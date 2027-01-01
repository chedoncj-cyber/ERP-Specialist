"""
Data Caucus store — persistent, searchable intelligence brain (ERP Specialist).

Mirrors the Govisk ExecCom caucus: a SQLite DB + FTS5 full-text search so every
snippet and source URL captured from the daily ERP intelligence refresh and the
knowledge seeds is stored durably, deduplicated, instantly searchable, and
retrievable as context when generating documents (RAG).

DB path prefers DATA_DIR (mount /data as an Azure Files volume for permanence),
then OUTPUT_DIR, then ./.tmp.
"""
from __future__ import annotations
import os
import re
import sqlite3
import hashlib
import threading
from datetime import datetime, timezone
from pathlib import Path


def _resolve_dir() -> Path:
    data_dir = os.getenv("DATA_DIR", "")
    if data_dir and Path(data_dir).exists():
        return Path(data_dir)
    out = os.getenv("OUTPUT_DIR", "")
    if out:
        return Path(out)
    return Path(__file__).parent.parent / ".tmp"


DB_PATH = _resolve_dir() / "caucus.db"

_lock = threading.Lock()
_conn: sqlite3.Connection | None = None


def _hash(url: str, snippet: str) -> str:
    basis = (url.strip().lower() or snippet.strip().lower()[:160])
    return hashlib.sha256(basis.encode("utf-8", "replace")).hexdigest()


def _connect() -> sqlite3.Connection:
    global _conn
    if _conn is not None:
        return _conn
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    # Concurrent writers (blueprint seeds, the twice-daily refresh, requests)
    # WAIT for the lock rather than failing with "database is locked".
    # NOT WAL — the DB is on the Azure Files (/data) SMB mount where WAL's
    # shared memory is unsupported; busy_timeout alone fixes the locking error.
    cx = sqlite3.connect(str(DB_PATH), timeout=30.0, check_same_thread=False)
    cx.row_factory = sqlite3.Row
    cx.execute("PRAGMA busy_timeout=30000")
    cx.executescript(
        """
        CREATE TABLE IF NOT EXISTS caucus (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            hash       TEXT UNIQUE,
            snippet    TEXT,
            url        TEXT,
            title      TEXT,
            region     TEXT,
            source     TEXT,
            date       TEXT,
            topic      TEXT,
            created_at TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_caucus_region ON caucus(region);
        CREATE INDEX IF NOT EXISTS idx_caucus_date   ON caucus(date);
        CREATE INDEX IF NOT EXISTS idx_caucus_source ON caucus(source);
        CREATE VIRTUAL TABLE IF NOT EXISTS caucus_fts
            USING fts5(snippet, title, region, source, content='caucus', content_rowid='id');
        CREATE TRIGGER IF NOT EXISTS caucus_ai AFTER INSERT ON caucus BEGIN
            INSERT INTO caucus_fts(rowid, snippet, title, region, source)
            VALUES (new.id, new.snippet, new.title, new.region, new.source);
        END;
        CREATE TRIGGER IF NOT EXISTS caucus_ad AFTER DELETE ON caucus BEGIN
            INSERT INTO caucus_fts(caucus_fts, rowid, snippet, title, region, source)
            VALUES ('delete', old.id, old.snippet, old.title, old.region, old.source);
        END;
        """
    )
    cx.commit()
    _conn = cx
    return cx


def save_snippet(snippet: str = "", url: str = "", title: str = "",
                 region: str = "", source: str = "", date: str = "",
                 topic: str = "") -> bool:
    """Insert one entry (deduplicated by url/snippet hash). Returns True if new."""
    snippet = (snippet or "").strip()
    url = (url or "").strip()
    if not snippet and not url:
        return False
    h = _hash(url, snippet)
    with _lock:
        cx = _connect()
        try:
            cx.execute(
                "INSERT INTO caucus(hash,snippet,url,title,region,source,date,topic,created_at) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (h, snippet[:2000], url, (title or "")[:300], region or "", source or "",
                 date or "", topic or "", datetime.now(timezone.utc).isoformat()),
            )
            cx.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        except Exception:
            return False


def save_items(items, feed_kind: str = "", region: str = "") -> int:
    """Save a list of snippet/feed items. Accepts dicts with snippet/content/
    url/citations (the shape used by caucus_refresh and the knowledge seeds).
    Returns count of NEW rows added."""
    if not isinstance(items, list):
        return 0
    added = 0
    for it in items:
        if not isinstance(it, dict):
            continue
        snippet = str(it.get("snippet") or it.get("content") or it.get("summary") or "").strip()
        title = str(it.get("title") or "").strip()
        cites = it.get("citations") if isinstance(it.get("citations"), list) else []
        cites = [c for c in cites if isinstance(c, str) and c.startswith("http")]
        url = str(it.get("url") or it.get("audit_url") or it.get("source_url")
                  or (cites[0] if cites else "")).strip()
        src = f"{feed_kind}:{it.get('source','')}".strip(":")
        reg = region or str(it.get("erp_system") or it.get("region") or "")
        date = str(it.get("date") or it.get("query") or "")
        if save_snippet(snippet, url, title, reg, src, date, it.get("query", "")):
            added += 1
        for u in cites[1:]:
            if save_snippet("", u, title, reg, src, date, ""):
                added += 1
    return added


def _fts_query(q: str) -> str:
    terms = re.findall(r"[A-Za-z0-9]+", q or "")
    return " OR ".join(f'{t}*' for t in terms) if terms else ""


def search(query: str = "", region: str = "", source: str = "",
           limit: int = 25) -> list[dict]:
    """Full-text + filtered search over the caucus (newest-first within relevance)."""
    cx = _connect()
    limit = max(1, min(int(limit or 25), 200))
    params: list = []
    if query and query.strip():
        sql = ("SELECT c.* FROM caucus_fts f JOIN caucus c ON c.id = f.rowid "
               "WHERE caucus_fts MATCH ? ")
        params.append(_fts_query(query) or query)
        if region:
            sql += "AND c.region LIKE ? "; params.append(f"%{region}%")
        if source:
            sql += "AND c.source LIKE ? "; params.append(f"%{source}%")
        sql += "ORDER BY c.date DESC, c.id DESC LIMIT ?"; params.append(limit)
    else:
        sql = "SELECT * FROM caucus WHERE 1=1 "
        if region:
            sql += "AND region LIKE ? "; params.append(f"%{region}%")
        if source:
            sql += "AND source LIKE ? "; params.append(f"%{source}%")
        sql += "ORDER BY date DESC, id DESC LIMIT ?"; params.append(limit)
    try:
        return [dict(r) for r in cx.execute(sql, params).fetchall()]
    except Exception:
        return []


def recent(limit: int = 25, region: str = "") -> list[dict]:
    return search(query="", region=region, limit=limit)


def stats() -> dict:
    cx = _connect()
    try:
        total = cx.execute("SELECT COUNT(*) FROM caucus").fetchone()[0]
        with_url = cx.execute("SELECT COUNT(*) FROM caucus WHERE url != ''").fetchone()[0]
        regions = cx.execute(
            "SELECT region, COUNT(*) n FROM caucus GROUP BY region ORDER BY n DESC LIMIT 15"
        ).fetchall()
        latest = cx.execute("SELECT MAX(date) FROM caucus").fetchone()[0]
        return {
            "total": total, "with_url": with_url, "latest_date": latest,
            "db_path": str(DB_PATH), "persistent": bool(os.getenv("DATA_DIR") and Path(os.getenv("DATA_DIR")).exists()),
            "by_region": {r["region"] or "unknown": r["n"] for r in regions},
        }
    except Exception as exc:
        return {"total": 0, "error": str(exc), "db_path": str(DB_PATH)}


def context_for(query: str, region: str = "", limit: int = 8) -> str:
    """RAG helper: compact context block of the most relevant stored intelligence
    (snippet + url) for injecting into document generation."""
    rows = search(query=query, region=region, limit=limit)
    lines = []
    for r in rows:
        snip = (r.get("snippet") or "").strip()
        url = (r.get("url") or "").strip()
        if not snip and not url:
            continue
        lines.append(f"- {snip[:300]}" + (f" (source: {url})" if url else ""))
    if not lines:
        return ""
    return ("PRIOR CAUCUS INTELLIGENCE (recent ERP implementation signals; use to "
            "ground the document and cite these sources where relevant):\n" + "\n".join(lines))


if __name__ == "__main__":
    import sys, json
    if "--stats" in sys.argv:
        print(json.dumps(stats(), indent=2))
    elif "--search" in sys.argv:
        i = sys.argv.index("--search")
        q = sys.argv[i + 1] if len(sys.argv) > i + 1 else ""
        for row in search(q, limit=10):
            print(f"[{row.get('date')}] {row.get('region')} — {(row.get('snippet') or '')[:90]} {row.get('url')}")
    else:
        print("Caucus DB at", DB_PATH, "| stats:", stats())
