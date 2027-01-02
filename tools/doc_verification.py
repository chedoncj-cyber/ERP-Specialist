"""
doc_verification.py — cite-or-omit grounding/verification for generated ERP docs,
the ERP analogue of GovRisk's report_verification.py.

ERP design docs are structured JSON (sections -> content) with no inline
citations, so the grounding signal is CORROBORATION by the ERP Data Caucus
(caucus_db.context_for) — the authoritative blueprint / OOB-knowledge brain. Each
section is tiered:

  high    — corroborated by the Data Caucus for this ERP system, or has no
            specific technical/factual claim to verify.
  low     — makes technical/factual claims (modules, figures, integration tech)
            with no corroboration in the caucus → candidate hallucination.

Non-destructive: annotations are attached as a top-level result["_verification"]
block (per-section confidence + overall verified_ratio). Section CONTENT is never
mutated, so the document builder renders exactly what the model produced — the
verification block is there for the eval harness, an audit view, or an analyst
sign-off gate.
"""
from __future__ import annotations

import os
import re
import sys

_TECH_RE = re.compile(r"[A-Z][A-Za-z0-9+./#-]{2,}|\b\d+(?:\.\d+)?\s?(?:%|days?|weeks?|months?|FTE|users?)\b", re.IGNORECASE)
_MONEY_RE = re.compile(r"[£$€]\s?\d|\b\d+(?:\.\d+)?\s?(?:million|billion|bn|k)\b", re.IGNORECASE)


def _flatten(val) -> str:
    if val is None:
        return ""
    if isinstance(val, str):
        return val
    if isinstance(val, list):
        return " ".join(_flatten(v) for v in val)
    if isinstance(val, dict):
        return " ".join(_flatten(v) for v in val.values())
    return str(val)


def _has_claims(text: str) -> bool:
    return bool(_MONEY_RE.search(text) or len(_TECH_RE.findall(text)) >= 2)


def _keywords(text: str, limit: int = 6) -> str:
    toks = re.findall(r"[A-Z][A-Za-z0-9+./#-]{3,}", text)
    seen, out = set(), []
    for t in toks:
        tl = t.lower()
        if tl not in seen:
            seen.add(tl)
            out.append(t)
        if len(out) >= limit:
            break
    return " ".join(out)


def _corroborates(erp_system: str, text: str) -> bool:
    """True only if the SECTION's own distinctive tokens (not merely the ERP
    name) actually appear in the caucus context — otherwise scoping by ERP name
    alone would make every section look corroborated."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import caucus_db
        erp_toks = set(re.findall(r"[a-z0-9]+", (erp_system or "").lower()))
        probe = {t.lower() for t in re.findall(r"[A-Z][A-Za-z0-9+./#-]{3,}", text)}
        probe = {t for t in probe if t not in erp_toks}
        if not probe:
            return True  # nothing distinctive beyond the ERP name to verify
        query = f"{erp_system} {' '.join(sorted(probe))}".strip()
        ctx = (caucus_db.context_for(query, limit=5) or "").lower()
        if not ctx.strip():
            return False
        hits = sum(1 for t in probe if t in ctx)
        return hits >= max(1, round(0.3 * len(probe)))
    except Exception:
        return False


def verify_doc(result: dict, erp_system: str = "", modules: list | None = None) -> dict:
    """Attach result['_verification'] with per-section confidence + verified_ratio.
    Never mutates section content. Returns the same result dict."""
    if not isinstance(result, dict):
        return result
    sections = result.get("sections")
    if not isinstance(sections, dict):
        return result

    per_section: dict[str, str] = {}
    tiers = {"high": 0, "low": 0}
    for key, val in sections.items():
        text = _flatten(val).strip()
        if not text or not _has_claims(text):
            per_section[key] = "high"          # nothing specific to verify
            tiers["high"] += 1
            continue
        if _corroborates(erp_system, text):
            per_section[key] = "high"
            tiers["high"] += 1
        else:
            per_section[key] = "low"
            tiers["low"] += 1

    total = sum(tiers.values()) or 1
    result["_verification"] = {
        "erp_system": erp_system,
        "sections": per_section,
        "tiers": tiers,
        "verified_ratio": round(tiers["high"] / total, 3),
        "low_confidence_sections": [k for k, v in per_section.items() if v == "low"],
        "note": ("per-section grounding vs the ERP Data Caucus; low-confidence "
                 "sections make technical/factual claims not corroborated by the "
                 "caucus and warrant analyst review before client delivery"),
    }
    return result


if __name__ == "__main__":
    demo = {"sections": {
        "executive_summary": "This project modernises finance on Microsoft Dynamics 365 F&O.",
        "integration": "Integrate via Dual-write to Dataverse and Azure Service Bus using OData v4 APIs.",
        "effort": "Estimated 120 days and 6 FTE across 3 sprints costing £450k.",
    }}
    import json
    print(json.dumps(verify_doc(demo, erp_system="Microsoft Dynamics 365 F&O")["_verification"], indent=2))
