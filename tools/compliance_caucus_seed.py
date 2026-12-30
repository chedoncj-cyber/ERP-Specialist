"""
IT Compliance knowledge seed for the Data Caucus brain.

Captures the IT compliance bodies, frameworks and certification requirements an
ERP implementation must satisfy — globally and across 23 regions — so the Data
Caucus can reason about what a client needs to be certified/compliant in any
market, and the generated documents (FRD/FDD/Solution Blueprint, CASS/compliance
reports) are grounded in real regulatory requirements.

Persistence: caucus_snippets/compliance_knowledge/
  - global.json                         (cross-border frameworks)
  - regions/<region-slug>.json          (per-region bodies & requirements)
This folder survives the daily refresh and is always retrievable.

Run:  python tools/compliance_caucus_seed.py            # seed all
      python tools/compliance_caucus_seed.py --status   # counts
"""
from __future__ import annotations
import os
import re
import json
from pathlib import Path
from datetime import date

_BASE = Path(os.environ.get("OUTPUT_DIR", ".tmp")) / "caucus_snippets"
_DIR = _BASE / "compliance_knowledge"
_REGIONS_DIR = _DIR / "regions"


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


# ── Global / cross-border frameworks every ERP programme should consider ──────
GLOBAL_FRAMEWORKS = [
    "ISO/IEC 27001 — Information Security Management System (ISMS); certifiable. Core baseline for ERP security governance.",
    "ISO/IEC 27002 — security controls guidance supporting 27001.",
    "ISO/IEC 27017 / 27018 — cloud security and cloud PII protection (for SaaS ERP).",
    "ISO/IEC 27701 — Privacy Information Management (PIMS) extension to 27001.",
    "ISO 22301 — Business Continuity Management; relevant to ERP DR/BCP.",
    "ISO 9001 — Quality Management (process documentation).",
    "SOC 1 (ISAE 3402) — controls over financial reporting (ERP finance relevance).",
    "SOC 2 (Type I/II) — Trust Services Criteria: security, availability, processing integrity, confidentiality, privacy.",
    "SOC 3 — public summary of SOC 2.",
    "PCI DSS v4.0 — payment card data security (ERP order-to-cash / payments).",
    "NIST Cybersecurity Framework (CSF 2.0) and NIST SP 800-53 — control catalogue.",
    "COBIT 2019 — IT governance framework.",
    "CSA STAR — Cloud Security Alliance cloud assurance (maps to 27001/27017).",
    "SOX (Sarbanes-Oxley) — ITGC and financial-reporting controls for listed entities.",
    "IFRS / IAS and local GAAP — financial statement standards the ERP GL must support.",
    "WCAG 2.2 / EN 301 549 — accessibility for ERP user interfaces/portals.",
]


# ── 23 regions: key bodies, laws and certification requirements ───────────────
REGIONS = {
    "United Kingdom": "ICO (UK GDPR & Data Protection Act 2018); FCA/PRA (financial services, incl. CASS client-asset rules); Cyber Essentials / Cyber Essentials Plus (NCSC); HMRC Making Tax Digital (MTD) for VAT; NHS DSP Toolkit (health); PSTI.",
    "European Union": "GDPR (EU 2016/679); NIS2 Directive (cybersecurity); DORA (financial sector digital operational resilience); eIDAS (e-signatures/trust); EU AI Act; ENISA guidance; e-invoicing (EN 16931) / ViDA.",
    "United States": "SOX (SEC/PCAOB); HIPAA/HITECH (health); GLBA (financial); CCPA/CPRA (California) + state privacy laws; FedRAMP (government cloud); NIST 800-171/CMMC (defense); SEC cyber disclosure; state breach-notification laws.",
    "Canada": "PIPEDA (federal privacy) + provincial (Quebec Law 25, BC/AB PIPA); CPA Canada standards; OSFI B-13 (financial IT risk); CRA GST/HST; accessibility (ACA).",
    "Australia": "Privacy Act 1988 / Australian Privacy Principles; APRA CPS 234 (information security) & CPS 230; ATO STP & e-invoicing (Peppol); Essential Eight (ACSC); Consumer Data Right.",
    "New Zealand": "Privacy Act 2020; IRD GST; NZ ISM (GCSB); XRB financial reporting.",
    "Singapore": "PDPA; MAS TRM Guidelines & Notice 655 (financial IT); IMDA; Cybersecurity Act; IRAS GST & InvoiceNow (Peppol).",
    "Hong Kong": "PDPO; HKMA TM-G-1 / SA-2 (financial IT risk); IRD; SFC electronic record rules.",
    "Japan": "APPI (privacy); FSA / J-SOX (internal control over financial reporting); My Number Act; qualified invoice system (consumption tax).",
    "China": "PIPL (personal information), DSL (data security), CSL (cybersecurity) + MLPS 2.0 grading; data-localisation & cross-border transfer (CAC); Golden Tax / Fapiao e-invoicing.",
    "India": "DPDP Act 2023; RBI cybersecurity & data-localisation; CERT-In directions; GST e-invoicing (IRN/e-way bill); SEBI.",
    "United Arab Emirates": "UAE PDPL + DIFC & ADGM data protection; UAE IA / NESA (SIA) controls; Central Bank IT risk; e-invoicing (phased) & corporate tax.",
    "Saudi Arabia": "PDPL (SDAIA); NCA ECC / CCC cybersecurity controls; SAMA Cyber Security Framework (financial); ZATCA Fatoora e-invoicing.",
    "South Africa": "POPIA (privacy); SARB & FSCA (financial); SARS VAT; King IV governance.",
    "Nigeria": "NDPA 2023 / NDPR; CBN risk-based cybersecurity framework; FIRS e-invoicing; NITDA.",
    "Brazil": "LGPD (privacy); BACEN (financial); Nota Fiscal (NF-e/NFS-e) e-invoicing; SPED fiscal/accounting digital bookkeeping.",
    "Mexico": "LFPDPPP (privacy); CFDI 4.0 e-invoicing (SAT); CNBV (financial).",
    "Switzerland": "revFADP (Federal Act on Data Protection); FINMA (financial); VAT (FTA); e-signature (ZertES).",
    "Germany": "GDPR + BDSG; GoBD (digital bookkeeping/retention); BaFin & BAIT (banking IT); X-Rechnung e-invoicing; BSI IT-Grundschutz.",
    "France": "GDPR + CNIL; e-invoicing reform (Factur-X / Chorus Pro); ACPR/AMF (financial); ANSSI.",
    "Nordics (SE/NO/DK/FI)": "GDPR; national FSAs; Peppol / EHF e-invoicing; strong e-ID (BankID); SAF-T (NO).",
    "South Korea": "PIPA (privacy); ISMS-P certification; FSC/FSS (financial); electronic tax invoice (NTS).",
    "International / Global": "OECD privacy & tax (BEPS, Pillar Two); UN/ISO standards; Peppol network; SWIFT CSP (payments); cross-border data-transfer mechanisms (SCCs, adequacy, BCRs).",
}


def _global_snippets() -> list[dict]:
    return [{
        "snippet": "GLOBAL IT COMPLIANCE FRAMEWORKS (certifiable / audit standards): " + " | ".join(GLOBAL_FRAMEWORKS),
        "title": "Global IT compliance & certification frameworks",
        "source": "compliance_knowledge",
        "query": "compliance certification framework ISO SOC PCI",
    }]


def _region_snippets(region: str, body: str) -> list[dict]:
    return [{
        "snippet": f"IT COMPLIANCE — {region}: {body}  [Baseline: apply ISO 27001 + SOC 2 where certification is required.]",
        "title": f"{region} — IT compliance bodies & certification requirements",
        "source": "compliance_knowledge",
        "query": "compliance regulatory requirement certification",
        "region": region,
    }]


def seed_all() -> dict:
    _DIR.mkdir(parents=True, exist_ok=True)
    _REGIONS_DIR.mkdir(parents=True, exist_ok=True)
    (_DIR / "global.json").write_text(json.dumps({
        "scope": "global", "source": "compliance_knowledge",
        "seeded_at": date.today().isoformat(), "snippets": _global_snippets(),
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    for region, body in REGIONS.items():
        (_REGIONS_DIR / f"{_slug(region)}.json").write_text(json.dumps({
            "region": region, "source": "compliance_knowledge",
            "seeded_at": date.today().isoformat(), "snippets": _region_snippets(region, body),
        }, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"global": 1, "regions": len(REGIONS)}


def load_compliance_knowledge(region: str = "") -> list[dict]:
    """Return global frameworks + (optionally) a specific region's requirements."""
    out: list[dict] = []
    gf = _DIR / "global.json"
    if gf.exists():
        try:
            out += json.loads(gf.read_text(encoding="utf-8")).get("snippets", [])
        except Exception:
            pass
    if region:
        rf = _REGIONS_DIR / f"{_slug(region)}.json"
        if rf.exists():
            try:
                out += json.loads(rf.read_text(encoding="utf-8")).get("snippets", [])
            except Exception:
                pass
    return out


def all_regions() -> list[str]:
    return list(REGIONS.keys())


if __name__ == "__main__":
    import sys
    if "--status" in sys.argv:
        g = (_DIR / "global.json").exists()
        n = len(list(_REGIONS_DIR.glob("*.json"))) if _REGIONS_DIR.exists() else 0
        print(f"global seeded: {g} | region files: {n}")
    else:
        r = seed_all()
        print(f"Seeded compliance knowledge: global frameworks + {r['regions']} regions into {_DIR}")
        for region in REGIONS:
            print(f"  - {region}")
