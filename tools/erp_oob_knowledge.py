"""
ERP Out-of-Box (OOB) Knowledge Base

Comprehensive OOB implementation knowledge for all 12 ERP systems
across all modules. Injected into the Data Caucus synthesis prompt
to ground every generated document in real product capabilities.

Structure:
  ERP_OOB[erp_name][module_name] = {
    "overview":      str,
    "oob_features":  list[str],   — what the system does natively
    "setup_steps":   list[str],   — standard configuration sequence
    "industries":    dict,        — industry-specific OOB guidance
    "integrations":  list[str],   — native integration points
    "limitations":   list[str],   — what requires customisation
    "golive_items":  list[str],   — go-live checklist
  }
"""

# ═══════════════════════════════════════════════════════════════════════════════
#  SAP S/4HANA
# ═══════════════════════════════════════════════════════════════════════════════

_SAP = {
    "Financial Accounting (FI)": {
        "overview": (
            "SAP S/4HANA Finance (formerly Simple Finance) leverages the HANA in-memory database "
            "to consolidate the general ledger, accounts payable, accounts receivable, asset accounting, "
            "and bank accounting into a single Universal Journal (table ACDOCA). Real-time financial "
            "close is OOB; no batch aggregation required."
        ),
        "oob_features": [
            "Universal Journal (ACDOCA) — single source of truth for all financial postings",
            "New Asset Accounting with parallel ledgers and depreciation areas",
            "Central Payment and Cash Management (BCM — Bank Communication Management)",
            "Predictive Accounting for open sales orders and purchase orders",
            "Automatic payment programme (F110) with SEPA/BACS/SWIFT OOB",
            "Credit management integration with S&D module",
            "Foreign currency revaluation (F.05) automated nightly job",
            "Financial Statement Versions (FSV) configurable in SPRO",
            "Tax codes, tax jurisdictions, and withholding tax OOB",
            "Intercompany posting with automatic reconciliation account substitution",
        ],
        "setup_steps": [
            "1. Define Company, Company Code, and Fiscal Year Variant in SPRO",
            "2. Configure Chart of Accounts (COA) — OB13 — assign to Company Code",
            "3. Set up Posting Periods (OB52) and Field Status Groups",
            "4. Configure Document Types and Number Ranges (FBN1)",
            "5. Define G/L Account Groups and create master data (FS00)",
            "6. Set up House Banks, Bank Accounts, and Payment Methods (FBZP)",
            "7. Configure Tax Codes (FTXP) and assign to country",
            "8. Define Exchange Rate Types and upload opening rates (OB08)",
            "9. Configure Tolerance Groups for employees and G/L accounts",
            "10. Set up parallel ledgers if IFRS + local GAAP required",
            "11. Define Asset Classes, Depreciation Keys, and Chart of Depreciation (OAAQ)",
            "12. Run data migration: G/L balances, AR/AP open items, asset takeover values",
        ],
        "industries": {
            "Manufacturing": "Cost of Goods Sold (COGS) split by cost component via Product Cost Controlling",
            "Retail":        "High-volume posting optimisation; POS integration via IDoc/RFC",
            "Financial Services": "In-house cash, payment factory, intercompany netting OOB",
            "Public Sector": "Fund accounting, grants management, and budgetary ledger OOB with S/4HANA Public",
        },
        "integrations": [
            "CO (Controlling) — real-time cost element posting via Universal Journal",
            "MM (Materials Management) — goods receipt/invoice receipt automatic FI postings",
            "SD (Sales & Distribution) — billing document → FI invoice automatic",
            "PS (Project System) — WBS settlement to cost centres",
            "Treasury — exposure management and in-house cash",
        ],
        "limitations": [
            "Complex holding company consolidation requires SAP S/4HANA for Group Reporting add-on",
            "XBRL filing requires SAP Disclosure Management or third-party",
            "Multi-GAAP reporting beyond 2 parallel ledgers needs careful configuration",
        ],
        "golive_items": [
            "Confirm all G/L account master data migrated and validated",
            "Open item clearing for AR/AP on cutover date",
            "Asset takeover values loaded (transaction AS91/ABLDT)",
            "Payment run executed and confirmed before go-live",
            "Bank statement import tested end-to-end (MT940/BAI2)",
            "Period-end close simulation run successfully",
            "Tax reporting validated against legacy system",
        ],
    },

    "Controlling (CO)": {
        "overview": (
            "SAP CO provides managerial accounting: cost centre accounting, profit centre accounting, "
            "internal orders, profitability analysis (CO-PA), and product cost controlling. "
            "In S/4HANA, CO is fully embedded in the Universal Journal."
        ),
        "oob_features": [
            "Cost Centre Accounting with standard hierarchy",
            "Profit Centre Accounting (EC-PCA) integrated with FI",
            "Internal Orders for project/campaign cost tracking",
            "Product Cost Planning (CK11N) with multi-level BOM costing",
            "Actual Costing / Material Ledger for actual cost of goods manufactured",
            "Profitability Analysis (CO-PA) — account-based and costing-based",
            "Overhead Calculation with cycle/segment and template allocation",
            "Activity-based costing via activity types",
            "Standard cost release (CK24) and variance analysis",
            "Integration with SAP Analytics Cloud for management reporting",
        ],
        "setup_steps": [
            "1. Define Controlling Area and assign Company Codes",
            "2. Set up Cost Element Categories (now merged with G/L in S/4HANA)",
            "3. Create Cost Centre Standard Hierarchy",
            "4. Define Activity Types and Statistical Key Figures",
            "5. Configure Profit Centres and Standard Hierarchy",
            "6. Set up Internal Order Types and Settlement Profiles",
            "7. Configure CO-PA Operating Concern and Characteristics",
            "8. Define Product Cost Variants and Costing Variants",
            "9. Set up Material Ledger (if actual costing required)",
            "10. Configure Assessment/Distribution Cycles for allocations",
        ],
        "industries": {
            "Manufacturing": "Product cost controlling with multi-level BOM/routing is core OOB capability",
            "Services":      "Service costing via internal orders and WBS elements",
            "Retail":        "Retail CO-PA for margin analysis by product, channel, region",
        },
        "integrations": [
            "FI — real-time CO postings via Universal Journal",
            "PP — confirmation postings trigger CO activity confirmations",
            "MM — goods movements generate CO cost object assignments",
            "SD — revenue and COGS flow to CO-PA automatically",
        ],
        "limitations": [
            "Complex transfer pricing requires SAP Group Reporting",
            "Statistical Profitability Analysis limited to defined characteristics",
        ],
        "golive_items": [
            "Cost centre planning uploaded for new fiscal year",
            "Standard cost estimates released (CK24) before first production order",
            "CO-PA derivation rules validated end-to-end",
            "Period-end allocation cycles tested (KSU5/KSV5)",
        ],
    },

    "Materials Management (MM)": {
        "overview": (
            "SAP MM covers procurement, inventory management, invoice verification, and logistics "
            "invoice management. S/4HANA simplifies the data model: material master uses MATDOC "
            "instead of MSEG/MKPF; real-time inventory valuation in Universal Journal."
        ),
        "oob_features": [
            "Purchase Requisition → Purchase Order → Goods Receipt → Invoice Verification (3-way match OOB)",
            "Source List and Quota Arrangement for preferred vendor sourcing",
            "Materials Requirement Planning (MRP) — deterministic and consumption-based",
            "Inventory valuation: Moving Average Price (MAP) and Standard Price OOB",
            "Physical Inventory / Cycle Counting (MI01-MI07) OOB",
            "Vendor Evaluation scoring OOB",
            "Output Management for PO printing/email via Adobe Forms",
            "Central Procurement hub for group-level consolidation",
            "Invoice parking, blocking, and tolerance key configuration",
            "Consignment, subcontracting, and third-party processing OOB",
        ],
        "setup_steps": [
            "1. Define Plant, Storage Location, and Purchasing Organisation",
            "2. Configure Material Master organisational levels",
            "3. Set up Purchasing Info Records and Source Lists",
            "4. Configure Account Determination (OBYC) for valuation",
            "5. Define Tolerance Keys for invoice verification (OMR6)",
            "6. Set up Output Determination for PO output",
            "7. Configure Release (Approval) Procedures for POs",
            "8. Define MRP types, lot-sizing procedures, and reorder points",
            "9. Set up Vendor Master and Payment Terms",
            "10. Configure Movement Types for special stock scenarios",
        ],
        "industries": {
            "Manufacturing": "MRP with BOM and routing integration; production supply via storage types",
            "Retail":        "Article management, distribution centre replenishment, assortment planning",
            "Oil & Gas":     "Batch management, dangerous goods, pipeline inventory",
            "Healthcare":    "Pharmaceutical batch tracking, expiry management, GS1 barcoding",
        },
        "integrations": [
            "FI-AP — automated invoice postings via LIV (Logistics Invoice Verification)",
            "PP — dependent requirements from production orders drive MRP",
            "WM/EWM — goods movements transfer to warehouse tasks",
            "SD — intercompany stock transport orders",
        ],
        "limitations": [
            "Supplier portal (SNC/Ariba integration) requires separate licensing",
            "Advanced variant configuration for high-mix manufacturing needs CO-PC setup",
        ],
        "golive_items": [
            "Material master data loaded and validated",
            "Opening inventory balances transferred (541 movement type)",
            "Vendor master data migrated with payment terms",
            "MRP run executed and purchase requisitions reviewed",
            "3-way match tested end-to-end (PO → GR → Invoice)",
        ],
    },

    "Sales and Distribution (SD)": {
        "overview": (
            "SAP SD covers order-to-cash: enquiry, quotation, sales order, delivery, billing, "
            "and credit management. Tight integration with FI, MM, and CO-PA."
        ),
        "oob_features": [
            "Sales Document Types: OR (standard order), RO (returns), CS (consignment fill-up)",
            "Pricing Procedure with condition types (Pr00, MWST, SKTO, etc.)",
            "Credit Management (FI-AR) — static and dynamic credit checks OOB",
            "Output Determination: order confirmation, delivery note, invoice via Adobe Forms",
            "Delivery Processing: picking, packing, goods issue (VL01N-VL02N)",
            "Billing: invoice, credit/debit memo, pro-forma, intercompany billing",
            "Revenue Account Determination (VKOA) — automatic G/L assignment",
            "Available to Promise (ATP) check via global ATP or basic availability",
            "Rebate processing (SD Rebate) OOB",
            "Route determination and shipping point determination OOB",
        ],
        "setup_steps": [
            "1. Define Sales Organisation, Distribution Channel, Division",
            "2. Configure Sales Document Types and Item Categories",
            "3. Set up Pricing Procedures and Condition Tables",
            "4. Define Delivery Types and Shipping Points",
            "5. Configure Output Determination (order, delivery, billing)",
            "6. Set up Billing Types and Revenue Account Determination",
            "7. Define Partner Functions (Sold-To, Ship-To, Bill-To, Payer)",
            "8. Configure Credit Management parameters",
            "9. Set up Tax Determination (domestic, export, intrastat)",
            "10. Customer Master migration with Sales Area data",
        ],
        "industries": {
            "Manufacturing":    "MTO (Make-to-Order) with variant configuration",
            "Retail":           "High volume, POS integration, cash sales",
            "Distribution":     "Third-party and cross-docking scenarios",
            "Services":         "Service contracts, billing plans, milestone billing",
        },
        "integrations": [
            "FI — billing document creates FI document automatically",
            "MM — goods issue from delivery reduces inventory",
            "CO-PA — revenue and COGS flow to profitability segments",
            "CRM/C4C — opportunity to quote integration",
        ],
        "limitations": [
            "Subscription billing requires SAP Billing and Revenue Innovation Management (BRIM)",
            "Complex rebate schemes (tiered, retrospective) require careful condition setup",
        ],
        "golive_items": [
            "Customer master data migrated",
            "Open sales orders transferred to new system",
            "Pricing conditions validated (spot-check 50 orders)",
            "Credit limits set and credit check activated",
            "Billing confirmed end-to-end (order → delivery → invoice → FI posting)",
        ],
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
#  Microsoft Dynamics 365 Finance & Operations
# ═══════════════════════════════════════════════════════════════════════════════

_D365FO = {
    "Finance": {
        "overview": (
            "D365 Finance provides General Ledger, AR, AP, Fixed Assets, Cash & Bank, "
            "Budgeting, Cost Accounting, and Tax. Cloud-first; updates via Microsoft FastTrack. "
            "Financial reporting via Financial Reporter (Management Reporter successor)."
        ),
        "oob_features": [
            "General Ledger with multi-currency, multi-company, and consolidation OOB",
            "Accounts Receivable: invoicing, collection letters, interest notes, ageing",
            "Accounts Payable: invoice register, invoice journal, payment proposals",
            "Fixed Assets: acquisition, depreciation (SL, DB, DB/SL), disposal OOB",
            "Cash & Bank Management: bank reconciliation, advanced bank reconciliation (BAI2/MT940)",
            "Budgeting: budget register entries, budget control with workflow approval",
            "Tax framework: UK VAT, EU VAT, US Sales Tax, GST — OOB configurations",
            "Electronic Reporting (ER) framework for localised statutory reports",
            "Financial dimensions: up to 11 configurable dimensions per ledger account",
            "Intercompany accounting with automatic settlement and elimination",
            "Revenue Recognition (ASC 606 / IFRS 15) OOB module",
            "Subscription billing via D365 Project Operations or Billing module",
        ],
        "setup_steps": [
            "1. Set up Legal Entities and Fiscal Calendars",
            "2. Configure Chart of Accounts and Main Account categories",
            "3. Define Financial Dimension Structure and Account Structure",
            "4. Set up Ledger (Chart of Accounts + Fiscal Calendar + Currency)",
            "5. Configure Currency Exchange Rate Types and upload rates",
            "6. Set up Bank Accounts and Bank Transaction Types",
            "7. Configure AP Payment Methods and Vendor Payment Journal",
            "8. Set up Tax Codes, Tax Groups, and Item Tax Groups",
            "9. Configure Fixed Asset Groups and Depreciation Profiles",
            "10. Set up Posting Profiles for AR, AP, Fixed Assets",
            "11. Configure Budget Parameters and Budget Control",
            "12. Set up Financial Reporter report definitions",
            "13. Configure Electronic Reporting (ER) for VAT returns / MTD",
        ],
        "industries": {
            "Manufacturing":    "Integration with Production Control for cost variance analysis",
            "Retail":           "Retail HQ financial close with store P&L consolidation",
            "Public Sector":    "Fund accounting, encumbrance accounting OOB in D365 Finance",
            "Financial Services": "Multi-entity, multi-currency consolidation; hedge accounting",
            "Professional Services": "Project accounting via Project Operations integration",
        },
        "integrations": [
            "Supply Chain Management — goods receipt/invoice receipt auto-posts to AP",
            "Project Operations — project cost and revenue to GL",
            "Human Resources — payroll journal import",
            "Power BI — Financial Insights dashboards OOB",
            "Azure Data Factory — external GL imports",
        ],
        "limitations": [
            "Complex statutory consolidation with minority interests needs Group Reporting add-on",
            "IFRS 16 lease accounting requires Lease module (separately licensed)",
            "Real-time POS integration needs Retail/Commerce module",
        ],
        "golive_items": [
            "Chart of Accounts and dimension structure validated",
            "Opening balances imported and trial balance reconciled",
            "AP/AR open items loaded and aged correctly",
            "Bank account reconciliation run successfully",
            "Tax returns tested in sandbox environment",
            "Financial Reporter reports validated vs legacy",
            "Period-end close process documented and rehearsed",
        ],
    },

    "Supply Chain Management": {
        "overview": (
            "D365 SCM covers Procurement & Sourcing, Product Information Management, "
            "Inventory Management, Warehouse Management (WMS), Transportation Management, "
            "and Master Planning. Leverages Planning Optimisation (Azure-hosted MRP engine)."
        ),
        "oob_features": [
            "Purchase Requisition → Purchase Order → Product Receipt → Vendor Invoice (OOB P2P)",
            "Planning Optimisation: Azure-based MRP replaces legacy planning engine",
            "Inventory management with on-hand, in-transit, and quarantine stock",
            "WMS: location directives, work templates, wave processing, mobile device OOB",
            "Transportation Management: load building, rate shopping, carrier integration",
            "Quality Management: quality orders, non-conformances, test instruments OOB",
            "Vendor Collaboration Portal (supplier self-service) OOB",
            "Demand Forecasting using Machine Learning (Azure ML integration)",
            "Safety stock calculation and automatic reorder OOB",
            "Intercompany planning and purchase orders OOB",
        ],
        "setup_steps": [
            "1. Configure Sites, Warehouses, and Locations",
            "2. Set up Item Model Groups (FIFO, LIFO, weighted average, standard cost)",
            "3. Configure Product Masters, Product Variants, and Item Numbers",
            "4. Set up Procurement Categories and Purchasing Policies",
            "5. Configure Release Products to legal entities",
            "6. Set up WMS Location Profiles, Zone Groups, and Location Directives",
            "7. Configure Work Templates and Wave Templates for WMS",
            "8. Set up Planning Parameters and Coverage Groups (Planning Optimisation)",
            "9. Configure Vendor Groups and Posting Profiles",
            "10. Set up Quality Associations for QC triggers",
        ],
        "industries": {
            "Manufacturing":    "Production orders, BOM management, route/operation scheduling",
            "Retail":           "Replenishment, assortment management, DC/store fulfilment",
            "Distribution":     "Cross-docking, 3PL integration, carrier management",
            "Healthcare":       "Batch traceability, serial number tracking, cold chain",
        },
        "integrations": [
            "Finance — goods receipt and invoice posting to AP",
            "Manufacturing — production orders drive material reservations",
            "Sales — sales order lines create demand in MRP",
            "Transportation — load tenders to carriers via Electronic Data Interchange",
        ],
        "limitations": [
            "Advanced hazmat/dangerous goods handling needs third-party",
            "Complex 3PL scenarios (non-WMS warehouses) may need customisation",
        ],
        "golive_items": [
            "Item master and BOM data loaded",
            "On-hand inventory counted and loaded",
            "Purchase orders transferred to new system",
            "MRP run and planned orders reviewed",
            "WMS receiving and pick-pack-ship tested",
        ],
    },

    "Manufacturing": {
        "overview": (
            "D365 Manufacturing covers Production Control (discrete, process, lean), "
            "Shop Floor Control, Production Scheduling (Finite Capacity Scheduling), "
            "and Costing integration with Finance."
        ),
        "oob_features": [
            "Production Orders (discrete), Batch Orders (process), Kanban (lean) OOB",
            "Bills of Materials (BOM) with version control and change management",
            "Routes and Operations with work centre capacity OOB",
            "Shop Floor Execution: job card, route card, MES integration via API",
            "Finite Capacity Scheduling via Production Scheduling module",
            "Co-products and by-products for process manufacturing OOB",
            "Rework and scrap recording with variance analysis",
            "Quality integration: quality orders triggered at production receipt",
            "Production Insights Power BI dashboard OOB",
            "Subcontracting (service items on BOM) OOB",
        ],
        "setup_steps": [
            "1. Define Production Pools, Production Groups, and Work Centres",
            "2. Configure BOM Parameters and BOM Versions",
            "3. Set up Route Groups and Operations",
            "4. Configure Cost Categories for work centres",
            "5. Set up Production Journal Names (pick list, route card, report as finished)",
            "6. Configure Costing Sheets for overhead absorption",
            "7. Set up MRP/MPS parameters for production orders",
            "8. Configure Released Products with Production Type",
            "9. Set up Shop Floor terminals (if using MES integration)",
            "10. Configure Production Flexible Reservation parameters",
        ],
        "industries": {
            "Discrete Manufacturing":  "Engineer-to-Order with project-based BOM and costing",
            "Process Manufacturing":   "Batch orders, formula management, potency-based ingredients",
            "High-Tech Electronics":   "Serial/lot traceability, revision control, ECO process",
            "Food & Beverage":         "Recipe management, allergen tracking, shelf-life FEFO",
        },
        "integrations": [
            "SCM Planning — planned production orders from MRP",
            "Finance — production variance postings to GL",
            "Quality Management — quality orders at production receipt",
            "Sales — customer-specific production via sales order BOM",
        ],
        "limitations": [
            "Advanced MES integration requires ISV solution or custom API",
            "Complex capacity scheduling beyond basic finite scheduling needs add-on",
        ],
        "golive_items": [
            "BOM and route data loaded and validated",
            "Opening WIP (Work in Progress) transferred",
            "First production order released and completed end-to-end",
            "Cost calculation run and variance analysis reviewed",
            "Shop floor terminals tested",
        ],
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
#  Microsoft Dynamics 365 Business Central
# ═══════════════════════════════════════════════════════════════════════════════

_D365BC = {
    "Financial Management": {
        "overview": (
            "Business Central Finance provides G/L, AR, AP, Fixed Assets, Cash Management, "
            "and Cost Accounting. Cloud-native SaaS; automatic Microsoft updates. "
            "Ideal for SMBs up to £500M revenue."
        ),
        "oob_features": [
            "General Ledger with account categories and account schedules",
            "Sales invoicing and collection workflow OOB",
            "Purchase invoicing with 3-way match (PO/Receipt/Invoice) OOB",
            "Fixed Asset Depreciation Books (multiple OOB)",
            "Bank Reconciliation with automatic matching OOB",
            "VAT Return and Making Tax Digital (MTD) for UK OOB",
            "Multi-currency with exchange rate services OOB",
            "Intercompany postings (between BC companies) OOB",
            "Cost Accounting module (cost types, cost centres, cost objects) OOB",
            "Cash Flow Forecast with AI-assisted predictions OOB",
            "Dimensions (up to 8) for analysis segmentation",
            "Approval Workflows for purchase orders, invoices OOB via Power Automate",
        ],
        "setup_steps": [
            "1. Set up Company Information, Fiscal Year, and Accounting Periods",
            "2. Configure Chart of Accounts and Account Categories",
            "3. Set up Dimensions (Department, Project, Cost Centre, etc.)",
            "4. Configure Posting Groups (G/L, VAT, Customer, Vendor)",
            "5. Set up Bank Accounts and Payment Methods",
            "6. Configure VAT Posting Setup for all supply/purchase combinations",
            "7. Set up Customer and Vendor Posting Groups",
            "8. Configure Fixed Asset Setup, Asset Classes, and Depreciation Books",
            "9. Import opening balances via journals",
            "10. Configure approval workflows via Power Automate",
        ],
        "industries": {
            "Professional Services": "Project accounting with WIP recognition OOB",
            "Wholesale/Distribution": "Inventory valuation, standard/FIFO/average OOB",
            "Manufacturing":          "Basic production orders and BOM OOB (light manufacturing)",
            "Retail":                 "Shopify connector OOB; point-of-sale via ISV",
        },
        "integrations": [
            "Microsoft 365 (Outlook, Teams, Excel) — native integration OOB",
            "Power BI — Business Central content pack OOB",
            "Shopify — e-commerce connector OOB",
            "Azure AD — single sign-on OOB",
            "Dataverse — dual-write with D365 Sales OOB",
        ],
        "limitations": [
            "Not suitable for multi-entity consolidation > 10 entities (use D365 Finance)",
            "No advanced manufacturing (use D365 Manufacturing instead)",
            "Limited payroll — requires third-party ISV",
        ],
        "golive_items": [
            "Chart of accounts configured and validated",
            "Opening balances imported and trial balance agreed",
            "VAT setup tested (MTD submission to HMRC sandbox)",
            "Customer and vendor master data migrated",
            "Bank account connected to bank feed",
        ],
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
#  Oracle Cloud ERP
# ═══════════════════════════════════════════════════════════════════════════════

_ORACLE = {
    "Financial Management": {
        "overview": (
            "Oracle Fusion Cloud Financials provides GL, AR, AP, Fixed Assets, Cash Management, "
            "Tax, and Expenses. Unified data model across Oracle Cloud suite. "
            "Smart View for Excel-based reporting. EPM for planning and consolidation."
        ),
        "oob_features": [
            "Unified Chart of Accounts (CoA) with Segment Values and Value Sets",
            "Subledger Accounting (SLA) for event-based accounting rules OOB",
            "Automated Bank Reconciliation with AI-based matching OOB",
            "Payments: EFT, check, SEPA, UK BACS OOB via Oracle Payments",
            "Tax: OBT (Oracle Tax) with regime/rate/rule engine OOB",
            "Expenses: mobile app, OCR receipt scanning, policy enforcement OOB",
            "Intercompany Accounting with automatic intracompany eliminations",
            "Account Analysis and Drill-Down to source transaction",
            "OTBI (Oracle Transactional Business Intelligence) reporting OOB",
            "Smart View connector for ad-hoc Excel analysis",
            "Financial Consolidation via Oracle EPM Cloud (separate)",
        ],
        "setup_steps": [
            "1. Define Enterprise Structure: Business Units, Ledgers, Legal Entities",
            "2. Configure Chart of Accounts segments and value sets",
            "3. Set up Accounting Calendar and Currencies",
            "4. Configure Subledger Accounting (SLA) Journal Entry Rule Sets",
            "5. Set up Banks, Branch, and Bank Accounts in Oracle Payments",
            "6. Configure Tax Regimes, Tax Rates, and Tax Rules",
            "7. Set up Payables Options and Invoice Approval Workflow",
            "8. Configure Receivables Activities and Receipt Methods",
            "9. Set up Fixed Asset Books, Categories, and Prorate Conventions",
            "10. Configure OTBI report definitions for financial reporting",
        ],
        "industries": {
            "Financial Services": "Banking-specific CoA, hedge accounting via Oracle RMCS",
            "Healthcare":         "Patient billing, insurance claim integration",
            "Higher Education":   "Fund accounting, grant management via Oracle Grants",
            "Public Sector":      "Budgetary control, encumbrance accounting OOB",
        },
        "integrations": [
            "Oracle SCM Cloud — P2P and O2C subledger integration",
            "Oracle HCM Cloud — payroll costing to GL",
            "Oracle EPM Cloud — financial consolidation and planning",
            "Oracle Autonomous Database — analytics",
            "Oracle Integration Cloud (OIC) — third-party ERP/CRM integration",
        ],
        "limitations": [
            "Complex customisation requires Oracle ADFBC (Application Development Framework)",
            "Oracle BI Publisher needed for complex formatted reports",
        ],
        "golive_items": [
            "CoA segments validated in production",
            "Subledger accounting rule sets tested",
            "Opening balances loaded via FBDI (File-Based Data Import)",
            "Payment runs tested in production environment",
            "Tax returns validated against tax authority sandbox",
        ],
    },

    "Procurement": {
        "overview": (
            "Oracle Procurement Cloud covers Purchasing, Sourcing, Supplier Management, "
            "and Self-Service Procurement. Fully integrated with Financials for P2P automation."
        ),
        "oob_features": [
            "Requisition to PO: self-service, punchout, non-catalogue OOB",
            "Blanket Purchase Agreements and Contract POs OOB",
            "Supplier Portal: invoice submission, PO acknowledgement, ASN OOB",
            "Sourcing: RFQ, RFP, auctions, award with one-click PO creation",
            "Procurement Contracts with milestone and deliverable tracking",
            "Spend Analytics via Oracle Transactional Business Intelligence",
            "3-way and 2-way match configuration (PO/Receipt/Invoice)",
            "Approval workflows with delegation and mobile approval OOB",
            "Supplier Qualification and Performance Scoring OOB",
            "Catalogue Management (local and hosted)",
        ],
        "setup_steps": [
            "1. Set up Procurement Business Functions and Units",
            "2. Configure Procurement Agents and Requisition Templates",
            "3. Set up Approval Groups and Approval Rules",
            "4. Configure Document Styles (PO types, receipt routing)",
            "5. Set up Supplier Registration and Supplier Profiles",
            "6. Configure Sourcing Event Types and Scoring Models",
            "7. Set up Receiving Parameters and Receipt Routing",
            "8. Configure Invoicing Rules and Hold Reasons",
            "9. Set up Spend Categories and Commodity Codes",
            "10. Load Supplier master data via SFTP/FBDI",
        ],
        "industries": {
            "Manufacturing":     "Direct material procurement with BOM demand integration",
            "Healthcare":        "GPO pricing, formulary management, medical device sourcing",
            "Retail":            "Merchandise procurement with EDI vendor integration",
            "Public Sector":     "Competitive bidding requirements, award transparency",
        },
        "integrations": [
            "Financials — AP invoice import and payment",
            "SCM Cloud — receipt posting to inventory",
            "Oracle Risk Management — supplier risk scoring",
            "Third-party e-invoicing (Basware, Tungsten) via Oracle Integration Cloud",
        ],
        "limitations": [
            "Complex spot-buy scenarios outside catalogue need configuration",
        ],
        "golive_items": [
            "Supplier master migrated and portal invitations sent",
            "Approval hierarchies validated (all levels)",
            "First PO created, received, and invoiced end-to-end",
            "Spend category mappings confirmed",
        ],
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
#  Workday HCM & Financials
# ═══════════════════════════════════════════════════════════════════════════════

_WORKDAY = {
    "HCM": {
        "overview": (
            "Workday HCM is a cloud-native HR platform covering Core HR, Talent, Absence, "
            "Learning, Recruiting, and Compensation. Configuration-driven (no code). "
            "Single version of truth — all HR data in one object model."
        ),
        "oob_features": [
            "Worker Profile: employment, job, compensation, personal, contact data OOB",
            "Organisational Management: supervisory, matrix, cost centre orgs OOB",
            "Absence Management: accrual plans, leave types, eligibility rules OOB",
            "Talent Management: performance review, succession planning, goals OOB",
            "Recruiting: job requisitions, candidate pipeline, offer letters OOB",
            "Learning: course catalogue, program assignments, compliance training OOB",
            "Compensation: salary grades, merit planning, bonus plans OOB",
            "Benefits Administration: benefit plans, open enrolment OOB",
            "Time Tracking: time entry, manager approval, payroll integration OOB",
            "Workday Assistant (AI chatbot) for HR queries OOB",
            "Workday Prism Analytics for custom data blending",
        ],
        "setup_steps": [
            "1. Define Organisation Types, Hierarchies, and Staffing Models",
            "2. Configure Job Families, Job Profiles, and Job Classifications",
            "3. Set up Locations, Time Zones, and Currencies",
            "4. Configure Compensation Grades, Grade Profiles, and Pay Components",
            "5. Set up Absence Types, Accrual Plans, and Leave Eligibility Rules",
            "6. Configure Business Processes (Hire, Change Job, Terminate) with approval steps",
            "7. Set up Security Roles and Security Groups",
            "8. Configure Talent Assessment Templates and Review Types",
            "9. Set up Integration System Users for payroll connectors",
            "10. Load Worker Historical Data via EIB (Enterprise Interface Builder)",
        ],
        "industries": {
            "Financial Services": "FCA/SEC headcount reporting; certified role tracking",
            "Healthcare":         "Credential management, nurse staffing, compliance training",
            "Higher Education":   "Faculty management, academic calendar, tenure tracking",
            "Technology":         "Global mobility, equity/stock compensation, remote work",
        },
        "integrations": [
            "Payroll (ADP, Ceridian, SAP) — via pre-built Workday connectors",
            "HRIS Data Exchange — EIB and Core Connector OOB",
            "Microsoft Teams/Outlook — Workday for Teams add-in OOB",
            "Background Screening (Sterling, First Advantage) — OOB connectors",
            "Workday Financial Management — headcount → budget integration",
        ],
        "limitations": [
            "Complex union/collective agreement rules may need custom business process conditions",
            "Payroll processing is Workday Payroll (US/Canada/UK OOB; others via partner)",
        ],
        "golive_items": [
            "Worker population loaded and spot-checked (10% sample)",
            "Organisational hierarchy validated",
            "Payroll parallel run completed (3 cycles minimum)",
            "Manager/employee self-service tested in production",
            "Security roles validated against test users",
        ],
    },

    "Financial Management": {
        "overview": (
            "Workday Financials provides Accounting, AR, AP, Expenses, Procurement, "
            "and Projects. Configuration-driven like HCM. Tight HCM integration for "
            "headcount-driven budgeting and cost allocation."
        ),
        "oob_features": [
            "Accounting Centres: companies, regions, cost centres as 'worktags' OOB",
            "Multi-book accounting with consolidation elimination OOB",
            "Supplier Invoice Management with AI receipt matching OOB",
            "Customer Account Management with invoice and payment OOB",
            "Expense Reports: mobile app, OCR, policy enforcement, approval OOB",
            "Procurement: requisitions, POs, contracts OOB",
            "Projects: resource management, project billing, revenue recognition OOB",
            "Banking: bank reconciliation, cash pooling, payment runs OOB",
            "Tax: global tax calculation engine OOB",
            "Workday Adaptive Planning integration for financial planning",
        ],
        "setup_steps": [
            "1. Define Organisation Hierarchy and Worktag Structure",
            "2. Configure Revenue Categories and Spend Categories",
            "3. Set up Banks, Bank Accounts, and Payment Types",
            "4. Configure Supplier Groups and Supplier Contracts",
            "5. Set up Tax Codes and Tax Rules by jurisdiction",
            "6. Configure Business Process flows for invoices, expenses, POs",
            "7. Set up Customer Hierarchies and Invoice Layouts",
            "8. Configure Revenue Recognition Rules (606/IFRS 15)",
            "9. Set up Period Close Checklist",
            "10. Define Security for Financial Roles",
        ],
        "industries": {
            "Professional Services": "Project revenue recognition and resource costing OOB",
            "Technology/SaaS":       "Subscription revenue, deferred revenue, MRR/ARR reporting",
            "Financial Services":    "Multi-entity consolidation, segment reporting",
            "Nonprofit":             "Fund accounting, grant tracking, restricted/unrestricted",
        },
        "integrations": [
            "Workday HCM — headcount costs to financials automatically",
            "Workday Adaptive Planning — budgeting and forecasting",
            "Workday Prism Analytics — combined financial/HR analytics",
            "Banking (BAI2/SWIFT MT940) — bank statement import OOB",
        ],
        "limitations": [
            "Complex statutory consolidation needs Workday Consolidation module",
            "Manufacturing costing not available in Workday (use D365/SAP)",
        ],
        "golive_items": [
            "Worktag structure validated end-to-end",
            "Opening balances loaded and trial balance agreed",
            "First payroll journal imported from HCM",
            "AP payment run tested",
            "Financial close checklist rehearsed",
        ],
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
#  IFS Cloud
# ═══════════════════════════════════════════════════════════════════════════════

_IFS = {
    "Manufacturing": {
        "overview": (
            "IFS Cloud Manufacturing covers discrete, project-based, MRO, and defence "
            "manufacturing. Strong in complex, high-value, engineer-to-order (ETO) environments. "
            "Single-platform ERP with built-in MES-lite, field service, and project."
        ),
        "oob_features": [
            "Manufacturing Orders (MO) with routing, BOM, and resource planning OOB",
            "Engineer-to-Order (ETO) with dynamic BOM and project-linked production",
            "Advanced Planning and Scheduling (APS) with finite capacity OOB",
            "Manufacturing Execution (shop floor reporting, barcode, MES API) OOB",
            "Quality Management: inspection plans, non-conformances, 8D reports OOB",
            "Configuration Management: product variants, option sets OOB",
            "Repair & Overhaul (MRO): work scope, parts consumption, airworthiness",
            "Serial/Lot traceability — full cradle-to-grave OOB",
            "Co-Products and By-Products for process manufacturing",
            "IFS Industrial AI: predictive quality, production anomaly detection OOB",
        ],
        "setup_steps": [
            "1. Define Sites, Work Centres, and Production Lines",
            "2. Configure Part Master (Manufactured, Purchased, Phantom)",
            "3. Set up Manufacturing BOM versions",
            "4. Configure Operations and Routing",
            "5. Set up Cost Elements and Standard Cost calculation",
            "6. Configure Work Order Types and Maintenance Organisation",
            "7. Set up Quality Inspection Plans and Quality Classes",
            "8. Configure APS parameters (planning horizon, buckets, constraints)",
            "9. Set up Shop Floor terminals (IFS Touch) for operator reporting",
            "10. Configure Traceability Requirements by part",
        ],
        "industries": {
            "Aerospace & Defence":   "AS9100 quality, configuration management, MRO, ITAR compliance",
            "Oil & Gas":             "Maintenance, Turnaround planning, inspection management",
            "Energy & Utilities":    "Asset lifecycle, capital project management",
            "Industrial Equipment":  "ETO, variant configuration, complex project quoting",
        },
        "integrations": [
            "IFS Finance — production costing postings to GL",
            "IFS Projects — ETO orders linked to project WBS",
            "IFS Field Service Management — service orders from maintenance",
            "IoT/Sensor data — IFS IoT Connect for predictive maintenance",
        ],
        "limitations": [
            "High-volume repetitive manufacturing (automotive) is not IFS's sweet spot",
            "Complex financial consolidation requires IFS Group & Consolidation add-on",
        ],
        "golive_items": [
            "Part master and BOM loaded",
            "Opening WIP and stock balances transferred",
            "First manufacturing order released and completed",
            "Cost calculation validated",
            "APS planning run reviewed",
        ],
    },

    "Service Management": {
        "overview": (
            "IFS Service Management is recognised as a Leader in Gartner MQ for Field Service. "
            "Covers work orders, scheduling, parts, warranty, contracts, and customer portal. "
            "Built for complex service with AI-assisted scheduling."
        ),
        "oob_features": [
            "Work Order Management: creation, assignment, parts, labour, close OOB",
            "IFS Intelligent Scheduling (AI scheduling engine) OOB",
            "Service Contracts: SLA management, entitlement checking, escalation OOB",
            "Customer Portal: self-service ticket creation, status tracking OOB",
            "Mobile Workforce (IFS Mobile) for iOS/Android technician app OOB",
            "Warranty Management: claims processing, warranty tracking OOB",
            "Installed Base Management: asset register with full service history OOB",
            "Return Material Authorisation (RMA) and depot repair OOB",
            "Parts Management: service van stock, depot, field warehouse OOB",
            "IFS Augmented Reality (remote assistance) — optional add-on",
        ],
        "setup_steps": [
            "1. Set up Service Organisations and Technician Calendars",
            "2. Configure Work Order Types and Document Routing",
            "3. Set up Service Contract Types and SLA Templates",
            "4. Configure Scheduling Parameters (zones, skills, travel time)",
            "5. Set up Installed Base Classes and Customer Objects",
            "6. Configure Parts Pricing and Parts Lists",
            "7. Set up Customer Portal branding and self-service configuration",
            "8. Configure Mobile App forms and offline sync settings",
            "9. Set up Warranty Terms and Claim Processing Rules",
            "10. Configure Integration with IFS Finance for invoicing",
        ],
        "industries": {
            "Utilities":           "Asset inspection, maintenance compliance, GIS integration",
            "Telecommunications":  "Network maintenance, CPE installation, SLA-driven dispatch",
            "HVAC/Facilities":     "Preventive maintenance, reactive callouts, compliance certs",
            "Medical Equipment":   "Regulated service with calibration records, ISO 13485",
        },
        "integrations": [
            "IFS Finance — service invoice generation",
            "IFS SCM — parts replenishment from service usage",
            "IFS Manufacturing — MRO repair orders",
            "Telematics (Trimble, TomTom) — vehicle tracking to scheduling",
        ],
        "limitations": [
            "Complex billing (time-and-material + fixed price hybrid) needs careful contract setup",
        ],
        "golive_items": [
            "Installed base loaded from legacy system",
            "Active service contracts transferred",
            "First work order created, dispatched, and invoiced end-to-end",
            "Mobile app tested on iOS and Android",
            "SLA breach alerts configured and tested",
        ],
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
#  Sage Intacct / Sage X3
# ═══════════════════════════════════════════════════════════════════════════════

_SAGE = {
    "Financials": {
        "overview": (
            "Sage Intacct is a cloud-native multi-entity financial management platform. "
            "Recognised by AICPA. Strong in multi-entity consolidation, dimensional reporting, "
            "and professional services. Sage X3 is for manufacturing/distribution mid-market."
        ),
        "oob_features": [
            "Multi-Entity and Multi-Currency consolidation with elimination OOB",
            "Dimensions: Entity, Department, Location, Project, Class, Item, Employee",
            "AR: invoicing, collections, AR automation OOB",
            "AP: bills, vendor payments, approval workflows OOB",
            "Cash Management: bank feeds, reconciliation OOB",
            "Project Accounting: time & expense, billing, revenue recognition OOB",
            "Subscription Billing (Sage Intacct Subscription Management) OOB",
            "Statistical Accounts for non-financial KPIs",
            "Sage Intacct AI: AI-powered GL anomaly detection OOB",
            "Collaborate (workflow and document routing) OOB",
            "ASC 606 / IFRS 15 Revenue Recognition engine OOB",
        ],
        "setup_steps": [
            "1. Define Entities, Subsidiaries, and Inter-entity Relationships",
            "2. Configure Chart of Accounts and Account Groups",
            "3. Set up Dimensions and Dimension Combinations",
            "4. Configure AR Invoice Templates and Payment Terms",
            "5. Set up AP Bill Templates, Vendor Groups, and Approval Workflows",
            "6. Configure Consolidation Books and Elimination Rules",
            "7. Set up Revenue Recognition Templates (ASC 606)",
            "8. Configure Bank Feeds for bank reconciliation",
            "9. Set up User Roles and Module-level Permissions",
            "10. Configure Dynamic Allocations for cost apportionment",
        ],
        "industries": {
            "Professional Services":  "Project billing, WIP, resource costing",
            "SaaS/Technology":        "Subscription management, deferred revenue, MRR/ARR",
            "Nonprofit":              "Fund accounting, grant management, Form 990",
            "Healthcare":             "Multi-location financial reporting, clinical cost accounting",
        },
        "integrations": [
            "Salesforce CRM — opportunity to billing (Sage Intacct Connector OOB)",
            "ADP/Paychex Payroll — payroll journal import OOB",
            "Expensify/Concur — expense report import",
            "Avalara — sales tax automation OOB",
            "Stripe/Braintree — payment gateway integration",
        ],
        "limitations": [
            "Not suitable for complex manufacturing (use Sage X3 or D365)",
            "Inventory management is basic (ISV extension required for WMS)",
        ],
        "golive_items": [
            "Chart of accounts and dimensions validated",
            "Inter-entity elimination rules tested",
            "Opening balances loaded (all entities)",
            "Revenue recognition schedules set up and tested",
            "Consolidation report validated vs legacy",
        ],
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
#  Epicor Kinetic
# ═══════════════════════════════════════════════════════════════════════════════

_EPICOR = {
    "Manufacturing": {
        "overview": (
            "Epicor Kinetic (formerly Epicor ERP) is purpose-built for manufacturing: "
            "job shops, make-to-order, mixed-mode. Browser-based cloud or on-premise. "
            "Strong quoting → production → shipping → invoicing flow."
        ),
        "oob_features": [
            "Job Costing: time and material, fixed price, cost-plus OOB",
            "Make-to-Order (MTO) and Make-to-Stock (MTS) OOB",
            "Quoting (CRM module): configured item pricing, BOM pull-through OOB",
            "Engineer-to-Order with Product Configurator OOB",
            "Shop Floor Data Collection (SFDC) via barcoding OOB",
            "Advanced MES Integration via REST API",
            "Finite Scheduling (Epicor Advanced Planning and Scheduling) OOB",
            "Quality Control: inspection plans, NCR, CAPA OOB",
            "Multi-site and Multi-company OOB",
            "Project Management module for capital projects",
            "Epicor Commerce Connect (B2B e-commerce) OOB",
        ],
        "setup_steps": [
            "1. Configure Company, Sites, and Warehouses",
            "2. Set up Part Master (manufactured, purchased, phantom)",
            "3. Configure Bills of Materials and Revisions",
            "4. Set up Operations, Resources, and Resource Groups",
            "5. Configure Cost Methods (standard, average, FIFO, LIFO)",
            "6. Set up Customer/Vendor Master",
            "7. Configure Quote Types and Configurator (if ETO)",
            "8. Set up Financial Accounts and Posting Rules",
            "9. Configure Shop Floor Data Collection terminals",
            "10. Set up Tax Types and Tax Regions (Avalara integration available)",
        ],
        "industries": {
            "Job Shop":          "Quote → job → production → invoice in one system",
            "Electronics":       "Revision control, lot traceability, RoHS compliance",
            "Plastics/Rubber":   "Mould tracking, cycle time, cavitation management",
            "Metal Fabrication": "Nesting, cutting optimisation, job scheduling",
        },
        "integrations": [
            "Epicor CRM — opportunity to quote to order",
            "Tax engines (Avalara, VertexO) — OOB connector",
            "EDI (SPS Commerce, TrueCommerce) — OOB adapters",
            "Shopify/WooCommerce — via Epicor Commerce Connect",
        ],
        "limitations": [
            "Complex financial consolidation is limited (not enterprise-grade)",
            "Advanced WMS requires Epicor WMS ISV add-on",
        ],
        "golive_items": [
            "Part master, BOM, and routing loaded",
            "Opening inventory counted and loaded",
            "First job created from sales order through to invoicing",
            "Cost roll-up completed and validated",
            "Shop floor terminals tested",
        ],
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
#  Infor CloudSuite
# ═══════════════════════════════════════════════════════════════════════════════

_INFOR = {
    "Manufacturing": {
        "overview": (
            "Infor CloudSuite Industrial (formerly SyteLine) and Infor CloudSuite Manufacturing "
            "serve complex make-to-order and configure-to-order manufacturers. "
            "Built on AWS; industry-specific micro-verticals pre-configured."
        ),
        "oob_features": [
            "Advanced Planning and Scheduling (Infor CloudSuite APS/SCP) OOB",
            "Engineer-to-Order with CPQ (Configure Price Quote) OOB",
            "Lean Manufacturing: Kanban, visual boards OOB",
            "Shop Floor Control with labour and machine tracking OOB",
            "Quality Management: certificates of conformance, FMEA, control plans OOB",
            "Aftermarket Service and MRO: field service integration OOB",
            "Multi-site, Multi-currency, Multi-language OOB",
            "Infor Birst embedded analytics OOB",
            "Infor ION Integration Middleware: pre-built BODs for all modules",
            "Infor Coleman AI: demand sensing, yield optimisation OOB",
        ],
        "setup_steps": [
            "1. Configure Base Sites, Warehouses, and Workcells",
            "2. Set up Item Master and BOM Structure",
            "3. Configure Work Centres, Routing, and Standard Hours",
            "4. Set up Costing Methods and Cost Codes",
            "5. Configure MRP/MPS Parameters",
            "6. Set up Customer Orders and Sales Regions",
            "7. Configure Financial Accounts and Posting Setup",
            "8. Set up Infor ION connections for middleware",
            "9. Configure Analytics (Infor Birst) report templates",
            "10. Set up User Roles and GFC (Generic Field Configuration)",
        ],
        "industries": {
            "Aerospace":          "AS9100, ITAR, configuration management, traceability",
            "Automotive":         "JIT, KANBAN, PPAP, APQP integration",
            "Healthcare Devices":  "FDA 21 CFR Part 11, ISO 13485, GxP compliance",
            "Industrial Machinery": "ETO with long lead times, project management",
        },
        "integrations": [
            "Infor Finance — production variance to GL",
            "Infor ION — SOA-based integration to any system",
            "Infor d/EPM — financial planning and consolidation",
            "Salesforce via Infor ION",
        ],
        "limitations": [
            "Process manufacturing (pharma, chemicals) better served by Infor CloudSuite Process",
        ],
        "golive_items": [
            "Item master and BOM loaded",
            "Opening inventory transferred",
            "ION integration tested (inbound/outbound)",
            "First customer order through to shipment",
            "Costing validated",
        ],
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
#  NetSuite
# ═══════════════════════════════════════════════════════════════════════════════

_NETSUITE = {
    "Financial Management": {
        "overview": (
            "NetSuite is Oracle's cloud ERP for fast-growing mid-market. "
            "Single unified platform for financials, CRM, e-commerce. "
            "Strong multi-subsidiary, multi-currency, and revenue recognition capabilities."
        ),
        "oob_features": [
            "Multi-Subsidiary with One World consolidation OOB",
            "General Ledger with account segments and classes OOB",
            "Accounts Receivable: invoices, payment links, collections OOB",
            "Accounts Payable: bills, vendor credits, payment runs OOB",
            "Fixed Assets Management module OOB",
            "Cash Management: bank reconciliation, bank feeds OOB",
            "Revenue Recognition (ASC 606/IFRS 15) with RRM engine OOB",
            "Tax engine: SuiteTax for global multi-jurisdiction tax OOB",
            "Demand Planning and Inventory Control OOB",
            "SuiteAnalytics: saved searches, dashboards, reports OOB",
            "SuiteFlow (workflow automation) for approvals and automation OOB",
        ],
        "setup_steps": [
            "1. Configure Subsidiaries, Chart of Accounts, and Fiscal Calendar",
            "2. Set up Accounting Periods and Lock Dates",
            "3. Configure Locations, Departments, and Classes as segments",
            "4. Set up Customer and Vendor payment terms",
            "5. Configure Tax Codes and Nexus (US) or Tax Groups (global)",
            "6. Set up Inventory Item Types and Costing Methods",
            "7. Configure SuiteFlow approval workflows for POs, invoices",
            "8. Set up OneWorld inter-company transaction routing",
            "9. Configure Revenue Arrangement Templates (ASC 606)",
            "10. Set up SuiteAnalytics dashboards by role",
        ],
        "industries": {
            "SaaS/Technology":    "Subscription billing, deferred revenue, MRR/ARR dashboards",
            "Professional Services": "Project billing, timesheet, resource utilisation",
            "Wholesale/Distribution": "Demand planning, fulfilment, 3PL integration",
            "E-Commerce":         "Native NetSuite Commerce for direct-to-consumer",
        },
        "integrations": [
            "Salesforce CRM — OOB SuiteApp connector",
            "Shopify / BigCommerce — SuiteApp connectors",
            "ADP/Paylocity payroll — SuiteApp connectors",
            "Celigo / Boomi — iPaaS for custom integrations",
        ],
        "limitations": [
            "Complex manufacturing (not suitable for discrete or process manufacturing)",
            "Real-time advanced manufacturing scheduling not available",
        ],
        "golive_items": [
            "Chart of accounts configured for all subsidiaries",
            "Opening balances loaded and OneWorld consolidation tested",
            "First invoice created and payment applied",
            "Revenue recognition tested (606)",
            "SuiteAnalytics dashboards validated by finance team",
        ],
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
#  Master Registry — all ERPs combined
# ═══════════════════════════════════════════════════════════════════════════════

ERP_OOB: dict[str, dict] = {
    "SAP S/4HANA":                             _SAP,
    "Microsoft Dynamics 365 F&O":              _D365FO,
    "Microsoft Dynamics 365 Business Central": _D365BC,
    "Oracle Cloud ERP":                        _ORACLE,
    "Workday HCM & Financials":                _WORKDAY,
    "IFS Cloud":                               _IFS,
    "Sage Intacct / Sage X3":                  _SAGE,
    "Epicor Kinetic":                          _EPICOR,
    "Infor CloudSuite":                        _INFOR,
    "NetSuite":                                _NETSUITE,
}


# ── Helper Functions ──────────────────────────────────────────────────────────

def get_oob_context(erp_system: str, modules: list[str], industry: str = "") -> str:
    """
    Build OOB context string for injection into AI generation prompt.
    Finds best matching ERP + modules and formats as structured text.
    """
    # Find matching ERP
    erp_key = None
    for key in ERP_OOB:
        if key.lower() in erp_system.lower() or erp_system.lower() in key.lower():
            erp_key = key
            break

    if not erp_key:
        return ""

    erp_data = ERP_OOB[erp_key]
    sections = []

    # Find matching modules (fuzzy match)
    matched = []
    for module in modules:
        for mod_key, mod_data in erp_data.items():
            if (module.lower() in mod_key.lower() or mod_key.lower() in module.lower()):
                if mod_key not in matched:
                    matched.append(mod_key)
                    sections.append((mod_key, mod_data))
                break

    # If no modules matched, include first 2 available
    if not sections:
        for i, (mod_key, mod_data) in enumerate(erp_data.items()):
            if i >= 2:
                break
            sections.append((mod_key, mod_data))

    if not sections:
        return ""

    lines = [f"ERP: {erp_key}"]
    for mod_key, mod_data in sections:
        lines.append(f"\n── {mod_key} ──")
        lines.append(f"Overview: {mod_data['overview'][:300]}")
        lines.append("OOB Features:")
        for feat in mod_data["oob_features"][:6]:
            lines.append(f"  • {feat}")
        lines.append("Setup Steps (key):")
        for step in mod_data["setup_steps"][:5]:
            lines.append(f"  {step}")

        # Industry-specific if match
        if industry:
            for ind_key, ind_text in mod_data.get("industries", {}).items():
                if industry.lower() in ind_key.lower() or ind_key.lower() in industry.lower():
                    lines.append(f"Industry Guidance ({ind_key}): {ind_text}")
                    break

        lines.append("Go-Live Checklist:")
        for item in mod_data.get("golive_items", [])[:4]:
            lines.append(f"  ☑ {item}")

    return "\n".join(lines)


def get_all_erps() -> list[str]:
    return list(ERP_OOB.keys())


def get_modules_for_erp(erp_system: str) -> list[str]:
    for key, data in ERP_OOB.items():
        if key.lower() in erp_system.lower() or erp_system.lower() in key.lower():
            return list(data.keys())
    return []
