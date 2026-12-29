"""
Solution Blueprint knowledge seed for the Caucus Brain.

Stores durable "solution design" intelligence for every supported ERP so the
Data Caucus always has a baseline of solution-blueprint knowledge — benchmarked
on the Sibylline D365 document set (SIB-FDD/FRD/OMNI) and generalised to the way
tier-1 systems integrators design solutions across the world and all industries.

Persistence: caucus_snippets/solution_knowledge/<slug>.json
This folder is SEPARATE from the daily refresh (latest/<slug>.json), so these
seeds survive the daily GDELT/search refresh and are always retrievable.

Run:  python tools/solution_blueprint_seed.py           # seed all ERPs
      python tools/solution_blueprint_seed.py --status  # show counts
"""
from __future__ import annotations
import os
import re
import json
from pathlib import Path
from datetime import date

_BASE = Path(os.environ.get("OUTPUT_DIR", ".tmp")) / "caucus_snippets"
_KNOWLEDGE_DIR = _BASE / "solution_knowledge"

# ── Supported ERPs (mirrors caucus_refresh.ALL_ERPS + the app's registry) ──────
ALL_ERPS = [
    "SAP S/4HANA", "SAP Business One",
    "Microsoft Dynamics 365 F&O", "Microsoft Dynamics 365 Business Central",
    "Microsoft Dynamics 365 CRM (Customer Engagement)",
    "Microsoft Dynamics 365 Contact Centre (CCaaS)", "Microsoft Dynamics GP (Great Plains)",
    "Oracle Fusion Cloud ERP", "Oracle NetSuite", "Oracle JD Edwards EnterpriseOne",
    "Oracle PeopleSoft", "Workday", "IFS Cloud", "Sage Intacct / Sage X3",
    "Epicor ERP", "Infor CloudSuite", "Unit4 ERP", "Acumatica", "SYSPRO",
    "Odoo", "Zoho ERP (Zoho Books / Zoho One)",
]


def _slug(erp: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", erp.lower()).strip("_")


# ── The Sibylline-benchmarked solution-blueprint structure ─────────────────────
# This is the canonical section set a solution blueprint must cover, derived from
# SIB-FDD-CE-001, SIB-FRD-FO-001, SIB-FDD-PO-001 and SIB-OMNI-001.
_BLUEPRINT_STRUCTURE = [
    "Document Control — version, author, reviewers, source documents (FRD, FDD).",
    "Executive Summary — outcomes and business value in business language.",
    "Business Context & Drivers — organisation overview, drivers, current-state pain points, target-state vision.",
    "Solution Architecture — core platform(s), master-data ownership, integration hub/pattern, foundation platform (identity, secrets, collaboration, analytics).",
    "Solution Scope — in-scope / out-of-scope / assumptions.",
    "Functional Solution Design — per module: solution summary, key configuration, OOB-vs-custom, requirements covered.",
    "Business Process Flows — EMBEDDED, explicit numbered steps, actors, systems touched, controls/approvals, outputs (e.g. Procure-to-Pay, Order-to-Cash, Record-to-Report, Period-End Close).",
    "Data & Entity Design — master data, key entities, ownership model.",
    "Integration Design — interface register with source/target/direction/frequency/technology.",
    "Security & Compliance — role model, data residency, compliance controls, segregation-of-duties.",
    "Automation Design — triggers, actions, platform.",
    "Data Migration Strategy — approach, objects, sequencing, validation gates.",
    "Reporting & Analytics — report register with audience/platform/type.",
    "Non-Functional Requirements — performance, availability, scalability, security.",
    "Implementation Roadmap — phased (Foundation → core module → integration → parallel → UAT/training → go-live/hypercare) with exit criteria per phase.",
    "Risks, Assumptions & Dependencies — with mitigations.",
    "Acceptance Criteria — measurable sign-off conditions.",
]

# ── Worldwide vendor solution patterns (all industries) ────────────────────────
# Keyed by substring match on the ERP name so new ERPs still get a sensible base.
_VENDOR_PATTERNS = {
    "sap s/4hana": [
        "SAP Activate methodology (Prepare→Explore→Realize→Deploy→Run) with Fit-to-Standard workshops.",
        "Clean Core principle — extensions on BTP (side-by-side) rather than core modifications; keep upgrades safe.",
        "Central Finance / Group Reporting for multi-entity consolidation; Universal Journal (ACDOCA) as single source.",
        "Embedded analytics via SAP Analytics Cloud; Joule copilot for assisted transactions.",
    ],
    "sap business one": [
        "SAP Business One for SME — localisation packages per country; add-ons via SAP Store partners.",
        "Integration Framework (B1if) for e-commerce and bank integrations.",
    ],
    "dynamics 365 f&o": [
        "Microsoft Success by Design + FastTrack governance; Dual-write to Dataverse for CE↔F&O master data.",
        "Business events + Power Automate for workflow; Electronic Reporting for statutory formats.",
        "LCS / Power Platform ALM for environments and deployable packages.",
    ],
    "dynamics 365 business central": [
        "Per-tenant extensions (AL) only — no base modifications; AppSource ISV apps for industry depth.",
        "Shopify / Power Platform connectors; Copilot for bank reconciliation and marketing text.",
    ],
    "dynamics 365 crm": [
        "Model-driven apps on Dataverse; Business Process Flows to enforce stage-gated processes.",
        "Power Pages portals (Azure AD B2C) for external engagement; Copilot for Sales/Service.",
    ],
    "oracle fusion cloud erp": [
        "Oracle True Cloud Method; quarterly update cadence — configure, don't customise; use Visual Builder for extensions.",
        "Enterprise Structures (Ledger→Legal Entity→Business Unit); FBDI/ADFdi for data loads; OTBI/FRS for reporting.",
    ],
    "netsuite": [
        "NetSuite SuiteSuccess industry editions; SuiteFlow/SuiteScript for automation; SuiteApps for extensions.",
        "OneWorld for multi-subsidiary consolidation and intercompany.",
    ],
    "workday": [
        "Workday Launch / Deployment methodology; configuration via business process framework (BP steps, approvals, conditions).",
        "EIB / Core Connectors / Studio for integrations; Prism Analytics for blended reporting.",
    ],
    "ifs cloud": [
        "IFS Cloud evergreen model; component-based scope (EAM, Service, Manufacturing, Projects); Lobby dashboards.",
    ],
    "sage": [
        "Sage Intacct dimensions-based GL (no rigid segment coding); Sage X3 for manufacturing/distribution depth.",
    ],
    "epicor": [
        "Epicor Kinetic — industry (manufacturing) focus; Application Studio + Functions for low-code extensions.",
    ],
    "infor": [
        "Infor CloudSuite industry-specific (last-mile) functionality; ION middleware + Data Lake; Birst analytics.",
    ],
    "acumatica": [
        "Acumatica xRP platform customisation; consumption-based licensing; strong construction/distribution verticals.",
    ],
    "odoo": [
        "Odoo modular apps; Studio for low-code; community/OCA modules; strong SME all-in-one footprint.",
    ],
}

# Core processes every ERP solution should design and embed, across industries.
_UNIVERSAL_PROCESSES = [
    "Procure-to-Pay: requisition → approval (authority matrix) → PO → goods/service receipt → 3-way match → post → pay.",
    "Order-to-Cash: order → credit check → fulfil → invoice → post to AR → collect → reconcile.",
    "Record-to-Report: capture → reconcile → adjust → close sub-ledgers → close GL → statements.",
    "Hire-to-Retire / Resource-to-Deliver (services): resource → assign → time/expense → bill → revenue recognition.",
    "Plan-to-Produce (manufacturing): demand plan → MRP → work order → execute → cost → stock.",
]


def _knowledge_for(erp: str) -> list[dict]:
    low = erp.lower()
    patterns = []
    for key, items in _VENDOR_PATTERNS.items():
        if key in low:
            patterns = items
            break
    snippets: list[dict] = []
    snippets.append({
        "snippet": f"SOLUTION BLUEPRINT — benchmark structure for {erp}: " + " | ".join(_BLUEPRINT_STRUCTURE),
        "title": f"{erp} Solution Blueprint — canonical structure (Sibylline-benchmarked)",
        "source": "solution_blueprint_knowledge",
        "query": "solution blueprint structure",
    })
    if patterns:
        snippets.append({
            "snippet": f"VENDOR SOLUTION PATTERNS for {erp}: " + " | ".join(patterns),
            "title": f"{erp} — worldwide implementation patterns & methodology",
            "source": "solution_blueprint_knowledge",
            "query": "vendor solution patterns methodology",
        })
    snippets.append({
        "snippet": f"EMBEDDED BUSINESS PROCESSES for {erp} (design as explicit numbered flows with actors, systems, controls): "
                   + " | ".join(_UNIVERSAL_PROCESSES),
        "title": f"{erp} — core business processes to embed",
        "source": "solution_blueprint_knowledge",
        "query": "business process flows",
    })
    return snippets


def seed_all() -> dict:
    """Write solution-blueprint knowledge for every ERP into the caucus brain."""
    _KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    written = {}
    for erp in ALL_ERPS:
        snippets = _knowledge_for(erp)
        payload = {
            "erp_system": erp,
            "source": "solution_blueprint_knowledge",
            "seeded_at": date.today().isoformat(),
            "snippets": snippets,
        }
        (_KNOWLEDGE_DIR / f"{_slug(erp)}.json").write_text(
            json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        written[erp] = len(snippets)
    return written


def load_solution_knowledge(erp_system: str) -> list[dict]:
    """Return the persisted solution-blueprint knowledge snippets for an ERP."""
    f = _KNOWLEDGE_DIR / f"{_slug(erp_system)}.json"
    if not f.exists():
        return []
    try:
        return json.loads(f.read_text(encoding="utf-8")).get("snippets", [])
    except Exception:
        return []


if __name__ == "__main__":
    import sys
    if "--status" in sys.argv:
        if not _KNOWLEDGE_DIR.exists():
            print("No solution knowledge seeded yet.")
        else:
            for f in sorted(_KNOWLEDGE_DIR.glob("*.json")):
                try:
                    n = len(json.loads(f.read_text(encoding="utf-8")).get("snippets", []))
                except Exception:
                    n = 0
                print(f"  {f.stem}: {n} snippets")
    else:
        result = seed_all()
        print(f"Seeded solution-blueprint knowledge for {len(result)} ERPs into {_KNOWLEDGE_DIR}")
        for erp, n in result.items():
            print(f"  [{n}] {erp}")
