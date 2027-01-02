"""
doc_eval.py — automated correctness scorer for generated ERP documents
(FRD / FDD / Solution Blueprint / Training Manual), the ERP analogue of GovRisk's
report_eval.py. Makes doc correctness MEASURED, not guessed.

Dimensions (automatable, no hand-labelling):

  vendor     — the doc uses the CORRECT ERP system's technology/terminology and
               does NOT bleed another vendor's exclusive tech (e.g. "ABAP" (SAP)
               or "SuiteScript" (NetSuite) inside a Dynamics 365 F&O doc). This is
               the ERP equivalent of "correct regulator for the region" — the
               #1 correctness failure for ERP docs is cross-vendor contamination.
  grounding  — factual/technical claims are backed by cited sources.
  structure  — required sections for the doc type are present.
  no_refusal — no LLM refusal / stale-cutoff boilerplate leaked in.

Vendor truth comes from global_solution_blueprints_seed.VENDORS: each vendor's
`dev` + `integration` text yields distinctive technical tokens; tokens unique to
ONE vendor are "exclusive" and used to detect contamination.
"""
from __future__ import annotations

import os
import re
import sys
import json
import argparse

_URL_RE = re.compile(r"https?://[^\s)>\]]+", re.IGNORECASE)
_YEAR_RE = re.compile(r"\b(?:19|20)\d{2}\b")

REFUSAL_RE = re.compile(
    r"as an ai\b|as a language model\b|i cannot provide|i can'?t provide|"
    r"i am unable to|i'?m unable to|knowledge (?:was|is)(?: last)? updated|"
    r"knowledge cut-?off|i do not have access|i don'?t have access",
    re.IGNORECASE,
)

# Distinctive multi-word / acronym tech tokens worth matching (case-sensitive-ish).
_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9+/#.]{2,}(?:\s[A-Z][A-Za-z0-9+/#.]+)?")

# Common words that appear across many vendors — never treat as exclusive.
_STOP = {
    "rest", "soap", "odata", "api", "apis", "rest/soap", "json", "xml", "webhooks",
    "event", "events", "cloud", "azure", "integration", "platform", "extensions",
    "extension", "power", "automate", "data", "management", "framework", "service",
    "services", "custom", "objects", "low-code", "no-overlayering", "clean",
    "virtual", "tables", "bulk", "import", "rest/xml", "json-rpc", "xml-rpc",
}


def _tools_dir() -> str:
    return os.path.dirname(os.path.abspath(__file__))


def _vendor_tokens() -> dict:
    """{vendor_name: set(distinctive tokens)} from VENDORS dev+integration text."""
    sys.path.insert(0, _tools_dir())
    from global_solution_blueprints_seed import VENDORS
    raw: dict[str, set] = {}
    for name, v in VENDORS.items():
        text = f"{v.get('dev','')} {v.get('integration','')}"
        toks = set()
        for m in re.findall(r"[A-Za-z][A-Za-z0-9+./#-]{2,}", text):
            t = m.strip(".")
            if t.lower() in _STOP or len(t) < 3:
                continue
            # Only DISTINCTIVE technical tokens, never lowercase connecting words
            # ("via", "for", "side"): a real tech token is an acronym, CamelCase,
            # a proper noun, or contains a special char / digit.
            distinctive = (any(c.isupper() for c in t)
                           or any(c in "+/#" for c in t)
                           or any(c.isdigit() for c in t))
            if not distinctive:
                continue
            toks.add(t)
        raw[name] = toks
    return raw


def _exclusive_map(vendor_tokens: dict) -> dict:
    """{token_lower: vendor} for tokens that belong to exactly ONE vendor."""
    counts: dict[str, set] = {}
    for vendor, toks in vendor_tokens.items():
        for t in toks:
            counts.setdefault(t.lower(), set()).add(vendor)
    return {t: next(iter(vs)) for t, vs in counts.items() if len(vs) == 1}


def _resolve_vendor(name: str, vendor_tokens: dict) -> str:
    """Map a free-text erp_system to the closest VENDORS key."""
    if not name:
        return ""
    n = name.lower()
    best, best_score = "", 0
    for vendor in vendor_tokens:
        vl = vendor.lower()
        score = len(set(re.findall(r"[a-z0-9]+", n)) & set(re.findall(r"[a-z0-9]+", vl)))
        if vl in n or n in vl:
            score += 3
        if score > best_score:
            best, best_score = vendor, score
    return best if best_score else ""


def score_doc(text: str, *, erp_system: str = "", doc_type: str = "",
              citations: list | None = None, required_sections: list | None = None) -> dict:
    text = text or ""
    low = text.lower()
    citations = citations or []
    vtok = _vendor_tokens()
    excl = _exclusive_map(vtok)
    vendor = _resolve_vendor(erp_system, vtok)

    # ── vendor correctness ─────────────────────────────────────────────────────
    own_tokens = {t.lower() for t in vtok.get(vendor, set())}
    present = set(re.findall(r"[A-Za-z][A-Za-z0-9+./#-]{2,}", text))
    present_l = {p.lower().strip(".") for p in present}
    own_hit = bool(own_tokens & present_l) if own_tokens else True
    foreign = sorted({excl[t] + f" ({t})" for t in present_l
                      if t in excl and excl[t] != vendor})
    if not vendor:
        vendor_score = 1.0
    else:
        vendor_score = 1.0
        if not own_hit:
            vendor_score -= 0.4                       # never uses its own ERP's tech
        vendor_score -= min(0.6, 0.2 * len(foreign))  # bleeds other vendors' exclusive tech
        vendor_score = max(0.0, vendor_score)

    # ── grounding ───────────────────────────────────────────────────────────
    url_count = len(set(_URL_RE.findall(text))) + len([c for c in citations if str(c).strip()])
    # technical claims ≈ sentences naming a distinctive token or a figure
    claims = [s for s in re.split(r"(?<=[.!?])\s+|\n+", text)
              if s.strip() and (re.search(r"\d", s) or (set(re.findall(r"[a-z0-9]+", s.lower())) & set(excl)))]
    if not claims:
        grounding = 0.7
    else:
        target = max(1, round(len(claims) / 4))
        grounding = min(1.0, url_count / target)

    # ── structure ───────────────────────────────────────────────────────────
    if required_sections:
        present_sec = sum(1 for s in required_sections if s.lower() in low)
        structure = present_sec / len(required_sections)
    else:
        structure = 1.0

    # ── no refusal ────────────────────────────────────────────────────────────
    refusals = REFUSAL_RE.findall(text)
    no_refusal = 1.0 if not refusals else max(0.0, 1.0 - 0.5 * len(refusals))

    weights = {"vendor": 0.40, "grounding": 0.25, "structure": 0.20, "no_refusal": 0.15}
    subs = {"vendor": vendor_score, "grounding": grounding,
            "structure": structure, "no_refusal": no_refusal}
    overall = round(100 * sum(subs[k] * w for k, w in weights.items()), 1)

    return {
        "overall": overall,
        "subscores": {k: round(v, 3) for k, v in subs.items()},
        "weights": weights,
        "signals": {
            "erp_system": erp_system, "resolved_vendor": vendor, "doc_type": doc_type,
            "own_tech_present": own_hit, "foreign_vendor_tech": foreign,
            "source_count": url_count, "refusal_hits": len(refusals),
        },
    }


def score_batch(docs: list[dict]) -> dict:
    scored = []
    for d in docs:
        s = score_doc(d.get("text", ""), erp_system=d.get("erp_system", ""),
                      doc_type=d.get("doc_type", ""), citations=d.get("citations"),
                      required_sections=d.get("required_sections"))
        s["id"] = d.get("id") or f"{d.get('doc_type','doc')}:{d.get('erp_system','')}"
        scored.append(s)
    if not scored:
        return {"count": 0, "mean_overall": 0.0, "docs": []}
    mean = round(sum(s["overall"] for s in scored) / len(scored), 1)
    agg = {k: round(sum(s["subscores"][k] for s in scored) / len(scored), 3)
           for k in ("vendor", "grounding", "structure", "no_refusal")}
    return {"count": len(scored), "mean_overall": mean, "mean_subscores": agg, "docs": scored}


def _main(argv=None):
    ap = argparse.ArgumentParser(description="ERP document-correctness scorer")
    ap.add_argument("--file", help="single doc JSON {text, erp_system, doc_type, citations?}")
    ap.add_argument("--dir", help="directory of doc JSON files")
    args = ap.parse_args(argv)
    docs = []
    if args.file:
        docs.append(json.load(open(args.file, encoding="utf-8")))
    if args.dir:
        for fn in os.listdir(args.dir):
            if fn.endswith(".json"):
                docs.append(json.load(open(os.path.join(args.dir, fn), encoding="utf-8")))
    if not docs:
        ap.error("provide --file or --dir")
    print(json.dumps(score_batch(docs), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
