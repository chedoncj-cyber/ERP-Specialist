"""
global_blueprints_live_refresh.py — LIVE layer (option b) on top of the curated
solution-blueprint seed (global_solution_blueprints_seed.py).

Twice daily it pulls the latest:
  • Partner / SI solution IP & accelerators (per implementation partner)
  • Industry ERP-transformation trends & solution best-practice
and persists them to the Data Caucus (feed 'blueprint-live', tagged) so Solution
Roadmap / FDD / FRD generation stays current.

Vendor + reseller live updates already come from caucus_refresh.refresh_all_erps
(site-targeted vendor/reseller queries); this module adds the PARTNER-per-industry
and INDUSTRY dimensions so the whole blueprint matrix is kept live.

Run:  python tools/global_blueprints_live_refresh.py
"""
from __future__ import annotations
import time


def _search(query: str) -> list[dict]:
    """Reuse the platform's multi-provider live search (Perplexity/Tavily/Exa/GDELT/Newsdata)."""
    try:
        from tools.caucus_refresh import _parallel_refresh_search, _deduplicate_snippets
        return _deduplicate_snippets(_parallel_refresh_search(query))
    except Exception:
        try:
            from caucus_refresh import _parallel_refresh_search, _deduplicate_snippets
            return _deduplicate_snippets(_parallel_refresh_search(query))
        except Exception:
            return []


def _caucus():
    try:
        import tools.caucus_db as caucus_db
    except Exception:
        import caucus_db
    return caucus_db


def _save(items: list[dict], tag: str) -> int:
    if not items:
        return 0
    for it in items:
        if isinstance(it, dict):
            it.setdefault("tags", [])
            for t in (tag, "blueprint", "live"):
                if t not in it["tags"]:
                    it["tags"].append(t)
    try:
        return _caucus().save_items(items, "blueprint-live", "")
    except Exception:
        return 0


def refresh_partner_ip() -> int:
    """Latest solution IP / accelerators / delivery methodology per partner/SI."""
    try:
        from tools.global_solution_blueprints_seed import PARTNERS
    except Exception:
        from global_solution_blueprints_seed import PARTNERS
    added = 0
    for p, d in PARTNERS.items():
        q = (f"{p} ERP CRM implementation solution accelerator industry blueprint "
             f"2026 2027 {d.get('vendors', '')} delivery methodology transformation")
        added += _save(_search(q), f"partner:{p}")
        time.sleep(0.2)
    return added


def refresh_industry_trends() -> int:
    """Latest ERP transformation trends / solution best-practice per industry."""
    try:
        from tools.global_solution_blueprints_seed import INDUSTRIES
    except Exception:
        from global_solution_blueprints_seed import INDUSTRIES
    added = 0
    for ind in INDUSTRIES:
        q = (f"{ind} ERP digital transformation solution 2026 2027 best practice "
             f"blueprint modules integration roadmap implementation")
        added += _save(_search(q), f"industry:{ind}")
        time.sleep(0.2)
    return added


def refresh_blueprints_matrix() -> dict:
    """Run the full live blueprint refresh (partners + industries). Idempotent
    in the Caucus (content-hash dedup). Called twice daily by the scheduler."""
    p = refresh_partner_ip()
    i = refresh_industry_trends()
    return {"partner_items": p, "industry_items": i, "total": p + i}


if __name__ == "__main__":
    print("Live blueprint refresh:", refresh_blueprints_matrix())
