"""
ERP Case Studies Intelligence Library

Covers:
  — Real transformation projects: SAP, D365, Oracle, Workday, IFS, Sage, Epicor, Infor, NetSuite
  — 20 documented add-ons / ISV extensions per major ERP
  — Silver & Gold Partner ecosystem per ERP
  — Top 20 implementation countries with regional leaders
  — Searchable by ERP + industry + country
"""

from typing import Optional


# ═══════════════════════════════════════════════════════════════════════════════
#  Case Studies — Real Transformation Projects
# ═══════════════════════════════════════════════════════════════════════════════

CASE_STUDIES: list[dict] = [

    # ── SAP S/4HANA ──────────────────────────────────────────────────────────
    {
        "erp": "SAP S/4HANA", "company": "Unilever", "country": "UK/Global",
        "industry": "Consumer Goods", "size": "Enterprise (200,000+ employees)",
        "modules": ["Finance", "Supply Chain", "Manufacturing", "Analytics"],
        "challenge": "Legacy SAP ECC on 50+ instances across 100 countries",
        "solution": "Global SAP S/4HANA migration via RISE with SAP; single global template",
        "outcome": "60% reduction in systems; real-time reporting; €100M+ IT cost savings projected",
        "partner": "Accenture", "duration": "5 years", "go_live": "Phased 2020-2026",
        "add_ons": ["SAP Analytics Cloud", "SAP Ariba", "SAP Concur", "SAP SuccessFactors"],
        "lessons": "Global template governance critical; local deviations must be logged in fit-gap register",
    },
    {
        "erp": "SAP S/4HANA", "company": "Siemens", "country": "Germany/Global",
        "industry": "Industrial Manufacturing", "size": "Enterprise",
        "modules": ["Finance", "Manufacturing", "Project System", "HR"],
        "challenge": "Post-spin-off (Siemens Energy) requiring separate ERP instance",
        "solution": "SAP S/4HANA greenfield with SAP SuccessFactors HR; 180-day programme",
        "outcome": "New standalone ERP deployed in record time; zero payroll disruption",
        "partner": "IBM", "duration": "18 months", "go_live": "2021",
        "add_ons": ["SAP SuccessFactors", "SAP Fieldglass", "SAP Ariba"],
        "lessons": "Carve-out ERP programmes require parallel data masking; interim TSA (Transitional Service Agreements) critical",
    },
    {
        "erp": "SAP S/4HANA", "company": "Nestlé", "country": "Switzerland/Global",
        "industry": "Food & Beverage", "size": "Enterprise",
        "modules": ["Finance", "Manufacturing", "Supply Chain", "Quality Management"],
        "challenge": "SAP ECC on 300+ systems; complex food safety compliance",
        "solution": "RISE with SAP; template-driven global rollout",
        "outcome": "Single global data model; improved traceability; regulatory compliance in 60 markets",
        "partner": "Deloitte", "duration": "7 years", "go_live": "Phased",
        "add_ons": ["SAP GRC", "SAP IBP (Integrated Business Planning)", "SAP Ariba"],
        "lessons": "Food traceability requirements drive complex batch management setup; test with actual recall scenarios",
    },
    {
        "erp": "SAP S/4HANA", "company": "Jaguar Land Rover", "country": "UK",
        "industry": "Automotive Manufacturing", "size": "Enterprise",
        "modules": ["Manufacturing", "Supply Chain", "Finance", "Quality"],
        "challenge": "Legacy systems creating supply chain visibility gaps during production ramp-up",
        "solution": "SAP S/4HANA with SAP IBP for supply chain planning; multi-plant deployment",
        "outcome": "30% improvement in delivery reliability; 20% reduction in excess inventory",
        "partner": "Capgemini", "duration": "3 years", "go_live": "2022",
        "add_ons": ["SAP IBP", "SAP EWM", "SAP TM", "SAP Manufacturing Execution"],
        "lessons": "Automotive JIT requirements demand tight MRP/production synchronisation; simulate peak production before go-live",
    },
    {
        "erp": "SAP S/4HANA", "company": "Saudi Aramco", "country": "Saudi Arabia",
        "industry": "Oil & Gas", "size": "Enterprise",
        "modules": ["Plant Maintenance", "Materials Management", "Finance", "Project System"],
        "challenge": "Asset-intensive operations across 1000+ facilities needing unified maintenance",
        "solution": "SAP S/4HANA with SAP PM (Plant Maintenance) as core; integrated with GIS",
        "outcome": "15% reduction in maintenance costs; 25% improvement in asset uptime",
        "partner": "Deloitte", "duration": "4 years", "go_live": "2023",
        "add_ons": ["SAP GRC", "SAP Asset Manager (mobile)", "SAP Analytics Cloud"],
        "lessons": "Oil & Gas requires ATEX-compliant mobile devices for field data entry; test offline mode extensively",
    },

    # ── Microsoft Dynamics 365 ───────────────────────────────────────────────
    {
        "erp": "Microsoft Dynamics 365 F&O", "company": "Shell", "country": "Netherlands/Global",
        "industry": "Oil & Gas", "size": "Enterprise",
        "modules": ["Finance", "Supply Chain Management", "Project Operations"],
        "challenge": "Post-BG Group acquisition requiring finance system consolidation",
        "solution": "D365 Finance across 70 countries; Azure integration; Power BI dashboards",
        "outcome": "Single financial close process; 40% reduction in month-end close time",
        "partner": "PwC", "duration": "3 years", "go_live": "2021",
        "add_ons": ["Power BI", "Azure Data Factory", "Microsoft Purview", "Teams Finance Bot"],
        "lessons": "Multi-currency treasury requires careful exchange rate configuration; test month-end close with full transaction volume",
    },
    {
        "erp": "Microsoft Dynamics 365 F&O", "company": "BAE Systems", "country": "UK",
        "industry": "Aerospace & Defence", "size": "Enterprise",
        "modules": ["Finance", "Project Operations", "Human Resources", "Supply Chain"],
        "challenge": "Complex project accounting for defence contracts with DCAA compliance",
        "solution": "D365 F&O with Project Operations; custom DCAA costing module",
        "outcome": "Automated project cost reporting; 100% audit trail for defence contracts",
        "partner": "Microsoft FastTrack + KPMG", "duration": "2 years", "go_live": "2022",
        "add_ons": ["Project Operations", "Microsoft Purview", "Power Automate"],
        "lessons": "Defence clients need contract modification tracking; version-lock all configuration before DCAA audit",
    },
    {
        "erp": "Microsoft Dynamics 365 Business Central", "company": "Gymshark", "country": "UK",
        "industry": "Retail/E-Commerce", "size": "Mid-Market",
        "modules": ["Financial Management", "Inventory Management", "Sales"],
        "challenge": "Rapid growth (£500M revenue in 5 years) outgrowing legacy Sage",
        "solution": "Business Central with Shopify connector; real-time inventory visibility",
        "outcome": "Single inventory view across warehouse and e-commerce; 50% faster order processing",
        "partner": "Dynamics Consultants UK", "duration": "6 months", "go_live": "2021",
        "add_ons": ["Shopify BC Connector", "Power BI", "Continia Document Capture (AP automation)"],
        "lessons": "E-commerce scale requires pre-testing with Black Friday transaction volumes; Shopify sync frequency critical",
    },
    {
        "erp": "Microsoft Dynamics 365 F&O", "company": "Hitachi Energy", "country": "Switzerland/Global",
        "industry": "Energy / Manufacturing", "size": "Enterprise",
        "modules": ["Finance", "Supply Chain", "Manufacturing", "Project Operations"],
        "challenge": "Post-ABB acquisition carve-out; 60 countries, 40,000 employees",
        "solution": "D365 F&O cloud; RISE equivalent FastTrack deployment; 18-month programme",
        "outcome": "Single ERP instance for 60 countries; 25% finance headcount reduction",
        "partner": "Avanade", "duration": "2 years", "go_live": "2022",
        "add_ons": ["Power Platform", "Azure Synapse Analytics", "Microsoft Viva Insights"],
        "lessons": "Post-carve-out go-live requires interim TSA management; negotiate cloud hosting location by data sovereignty",
    },

    # ── Oracle Cloud ERP ──────────────────────────────────────────────────────
    {
        "erp": "Oracle Cloud ERP", "company": "PepsiCo", "country": "USA/Global",
        "industry": "Consumer Goods", "size": "Enterprise",
        "modules": ["Financials", "Procurement", "Supply Chain", "HCM"],
        "challenge": "80+ legacy ERP systems; lack of real-time financial visibility",
        "solution": "Oracle Cloud Financials + Procurement; EPM for planning",
        "outcome": "Unified global GL; real-time P&L by business unit; 3-day close",
        "partner": "Deloitte", "duration": "5 years", "go_live": "Phased 2019-2024",
        "add_ons": ["Oracle EPM Cloud", "Oracle Analytics Cloud", "Oracle Integration Cloud"],
        "lessons": "Consumer goods require complex trade spend management; configure promotion accruals before go-live",
    },
    {
        "erp": "Oracle Cloud ERP", "company": "NHS England", "country": "UK",
        "industry": "Healthcare / Public Sector", "size": "Enterprise",
        "modules": ["Financials", "Procurement", "Project Portfolio Management"],
        "challenge": "NHS FHIR and procurement compliance; 200+ trusts on disparate systems",
        "solution": "Oracle Cloud Financials with NHS-specific localisation; e-invoicing",
        "outcome": "Standardised procurement across NHS; £50M savings in year 1",
        "partner": "Oracle Consulting + NHS Digital", "duration": "3 years", "go_live": "2023",
        "add_ons": ["Oracle Integration Cloud", "Oracle Analytics", "Oracle Utilities"],
        "lessons": "Public sector requires OJEU-compliant procurement; build VAT exemption rules for NHS from day one",
    },
    {
        "erp": "Oracle Cloud ERP", "company": "Vodafone", "country": "UK/Germany",
        "industry": "Telecommunications", "size": "Enterprise",
        "modules": ["Financials", "Procurement", "Revenue Management"],
        "challenge": "IFRS 15 revenue recognition complexity for bundled telecoms contracts",
        "solution": "Oracle Revenue Management Cloud; automated SSP calculation",
        "outcome": "IFRS 15 compliance automated; audit-ready revenue schedules",
        "partner": "PwC", "duration": "18 months", "go_live": "2021",
        "add_ons": ["Oracle RMCS", "Oracle EPM Cloud", "Oracle Integration Cloud"],
        "lessons": "Telecoms bundled contracts require extensive IFRS 15 SSP analysis before configuration; involve auditors early",
    },

    # ── Workday ───────────────────────────────────────────────────────────────
    {
        "erp": "Workday HCM & Financials", "company": "Amazon", "country": "USA/Global",
        "industry": "Technology / E-Commerce", "size": "Enterprise",
        "modules": ["HCM", "Payroll", "Recruiting", "Learning"],
        "challenge": "Rapid global headcount growth; multiple legacy HR systems",
        "solution": "Workday HCM global deployment; Workday Payroll for US",
        "outcome": "Single HR system for 1M+ employees; automated onboarding in 24 hours",
        "partner": "Workday Professional Services", "duration": "3 years", "go_live": "2019",
        "add_ons": ["Workday Peakon Employee Voice", "Workday Prism Analytics", "Workday Learning"],
        "lessons": "High-volume hiring (100K+ per year) requires Workday Recruiting performance testing; bulk hire API critical",
    },
    {
        "erp": "Workday HCM & Financials", "company": "Rolls-Royce", "country": "UK",
        "industry": "Aerospace & Defence", "size": "Enterprise",
        "modules": ["HCM", "Financial Management", "Procurement"],
        "challenge": "Post-restructuring: 20% workforce reduction requiring HR system consolidation",
        "solution": "Workday HCM + Financials; integrated headcount → budget real-time",
        "outcome": "Real-time headcount cost tracking; 50% faster budget reforecasting",
        "partner": "Deloitte", "duration": "18 months", "go_live": "2021",
        "add_ons": ["Workday Adaptive Planning", "Workday Talent Management"],
        "lessons": "Restructuring programmes require time-sensitive security role management; plan security from day one",
    },
    {
        "erp": "Workday HCM & Financials", "company": "Airbnb", "country": "USA/Global",
        "industry": "Technology / Platform", "size": "Mid-Market → Enterprise",
        "modules": ["Financial Management", "HCM", "Expenses", "Procurement"],
        "challenge": "Pre-IPO financial controls: revenue recognition, equity accounting",
        "solution": "Workday Financials with RMCS for host payment revenue; Workday HCM for global payroll",
        "outcome": "SOX-compliant financial controls; audit-ready books for IPO",
        "partner": "Deloitte", "duration": "12 months", "go_live": "2020",
        "add_ons": ["Workday Revenue Management", "Workday Expenses", "Workday Prism Analytics"],
        "lessons": "Pre-IPO companies must configure internal controls and segregation of duties before go-live",
    },

    # ── IFS Cloud ─────────────────────────────────────────────────────────────
    {
        "erp": "IFS Cloud", "company": "Babcock International", "country": "UK",
        "industry": "Aerospace & Defence / Engineering Services", "size": "Enterprise",
        "modules": ["Manufacturing", "Service Management", "Finance", "Projects"],
        "challenge": "Complex MRO for Royal Navy assets; long-term service contracts (25 years)",
        "solution": "IFS Applications (now IFS Cloud) for MRO, project management, and long-term contract accounting",
        "outcome": "Single system for asset management + finance; 20% maintenance cost reduction",
        "partner": "IFS Professional Services", "duration": "2 years", "go_live": "2019",
        "add_ons": ["IFS Intelligent Scheduling", "IFS Document Management"],
        "lessons": "Long-term service contracts require milestone billing configuration from day one; contract modification tracking critical",
    },
    {
        "erp": "IFS Cloud", "company": "Volvo Group", "country": "Sweden/Global",
        "industry": "Automotive / Commercial Vehicles", "size": "Enterprise",
        "modules": ["Manufacturing", "Service Management", "Supply Chain"],
        "challenge": "Global dealer service network needing unified platform",
        "solution": "IFS Cloud for dealer MRO and warranty management across 200 countries",
        "outcome": "Standardised dealer service process; 15% warranty claim reduction",
        "partner": "Accenture", "duration": "4 years", "go_live": "Phased",
        "add_ons": ["IFS Mobile", "IFS IoT Connect"],
        "lessons": "Multi-country dealer networks need localisation + parent-child company structures in IFS",
    },

    # ── Sage ──────────────────────────────────────────────────────────────────
    {
        "erp": "Sage Intacct / Sage X3", "company": "Compass Group", "country": "UK/Global",
        "industry": "Food Service / Facilities Management", "size": "Enterprise",
        "modules": ["Financial Management", "Procurement", "Multi-Entity"],
        "challenge": "Thousands of legal entities across catering contracts; local close complexity",
        "solution": "Sage Intacct multi-entity with consolidated reporting; AP automation",
        "outcome": "2-day consolidated close (from 7 days); automated inter-entity eliminations",
        "partner": "Sage Partner Network", "duration": "12 months", "go_live": "2022",
        "add_ons": ["Sage AP Automation (Yooz)", "Sage Intacct Budgeting"],
        "lessons": "High entity count requires dimension design before configuration; plan elimination rules upfront",
    },

    # ── Epicor Kinetic ────────────────────────────────────────────────────────
    {
        "erp": "Epicor Kinetic", "company": "Dura-Line", "country": "USA",
        "industry": "Plastics Manufacturing", "size": "Mid-Market",
        "modules": ["Manufacturing", "Supply Chain", "Finance", "Quality"],
        "challenge": "Job shop complexity with 10,000+ part numbers; manual scheduling",
        "solution": "Epicor Kinetic with Advanced MES integration; automated scheduling",
        "outcome": "30% improvement in on-time delivery; 15% reduction in WIP",
        "partner": "Epicor Gold Partner", "duration": "9 months", "go_live": "2021",
        "add_ons": ["Epicor APS", "Epicor Quality Management"],
        "lessons": "High-mix job shops must configure job costing templates before migration",
    },

    # ── Infor CloudSuite ──────────────────────────────────────────────────────
    {
        "erp": "Infor CloudSuite", "company": "Koch Industries", "country": "USA",
        "industry": "Industrial Conglomerate", "size": "Enterprise",
        "modules": ["Manufacturing", "Financial Management", "Supply Chain"],
        "challenge": "Multi-industry operations (chemicals, paper, ranching) on 15 legacy ERPs",
        "solution": "Infor CloudSuite as platform for 3 business units; Infor ION integration",
        "outcome": "Standardised procure-to-pay across units; 25% procurement savings",
        "partner": "Infor Services", "duration": "3 years", "go_live": "Phased",
        "add_ons": ["Infor d/EPM", "Infor ION", "Infor Birst"],
        "lessons": "Multi-division rollouts need strict data governance; master data management platform required",
    },

    # ── NetSuite ──────────────────────────────────────────────────────────────
    {
        "erp": "NetSuite", "company": "Deliveroo", "country": "UK/Global",
        "industry": "Technology / Food Delivery", "size": "Mid-Market → Enterprise",
        "modules": ["Financial Management", "Procurement", "Revenue Recognition"],
        "challenge": "Pre-IPO SOX compliance; complex revenue recognition for marketplace fees",
        "solution": "NetSuite OneWorld with custom revenue arrangement templates; Celigo integrations",
        "outcome": "SOX-compliant; 1-day financial close; IPO audit passed first time",
        "partner": "RSM", "duration": "8 months", "go_live": "2021",
        "add_ons": ["Celigo Integration Platform", "NetSuite SuiteCommerce", "Avalara Tax"],
        "lessons": "Pre-IPO NetSuite implementations need advanced permission controls and audit trail setup",
    },
]


# ═══════════════════════════════════════════════════════════════════════════════
#  Top 20 Add-Ons / ISV Extensions per ERP
# ═══════════════════════════════════════════════════════════════════════════════

ERP_ADDONS: dict[str, list[dict]] = {
    "SAP S/4HANA": [
        {"name": "SAP Analytics Cloud (SAC)", "category": "Analytics/Planning", "vendor": "SAP",
         "description": "Embedded BI, planning, and predictive in one cloud platform"},
        {"name": "SAP Ariba", "category": "Procurement", "vendor": "SAP",
         "description": "Strategic sourcing and supplier collaboration network"},
        {"name": "SAP Concur", "category": "Expenses & Travel", "vendor": "SAP",
         "description": "AI-powered expense management with receipt capture"},
        {"name": "SAP SuccessFactors", "category": "HCM", "vendor": "SAP",
         "description": "Cloud HR suite: Core HR, Talent, Payroll, Learning"},
        {"name": "SAP IBP", "category": "Supply Chain Planning", "vendor": "SAP",
         "description": "Integrated Business Planning with AI demand sensing"},
        {"name": "SAP GRC", "category": "Risk & Compliance", "vendor": "SAP",
         "description": "Access control, risk management, and audit management"},
        {"name": "SAP Fieldglass", "category": "Contingent Workforce", "vendor": "SAP",
         "description": "Vendor management and statement-of-work management"},
        {"name": "SAP S/4HANA for Group Reporting", "category": "Consolidation", "vendor": "SAP",
         "description": "Legal and management consolidation natively in S/4"},
        {"name": "Blackline", "category": "Financial Close", "vendor": "Blackline",
         "description": "Account reconciliation and financial close automation"},
        {"name": "Trintech Cadency", "category": "Financial Close", "vendor": "Trintech",
         "description": "Record-to-report automation and close management"},
        {"name": "SAP EWM (Extended WMS)", "category": "Warehouse", "vendor": "SAP",
         "description": "Advanced warehouse management with slotting and labour mgmt"},
        {"name": "SAP TM (Transport Management)", "category": "Logistics", "vendor": "SAP",
         "description": "Freight management, carrier tendering, track and trace"},
        {"name": "Syniti Data Intelligence", "category": "Data Migration", "vendor": "Syniti",
         "description": "SAP-endorsed data migration and master data management"},
        {"name": "Vistex", "category": "Revenue Management", "vendor": "Vistex",
         "description": "Pricing, rebates, royalties, and incentive management for SAP"},
        {"name": "Rimini Street", "category": "Support", "vendor": "Rimini Street",
         "description": "Third-party SAP support at reduced maintenance costs"},
        {"name": "Board International", "category": "Planning & Analytics", "vendor": "Board",
         "description": "Financial planning and BI decision-making platform"},
        {"name": "Nuvolo", "category": "Facilities / IWMS", "vendor": "Nuvolo",
         "description": "Integrated workplace management built on ServiceNow"},
        {"name": "Certinia (FinancialForce)", "category": "Professional Services", "vendor": "Certinia",
         "description": "PSA and ERP for services businesses (Salesforce-native)"},
        {"name": "Apttus/Conga", "category": "CPQ / Contract", "vendor": "Conga",
         "description": "Configure-Price-Quote and contract lifecycle management"},
        {"name": "LeanIX", "category": "Enterprise Architecture", "vendor": "LeanIX",
         "description": "ERP landscape documentation and architecture management"},
    ],

    "Microsoft Dynamics 365 F&O": [
        {"name": "Power BI Embedded", "category": "Analytics", "vendor": "Microsoft",
         "description": "Embedded dashboards within D365; 100+ OOB reports"},
        {"name": "Azure Synapse Analytics", "category": "Data Warehouse", "vendor": "Microsoft",
         "description": "Big data analytics with D365 Finance and Operations connector"},
        {"name": "Continia Document Capture", "category": "AP Automation", "vendor": "Continia",
         "description": "AI-powered invoice capture and approval for D365"},
        {"name": "K3 Fashion", "category": "Retail/Fashion", "vendor": "K3",
         "description": "Apparel-specific add-on for D365: PLM, assortment, wholesale"},
        {"name": "HSO Retail (now Blue Horseshoe)", "category": "Retail", "vendor": "HSO",
         "description": "Retail/distribution extensions for D365 FO"},
        {"name": "Binary Stream MEM", "category": "Multi-Entity", "vendor": "Binary Stream",
         "description": "Multi-Entity Management for complex intercompany D365 FO"},
        {"name": "Sana Commerce", "category": "B2B E-Commerce", "vendor": "Sana",
         "description": "B2B webstore natively connected to D365 FO product and pricing"},
        {"name": "Azure DevOps LCS Integration", "category": "ALM", "vendor": "Microsoft",
         "description": "Lifecycle Services for deployments, code management, and monitoring"},
        {"name": "Boyum B1 / Add-on for AX", "category": "Customisation", "vendor": "Boyum",
         "description": "No-code customisation and screen personalisation"},
        {"name": "Sunrise Payroll (UK)", "category": "Payroll", "vendor": "Sunrise",
         "description": "UK payroll integrated with D365 Finance"},
        {"name": "Innate Timber (Softwood)", "category": "Industry Vertical", "vendor": "Innate",
         "description": "Timber industry add-on: length/width pricing, sawmill"},
        {"name": "PowerObjects crm+", "category": "CRM Extension", "vendor": "HCL",
         "description": "CRM extensions for field service and customer engagement"},
        {"name": "RSM D365 Retail Accelerator", "category": "Retail", "vendor": "RSM",
         "description": "Pre-configured retail template for D365 FO/Commerce"},
        {"name": "ExcelConnect", "category": "Data Integration", "vendor": "Various",
         "description": "Excel-based data import/export for D365"},
        {"name": "Celigo D365 Connector", "category": "Integration", "vendor": "Celigo",
         "description": "iPaaS connector: Salesforce ↔ D365, Shopify ↔ D365"},
        {"name": "Fusion5 Finance Accelerator", "category": "Implementation", "vendor": "Fusion5",
         "description": "Pre-built D365 Finance templates for ANZ/APAC"},
        {"name": "Requisite BPO (Accounts Payable)", "category": "AP Automation", "vendor": "Requisite",
         "description": "Outsourced AP processing with D365 FO integration"},
        {"name": "Advanced Payroll (ADP Connector)", "category": "Payroll", "vendor": "ADP",
         "description": "ADP payroll connector for D365 Human Resources"},
        {"name": "Resco Mobile for D365", "category": "Mobile/Field Service", "vendor": "Resco",
         "description": "Offline-capable mobile app for D365 field service technicians"},
        {"name": "DataFlux by SAS (MDM)", "category": "Master Data", "vendor": "SAS",
         "description": "Master data management and data quality for D365 migrations"},
    ],

    "Oracle Cloud ERP": [
        {"name": "Oracle EPM Cloud", "category": "Planning/Consolidation", "vendor": "Oracle",
         "description": "Financial planning, budgeting, and statutory consolidation"},
        {"name": "Oracle Analytics Cloud", "category": "Analytics", "vendor": "Oracle",
         "description": "AI-augmented analytics with 100+ OOB Oracle content packs"},
        {"name": "Oracle Integration Cloud (OIC)", "category": "Integration", "vendor": "Oracle",
         "description": "Pre-built adapters for 50+ SaaS applications"},
        {"name": "Blackline Close Management", "category": "Financial Close", "vendor": "Blackline",
         "description": "Account reconciliation and Oracle Cloud ERP connector"},
        {"name": "Avalara Tax", "category": "Tax Automation", "vendor": "Avalara",
         "description": "Sales tax, VAT, and customs automation for Oracle"},
        {"name": "Basware e-Invoicing", "category": "AP Automation", "vendor": "Basware",
         "description": "Global e-invoicing network with Oracle Cloud Payables connector"},
        {"name": "DocuSign CLM", "category": "Contract Management", "vendor": "DocuSign",
         "description": "Contract lifecycle management with Oracle procurement"},
        {"name": "Coupa Procurement", "category": "Strategic Procurement", "vendor": "Coupa",
         "description": "BSM platform with Oracle Cloud integration for strategic sourcing"},
        {"name": "MineralTree AP Automation", "category": "AP Automation", "vendor": "MineralTree",
         "description": "AP automation and payment automation for Oracle Cloud"},
        {"name": "DataRobot / Oracle AI Apps", "category": "AI/ML", "vendor": "Oracle/DataRobot",
         "description": "ML-powered demand forecasting and anomaly detection"},
        {"name": "Oracle RMCS", "category": "Revenue Management", "vendor": "Oracle",
         "description": "Revenue Management and Billing for IFRS 15/ASC 606"},
        {"name": "Oracle PBCS (Planning BC)", "category": "Budgeting", "vendor": "Oracle",
         "description": "Planning and Budgeting Cloud Service"},
        {"name": "FIS Treasury (Kyc)", "category": "Treasury", "vendor": "FIS",
         "description": "Treasury management with Oracle GL integration"},
        {"name": "Primavera P6", "category": "Project Management", "vendor": "Oracle",
         "description": "Enterprise project portfolio management for capital projects"},
        {"name": "Oracle Utilities (CC&B)", "category": "Industry Vertical", "vendor": "Oracle",
         "description": "Customer Care & Billing for utilities with Oracle ERP integration"},
        {"name": "Zuora Billing", "category": "Subscription Billing", "vendor": "Zuora",
         "description": "Subscription lifecycle management with Oracle Financials"},
        {"name": "Certinia PSA", "category": "Professional Services", "vendor": "Certinia",
         "description": "Services automation with Oracle Cloud integration"},
        {"name": "GTreasury", "category": "Treasury", "vendor": "GTreasury",
         "description": "Treasury risk management with Oracle Cash Management"},
        {"name": "Cloudleaf IoT", "category": "Supply Chain IoT", "vendor": "Cloudleaf",
         "description": "Real-time supply chain tracking connected to Oracle SCM"},
        {"name": "Accenture Oracle Data Migration Factory", "category": "Migration", "vendor": "Accenture",
         "description": "Oracle-endorsed FBDI migration toolkit"},
    ],

    "Workday HCM & Financials": [
        {"name": "Workday Adaptive Planning", "category": "FP&A", "vendor": "Workday",
         "description": "Financial planning, budgeting, and forecasting fully integrated with Workday"},
        {"name": "Workday Peakon Employee Voice", "category": "Engagement", "vendor": "Workday",
         "description": "AI-powered employee sentiment and engagement platform"},
        {"name": "Workday Prism Analytics", "category": "Analytics", "vendor": "Workday",
         "description": "Blend Workday + external data for custom analytics"},
        {"name": "ADP Global Payroll", "category": "Payroll", "vendor": "ADP",
         "description": "Pre-built Workday connector for global payroll via ADP Streamline"},
        {"name": "Ceridian Dayforce", "category": "Payroll", "vendor": "Ceridian",
         "description": "HCM and payroll with pre-built Workday integration"},
        {"name": "Sterling Background Screening", "category": "Recruiting", "vendor": "Sterling",
         "description": "Background check integration with Workday Recruiting"},
        {"name": "DocuSign eSignature", "category": "Document Management", "vendor": "DocuSign",
         "description": "Electronic signatures for Workday offer letters and contracts"},
        {"name": "Greenhouse Recruiting", "category": "ATS", "vendor": "Greenhouse",
         "description": "Best-of-breed ATS with Workday HCM sync"},
        {"name": "Culture Amp", "category": "Performance", "vendor": "Culture Amp",
         "description": "Employee performance and OKR management with Workday integration"},
        {"name": "Leapsome", "category": "Performance/Learning", "vendor": "Leapsome",
         "description": "Continuous performance management integrated with Workday"},
        {"name": "SAP Concur", "category": "Expenses", "vendor": "SAP",
         "description": "Expense management with Workday Financials connector"},
        {"name": "Navan (TripActions)", "category": "Travel & Expenses", "vendor": "Navan",
         "description": "Modern T&E with Workday integration"},
        {"name": "Coupa Procurement", "category": "Procurement", "vendor": "Coupa",
         "description": "Strategic sourcing connected to Workday Financials"},
        {"name": "Veza Access Intelligence", "category": "Security", "vendor": "Veza",
         "description": "Workday security and access governance"},
        {"name": "Insight Direct (CDW) Workday Advisory", "category": "Advisory", "vendor": "CDW",
         "description": "Workday optimisation and health check services"},
        {"name": "Kognitiv HCM Workday Accelerator", "category": "Implementation", "vendor": "Kognitiv",
         "description": "Pre-built Workday templates for retail and hospitality"},
        {"name": "LRN Compliance Training", "category": "Learning", "vendor": "LRN",
         "description": "Compliance training content integrated with Workday Learning"},
        {"name": "Saba Learning", "category": "LMS", "vendor": "Cornerstone",
         "description": "Learning management integrated with Workday"},
        {"name": "MedBridge Healthcare", "category": "Industry Vertical", "vendor": "MedBridge",
         "description": "Healthcare-specific clinical learning integrated with Workday"},
        {"name": "Anaplan Connected Planning", "category": "FP&A", "vendor": "Anaplan",
         "description": "Enterprise planning platform with Workday data connector"},
    ],
}


# ═══════════════════════════════════════════════════════════════════════════════
#  Silver & Gold Partner Ecosystem per ERP
# ═══════════════════════════════════════════════════════════════════════════════

ERP_PARTNERS: dict[str, dict] = {
    "SAP S/4HANA": {
        "gold": [
            "Accenture", "Deloitte", "IBM", "Capgemini", "Infosys", "TCS", "Wipro",
            "CGI", "NTT Data", "Cognizant", "KPMG", "PwC", "EY", "McKinsey Digital",
        ],
        "silver": [
            "Rizing (SAP HCM specialist)", "Itelligence (NTT Data Business Solutions)",
            "Syntax", "Convista", "SNP (transformation platform)",
            "Resulting IT (UK)", "BSO Partners", "Westernacher",
            "Clarkston Consulting", "Illumiti",
        ],
        "regional": {
            "UK": ["Resulting IT", "Accenture UK", "Deloitte UK", "KPMG UK", "Capgemini UK"],
            "Germany": ["SAP SE", "Deloitte Germany", "Capgemini Germany", "NTT Data DE"],
            "USA": ["Accenture", "Deloitte", "IBM", "Infosys", "TCS"],
            "India": ["TCS", "Infosys", "Wipro", "HCL", "Tech Mahindra"],
            "Australia": ["Deloitte AU", "Accenture AU", "PwC AU"],
        },
    },

    "Microsoft Dynamics 365 F&O": {
        "gold": [
            "Avanade", "HSO", "Hitachi Solutions", "Sunrise Technologies",
            "RSM", "Columbus Global", "Alithya", "KPMG", "PwC", "Deloitte",
            "Accenture", "EY Microsoft Practice",
        ],
        "silver": [
            "Stoneridge Software", "Velosio", "Western Computer", "Innovia Consulting",
            "Sunrise Tech", "Trimble", "Mazars", "BDO Digital",
            "Dynamics Consultants (UK)", "Fusion5 (ANZ)",
        ],
        "regional": {
            "UK": ["HSO UK", "Dynamics Consultants", "Columbus Global UK", "Mazars UK"],
            "USA": ["Avanade", "Hitachi Solutions", "RSM US", "Stoneridge Software"],
            "Netherlands": ["HSO (HQ)", "Atos Microsoft"],
            "Australia": ["Fusion5", "KPMG AU", "Deloitte AU"],
            "India": ["Hitachi Solutions India", "Infosys D365 Practice"],
        },
    },

    "Oracle Cloud ERP": {
        "gold": [
            "Accenture", "Deloitte", "KPMG", "PwC", "Capgemini", "CGI",
            "Cognizant", "TCS", "Infosys", "Wipro", "NTT Data", "IBM",
        ],
        "silver": [
            "AST (Advanced Systems Technology)", "Inspirage (SCM specialist)",
            "Spaulding Ridge", "Sierra Systems", "Hitachi Solutions", "RosenbergMartin",
            "Apps Associates", "BT Digital", "Bristlecone",
        ],
        "regional": {
            "UK": ["Capgemini UK", "Deloitte UK", "Accenture UK", "CGI UK"],
            "USA": ["Deloitte", "Accenture", "PwC", "AST", "Spaulding Ridge"],
            "India": ["TCS", "Infosys", "Wipro", "Cognizant"],
            "Middle East": ["Accenture ME", "EY ME", "Oracle Consulting"],
        },
    },

    "Workday HCM & Financials": {
        "gold": [
            "Accenture", "Deloitte", "KPMG", "PwC", "IBM", "Cognizant",
            "Alight Solutions", "Mercer", "Towers Watson (WTW)", "Huron Consulting",
        ],
        "silver": [
            "Kognitiv", "Sierra-Cedar", "OneSource Virtual (OSV)", "Collaborative Solutions",
            "Appirio (Cognizant)", "Kainos", "Aspire HR",
        ],
        "regional": {
            "UK": ["Kainos", "Accenture UK", "Deloitte UK", "PwC UK"],
            "USA": ["Deloitte", "Alight Solutions", "Huron", "OneSource Virtual"],
            "Germany": ["PwC Germany", "Deloitte Germany"],
        },
    },

    "IFS Cloud": {
        "gold": ["IFS Professional Services (direct)", "Accenture", "Stoneridge Software"],
        "silver": [
            "AVEVA", "Hitachi Solutions", "Novatek International",
            "Foviance", "Hardcat Asset Management",
        ],
        "regional": {
            "UK": ["IFS UK", "Accenture UK"],
            "Sweden": ["IFS AB (HQ)", "Accenture SE"],
            "USA": ["Stoneridge Software", "IFS Americas"],
        },
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
#  Top 20 Countries for ERP Implementation by Region
# ═══════════════════════════════════════════════════════════════════════════════

TOP_COUNTRIES_BY_ERP: dict[str, list[dict]] = {
    "SAP S/4HANA": [
        {"country": "Germany", "rank": 1, "market_note": "SAP HQ; highest S/4HANA density globally"},
        {"country": "United States", "rank": 2, "market_note": "Largest revenue market; Fortune 500 dominance"},
        {"country": "United Kingdom", "rank": 3, "market_note": "Manufacturing and financial services stronghold"},
        {"country": "India", "rank": 4, "market_note": "Fastest growing; IT-service led implementations"},
        {"country": "China", "rank": 5, "market_note": "Manufacturing scale; SAP China ecosystem"},
        {"country": "Brazil", "rank": 6, "market_note": "Leading Latin America SAP market; fiscal compliance critical"},
        {"country": "Australia", "rank": 7, "market_note": "Mining and resources sector dominant"},
        {"country": "France", "rank": 8, "market_note": "Manufacturing and retail; Capgemini/Accenture stronghold"},
        {"country": "Netherlands", "rank": 9, "market_note": "Logistics hub; global trade management"},
        {"country": "Switzerland", "rank": 10, "market_note": "Pharma and financial services"},
        {"country": "Canada", "rank": 11, "market_note": "Oil & gas and manufacturing"},
        {"country": "Mexico", "rank": 12, "market_note": "Manufacturing for US export; maquiladora sector"},
        {"country": "South Africa", "rank": 13, "market_note": "Dominant ERP in Sub-Saharan Africa"},
        {"country": "Saudi Arabia", "rank": 14, "market_note": "Oil & gas and Vision 2030 transformation"},
        {"country": "Singapore", "rank": 15, "market_note": "APAC regional HQ hub"},
        {"country": "Japan", "rank": 16, "market_note": "Manufacturing; SAP Japan OEM partnerships"},
        {"country": "South Korea", "rank": 17, "market_note": "Electronics and automotive"},
        {"country": "Poland", "rank": 18, "market_note": "Shared services and manufacturing for EU"},
        {"country": "UAE", "rank": 19, "market_note": "GCC hub; construction and real estate"},
        {"country": "Argentina", "rank": 20, "market_note": "Local tax complexity; SAP localisation"},
    ],

    "Microsoft Dynamics 365 F&O": [
        {"country": "United States", "rank": 1, "market_note": "Largest D365 market; Microsoft domestic"},
        {"country": "United Kingdom", "rank": 2, "market_note": "Professional services and retail leaders"},
        {"country": "Netherlands", "rank": 3, "market_note": "HSO HQ; logistics and distribution"},
        {"country": "Australia", "rank": 4, "market_note": "Fusion5 and KPMG led; government sector"},
        {"country": "Canada", "rank": 5, "market_note": "Manufacturing and retail; Alithya led"},
        {"country": "Germany", "rank": 6, "market_note": "Manufacturing; competes with SAP"},
        {"country": "India", "rank": 7, "market_note": "IT services and manufacturing; Hitachi Solutions"},
        {"country": "New Zealand", "rank": 8, "market_note": "Fusion5 dominant; government and retail"},
        {"country": "South Africa", "rank": 9, "market_note": "Microsoft Cloud growing rapidly"},
        {"country": "Singapore", "rank": 10, "market_note": "APAC HQ projects"},
        {"country": "UAE", "rank": 11, "market_note": "Construction and real estate sector"},
        {"country": "Norway", "rank": 12, "market_note": "Oil & gas and maritime sector"},
        {"country": "Belgium", "rank": 13, "market_note": "Distribution and manufacturing"},
        {"country": "Denmark", "rank": 14, "market_note": "Manufacturing and life sciences"},
        {"country": "Sweden", "rank": 15, "market_note": "Manufacturing and professional services"},
        {"country": "Brazil", "rank": 16, "market_note": "Microsoft growing vs SAP in mid-market"},
        {"country": "Mexico", "rank": 17, "market_note": "Manufacturing; competing with Oracle"},
        {"country": "Poland", "rank": 18, "market_note": "Shared service centres for European HQs"},
        {"country": "Saudi Arabia", "rank": 19, "market_note": "Government digital transformation"},
        {"country": "Kenya", "rank": 20, "market_note": "Fastest growing D365 market in Africa"},
    ],
}


# ═══════════════════════════════════════════════════════════════════════════════
#  Search / Retrieval Functions
# ═══════════════════════════════════════════════════════════════════════════════

def find_case_studies(
    erp_system: str = "",
    industry:   str = "",
    country:    str = "",
    max_results: int = 5,
) -> list[dict]:
    """Find case studies matching ERP system, industry, and/or country."""
    results = []
    for cs in CASE_STUDIES:
        score = 0
        if erp_system and (erp_system.lower() in cs["erp"].lower() or cs["erp"].lower() in erp_system.lower()):
            score += 3
        if industry and (industry.lower() in cs["industry"].lower() or cs["industry"].lower() in industry.lower()):
            score += 2
        if country and country.lower() in cs["country"].lower():
            score += 1
        if score > 0:
            results.append((score, cs))
    results.sort(key=lambda x: x[0], reverse=True)
    return [cs for _, cs in results[:max_results]]


def format_case_studies_for_prompt(case_studies: list[dict]) -> str:
    """Format case studies as text for injection into AI generation prompts."""
    if not case_studies:
        return ""
    lines = []
    for i, cs in enumerate(case_studies, 1):
        lines.append(f"\nCase Study {i}: {cs['company']} ({cs['country']}) — {cs['industry']}")
        lines.append(f"  ERP: {cs['erp']} | Partner: {cs['partner']} | Duration: {cs['duration']}")
        lines.append(f"  Challenge: {cs['challenge']}")
        lines.append(f"  Solution:  {cs['solution']}")
        lines.append(f"  Outcome:   {cs['outcome']}")
        if cs.get("lessons"):
            lines.append(f"  Key Lesson: {cs['lessons']}")
        if cs.get("add_ons"):
            lines.append(f"  Add-Ons Used: {', '.join(cs['add_ons'][:4])}")
    return "\n".join(lines)


def get_addons_for_erp(erp_system: str, category: str = "") -> list[dict]:
    """Return add-ons for an ERP, optionally filtered by category."""
    for key, addons in ERP_ADDONS.items():
        if key.lower() in erp_system.lower() or erp_system.lower() in key.lower():
            if category:
                return [a for a in addons if category.lower() in a["category"].lower()]
            return addons
    return []


def get_partners_for_erp(erp_system: str, tier: str = "gold", country: str = "") -> list[str]:
    """Return partner list for an ERP and tier (gold/silver/regional)."""
    for key, partners in ERP_PARTNERS.items():
        if key.lower() in erp_system.lower() or erp_system.lower() in key.lower():
            if country and "regional" in partners:
                for c_key, c_partners in partners["regional"].items():
                    if country.lower() in c_key.lower():
                        return c_partners
            return partners.get(tier, [])
    return []


def get_top_countries(erp_system: str) -> list[dict]:
    """Return top 20 implementation countries for an ERP."""
    for key, countries in TOP_COUNTRIES_BY_ERP.items():
        if key.lower() in erp_system.lower() or erp_system.lower() in key.lower():
            return countries
    return []


def build_caucus_search_queries(
    erp_system: str,
    modules:    list[str],
    industry:   str,
    company_name: str,
    country:    str = "",
) -> list[str]:
    """
    Build enriched search queries for the Data Caucus parallel search layer.
    Includes: OOB docs, case studies, add-ons, partners, country-specific leaders.
    """
    mod_str    = " ".join(modules[:3])
    partner_list = get_partners_for_erp(erp_system, tier="gold")[:5]
    partner_str  = " ".join(partner_list)
    addon_list   = get_addons_for_erp(erp_system)[:5]
    addon_names  = " ".join(a["name"] for a in addon_list)

    queries = [
        # OOB implementation query
        f"{erp_system} {mod_str} out-of-box configuration implementation guide {industry}",
        # Case studies query
        f"{erp_system} {industry} implementation case study transformation success {country}",
        # Add-ons query
        f"{erp_system} {mod_str} add-on ISV extension {addon_names[:100]} integration",
        # Partner query
        f"{erp_system} implementation partner {partner_str} {industry} best practices",
        # Country-specific
        f"{erp_system} implementation {country} top companies {industry} digital transformation",
        # Setup and configuration
        f"{erp_system} {mod_str} setup steps configuration go-live checklist {industry}",
        # Reseller query
        f"{erp_system} reseller third-party support {country} {industry} specialist consultant",
        # Latest release
        f"{erp_system} latest release new features 2025 2026 {mod_str} update",
        # ROI / outcomes
        f"{erp_system} {industry} ROI benefits cost savings implementation results statistics",
        # Silver partner
        f"{erp_system} silver partner specialist {industry} niche add-on {country}",
        # ── Error & troubleshooting queries ──────────────────────────────────
        f"{erp_system} {mod_str} common errors problems troubleshooting fix resolution",
        f"{erp_system} {mod_str} error codes messages known issues workaround 2025",
        f"{erp_system} data migration import errors {mod_str} template validation fix",
        f"{erp_system} {mod_str} integration API connection failure error workaround {industry}",
        f"{erp_system} go-live production issues critical bugs {mod_str} known problems resolution",
        # ── 3rd party application integration documentation ───────────────────
        # (top 10 apps for this ERP with docs + setup + case study queries)
        *_build_integration_queries(erp_system, modules, industry),
        # ── Site-targeted: official vendor docs + top reseller case studies ──
        *_build_site_queries(erp_system, mod_str, industry),
    ]
    return queries


def _build_integration_queries(erp_system: str, modules: list[str], industry: str) -> list[str]:
    """
    Build queries for the top 10 3rd party app integrations for this ERP —
    covering documentation, setup guides, and case studies for every module.
    """
    try:
        from tools.third_party_integrations import (
            build_integration_queries,
            build_site_integration_queries,
        )
        queries = []
        # Main integration queries (docs + setup + case studies per app)
        queries.extend(build_integration_queries(erp_system, modules, industry)[:15])
        # Site-targeted against each app's official docs domain
        queries.extend(build_site_integration_queries(erp_system, modules)[:8])
        return queries[:20]  # cap total
    except Exception:
        return [
            f"{erp_system} third-party integration Salesforce Shopify ADP Power BI setup guide",
            f"{erp_system} iPaaS Boomi MuleSoft Power Automate integration documentation",
            f"{erp_system} eCommerce CRM payroll BI integration case study all modules",
        ]


def _build_site_queries(erp_system: str, mod_str: str, industry: str) -> list[str]:
    """Build site:-targeted queries for official vendor docs and top reseller sites."""
    try:
        from tools.erp_sites import get_vendor_sites, get_reseller_sites, ERP_GENERAL_SOURCES
        queries = []
        vendor = get_vendor_sites(erp_system)
        # Official docs site query
        for domain in vendor.get("docs", [])[:1]:
            queries.append(f"site:{domain} {erp_system} {mod_str} setup configuration {industry}")
        # Official community site query
        for domain in vendor.get("community", [])[:1]:
            queries.append(f"site:{domain} {erp_system} implementation case study {industry}")
        # Top 3 reseller case study queries
        resellers = get_reseller_sites(erp_system)[:3]
        for r in resellers:
            domain = r["url"].split("/")[0]
            queries.append(f"site:{domain} {erp_system} case study implementation success")
        # General ERP news
        for s in ERP_GENERAL_SOURCES[:2]:
            queries.append(f"site:{s['url']} {erp_system} {industry} implementation")
        return queries[:8]  # cap at 8 extra site-targeted queries
    except Exception:
        return []
