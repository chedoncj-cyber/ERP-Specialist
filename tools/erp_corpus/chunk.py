"""
ERP Corpus — Chunk dataclass
One chunk = one discrete piece of ERP implementation knowledge, ready for embedding.
Mirrors Govisk's CorpusChunk but adapted for ERP vendor/module taxonomy.
"""

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

_data_root = os.getenv("DATA_DIR")
CORPUS_DIR = Path(_data_root) / "corpus" / "erp" if _data_root else Path(__file__).parent.parent.parent / ".corpus" / "erp"
CORPUS_DIR.mkdir(parents=True, exist_ok=True)


class ERPCorpusChunk:
    """
    A single ERP implementation knowledge chunk ready for embedding.

    Fields map to Qdrant payload so every field can be used as a filter.
    """

    __slots__ = (
        "id",
        "vendor",           # "SAP S/4HANA" | "Microsoft D365 F&O" | "Oracle Fusion" | ...
        "version",          # "2023" | "10.0.1" | "latest"
        "module",           # "Financial Accounting" | "Materials Management" | ...
        "region",           # "Global" | "UK" | "EU" | "US" | "APAC" | ...
        "doc_type",         # "FRD" | "FDD" | "Config" | "Migration" | "UAT" | "Integration" | ...
        "category",         # "Configuration" | "Best Practice" | "Error Resolution" | ...
                            # "Data Migration" | "Integration" | "Go-Live" | "Licensing" | ...
        "rule_ref",         # "SAP Note 2755786" | "MS KB4587148" | "Best Practice" | ...
        "title",            # Short descriptive title (50 chars max)
        "text",             # The actual knowledge text (150-400 words)
        "source",           # "SAP Community" | "Microsoft Learn" | "AI-generated" | "OOB Knowledge"
        "severity_signal",  # "Critical" | "Important" | "Advisory"
        "tags",             # ["finance", "go-live", "cloud", "s4hana", "migration"]
        "created_at",       # ISO 8601 timestamp
    )

    def __init__(self, **kwargs):
        for k in self.__slots__:
            setattr(self, k, kwargs.get(k, ""))
        # tags must be a list
        if isinstance(self.tags, str):
            self.tags = [t.strip() for t in self.tags.split(",") if t.strip()]
        if not self.tags:
            self.tags = []
        # Auto-generate stable ID from content fingerprint
        if not self.id:
            fingerprint = f"{self.vendor}|{self.module}|{self.rule_ref}|{self.text[:120]}"
            self.id = hashlib.sha256(fingerprint.encode()).hexdigest()[:16]
        if not self.created_at:
            self.created_at = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> dict:
        return {k: getattr(self, k) for k in self.__slots__}

    @classmethod
    def from_dict(cls, d: dict) -> "ERPCorpusChunk":
        return cls(**d)

    def save(self) -> Path:
        """Persist this chunk as JSON to .corpus/erp/{vendor}/{module}/"""
        vendor_slug = self.vendor.lower().replace(" ", "_").replace("/", "_").replace(".", "")
        module_slug = self.module.lower().replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "")
        dest = CORPUS_DIR / vendor_slug / module_slug
        dest.mkdir(parents=True, exist_ok=True)
        path = dest / f"{self.id}.json"
        path.write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False))
        return path


# ── Bulk helpers ──────────────────────────────────────────────────────────────

def load_corpus_chunks(
    vendor: str | None = None,
    module: str | None = None,
) -> list[ERPCorpusChunk]:
    """Load all chunks from disk, optionally filtered by vendor and/or module."""
    root = CORPUS_DIR
    chunks: list[ERPCorpusChunk] = []

    if vendor:
        vendor_slug = vendor.lower().replace(" ", "_").replace("/", "_").replace(".", "")
        roots = [root / vendor_slug]
    else:
        roots = [d for d in root.iterdir() if d.is_dir()] if root.exists() else []

    for vdir in roots:
        if not vdir.exists():
            continue
        if module:
            module_slug = module.lower().replace(" ", "_").replace("/", "_").replace("(", "").replace(")", "")
            mdirs = [vdir / module_slug]
        else:
            mdirs = [d for d in vdir.iterdir() if d.is_dir()]
        for mdir in mdirs:
            if not mdir.exists():
                continue
            for f in mdir.glob("*.json"):
                try:
                    chunks.append(ERPCorpusChunk.from_dict(json.loads(f.read_text())))
                except Exception:
                    pass
    return chunks


def corpus_stats() -> dict:
    """Return chunk counts by vendor."""
    stats: dict[str, int] = {}
    if not CORPUS_DIR.exists():
        return stats
    for vdir in CORPUS_DIR.iterdir():
        if vdir.is_dir():
            count = sum(1 for _ in vdir.rglob("*.json"))
            stats[vdir.name] = count
    stats["_total"] = sum(stats.values())
    return stats
