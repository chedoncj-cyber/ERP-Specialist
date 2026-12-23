"""
Web knowledge fetcher for ERP documentation.
Fetches real-time content from ERP vendor documentation APIs and websites
to augment the local knowledge base with up-to-date configuration details.
"""

import os
import json
import time
import hashlib
import requests
from pathlib import Path
from datetime import datetime, timedelta
from urllib.parse import urljoin, urlparse, quote

# ─────────────────────────────────────────────────────────────────────────────
# Cache layer — saves fetched content to .tmp/web_cache/ to avoid repeat hits
# ─────────────────────────────────────────────────────────────────────────────
CACHE_DIR = Path(__file__).parent.parent / ".tmp" / "web_cache"
CACHE_TTL_HOURS = 24

ERP_DOC_SOURCES = {
    "SAP S/4HANA": [
        {
            "name": "SAP Help Portal",
            "base_url": "https://help.sap.com",
            "search_url": "https://help.sap.com/docs/search",
            "topics": [
                "SAP S/4HANA Cloud Best Practices",
                "Financial Accounting configuration",
                "Controlling configuration",
                "Material Management configuration",
                "Sales and Distribution configuration",
            ],
        },
        {
            "name": "SAP Best Practices Explorer",
            "base_url": "https://rapid.sap.com",
            "search_url": "https://rapid.sap.com/bp/scopeitems",
            "topics": ["scope items", "best practices", "localization"],
        },
    ],
    "Microsoft Dynamics 365 F&O": [
        {
            "name": "Microsoft Learn",
            "base_url": "https://learn.microsoft.com",
            "search_url": "https://learn.microsoft.com/en-us/dynamics365/finance",
            "topics": [
                "Finance module setup",
                "FastTrack implementation",
                "Data entities",
                "Financial management",
            ],
        },
    ],
    "Microsoft Dynamics 365 Business Central": [
        {
            "name": "Microsoft Learn BC",
            "base_url": "https://learn.microsoft.com",
            "search_url": "https://learn.microsoft.com/en-us/dynamics365/business-central",
            "topics": [
                "RapidStart setup",
                "Chart of accounts",
                "Posting groups",
                "Number series",
            ],
        },
    ],
    "Oracle Fusion Cloud ERP": [
        {
            "name": "Oracle Help Center",
            "base_url": "https://docs.oracle.com",
            "search_url": "https://docs.oracle.com/en/cloud/saas/financials",
            "topics": [
                "Rapid Implementation",
                "FBDI templates",
                "Chart of accounts setup",
                "Business units configuration",
            ],
        },
    ],
    "Workday": [
        {
            "name": "Workday Community",
            "base_url": "https://community.workday.com",
            "search_url": "https://community.workday.com/documentation",
            "topics": [
                "Workday Deployment Methodology",
                "Worktag configuration",
                "Business process framework",
                "Security groups",
            ],
        },
    ],
    "Oracle NetSuite": [
        {
            "name": "NetSuite Help Center",
            "base_url": "https://docs.oracle.com/en/cloud/saas/netsuite",
            "search_url": "https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help",
            "topics": [
                "SuiteSuccess implementation",
                "Chart of accounts",
                "SuiteFlow workflows",
                "CSV import",
            ],
        },
    ],
    "Infor CloudSuite": [
        {
            "name": "Infor Documentation",
            "base_url": "https://docs.infor.com",
            "search_url": "https://docs.infor.com",
            "topics": [
                "IIM methodology",
                "FastStart configuration",
                "ION integration",
                "BIRST analytics",
            ],
        },
    ],
    "Epicor ERP": [
        {
            "name": "Epicor Documentation",
            "base_url": "https://epicor.com",
            "search_url": "https://epicweb.epicor.com",
            "topics": [
                "Epicor Signature methodology",
                "Kinetic configuration",
                "DMT data migration",
                "BPM rules",
            ],
        },
    ],
    "Sage Intacct / Sage X3": [
        {
            "name": "Sage Knowledgebase",
            "base_url": "https://www.sagecity.com",
            "search_url": "https://www.sagecity.com/support_communities/sage_intacct",
            "topics": [
                "Sage Intacct setup",
                "Dimensions configuration",
                "Multi-entity consolidation",
                "Sage X3 manufacturing",
            ],
        },
    ],
    "IFS Cloud": [
        {
            "name": "IFS Documentation",
            "base_url": "https://docs.ifs.com",
            "search_url": "https://docs.ifs.com",
            "topics": [
                "AVP implementation",
                "EAM configuration",
                "FSM setup",
                "IFS Compose",
            ],
        },
    ],
}

# Public REST APIs that don't require authentication
PUBLIC_APIS = {
    "sap_best_practices": {
        "url": "https://rapid.sap.com/api/v1/public/scope-items",
        "description": "SAP Best Practices scope items catalog",
        "requires_auth": False,
    },
    "microsoft_learn": {
        "url": "https://learn.microsoft.com/api/search",
        "description": "Microsoft Learn documentation search",
        "requires_auth": False,
        "params": {"locale": "en-us", "facet": "category", "$filter": "category eq 'Documentation'"},
    },
}


def _cache_key(url: str, params: dict = None) -> str:
    raw = url + json.dumps(params or {}, sort_keys=True)
    return hashlib.md5(raw.encode()).hexdigest()


def _read_cache(key: str) -> dict | None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = CACHE_DIR / f"{key}.json"
    if not cache_file.exists():
        return None
    try:
        data = json.loads(cache_file.read_text(encoding="utf-8"))
        cached_at = datetime.fromisoformat(data.get("cached_at", "2000-01-01"))
        if datetime.now() - cached_at > timedelta(hours=CACHE_TTL_HOURS):
            return None
        return data
    except Exception:
        return None


def _write_cache(key: str, data: dict) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    data["cached_at"] = datetime.now().isoformat()
    (CACHE_DIR / f"{key}.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def _safe_get(url: str, params: dict = None, headers: dict = None,
              timeout: int = 15, retries: int = 2) -> dict:
    """HTTP GET with caching, retry, and rate-limit backoff."""
    key = _cache_key(url, params)
    cached = _read_cache(key)
    if cached:
        return cached

    default_headers = {
        "User-Agent": "ERPImplementationApp/1.0 (educational; documentation research)",
        "Accept": "application/json, text/html, */*",
    }
    if headers:
        default_headers.update(headers)

    for attempt in range(retries + 1):
        try:
            resp = requests.get(url, params=params, headers=default_headers,
                                timeout=timeout)
            if resp.status_code == 429:
                # Rate limited — wait and retry
                wait = int(resp.headers.get("Retry-After", 5)) * (attempt + 1)
                time.sleep(wait)
                continue
            if resp.status_code == 200:
                try:
                    result = {"status": "ok", "data": resp.json(), "source_url": url}
                except Exception:
                    result = {"status": "ok", "data": {"text": resp.text[:5000]}, "source_url": url}
                _write_cache(key, result)
                return result
            else:
                return {"status": "error", "code": resp.status_code, "source_url": url, "data": {}}
        except requests.exceptions.Timeout:
            if attempt == retries:
                return {"status": "timeout", "source_url": url, "data": {}}
        except requests.exceptions.RequestException as e:
            return {"status": "error", "message": str(e), "source_url": url, "data": {}}
        time.sleep(1)

    return {"status": "failed", "source_url": url, "data": {}}


# ─────────────────────────────────────────────────────────────────────────────
# Public ERP documentation fetchers
# ─────────────────────────────────────────────────────────────────────────────

def fetch_sap_best_practices(query: str = "") -> dict:
    """
    Fetch SAP Best Practices scope items from the public SAP Rapid portal.
    Returns a dict with scope items relevant to the query.
    """
    url = "https://rapid.sap.com/api/v1/public/scope-items"
    result = _safe_get(url, params={"language": "EN", "country": "US"} if not query else
                       {"language": "EN", "country": "US", "search": query})
    return {
        "source": "SAP Best Practices Explorer",
        "url": url,
        "status": result.get("status"),
        "scope_items": result.get("data", {}).get("scopeItems", result.get("data", {})),
    }


def fetch_microsoft_learn(erp_variant: str, query: str) -> dict:
    """
    Search Microsoft Learn documentation for D365 F&O or Business Central.
    Uses the public Microsoft Learn search API.
    """
    product_map = {
        "Microsoft Dynamics 365 F&O": "dynamics365",
        "Microsoft Dynamics 365 Business Central": "dynamics365",
    }
    product = product_map.get(erp_variant, "dynamics365")
    url = "https://learn.microsoft.com/api/search"
    params = {
        "search": query,
        "locale": "en-us",
        "facet": "products",
        "$filter": f"products/any(p: p eq '{product}')",
        "$top": "10",
    }
    result = _safe_get(url, params=params)
    items = []
    if result.get("status") == "ok":
        raw = result.get("data", {})
        for item in raw.get("results", [])[:10]:
            items.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "summary": item.get("description", "")[:300],
            })
    return {
        "source": "Microsoft Learn",
        "query": query,
        "status": result.get("status"),
        "articles": items,
    }


def fetch_oracle_docs(erp_variant: str, query: str) -> dict:
    """
    Search Oracle documentation (public) for Fusion Cloud or NetSuite.
    """
    oracle_product_map = {
        "Oracle Fusion Cloud ERP": "financials",
        "Oracle NetSuite": "netsuite",
    }
    product = oracle_product_map.get(erp_variant, "financials")
    url = f"https://docs.oracle.com/pls/topic/lookup"
    params = {"id": query, "product": product}
    result = _safe_get(url, params=params)
    return {
        "source": "Oracle Help Center",
        "query": query,
        "status": result.get("status"),
        "data": result.get("data", {}),
    }


def fetch_netsuite_docs(query: str) -> dict:
    """Fetch Oracle NetSuite public documentation."""
    url = "https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/bridgehead_N2282989.html"
    result = _safe_get(url)
    return {
        "source": "NetSuite Help Center",
        "query": query,
        "status": result.get("status"),
        "data": result.get("data", {}),
    }


# ─────────────────────────────────────────────────────────────────────────────
# Main knowledge enrichment function
# ─────────────────────────────────────────────────────────────────────────────

def enrich_erp_knowledge(erp_system: str, modules: list, topic: str = "") -> dict:
    """
    Fetch real-time documentation for the given ERP and return enriched
    knowledge that can supplement the local knowledge base.

    Returns:
        dict with keys: erp_system, fetched_at, sources, knowledge_snippets
    """
    snippets = []
    sources_hit = []

    query = topic or f"{erp_system} implementation configuration {' '.join(modules[:3])}"

    # SAP
    if erp_system == "SAP S/4HANA":
        result = fetch_sap_best_practices(query)
        sources_hit.append(result.get("source"))
        items = result.get("scope_items", {})
        if isinstance(items, list) and items:
            snippets.append({
                "source": result["source"],
                "type": "scope_items",
                "count": len(items),
                "sample": items[:5] if isinstance(items[0], dict) else [],
            })

    # Microsoft D365
    elif erp_system in ("Microsoft Dynamics 365 F&O", "Microsoft Dynamics 365 Business Central"):
        result = fetch_microsoft_learn(erp_system, query)
        sources_hit.append(result.get("source"))
        if result.get("articles"):
            snippets.append({
                "source": result["source"],
                "type": "documentation_articles",
                "articles": result["articles"],
            })

    # Oracle
    elif erp_system == "Oracle Fusion Cloud ERP":
        result = fetch_oracle_docs(erp_system, query)
        sources_hit.append(result.get("source"))
        snippets.append({"source": result["source"], "type": "oracle_docs", "data": result.get("data", {})})

    elif erp_system == "Oracle NetSuite":
        result = fetch_netsuite_docs(query)
        sources_hit.append(result.get("source"))
        snippets.append({"source": result["source"], "type": "netsuite_docs", "data": result.get("data", {})})

    # For other ERP systems we rely on the local knowledge base;
    # extend this section as vendor APIs become available.
    else:
        sources_hit.append("local_knowledge_base")
        snippets.append({
            "source": "local_knowledge_base",
            "type": "note",
            "message": f"No public API configured for {erp_system}. Using local OOB knowledge base.",
        })

    return {
        "erp_system": erp_system,
        "fetched_at": datetime.now().isoformat(),
        "query": query,
        "sources_queried": sources_hit,
        "knowledge_snippets": snippets,
    }


def get_erp_release_notes(erp_system: str) -> dict:
    """
    Attempt to fetch the latest release notes / what's new page for an ERP.
    Returns whatever is publicly accessible without authentication.
    """
    release_urls = {
        "SAP S/4HANA": "https://help.sap.com/whats-new/cf0cb2cb149647329b5d02aa96303f56",
        "Microsoft Dynamics 365 F&O": "https://learn.microsoft.com/en-us/dynamics365/finance/get-started/whats-new-changed",
        "Microsoft Dynamics 365 Business Central": "https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/whatsnew/whatsnew-overview",
        "Oracle Fusion Cloud ERP": "https://docs.oracle.com/en/cloud/saas/financials/24d/faups/whats-new-in-oracle-fusion-cloud-financials.html",
        "Workday": "https://community.workday.com/node/1082783",
        "Oracle NetSuite": "https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/bridgehead_N2282989.html",
        "Infor CloudSuite": "https://docs.infor.com",
        "Epicor ERP": "https://epicweb.epicor.com/support",
        "Sage Intacct / Sage X3": "https://www.sagecity.com/support_communities/sage_intacct",
        "IFS Cloud": "https://docs.ifs.com",
    }
    url = release_urls.get(erp_system, "")
    if not url:
        return {"status": "no_url", "erp_system": erp_system}

    result = _safe_get(url, timeout=10)
    return {
        "erp_system": erp_system,
        "release_notes_url": url,
        "status": result.get("status", "unknown"),
        "preview": str(result.get("data", {}).get("text", ""))[:500] if result.get("status") == "ok" else "",
    }


def _perplexity_research(erp_system: str, modules: list) -> str:
    """Use Perplexity to fetch live ERP documentation if the key is configured."""
    try:
        from tools.providers import call, is_available
    except ImportError:
        try:
            from providers import call, is_available
        except ImportError:
            return ""

    if not is_available("perplexity"):
        return ""

    query = (
        f"Latest {erp_system} implementation best practices "
        f"{', '.join(modules[:3])} configuration 2025 — "
        "OOB setup, transaction codes, menu paths, known issues"
    )
    system = (
        f"You are an {erp_system} implementation expert. "
        "Summarise the most current official documentation on the topics requested. "
        "Be concise and include specific version numbers, transaction codes, "
        "and configuration paths where available."
    )
    try:
        result = call("perplexity", query, system=system, max_tokens=2048)
        if result:
            return f"\n\n## LIVE RESEARCH — {erp_system} (Perplexity AI)\n{result}\n"
    except Exception:
        pass
    return ""


def build_web_knowledge_prompt_addition(erp_system: str, modules: list) -> str:
    """
    Fetch web knowledge and format it as a prompt addition for the AI generator.
    Tries Perplexity live search first; falls back to URL-scraping if unavailable.
    Returns a string to append to system/user prompts.
    """
    perplexity_addition = _perplexity_research(erp_system, modules)
    if perplexity_addition:
        return perplexity_addition

    knowledge = enrich_erp_knowledge(erp_system, modules)
    snippets = knowledge.get("knowledge_snippets", [])
    if not snippets:
        return ""

    lines = [f"\n\n## LIVE WEB KNOWLEDGE — {erp_system} (fetched {knowledge['fetched_at'][:10]})\n"]
    for snippet in snippets:
        source = snippet.get("source", "")
        stype = snippet.get("type", "")
        if stype == "documentation_articles":
            for art in snippet.get("articles", [])[:5]:
                title = art.get("title", "")
                summary = art.get("summary", "")
                url = art.get("url", "")
                if title:
                    lines.append(f"- **{title}**: {summary} [{url}]")
        elif stype == "scope_items" and snippet.get("sample"):
            lines.append(f"**SAP Best Practices Scope Items (sample):**")
            for item in snippet["sample"]:
                if isinstance(item, dict):
                    lines.append(f"  - {item.get('name', item.get('id', str(item)))}")
        elif snippet.get("message"):
            lines.append(f"*{snippet['message']}*")

    return "\n".join(lines) if len(lines) > 1 else ""


if __name__ == "__main__":
    # Quick test — run from project root
    print("Testing web knowledge fetcher...")
    result = enrich_erp_knowledge("Microsoft Dynamics 365 F&O",
                                  ["Finance", "Supply Chain Management"],
                                  "financial close configuration")
    print(json.dumps(result, indent=2, default=str))
