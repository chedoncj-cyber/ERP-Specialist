"""
ERP Data Caucus v4 — Daily Refresh Engine

Scans the web each day for new case studies, reseller documents, ISV add-ons,
implementation reports, and error/troubleshooting articles for ALL ERP systems
worldwide. Stores snippets + source URLs in persistent JSON files.

Storage:
  .tmp/caucus_snippets/YYYY-MM-DD/<erp_slug>.json
  .tmp/caucus_snippets/latest/<erp_slug>.json   (always the most recent)
  .tmp/caucus_snippets/index.json               (run manifest)

The caucus_generate() function in erp_caucus.py calls load_stored_snippets()
to augment live search results with the stored knowledge base.
"""

import os
import re
import json
import time
import hashlib
import threading
import requests
from datetime import date, datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

# ── Storage paths ─────────────────────────────────────────────────────────────
_BASE = Path(os.environ.get("OUTPUT_DIR", ".tmp")) / "caucus_snippets"
_LATEST_DIR = _BASE / "latest"
_INDEX_FILE = _BASE / "index.json"

_BASE.mkdir(parents=True, exist_ok=True)
_LATEST_DIR.mkdir(parents=True, exist_ok=True)

# ── All ERP systems to scan ───────────────────────────────────────────────────
ALL_ERPS = [
    "SAP S/4HANA",
    "Microsoft Dynamics 365 F&O",
    "Microsoft Dynamics 365 Business Central",
    "Microsoft Dynamics 365 CRM (Customer Engagement)",
    "Microsoft Dynamics 365 Contact Centre (CCaaS)",
    "Oracle Fusion Cloud ERP",
    "Oracle NetSuite",
    "Workday",
    "IFS Cloud",
    "Sage Intacct / Sage X3",
    "Epicor ERP",
    "Infor CloudSuite",
    "Unit4 ERP",
    "Acumatica",
    "SYSPRO",
    "Odoo",
]

# ── Search query templates per refresh topic ─────────────────────────────────
REFRESH_QUERIES = [
    # ── Vendor patches / release notes (kept at the top so they run first) ────
    "{erp} latest release notes patch update 2026 what's new official site",
    "{erp} 2026 release wave feature pack service pack cumulative update changelog",
    "{erp} security patch hotfix 2025 2026 vendor advisory version",
    "{erp} release schedule roadmap 2026 end of support upgrade version",
    "{erp} implementation case study 2025 2026 success digital transformation",
    "{erp} third party reseller implementation partner project report",
    "{erp} ISV add-on extension new 2025 2026 integration marketplace",
    "{erp} gold silver partner project delivery lessons learned",
    "{erp} implementation errors common issues troubleshooting solutions",
    "{erp} go-live post implementation review lessons learned",
    "{erp} ROI business value outcomes statistics implementation survey",
    "{erp} new release update features 2025 2026 module enhancement",
    "{erp} industry specific implementation finance manufacturing retail healthcare",
    "{erp} community forum user group blog implementation experience",
    # 3rd party application integration documentation
    "{erp} integration third party application Salesforce Shopify HubSpot connector guide",
    "{erp} API integration documentation webhook middleware connector setup",
    "{erp} third party software integration guide technical specification",
    "{erp} Boomi MuleSoft Dell Boomi Azure Logic Apps integration implementation",
    "{erp} payment gateway integration Stripe PayPal WooCommerce connector",
    "{erp} warehouse management WMS integration 3PL API documentation",
    "{erp} payroll HR integration ADP Paychex Ceridian BambooHR connector",
    "{erp} eCommerce integration Amazon Shopify Magento BigCommerce setup",
    "{erp} CRM integration Salesforce HubSpot Microsoft Dynamics 365 connector",
    "{erp} business intelligence BI Power BI Tableau Qlik integration guide",
]

# ── 3rd party app integration documentation sources ───────────────────────────
INTEGRATION_DOC_SOURCES = [
    "docs.microsoft.com",
    "help.sap.com",
    "docs.oracle.com",
    "developer.salesforce.com",
    "shopify.dev",
    "developers.hubspot.com",
    "docs.boomi.com",
    "docs.mulesoft.com",
    "docs.workato.com",
    "zapier.com/apps",
    "marketplace.dynamics.com",
    "appsource.microsoft.com",
    "apps.odoo.com",
    "apps.epicor.com",
]


def _erp_slug(erp: str) -> str:
    """Convert ERP name to filesystem-safe slug."""
    return re.sub(r"[^a-z0-9]+", "_", erp.lower()).strip("_")


def _search_perplexity_with_url(query: str) -> list[dict]:
    """Perplexity live web search via the Agent API (/v1/responses).

    The legacy /chat/completions + sonar-pro path was deprecated (403); use the
    new endpoint with model 'perplexity/sonar' so live web search works again.
    """
    api_key = os.environ.get("PERPLEXITY_API_KEY", "").strip()
    if not api_key:
        return []
    try:
        resp = requests.post(
            "https://api.perplexity.ai/v1/responses",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": "perplexity/sonar", "input": query, "max_output_tokens": 700},
            timeout=40,
        )
        if resp.status_code != 200:
            return []
        data = resp.json()
        text = data.get("output_text") or ""
        citations = []
        if not text:
            for item in data.get("output", []) or []:
                for block in item.get("content", []) or []:
                    if block.get("text"):
                        text += block["text"] + "\n"
                    for ann in block.get("annotations", []) or []:
                        url = ann.get("url") or ann.get("uri")
                        if url:
                            citations.append(url)
        snippets = [s.strip() for s in text.split("\n") if len(s.strip()) > 60][:6]
        out = []
        for i, s in enumerate(snippets):
            item = {"snippet": s, "source": "perplexity_search", "query": query}
            if i < len(citations):
                item["url"] = citations[i]
            out.append(item)
        return out
    except Exception:
        return []


def _search_tavily_with_url(query: str) -> list[dict]:
    """Tavily search returning title + URL + content."""
    api_key = os.environ.get("TAVILY_API_KEY", "").strip()
    if not api_key:
        return []
    try:
        resp = requests.post(
            "https://api.tavily.com/search",
            json={"api_key": api_key, "query": query, "search_depth": "advanced", "max_results": 5},
            timeout=15,
        )
        results = resp.json().get("results", [])
        return [
            {
                "snippet": r.get("content", "")[:500],
                "url": r.get("url", ""),
                "title": r.get("title", ""),
                "source": "tavily",
                "query": query,
            }
            for r in results if r.get("content")
        ]
    except Exception:
        return []


def _search_exa_with_url(query: str) -> list[dict]:
    """Exa neural search returning URL + text."""
    api_key = os.environ.get("EXA_API_KEY", "").strip()
    if not api_key:
        return []
    try:
        resp = requests.post(
            "https://api.exa.ai/search",
            headers={"x-api-key": api_key, "Content-Type": "application/json"},
            json={
                "query": query,
                "num_results": 5,
                "use_autoprompt": True,
                "contents": {"text": {"max_characters": 500}},
            },
            timeout=15,
        )
        results = resp.json().get("results", [])
        return [
            {
                "snippet": r.get("text", "")[:500],
                "url": r.get("url", ""),
                "title": r.get("title", ""),
                "source": "exa",
                "query": query,
            }
            for r in results if r.get("text")
        ]
    except Exception:
        return []


def _gdelt_query(raw: str) -> str:
    """Build a GDELT-valid query from an ERP name / raw phrase.

    GDELT ANDs every term, so a long natural-language string matches nothing.
    Slashes and punctuation also break parsing. We keep the ERP core terms and
    OR a few topical keywords so there is always something to match.
    """
    # Strip punctuation (notably the "/" in "S/4HANA") and collapse to words.
    core = re.sub(r"[^a-zA-Z0-9 ]+", " ", raw)
    words = [w for w in core.split() if len(w) > 1][:4]
    core_q = " ".join(words) if words else "ERP software"
    return f'{core_q} (ERP OR software OR AI OR cloud OR update)'


def _search_gdelt_with_url(query: str, _retried: bool = False) -> list[dict]:
    """GDELT article search — free, no key. Handles GDELT's 1-req/5s rate limit
    (returns plain-text 429) and over-constrained queries gracefully."""
    try:
        encoded = requests.utils.quote(_gdelt_query(query))
        url = (
            "https://api.gdeltproject.org/api/v2/doc/doc?"
            f"query={encoded}&mode=artlist&maxrecords=15&format=json&sort=datedesc"
        )
        resp = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0 (ERP-Specialist)"})

        # GDELT throttles to 1 request / 5s and replies with a plain-text 429.
        ctype = resp.headers.get("content-type", "")
        if resp.status_code == 429 or "application/json" not in ctype:
            if not _retried:
                time.sleep(5.5)
                return _search_gdelt_with_url(query, _retried=True)
            return []

        articles = resp.json().get("articles", []) or []
        return [
            {
                "snippet": (a.get("title", "") + " — " + a.get("seendescription", "")).strip(" —")[:500],
                "url": a.get("url", ""),
                "title": a.get("title", ""),
                "source": "gdelt",
                "query": query,
            }
            for a in articles if a.get("title")
        ]
    except Exception:
        return []


def _search_newsdata_with_url(query: str) -> list[dict]:
    """Newsdata.io search — 180 countries."""
    api_key = os.environ.get("NEWSDATA_API_KEY", "").strip()
    if not api_key:
        return []
    try:
        resp = requests.get(
            "https://newsdata.io/api/1/news",
            params={"apikey": api_key, "q": query, "language": "en", "size": 5},
            timeout=12,
        )
        articles = resp.json().get("results", [])
        return [
            {
                "snippet": (a.get("title", "") + ". " + (a.get("description") or ""))[:500],
                "url": a.get("link", ""),
                "title": a.get("title", ""),
                "source": "newsdata",
                "query": query,
            }
            for a in articles if a.get("title")
        ]
    except Exception:
        return []


def _parallel_refresh_search(query: str) -> list[dict]:
    """Fire all search providers simultaneously for a single query."""
    searchers = [
        _search_perplexity_with_url,
        _search_tavily_with_url,
        _search_exa_with_url,
        _search_gdelt_with_url,
        _search_newsdata_with_url,
    ]
    all_results = []
    with ThreadPoolExecutor(max_workers=5) as ex:
        futures = [ex.submit(fn, query) for fn in searchers]
        for future in as_completed(futures, timeout=20):
            try:
                all_results.extend(future.result(timeout=2))
            except Exception:
                pass
    return all_results


def _deduplicate_snippets(items: list[dict]) -> list[dict]:
    """Deduplicate by URL first, then by first 80 chars of snippet."""
    seen_urls = set()
    seen_text = set()
    uniq = []
    for item in items:
        url = item.get("url", "").strip()
        text_key = item.get("snippet", "").lower()[:80].strip()
        if url and url in seen_urls:
            continue
        if text_key and text_key in seen_text:
            continue
        if url:
            seen_urls.add(url)
        if text_key:
            seen_text.add(text_key)
        uniq.append(item)
    return uniq


def refresh_erp(erp_system: str, today_str: str = None) -> dict:
    """
    Run all refresh queries for one ERP. Returns a result dict with
    all snippets + URLs found, deduped, with metadata.
    Includes: generic topic queries + site:-targeted vendor & reseller queries.
    """
    today_str = today_str or date.today().isoformat()
    slug = _erp_slug(erp_system)
    all_results: list[dict] = []

    # ── Generic topic queries ──────────────────────────────────────────────────
    for template in REFRESH_QUERIES:
        query = template.format(erp=erp_system)
        try:
            results = _parallel_refresh_search(query)
            all_results.extend(results)
        except Exception:
            pass
        time.sleep(0.3)

    # ── Site:-targeted queries: official vendor + reseller sites ───────────────
    try:
        from tools.erp_sites import build_site_targeted_queries, get_reseller_sites, ERP_GENERAL_SOURCES
        # Site-targeted queries for authoritative sources
        site_queries = build_site_targeted_queries(
            erp_system, "implementation case study", []
        )
        for q in site_queries[:12]:  # cap to avoid rate limits
            try:
                results = _parallel_refresh_search(q)
                # Tag these results as site-targeted
                for r in results:
                    r["site_targeted"] = True
                all_results.extend(results)
            except Exception:
                pass
            time.sleep(0.2)

        # Additional reseller case-study specific queries
        resellers = get_reseller_sites(erp_system)[:8]
        for reseller in resellers:
            domain = reseller["url"].split("/")[0]
            q = f"site:{domain} {erp_system} case study implementation success"
            try:
                results = _parallel_refresh_search(q)
                for r in results:
                    r["reseller"] = reseller["name"]
                    r["reseller_url"] = reseller["url"]
                    r["site_targeted"] = True
                all_results.extend(results)
            except Exception:
                pass
            time.sleep(0.2)

        # General ERP news aggregators
        for source in ERP_GENERAL_SOURCES[:5]:
            q = f"site:{source['url']} {erp_system} implementation"
            try:
                results = _parallel_refresh_search(q)
                for r in results:
                    r["aggregator"] = source["name"]
                    r["site_targeted"] = True
                all_results.extend(results)
            except Exception:
                pass
            time.sleep(0.2)
    except Exception:
        pass

    # ── 3rd party application integration documentation (all 30 apps) ─────────
    # Uses build_integration_refresh_queries() which covers all 30 apps × this ERP
    try:
        from tools.third_party_integrations import build_integration_refresh_queries
        integration_queries = build_integration_refresh_queries(erp_system)
        for q in integration_queries[:40]:  # cap: 30 apps × 3 queries each but space-limited
            try:
                results = _parallel_refresh_search(q)
                for r in results:
                    r["integration_doc"] = True
                all_results.extend(results)
            except Exception:
                pass
            time.sleep(0.15)
    except Exception:
        # Fallback: generic integration doc sources
        for domain in INTEGRATION_DOC_SOURCES[:8]:
            q = f"site:{domain} {erp_system} integration setup documentation"
            try:
                results = _parallel_refresh_search(q)
                for r in results:
                    r["integration_doc"] = True
                    r["integration_domain"] = domain
                all_results.extend(results)
            except Exception:
                pass
            time.sleep(0.2)

    deduped = _deduplicate_snippets(all_results)

    result = {
        "erp_system":    erp_system,
        "date":          today_str,
        "refreshed_at":  datetime.utcnow().isoformat() + "Z",
        "total_hits":    len(deduped),
        "snippets":      deduped[:60],  # cap at 60 stored items per ERP per day
        "queries_run":   len(REFRESH_QUERIES),
    }

    # Write to daily dir
    daily_dir = _BASE / today_str
    daily_dir.mkdir(parents=True, exist_ok=True)
    (daily_dir / f"{slug}.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Write to latest
    (_LATEST_DIR / f"{slug}.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Also persist every snippet + URL to the searchable Data Caucus DB
    # (SQLite + FTS5) so intelligence accumulates and is retrievable for RAG.
    try:
        import tools.caucus_db as caucus_db
        caucus_db.save_items(deduped, "live", erp_system)
    except Exception:
        pass

    return result


def refresh_all_erps(erp_list: list[str] = None, max_workers: int = 4) -> dict:
    """
    Daily refresh — scan all ERPs in parallel. Called by the scheduler.
    Returns summary dict with per-ERP hit counts.
    """
    erp_list = erp_list or ALL_ERPS
    today_str = date.today().isoformat()
    summary = {
        "date": today_str,
        "started_at": datetime.utcnow().isoformat() + "Z",
        "erps_scanned": len(erp_list),
        "results": {},
    }

    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futures = {ex.submit(refresh_erp, erp, today_str): erp for erp in erp_list}
        for future in as_completed(futures, timeout=600):
            erp = futures[future]
            try:
                result = future.result(timeout=10)
                summary["results"][erp] = {
                    "total_hits": result["total_hits"],
                    "refreshed_at": result["refreshed_at"],
                }
            except Exception as e:
                summary["results"][erp] = {"error": str(e)}

    summary["completed_at"] = datetime.utcnow().isoformat() + "Z"

    # Update index
    index = {}
    if _INDEX_FILE.exists():
        try:
            index = json.loads(_INDEX_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    index[today_str] = summary
    _INDEX_FILE.write_text(json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8")

    return summary


def load_stored_snippets(erp_system: str, max_snippets: int = 10) -> list[dict]:
    """
    Load latest stored snippets for an ERP from the latest/ dir, always prefixed
    with the durable Solution-Blueprint knowledge seed so the Data Caucus has a
    reliable baseline even before any live refresh has run.
    Returns list of {snippet, url, title, source} dicts.
    """
    # Durable seeded knowledge (survives daily refresh) comes first:
    # solution-blueprint structure + OOB implementation knowledge (vendor OOB
    # transformations, reseller/SI delivery patterns, all-industry profiles).
    seed: list[dict] = []
    try:
        from tools.solution_blueprint_seed import load_solution_knowledge
        seed += load_solution_knowledge(erp_system)
    except Exception:
        pass
    try:
        from tools.implementation_caucus_seed import load_implementation_knowledge
        seed += load_implementation_knowledge(erp_system)
    except Exception:
        pass
    try:
        from tools.compliance_caucus_seed import load_compliance_knowledge
        seed += load_compliance_knowledge()  # global frameworks baseline
    except Exception:
        pass

    live: list[dict] = []
    slug = _erp_slug(erp_system)
    latest_file = _LATEST_DIR / f"{slug}.json"
    if latest_file.exists():
        try:
            live = json.loads(latest_file.read_text(encoding="utf-8")).get("snippets", [])
        except Exception:
            live = []

    return (seed + live)[:max_snippets] if (seed or live) else []


def get_refresh_index() -> dict:
    """Return the full refresh run index."""
    if not _INDEX_FILE.exists():
        return {}
    try:
        return json.loads(_INDEX_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def get_latest_summary() -> dict:
    """Return summary of the most recent refresh run."""
    index = get_refresh_index()
    if not index:
        return {"status": "no_refresh_run_yet"}
    latest_date = max(index.keys())
    return {**index[latest_date], "date": latest_date}


# ── Background scheduler (twice daily: 02:00 + 14:00 UTC) ────────────────────

_refresh_thread: threading.Thread = None
_stop_event = threading.Event()
_REFRESH_HOURS = (2, 14)  # 02:00 and 14:00 UTC


def _caucus_is_empty() -> bool:
    try:
        import tools.caucus_db as caucus_db
        return int(caucus_db.stats().get("total", 0)) == 0
    except Exception:
        return False


def _scheduler_loop():
    """Background thread: run refresh_all_erps() TWICE per day (02:00 + 14:00 UTC),
    plus immediately on startup when the caucus is empty (e.g. after a deploy
    wiped ephemeral storage) so intelligence is never missing for long."""
    def _refresh_blueprints():
        # Live blueprint matrix (partners/SIs + industries) layered on the curated
        # seed — keeps Solution Roadmap / FDD / FRD generation current.
        try:
            from tools.global_blueprints_live_refresh import refresh_blueprints_matrix
        except Exception:
            try:
                from global_blueprints_live_refresh import refresh_blueprints_matrix
            except Exception:
                return
        try:
            refresh_blueprints_matrix()
        except Exception:
            pass

    # Startup-if-empty: repopulate right after a deploy.
    if not _stop_event.is_set() and _caucus_is_empty():
        try:
            refresh_all_erps()
            _refresh_blueprints()
        except Exception:
            pass

    while not _stop_event.is_set():
        now = datetime.utcnow()
        # Seconds until the next scheduled hour (02:00 or 14:00 UTC).
        candidates = []
        for h in _REFRESH_HOURS:
            secs = ((h - now.hour - 1) % 24) * 3600 + (60 - now.minute) * 60 + (60 - now.second)
            if secs < 60:
                secs += 86400
            candidates.append(secs)
        _stop_event.wait(timeout=min(candidates))
        if not _stop_event.is_set():
            try:
                refresh_all_erps()
                _refresh_blueprints()
            except Exception:
                pass


def start_daily_refresh():
    """Start the background daily refresh scheduler (call once at app startup)."""
    global _refresh_thread
    if _refresh_thread is None or not _refresh_thread.is_alive():
        _refresh_thread = threading.Thread(target=_scheduler_loop, daemon=True, name="caucus-daily-refresh")
        _refresh_thread.start()


def stop_daily_refresh():
    """Signal the background refresh thread to stop."""
    _stop_event.set()
