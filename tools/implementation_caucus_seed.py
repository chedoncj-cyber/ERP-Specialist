"""
Implementation-knowledge seed for the Data Caucus brain.

Captures OUT-OF-THE-BOX transformation implementations as delivered by every ERP
vendor AND their 3rd-party resellers / systems integrators, across ALL
industries. This teaches the caucus how real transformation projects are scoped
and delivered so the Solution Blueprint and Intelligence features draw on actual
implementation patterns — not generic text.

Three knowledge layers per ERP:
  1. Vendor OOB transformation assets  — the pre-built reference content each
     vendor ships (model companies, best-practice process libraries, industry
     editions, accelerators).
  2. Reseller / SI delivery patterns    — how the big partners and VARs deliver.
  3. Industry transformation profiles   — per-industry drivers, scope, KPIs.

Persistence: caucus_snippets/implementation_knowledge/<slug>.json
(Separate from the daily refresh, so it survives and is always retrievable.)

Run:  python tools/implementation_caucus_seed.py            # seed all ERPs
      python tools/implementation_caucus_seed.py --status   # counts
"""
from __future__ import annotations
import os
import re
import json
from pathlib import Path
from datetime import date

_BASE = Path(os.environ.get("OUTPUT_DIR", ".tmp")) / "caucus_snippets"
_KNOWLEDGE_DIR = _BASE / "implementation_knowledge"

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


# ── 1. Vendor OOB transformation assets (what ships in the box) ────────────────
# Keyed by substring on the ERP name.
_VENDOR_OOB = {
    "sap s/4hana": "SAP ships OOB transformation content via **SAP Best Practices Explorer**, **Model Company**, and **RISE with SAP** (business transformation as a service). SAP Activate delivers Fit-to-Standard workshops against pre-configured scope items (e.g. 2-step procurement J45, sell-from-stock BD9). Signavio process models provide reference flows; Central Business Configuration drives guided config. Clean Core keeps extensions on BTP.",
    "sap business one": "SAP Business One ships OOB localisation packages (country versions) and industry micro-vertical add-ons via SAP Store. Implementation Starter Package and B1 Usability Package accelerate standard SMB rollouts.",
    "dynamics 365 f&o": "Microsoft ships **Dynamics 365 Implementation Guide** + **Success by Design** gates, demo data, and the **RapidStart/Catalog** accelerators. FastTrack governs enterprise rollouts. Dual-write + Dataverse provide OOB CE↔F&O integration; Electronic Reporting ships statutory formats per country.",
    "dynamics 365 business central": "Business Central ships OOB with the **RapidStart Services** configuration packages, assisted setup wizards, and country localisations. AppSource ISV apps add industry depth; Shopify and Power Platform connectors are OOB.",
    "dynamics 365 crm": "Dynamics 365 CE ships OOB first-party apps (Sales, Customer Service, Field Service) on Dataverse with ready-made Business Process Flows, sitemaps and dashboards; Copilot is embedded. Accelerators (e.g. Nonprofit, Automotive) ship reference data models.",
    "oracle fusion cloud erp": "Oracle ships **Oracle Modern Best Practice** (end-to-end reference process flows per role) and the **True Cloud Method** with Rapid Start configuration. Quarterly updates deliver new OOB capabilities; Redwood UX and Oracle Guided Learning are OOB.",
    "netsuite": "NetSuite's **SuiteSuccess** ships pre-built industry editions (Software, Manufacturing, Retail, Nonprofit, Services, etc.) with ~2,700 leading-practice business processes, pre-configured roles, KPIs, dashboards, and reminders — a true OOB transformation accelerator with a staged 'Walk-Crawl-Run' adoption.",
    "jd edwards": "Oracle JD Edwards ships OOB UX One role-based pages, Orchestrator process automation, and reference configurations per industry (manufacturing, construction, distribution, agriculture).",
    "peoplesoft": "Oracle PeopleSoft ships OOB Fluid UI, delivered business processes, and PeopleSoft Test Framework; selective adoption via PeopleSoft Update Manager.",
    "workday": "Workday delivers OOB via the **Workday Launch** method with pre-configured tenants, delivered business processes (BP framework with steps/approvals/conditions), and industry accelerators (Financial Services, Healthcare, Higher Ed, Retail).",
    "ifs cloud": "IFS Cloud ships OOB industry reference models for its target verticals (Aerospace & Defence, Energy & Utilities, Service, Manufacturing, Construction) with evergreen quarterly releases and Lobbies as OOB dashboards.",
    "sage": "Sage Intacct ships OOB dimensions-based GL, pre-built financial reports, and the Sage Intacct Accelerate onboarding; Sage X3 ships industry templates for manufacturing and distribution.",
    "epicor": "Epicor Kinetic ships OOB industry functionality for manufacturing (make-to-order/stock, MES), plus Application Studio and Epicor Functions for low-code extensions and pre-built EDI.",
    "infor": "Infor CloudSuite ships **last-mile** industry-specific functionality OOB (Fashion, Food & Beverage, Automotive, Aerospace, Healthcare, Distribution) with **Infor Implementation Accelerator (2-tier)**, ION middleware, and Birst analytics pre-built.",
    "unit4": "Unit4 ERP ships OOB for people-centric services (Professional Services, Public Sector, Higher Ed, Nonprofit) with Industry Models and the Unit4 Success Plans delivery approach.",
    "acumatica": "Acumatica ships OOB industry editions (Construction, Manufacturing, Distribution, Retail-Commerce) on the xRP platform with consumption-based licensing and pre-built dashboards.",
    "syspro": "SYSPRO ships OOB for manufacturing and distribution with pre-configured roles, the SYSPRO Avanti web UI, and industry-specific process flows.",
    "odoo": "Odoo ships OOB modular apps (Accounting, Inventory, MRP, CRM, Sales, HR) with Odoo Studio low-code and community/OCA modules; strong SME all-in-one footprint across industries.",
    "zoho": "Zoho One ships OOB 45+ integrated apps (Books, Inventory, CRM, People) with Blueprint process automation and Deluge low-code; fast SME rollouts.",
}

# ── 2. 3rd-party reseller / SI delivery patterns ──────────────────────────────
_SI_GLOBAL = (
    "Global SIs — Accenture, Deloitte, PwC, EY, KPMG, Capgemini, IBM, Infosys, TCS, "
    "Wipro, Cognizant, DXC, Atos — deliver via proprietary accelerators layered on the "
    "vendor method: pre-built industry process libraries, migration factories, test "
    "automation suites, and 'bring-your-own-template' RICEFW catalogues."
)
_SI_BY_VENDOR = {
    "sap": "SAP VARs/SIs: Accenture (myConcerto), Deloitte (Kinetic Enterprise), KPMG (Powered Enterprise), Capgemini, IBM, Infosys Cobalt, TCS. RISE with SAP engagements co-delivered with partners.",
    "dynamics": "Microsoft partners: Avanade, HSO, Hitachi Solutions, KPMG, Sikich, RSM, Columbus, To-Increase, DXC — ship ISV accelerators on AppSource and industry cloud templates.",
    "oracle": "Oracle partners: Accenture, Deloitte, KPMG, Infosys, Inoapps, Jade Global, Evosys — deliver via Oracle True Cloud Method with pre-built CEMLIs and reports.",
    "netsuite": "NetSuite Solution Providers & SDN partners deliver SuiteSuccess editions plus SuiteApps (e.g. Celigo, FarApp, Boomi connectors).",
    "workday": "Workday partners: Deloitte, KPMG, Kainos, Alight, Collaborative Solutions (Cognizant), PwC — deliver via Workday Launch/Deployment with pre-built integrations.",
    "infor": "Infor partners (Channel/Alliance) deliver 2-tier and last-mile industry CloudSuites with ION-based integrations.",
    "epicor": "Epicor partners deliver vertical manufacturing/distribution templates and EDI/MES integrations.",
    "acumatica": "Acumatica VARs deliver construction and distribution editions with ISV marketplace add-ons.",
    "odoo": "Odoo partners (Gold/Silver) and integrators deliver localised, modular SME rollouts, often fixed-scope 'Success Packs'.",
}

# ── 3. Industry transformation profiles (all industries) ──────────────────────
_INDUSTRIES = {
    "Manufacturing": "Drivers: cost-to-serve, supply resilience, OTIF. OOB scope: MRP, shop-floor/MES, quality, costing, S&OP. KPIs: OEE, schedule adherence, inventory turns, scrap %.",
    "Retail & Consumer Goods": "Drivers: omnichannel, margin, demand sensing. OOB scope: merchandising, replenishment, POS/OMS integration, promotions. KPIs: GMROI, sell-through, stock accuracy.",
    "Financial Services & Banking": "Drivers: regulatory (IFRS9, Basel), cost-income ratio, controls. OOB scope: multi-GAAP GL, intercompany, consolidation, regulatory reporting. KPIs: close cycle time, reconciliation breaks, audit findings.",
    "Healthcare & Life Sciences": "Drivers: compliance (GxP, HIPAA), traceability, cost control. OOB scope: procurement, inventory/lot & expiry, project accounting, grants. KPIs: supply availability, compliance exceptions, cost per case.",
    "Public Sector & Government": "Drivers: transparency, fund accounting, procurement compliance. OOB scope: budgetary control, grants, commitment accounting, e-procurement. KPIs: budget utilisation, on-time payments, audit compliance.",
    "Professional Services": "Drivers: utilisation, project margin, cash. OOB scope: resource management, project accounting, T&E, revenue recognition (ASC 606/IFRS 15). KPIs: utilisation %, realisation, DSO, project margin.",
    "Distribution & Logistics": "Drivers: velocity, fulfilment cost, service levels. OOB scope: WMS/3PL integration, landed cost, EDI, demand planning. KPIs: perfect-order rate, cost per shipment, fill rate.",
    "Energy & Utilities": "Drivers: asset uptime, regulatory, safety. OOB scope: EAM/asset management, work & resource mgmt, projects, joint venture accounting. KPIs: asset availability, maintenance backlog, HSE incidents.",
    "Construction & Real Estate": "Drivers: project profitability, cash, compliance. OOB scope: job costing, progress billing, subcontractor mgmt, retentions, CVR. KPIs: cost-to-complete variance, cash position, margin slippage.",
    "Technology & Software": "Drivers: recurring revenue, rev-rec, scale. OOB scope: subscription billing, revenue recognition, multi-entity consolidation, SaaS metrics. KPIs: ARR, churn, rule-of-40, close time.",
    "Education": "Drivers: funding, student/HR mgmt, grants. OOB scope: fund & grant accounting, procurement, HCM, projects. KPIs: grant compliance, cost per student, budget variance.",
    "Hospitality & Services": "Drivers: labour cost, multi-site, cash. OOB scope: multi-entity finance, procurement, fixed assets, intercompany. KPIs: cost %, RevPAR, cash conversion.",
    "Automotive": "Drivers: JIT/JIS, quality (IATF 16949), cost. OOB scope: lean manufacturing, EDI/sequencing, warranty, costing. KPIs: PPM defects, schedule adherence, inventory days.",
    "Non-Profit": "Drivers: fund accounting, donor transparency, grants. OOB scope: fund/grant accounting, restricted funds, FR&C. KPIs: programme-to-admin ratio, grant compliance, reserves.",
    "Telecommunications": "Drivers: revenue assurance, capex, subscriber scale. OOB scope: project/asset accounting, subscription billing integration, revenue recognition. KPIs: ARPU, capex efficiency, revenue leakage.",
}


def _vendor_oob_for(erp: str) -> str:
    low = erp.lower()
    for key, text in _VENDOR_OOB.items():
        if key in low:
            return text
    return ("Vendor ships OOB reference configurations, demo data and an implementation "
            "methodology to accelerate standard rollouts.")


def _si_for(erp: str) -> str:
    low = erp.lower()
    for key, text in _SI_BY_VENDOR.items():
        if key in low:
            return text
    return _SI_GLOBAL


def _knowledge_for(erp: str) -> list[dict]:
    snippets: list[dict] = [
        {
            "snippet": f"OOB TRANSFORMATION ASSETS — {erp}: {_vendor_oob_for(erp)}",
            "title": f"{erp} — vendor out-of-the-box transformation content",
            "source": "implementation_knowledge",
            "query": "out of the box transformation implementation",
        },
        {
            "snippet": f"RESELLER / SI DELIVERY — {erp}: {_si_for(erp)} {_SI_GLOBAL}",
            "title": f"{erp} — 3rd-party reseller & systems-integrator delivery patterns",
            "source": "implementation_knowledge",
            "query": "reseller systems integrator implementation partner",
        },
    ]
    # One industry-transformation snippet covering ALL industries for this ERP.
    industries_blob = " | ".join(f"{name}: {prof}" for name, prof in _INDUSTRIES.items())
    snippets.append({
        "snippet": f"INDUSTRY TRANSFORMATIONS for {erp} (all industries): {industries_blob}",
        "title": f"{erp} — transformation profiles across all industries",
        "source": "implementation_knowledge",
        "query": "industry specific implementation transformation",
    })
    return snippets


def seed_all() -> dict:
    """Write OOB implementation knowledge for every ERP into the caucus brain."""
    _KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    written = {}
    for erp in ALL_ERPS:
        snippets = _knowledge_for(erp)
        payload = {
            "erp_system": erp,
            "source": "implementation_knowledge",
            "seeded_at": date.today().isoformat(),
            "industries_covered": list(_INDUSTRIES.keys()),
            "snippets": snippets,
        }
        (_KNOWLEDGE_DIR / f"{_slug(erp)}.json").write_text(
            json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        written[erp] = len(snippets)
    return written


def load_implementation_knowledge(erp_system: str) -> list[dict]:
    """Return the persisted OOB implementation-knowledge snippets for an ERP."""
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
            print("No implementation knowledge seeded yet.")
        else:
            for f in sorted(_KNOWLEDGE_DIR.glob("*.json")):
                try:
                    n = len(json.loads(f.read_text(encoding="utf-8")).get("snippets", []))
                except Exception:
                    n = 0
                print(f"  {f.stem}: {n} snippets")
    else:
        result = seed_all()
        print(f"Seeded OOB implementation knowledge for {len(result)} ERPs "
              f"across {len(_INDUSTRIES)} industries into {_KNOWLEDGE_DIR}")
        for erp, n in result.items():
            print(f"  [{n}] {erp}")
