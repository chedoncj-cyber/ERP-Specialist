"""
global_solution_blueprints_seed.py — Curated solution-blueprint knowledge seeded
into the ERP Specialist Data Caucus (caucus_db), covering the FULL delivery
matrix so the platform can generate Solution Roadmaps, FDDs and FRDs for client
transformation projects:

  • VENDORS          — every supported ERP / CRM / CCaaS platform (solution,
                       development & integration model)
  • RESELLERS / SIs  — major 3rd-party implementation partners & their delivery
                       methodologies/blueprints
  • INDUSTRIES       — industry solution blueprints (processes, modules, KPIs)
  • REGIONS          — 23 regions: localisation, compliance & deployment
  • INTEGRATION/DEV  — integration architectures and development approaches

No API cost — authoritative, stable reference data. Each entry becomes a Caucus
item (tagged by vendor/partner/industry/region) so it is retrievable and feeds
the FDD/FRD/roadmap generation RAG.

Run:  python tools/global_solution_blueprints_seed.py
"""
from __future__ import annotations


def _j(xs):  # join bullet list into a sentence fragment
    return "; ".join(xs)


# ── Vendors (ERP / CRM / CCaaS) — solution, dev & integration model ──────────
VENDORS = {
    "SAP S/4HANA": {"cat": "Tier-1 ERP", "dev": "ABAP + RAP/CAP, BTP side-by-side extensions (clean core), Fiori UX",
        "integration": "SAP Integration Suite / CPI, OData & SOAP APIs, Event Mesh, IDoc/ALE for legacy",
        "fit": "Large manufacturing, CPG, energy, complex multi-entity global"},
    "SAP Business One": {"cat": "SMB ERP", "dev": "SDK/DI-API, Service Layer, B1 extensions",
        "integration": "Integration Framework (B1if), Service Layer REST", "fit": "SMB manufacturing & distribution"},
    "Microsoft Dynamics 365 F&O": {"cat": "Tier-1 ERP", "dev": "X++ extensions, Power Platform, Dataverse, clean-core no-overlayering",
        "integration": "Dual-write to Dataverse, Data Management Framework, Azure Logic Apps/Service Bus, OData",
        "fit": "Manufacturing, retail, distribution, professional services, public sector"},
    "Microsoft Dynamics 365 Business Central": {"cat": "SMB/Mid ERP", "dev": "AL extensions, per-tenant & AppSource apps, Power Platform",
        "integration": "Business Central APIs (OData v4), Power Automate, Dataverse virtual tables", "fit": "SMB & mid-market all industries"},
    "Microsoft Dynamics 365 CRM (Customer Engagement)": {"cat": "CRM", "dev": "Power Platform, Dataverse, PCF controls, plug-ins",
        "integration": "Dataverse Web API, Power Automate, Azure Service Bus, dual-write to F&O", "fit": "Sales, service, field service, marketing"},
    "Microsoft Dynamics 365 Contact Centre (CCaaS)": {"cat": "CCaaS", "dev": "Copilot/Nuance, Power Platform, custom channels",
        "integration": "Omnichannel APIs, Azure Communication Services, CRM unified routing", "fit": "Customer service / contact centre modernisation"},
    "Microsoft Dynamics GP (Great Plains)": {"cat": "Legacy ERP", "dev": "Dexterity, eConnect, VBA/Modifier",
        "integration": "eConnect, Integration Manager, SmartConnect", "fit": "Legacy SMB — migration source to BC/F&O"},
    "Oracle Fusion Cloud ERP": {"cat": "Tier-1 ERP", "dev": "Visual Builder/VBCS, Oracle Integration Cloud, no-overlay config",
        "integration": "Oracle Integration Cloud (OIC), REST/SOAP, FBDI bulk import", "fit": "Finance-led, large enterprise, services"},
    "Oracle NetSuite": {"cat": "Cloud ERP", "dev": "SuiteScript, SuiteFlow, SuiteBuilder (SuiteCloud)",
        "integration": "SuiteTalk REST/SOAP, RESTlets, SuiteConnect", "fit": "High-growth SMB/mid, subscription, ecommerce"},
    "Oracle JD Edwards EnterpriseOne": {"cat": "ERP", "dev": "C/NER, Orchestrator, UX One",
        "integration": "JDE Orchestrator REST, AIS server, BSSV", "fit": "Manufacturing, construction, asset-intensive"},
    "Oracle PeopleSoft": {"cat": "ERP/HCM", "dev": "PeopleTools, PeopleCode, Fluid UI",
        "integration": "Integration Broker, Component Interfaces, REST", "fit": "HCM, higher-ed, public sector"},
    "Workday": {"cat": "Cloud HCM/FIN", "dev": "Workday Extend, Prism Analytics, calculated fields/configuration",
        "integration": "Workday Studio, EIB, Core Connectors, RaaS/REST", "fit": "HCM & financials, services, higher-ed, healthcare"},
    "IFS Cloud": {"cat": "ERP/EAM/FSM", "dev": "IFS Cloud customisation layer, Aurena, custom objects",
        "integration": "IFS Connect, REST/OData, projection APIs", "fit": "Asset-intensive, aerospace & defence, energy, service"},
    "Sage Intacct / Sage X3": {"cat": "Financials/ERP", "dev": "Intacct Platform Services / X3 4GL & Syracuse",
        "integration": "Intacct REST/XML API, X3 SOAP/REST", "fit": "Finance-first SMB/mid, distribution, process mfg"},
    "Epicor ERP": {"cat": "ERP", "dev": "Epicor Functions (low-code), BPM, Application Studio",
        "integration": "Epicor REST API, Service Connect, Kinetic", "fit": "Discrete manufacturing & distribution"},
    "Infor CloudSuite": {"cat": "ERP", "dev": "Infor Mongoose, Extensibility, ION scripting",
        "integration": "Infor OS / ION (event-driven), API Gateway", "fit": "Industry CloudSuites — mfg, fashion, food & bev, healthcare"},
    "Unit4 ERP": {"cat": "ERP (services)", "dev": "Unit4 Extension Kit, People Platform",
        "integration": "Unit4 REST APIs, integration platform", "fit": "People-centric services, public sector, higher-ed, nonprofit"},
    "Acumatica": {"cat": "Cloud ERP", "dev": "Acumatica Framework (C#/xRP), customisation projects",
        "integration": "Contract-based REST/SOAP API, webhooks", "fit": "SMB/mid manufacturing, distribution, construction, retail"},
    "SYSPRO": {"cat": "ERP", "dev": "VBScript business objects, SYSPRO Espresso, Workflow",
        "integration": "e.net business objects (REST/SOAP)", "fit": "Manufacturing & distribution SMB/mid"},
    "Odoo": {"cat": "Open-source ERP", "dev": "Python modules, ORM, OWL JS, QWeb",
        "integration": "XML-RPC/JSON-RPC, REST via modules", "fit": "SMB all-in-one, flexible/low-cost"},
    "Zoho ERP (Zoho Books / Zoho One)": {"cat": "SMB suite", "dev": "Deluge scripting, Zoho Creator low-code",
        "integration": "Zoho REST APIs, Flow, Zoho Connect", "fit": "Micro/SMB, integrated business apps"},
}

# ── 3rd-party resellers / System Integrators — delivery blueprints ───────────
PARTNERS = {
    "Accenture": {"tier": "Global Tier-1 SI", "method": "myConcerto / Intelligent Enterprise, industry X, accelerators",
        "vendors": "SAP, Oracle, Microsoft, Workday, Salesforce", "strength": "Large complex global transformations, industry depth"},
    "Deloitte": {"tier": "Global Tier-1 SI (Big 4)", "method": "Enterprise Value Delivery (EVD), Ascend (SAP), industry print",
        "vendors": "SAP, Oracle, Workday, Microsoft", "strength": "Finance transformation, risk/controls, change management"},
    "PwC": {"tier": "Global Tier-1 SI (Big 4)", "method": "BXT (Business-eXperience-Technology), Fit-to-Standard",
        "vendors": "SAP, Oracle, Workday, Microsoft", "strength": "Tax/finance, regulatory-heavy transformations"},
    "EY": {"tier": "Global Tier-1 SI (Big 4)", "method": "EY Nexus, leading-practice process models",
        "vendors": "SAP, Microsoft, Oracle, Workday", "strength": "Finance & supply-chain, sector regulation"},
    "KPMG": {"tier": "Global Tier-1 SI (Big 4)", "method": "Powered Enterprise (pre-built target operating model & process)",
        "vendors": "Oracle, Microsoft, SAP, Workday, ServiceNow", "strength": "Powered functions (Finance/HR/Procurement), TOM-led"},
    "Capgemini": {"tier": "Global Tier-1 SI", "method": "D-GEM delivery platform, RightShore, industry accelerators",
        "vendors": "SAP, Microsoft, Oracle, Salesforce", "strength": "Global delivery, engineering + integration at scale"},
    "IBM Consulting": {"tier": "Global Tier-1 SI", "method": "IBM Garage, IBM Consulting Advantage, hybrid-cloud integration",
        "vendors": "SAP, Oracle, Salesforce, Microsoft", "strength": "Complex integration, AI/automation, cloud"},
    "Infosys": {"tier": "Global SI (offshore-led)", "method": "Infosys Cobalt, Live Enterprise, fit-to-standard",
        "vendors": "SAP, Oracle, Microsoft, Salesforce, Workday", "strength": "Cost-effective global delivery, managed services"},
    "TCS": {"tier": "Global SI (offshore-led)", "method": "TCS Crystallus, Machine First, Enterprise Agile",
        "vendors": "SAP, Oracle, Microsoft, Salesforce", "strength": "Scale delivery, industry solutions, run/operate"},
    "Wipro": {"tier": "Global SI", "method": "Wipro FullStride, transformation accelerators",
        "vendors": "SAP, Oracle, Microsoft, ServiceNow", "strength": "Cloud migration, managed services"},
    "Cognizant": {"tier": "Global SI", "method": "Cognizant Flowsource, industry blueprints",
        "vendors": "SAP, Oracle, Microsoft, Salesforce", "strength": "Digital + core modernisation, healthcare/BFSI"},
    "DXC Technology": {"tier": "Global SI", "method": "DXC Platform X, application modernisation",
        "vendors": "SAP, Oracle, Microsoft", "strength": "Large legacy estates, managed run"},
    "Avanade": {"tier": "Microsoft-focused SI (Accenture/MS JV)", "method": "Avanade Intelligent TOM, Microsoft-first accelerators",
        "vendors": "Microsoft Dynamics 365, Power Platform, Azure", "strength": "Deep Microsoft / Dynamics 365 delivery"},
    "Hitachi Solutions": {"tier": "Microsoft SI", "method": "Industry solution templates on Dynamics 365",
        "vendors": "Microsoft Dynamics 365, Power Platform", "strength": "Dynamics 365 industry IP (mfg, FS, retail)"},
    "HSO": {"tier": "Microsoft SI", "method": "HSO industry accelerators, fit-to-standard",
        "vendors": "Microsoft Dynamics 365", "strength": "Mid-market/enterprise Dynamics 365 delivery"},
    "Sikich / Columbus / To-Increase": {"tier": "Mid-market SIs / ISVs", "method": "Pre-built industry ISV add-ons + implementation",
        "vendors": "Microsoft Dynamics 365, SAP, Infor", "strength": "Vertical ISV IP accelerating time-to-value"},
    "NTT DATA": {"tier": "Global SI", "method": "NTT DATA industry blueprints, global-local delivery",
        "vendors": "SAP, Microsoft, ServiceNow", "strength": "SAP + infrastructure, APAC/EMEA reach"},
    "Tech Mahindra / HCLTech / LTIMindtree": {"tier": "Global SIs", "method": "Platform-led accelerators, managed services",
        "vendors": "SAP, Oracle, Microsoft, Salesforce", "strength": "Scale delivery, telecom/mfg/BFSI verticals"},
}

# ── Industry solution blueprints ─────────────────────────────────────────────
INDUSTRIES = {
    "Manufacturing (Discrete)": {"processes": ["Plan-to-Produce", "Procure-to-Pay", "MRP/MES", "Quality (QMS)", "Shop-floor/IoT"],
        "modules": ["Production control", "Inventory/WMS", "Costing", "Quality", "Maintenance (EAM)"],
        "kpis": ["OEE", "On-time-in-full (OTIF)", "Scrap rate", "Inventory turns"], "fit": "SAP S/4, D365 F&O, Epicor, Infor, IFS, Acumatica"},
    "Process Manufacturing (Food/Chem/Pharma)": {"processes": ["Formula/recipe mgmt", "Batch & lot traceability", "Compliance (GMP/FDA)", "Catch-weight"],
        "modules": ["Formulation", "Batch", "Quality/LIMS", "Regulatory"], "kpis": ["Batch yield", "Right-first-time", "Traceability time"],
        "fit": "SAP S/4, Infor CloudSuite F&B, Sage X3, D365 F&O"},
    "Retail & CPG": {"processes": ["Order-to-Cash", "Omnichannel commerce", "Merchandising", "Replenishment", "POS"],
        "modules": ["Commerce/POS", "Merchandising", "Supply chain", "Loyalty/CRM"], "kpis": ["GMROI", "Conversion", "Stock availability"],
        "fit": "D365 Commerce, SAP S/4 Retail, NetSuite, Acumatica Retail"},
    "Distribution & Logistics": {"processes": ["Procure-to-Pay", "Warehouse & transport", "Demand/supply planning", "3PL"],
        "modules": ["WMS/TMS", "Inventory", "Purchasing", "Planning"], "kpis": ["Fill rate", "Cost-to-serve", "Perfect order"],
        "fit": "D365 F&O/SCM, SAP S/4, NetSuite, Acumatica, SYSPRO"},
    "Financial Services & Banking": {"processes": ["Record-to-Report", "Regulatory reporting", "Risk & controls", "Client onboarding"],
        "modules": ["Core finance", "Consolidation", "Compliance", "CRM"], "kpis": ["Close cycle time", "Control effectiveness", "NPS"],
        "fit": "Oracle Fusion, SAP S/4, Workday Financials, D365 F&O + CE"},
    "Healthcare & Life Sciences": {"processes": ["Patient/member admin", "Supply chain (GS1)", "Validation (GxP)", "R2R"],
        "modules": ["Finance", "Supply chain", "HCM", "CRM/Service"], "kpis": ["Days-in-AR", "Supply availability", "Compliance findings"],
        "fit": "Workday, Infor CloudSuite Healthcare, Oracle Fusion, D365"},
    "Public Sector & Government": {"processes": ["Budget-to-report", "Grants & funds", "Procurement", "Citizen services"],
        "modules": ["Fund accounting", "Procurement", "HCM", "CRM/311"], "kpis": ["Budget variance", "Service SLA", "Audit findings"],
        "fit": "Unit4, Workday, Oracle Fusion, D365 F&O + Power Platform"},
    "Energy, Utilities & Resources": {"processes": ["Asset lifecycle (EAM)", "Work & maintenance", "Meter-to-cash", "HSE"],
        "modules": ["EAM/APM", "Work management", "Finance", "Field service"], "kpis": ["Asset uptime", "Maintenance cost", "Safety incidents"],
        "fit": "IFS Cloud, SAP S/4 (PM/EAM), Oracle, D365 Field Service"},
    "Professional Services": {"processes": ["Opportunity-to-Cash", "Resource/project mgmt", "Time & expense", "Revenue recognition"],
        "modules": ["PSA/Project Operations", "Finance", "HCM", "CRM"], "kpis": ["Utilisation", "Project margin", "DSO"],
        "fit": "D365 Project Operations, NetSuite, Workday, Unit4, Sage Intacct"},
    "Construction & Engineering": {"processes": ["Estimate-to-Cash", "Project & job costing", "Subcontractor mgmt", "Progress billing"],
        "modules": ["Project accounting", "Job costing", "Procurement", "Field"], "kpis": ["Cost-to-complete", "Margin erosion", "Cash cycle"],
        "fit": "Acumatica Construction, JD Edwards, IFS, D365 F&O"},
    "Telecom, Media & Technology": {"processes": ["Quote-to-Cash (subscription)", "Billing/usage", "Partner mgmt", "Service assurance"],
        "modules": ["Subscription billing", "Revenue rec (ASC 606)", "CRM", "Service"], "kpis": ["ARR", "Churn", "MRR"],
        "fit": "NetSuite, SAP BRIM, D365, Zuora-style integrations"},
    "Higher Education & Nonprofit": {"processes": ["Grant & fund accounting", "Student/constituent mgmt", "Donor/CRM", "HCM"],
        "modules": ["Fund accounting", "Grants", "HCM", "CRM/engagement"], "kpis": ["Grant compliance", "Donor retention", "Cost per outcome"],
        "fit": "Workday, Unit4, Oracle, D365 Nonprofit"},
    "Automotive & Aerospace": {"processes": ["Plan-to-Produce (lean)", "Supplier quality (PPAP/APQP)", "Config/variant", "MRO"],
        "modules": ["Production", "Quality", "PLM integration", "EAM/MRO"], "kpis": ["PPM defects", "Line efficiency", "MRO turnaround"],
        "fit": "SAP S/4, IFS (A&D), Infor, D365 F&O"},
}

# ── 23 regions — localisation, compliance & deployment considerations ────────
REGIONS = {
    "uk": "UK & Ireland: MTD/HMRC, UK GAAP/IFRS, GDPR (UK), PCI-DSS; Azure UK South/West; e-invoicing roadmap.",
    "north-america": "North America: US GAAP, SOX, ASC 606, state sales tax (Avalara), SOC 2; CRA/GST-HST (Canada); cloud US/Canada regions.",
    "latin-america": "Latin America: complex e-invoicing (SAT CFDI MX, SPED/NF-e BR), local fiscal localisations, tax engines per country.",
    "europe": "Europe: IFRS, VAT/OSS, SAF-T, EU e-invoicing (ViDA), GDPR, DORA; EU data residency; country localisations (DE/FR/IT/ES/NL).",
    "asia-pacific": "Asia-Pacific: GST (AU/IN/SG), India e-invoicing/GSTN, Peppol (AU/SG/JP), PDPA/APPI; multi-currency/multi-GAAP.",
    "africa": "Africa: IFRS, VAT per country, e-invoicing (KRA eTIMS, FIRS), POPIA (SA); connectivity & phased rollout considerations.",
    "middle-east": "Middle East: VAT (GCC), ZATCA e-invoicing (KSA Fatoora), UAE CT; data-residency (KSA/UAE); Arabic localisation.",
    "south-asia": "South Asia: India GST/e-invoicing/e-way bill, TDS, Ind-AS; Pakistan/Bangladesh fiscal localisation; data localisation.",
    "southeast-asia": "Southeast Asia: e-invoicing (MY MyInvois, SG InvoiceNow/Peppol, ID), SST/VAT, multi-entity ASEAN.",
    "eastern-europe": "Eastern Europe & CIS: SAF-T (PL JPK), local statutory reporting, VAT, e-invoicing mandates.",
    "nordic-baltic": "Nordic & Baltic: e-invoicing (EHF/Peppol), SAF-T, IFRS, strong digital-government integration.",
    "caribbean": "Caribbean & offshore: IFRS, local GST/VAT, offshore financial-centre reporting, economic-substance.",
    "oceania": "Oceania: AU STP & e-invoicing (Peppol), NZ IRD/GST, Privacy Act; ANZ data residency.",
    "central-america": "Central America: e-invoicing mandates (CR, GT, PA), local VAT/fiscal, Spanish localisation.",
    "north-africa": "North Africa: VAT, e-invoicing (EG), local statutory, bilingual (AR/FR).",
    "west-africa": "West Africa: FIRS e-invoicing (NG), OHADA accounting (francophone), VAT, phased connectivity rollout.",
    "east-africa": "East Africa: KRA eTIMS (KE), VAT, IFRS, mobile-money integration.",
    "southern-africa": "Southern Africa: POPIA/SARS (SA), IFRS, VAT, e-invoicing roadmap.",
    "central-africa": "Central Africa: OHADA/SYSCOHADA accounting, CEMAC VAT, francophone localisation.",
    "central-asia": "Central Asia: local statutory & tax, e-invoicing (KZ), Russian/local-language localisation.",
    "caucasus": "Caucasus: local GAAP/IFRS adoption, VAT, e-invoicing (GE), local-language UX.",
    "indian-ocean": "Indian Ocean islands: IFRS, VAT (MU/SC), offshore reporting, economic substance.",
    "pacific-islands": "Pacific Islands: IFRS, VAT/GST, connectivity-aware phased deployment, hosted/cloud-edge.",
}

# ── Integration & development patterns (blueprints) ──────────────────────────
INTEGRATION = {
    "iPaaS / Middleware": "Cloud integration platform (SAP Integration Suite, Oracle OIC, Azure Integration Services, Boomi, MuleSoft) as the hub-and-spoke backbone; canonical data model; retry/idempotency; monitoring.",
    "API-led connectivity": "Layered APIs (system / process / experience) exposing ERP capabilities as reusable services; OData/REST; API gateway, versioning, OAuth2.",
    "Event-driven / EDA": "Publish-subscribe events (SAP Event Mesh, Infor ION, Azure Service Bus/Event Grid) for near-real-time, loosely-coupled integration and order/inventory propagation.",
    "Data migration & MDM": "ETL (SAP Migration Cockpit, D365 DMF/FastTrack, Oracle FBDI), data-quality gates, master-data governance, mock-load cycles.",
    "Extension / clean-core dev": "Side-by-side extensions (SAP BTP, Power Platform, Oracle VBCS, NetSuite SuiteCloud) instead of core modification — preserves upgradability; fit-to-standard first.",
    "Identity & security": "SSO (Entra ID/Okta), RBAC & segregation-of-duties, PII encryption, audit logging, SOC 2 / ISO 27001 aligned controls.",
    "Analytics & AI layer": "Data lakehouse (Fabric/Databricks/BigQuery), embedded analytics (Power BI/Analytics Cloud), Copilot/AI agents on top of the ERP data estate.",
}

# ── Delivery methodology blueprint (how FDD/FRD/roadmaps are structured) ─────
DELIVERY_BLUEPRINT = {
    "Solution Roadmap": ["Current-state & pain-point assessment", "Target operating model & capability map",
        "Phased wave plan (MVP → scale)", "Platform & integration architecture", "Value case & KPIs", "Risk, change & governance"],
    "FDD (Functional Design)": ["Business process model (L1–L4)", "Fit-to-standard vs gap analysis",
        "Functional requirements traced to processes", "Configuration design", "Security & roles", "Reporting & analytics", "Integration points"],
    "FRD (Functional Requirements)": ["Scope & objectives", "Detailed functional requirements (numbered, testable)",
        "Data requirements & migration", "Interface/integration requirements", "Non-functional (perf/security/compliance)", "Acceptance criteria"],
}


def _item(headline, detail, *, source="", region="", tags=None, url=""):
    return {"headline": headline, "title": headline, "detail": detail, "summary": detail,
            "content": detail, "snippet": detail, "source": source, "region": region,
            "url": url, "date": "", "tags": tags or []}


def build_caucus_items() -> list[dict]:
    items: list[dict] = []
    # Vendors — one platform blueprint + one transformation-delivery blueprint each
    for v, d in VENDORS.items():
        detail = (f"{v} ({d['cat']}). Development model: {d['dev']}. "
                  f"Integration: {d['integration']}. Best-fit: {d['fit']}.")
        items.append(_item(f"{v} — solution, development & integration blueprint", detail,
                           source=v, tags=["vendor", "blueprint", "development", "integration", v]))
        # Transformation delivery blueprint for THIS ERP (drives roadmap/FDD/FRD).
        delivery = (
            f"{v} transformation delivery blueprint. Approach: fit-to-standard first, "
            f"clean-core extensions ({d['dev'].split(',')[0]}), phased waves (MVP → scale). "
            f"Integration architecture via {d['integration'].split(',')[0]} with canonical data model, "
            f"API-led + event-driven where real-time is needed. Data migration with staged mock loads & "
            f"master-data governance. Roadmap: current-state assessment → target operating model → wave plan "
            f"→ value case/KPIs. FDD focus: L1–L4 process model, fit/gap, configuration, security roles, "
            f"reporting, interfaces. FRD focus: numbered testable requirements, data & interface specs, "
            f"non-functional (perf/security/compliance), acceptance criteria. Typical industries: {d['fit']}."
        )
        items.append(_item(f"{v} — transformation roadmap / FDD / FRD delivery blueprint", delivery,
                           source=v, tags=["vendor", "transformation", "roadmap", "FDD", "FRD", "blueprint", v]))
    # Partners / resellers / SIs
    for p, d in PARTNERS.items():
        detail = (f"{p} ({d['tier']}). Delivery methodology: {d['method']}. "
                  f"Platforms: {d['vendors']}. Strength: {d['strength']}.")
        items.append(_item(f"{p} — implementation partner delivery blueprint", detail,
                           source=p, tags=["partner", "reseller", "SI", "blueprint", p]))
    # Industries
    for ind, d in INDUSTRIES.items():
        detail = (f"{ind} solution blueprint. Core processes: {_j(d['processes'])}. "
                  f"Modules: {_j(d['modules'])}. KPIs: {_j(d['kpis'])}. Platform fit: {d['fit']}.")
        items.append(_item(f"{ind} — industry solution blueprint", detail,
                           source="industry", tags=["industry", "blueprint", ind]))
    # Regions
    for slug, text in REGIONS.items():
        detail = f"Deployment & localisation blueprint — {text}"
        items.append(_item(f"{slug} — regional deployment & localisation blueprint", detail,
                           source="region", region=slug, tags=["region", "localisation", "deployment", slug]))
    # Integration / dev patterns
    for pat, text in INTEGRATION.items():
        items.append(_item(f"Integration/Dev pattern — {pat}", f"{pat}: {text}",
                           source="architecture", tags=["integration", "development", "architecture", "blueprint"]))
    # Delivery/document blueprints (how to structure roadmap/FDD/FRD)
    for doc, parts in DELIVERY_BLUEPRINT.items():
        detail = f"{doc} standard structure: {_j(parts)}."
        items.append(_item(f"{doc} — standard structure blueprint", detail,
                           source="methodology", tags=["methodology", "FDD", "FRD", "roadmap", "blueprint"]))
    return items


def seed_into_caucus() -> int:
    """Load all solution blueprints into the ERP Data Caucus. Idempotent."""
    import sys, os
    sys.path.insert(0, os.path.dirname(__file__))
    import caucus_db
    items = build_caucus_items()
    added = 0
    # region-tagged items carry their region; the rest are global ("")
    by_region: dict[str, list] = {}
    for it in items:
        by_region.setdefault(it.get("region", ""), []).append(it)
    for region, region_items in by_region.items():
        added += caucus_db.save_items(region_items, "solution-blueprint", region)
    return added


if __name__ == "__main__":
    total = len(build_caucus_items())
    n = seed_into_caucus()
    print(f"Solution blueprints: {total} items "
          f"({len(VENDORS)} vendors, {len(PARTNERS)} partners/SIs, {len(INDUSTRIES)} industries, "
          f"{len(REGIONS)} regions, {len(INTEGRATION)} integration patterns). {n} new rows added to the Caucus.")
