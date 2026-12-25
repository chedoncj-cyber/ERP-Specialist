"""
Module-Specific FRD & FDD Generators — ERP Specialist
Parametrized generators for 20 ERP modules × 2 document types (FRD + FDD)
covering all 16 ERP systems.
"""

from tools.ai_generator import (
    _call_claude, _extract_json, build_system_prompt, _get_oob_context,
)

# ── Module Terminology & Process Descriptions ─────────────────────────────────
# Maps generic module names → ERP-specific terminology per system.

MODULE_CONFIG = {
    "Finance & General Ledger": {
        "process_areas": [
            "Chart of Accounts design", "Period-end close (trial balance, journal entries)",
            "Intercompany accounting", "Consolidation and reporting", "Currency revaluation",
            "Accruals and prepayments", "Tax accounting (VAT/GST)", "Financial reporting (P&L, Balance Sheet, Cash Flow)",
        ],
        "erp_objects": {
            "SAP S/4HANA": "G/L accounts, company codes, controlling areas, profit centers, cost elements, posting periods",
            "Microsoft Dynamics 365 F&O": "Legal entities, chart of accounts, financial dimensions, posting profiles, ledger",
            "Microsoft Dynamics 365 Business Central": "G/L accounts, general journals, fiscal years, dimensions",
            "Oracle Fusion Cloud ERP": "Ledgers, chart of accounts segments, accounting calendar, subledger accounting",
            "Workday": "Ledger accounts, worktags, accounting periods, journal sources",
            "Oracle NetSuite": "Chart of accounts, accounting periods, subsidiaries, classes, departments",
        },
    },
    "Accounts Payable": {
        "process_areas": [
            "Vendor master management", "Purchase invoice processing and matching (2-way, 3-way)",
            "Payment runs (BACS, SEPA, ACH, wire)", "Vendor statement reconciliation",
            "Early payment discounts", "Duplicate invoice prevention",
            "Debit notes and credit notes", "Month-end AP closing",
        ],
        "erp_objects": {
            "SAP S/4HANA": "Vendor master (BP), FI-AP, payment program (F110), MIRO invoice verification",
            "Microsoft Dynamics 365 F&O": "Vendor accounts, invoice journal, payment journal, vendor payment proposals",
            "Oracle Fusion Cloud ERP": "Payables invoices, payment batches, supplier sites, approval workflows",
            "Workday": "Supplier invoices, payment runs, supplier profiles, payment elections",
            "Oracle NetSuite": "Vendor bills, payment batches, vendor credits, bill payment",
        },
    },
    "Accounts Receivable": {
        "process_areas": [
            "Customer master management", "Sales invoice generation",
            "Cash application and allocations", "Collections management",
            "Credit limit management", "Dunning and chasing",
            "Dispute management", "Month-end AR closing and aging",
        ],
        "erp_objects": {
            "SAP S/4HANA": "Customer master (BP), FI-AR, billing (SD), dunning program (F150), credit management",
            "Microsoft Dynamics 365 F&O": "Customer accounts, free-text invoices, customer payment journals, collection letters",
            "Oracle Fusion Cloud ERP": "Receivables transactions, payment lockboxes, customer profiles, dunning letters",
            "Workday": "Customer accounts, customer invoices, payment applications, aging reports",
            "Oracle NetSuite": "Customer records, invoices, cash receipts, payment terms, AR aging",
        },
    },
    "Fixed Assets": {
        "process_areas": [
            "Asset master creation and classification", "Asset capitalisation from PO/invoice",
            "Depreciation run (straight-line, reducing balance, MACRS)",
            "Asset transfers and disposals", "Asset revaluation",
            "Capital expenditure (CapEx) tracking", "Leased assets (IFRS 16 / ASC 842)",
            "Asset register reconciliation to GL",
        ],
        "erp_objects": {
            "SAP S/4HANA": "Asset classes, depreciation areas, chart of depreciation, AFAB depreciation run",
            "Microsoft Dynamics 365 F&O": "Fixed asset groups, depreciation profiles, value models, asset books",
            "Oracle Fusion Cloud ERP": "Asset books, depreciation methods, asset categories, mass additions",
            "Workday": "Asset book, depreciation schedules, asset profiles, impairment",
            "Oracle NetSuite": "Asset records, depreciation methods, asset groups, asset register report",
        },
    },
    "Cash & Treasury Management": {
        "process_areas": [
            "Bank account management", "Bank reconciliation (automated/manual)",
            "Cash position forecasting", "Liquidity planning",
            "Intercompany netting", "FX exposure management",
            "Cash pooling", "Bank connectivity (SWIFT, Open Banking)",
        ],
        "erp_objects": {
            "SAP S/4HANA": "Bank master data, FF7A/FF7B liquidity planning, SAP Cash Management (BCM), bank communication management",
            "Microsoft Dynamics 365 F&O": "Bank accounts, bank reconciliation worksheets, advanced bank reconciliation",
            "Oracle Fusion Cloud ERP": "Cash management bank statements, bank reconciliation, cash positions",
            "Workday": "Banking and settlement, bank accounts, cash flow forecasting, payment elections",
        },
    },
    "Procurement & Purchase Orders": {
        "process_areas": [
            "Vendor onboarding and qualification", "Purchase requisition creation",
            "Purchase order approval workflow", "Goods receipt (GR) and invoice matching",
            "Blanket/framework agreements", "Catalogue and spot buying",
            "Vendor performance tracking", "Procurement policy compliance",
        ],
        "erp_objects": {
            "SAP S/4HANA": "Purchase requisition (PR), purchase order (PO), info records, source lists, GR/IR clearing, ME21N/ME51N",
            "Microsoft Dynamics 365 F&O": "Purchase requisitions, purchase orders, vendor invoices, procurement categories",
            "Oracle Fusion Cloud ERP": "Purchase orders, requisitions, purchase agreements, receiving transactions",
            "Workday": "Requisitions, purchase orders, supplier contracts, receiving",
            "Oracle NetSuite": "Purchase orders, vendor bills, item receipts, purchase contracts",
        },
    },
    "Sales Order Management": {
        "process_areas": [
            "Quotation and order management (OTC cycle)", "Customer credit checks",
            "Pricing and discount management", "Available-to-promise (ATP)",
            "Order picking and despatch", "Invoicing and billing",
            "Returns and credit notes", "Sales KPI reporting",
        ],
        "erp_objects": {
            "SAP S/4HANA": "Sales orders (VA01), quotations (VA21), pricing conditions, delivery (VL01N), billing (VF01), SD-FI integration",
            "Microsoft Dynamics 365 F&O": "Sales orders, trade agreements, delivery notes, invoice proposals, customer hierarchy",
            "Oracle Fusion Cloud ERP": "Order Management Cloud, order lines, pricing rules, fulfilment, billing",
            "Workday": "Customer contracts, order management, revenue schedules",
            "Oracle NetSuite": "Sales orders, item fulfilment, invoice generation, pick pack ship",
        },
    },
    "Inventory Management": {
        "process_areas": [
            "Stock master data and costing methods (FIFO, AVCO, standard)",
            "Goods receipt and goods issue", "Stock transfers and movements",
            "Inventory counting and cycle counting", "Minimum/maximum replenishment",
            "Obsolescence and write-off management", "Valuation and stock reconciliation",
            "Batch and serial number tracking",
        ],
        "erp_objects": {
            "SAP S/4HANA": "Material master, plant and storage location, movement types (MIGO), material valuation (MR21)",
            "Microsoft Dynamics 365 F&O": "Item setup, inventory journals, storage dimensions, tracking dimensions, costing methods",
            "Oracle Fusion Cloud ERP": "Items, subinventories, locators, inventory transactions, ABC analysis",
            "Workday": "Inventory items, inventory transactions, cycle counts, item valuations",
            "Oracle NetSuite": "Items, inventory locations, inventory adjustments, costing",
        },
    },
    "Warehouse Management": {
        "process_areas": [
            "Warehouse and bin structure configuration", "Inbound (putaway strategies)",
            "Outbound (pick, pack, ship)", "Warehouse labour management",
            "Cross-docking", "Cycle counting by zone",
            "Returns processing", "ASN and barcode scanning",
        ],
        "erp_objects": {
            "SAP S/4HANA": "EWM warehouse structure (storage types, sections, bins), LT0A transfer orders, putaway/pick strategies",
            "Microsoft Dynamics 365 F&O": "Warehouse management mobile device, work templates, location directives, wave processing",
            "Oracle Fusion Cloud ERP": "WMS locations, pick slips, shipping transactions, lot control",
            "Oracle NetSuite": "Bin locations, fulfilment, pick pack ship, warehouse management add-on",
        },
    },
    "Manufacturing": {
        "process_areas": [
            "Bill of Materials (BOM) and routing setup", "Production orders / work orders",
            "MRP / MPS planning", "Shop floor execution and labour booking",
            "Quality inspection at goods receipt and production",
            "Backflushing and auto-confirmation", "Costing and WIP accounting",
            "Subcontracting / tolling",
        ],
        "erp_objects": {
            "SAP S/4HANA": "BOM (CS01), routing (CA01), planned orders, production orders (CO01), MRP (MD01N), PP-CO integration",
            "Microsoft Dynamics 365 F&O": "Bills of materials, routes, production orders, MRP master planning, production journals",
            "Oracle Fusion Cloud ERP": "Work orders, resources, bills of materials, supply chain orchestration",
            "Oracle NetSuite": "Assemblies, work orders, manufacturing BOMs, routing",
        },
    },
    "HR & HCM": {
        "process_areas": [
            "Employee master and position management", "Recruitment (ATS integration)",
            "Onboarding and offboarding workflows", "Performance management",
            "Learning and development", "Compensation and benefits administration",
            "Absence and leave management", "Organisational structure and job framework",
        ],
        "erp_objects": {
            "SAP S/4HANA": "SAP HCM infotypes, personnel areas, org management (OM), ESS/MSS, SAP SuccessFactors integration",
            "Microsoft Dynamics 365 F&O": "Workers, positions, leave and absence, benefits, HR parameters",
            "Oracle Fusion Cloud ERP": "HCM: person records, positions, assignments, goal management, absence plans",
            "Workday": "Workers, positions, job profiles, supervisory orgs, compensation grades, learning courses",
        },
    },
    "Payroll": {
        "process_areas": [
            "Payroll schema and calculation rules", "Tax codes and statutory deductions (PAYE, NIC, state)",
            "Payroll periods and cutoffs", "Integration with HR and time",
            "Payslip generation", "BACS/ACH payment file generation",
            "RTI / year-end (P60, W-2, T4)", "Payroll journal to GL posting",
        ],
        "erp_objects": {
            "SAP S/4HANA": "SAP Payroll schema, wage types, payroll areas, HR-FI posting, DME file (F110)",
            "Microsoft Dynamics 365 F&O": "Payroll pay periods, earning codes, benefit accruals, payroll journal, tax configurations",
            "Oracle Fusion Cloud ERP": "Payroll flows, element definitions, calculation cards, run results, GL costing",
            "Workday": "Payroll processing, pay groups, earning/deduction codes, retro pay, payroll accounting",
        },
    },
    "Project Management": {
        "process_areas": [
            "Project structure (WBS) and budgeting", "Resource planning and booking",
            "Time and expense capture against projects", "Project cost tracking and EVM",
            "Project billing (T&M, fixed price, milestone)", "Revenue recognition (IFRS 15 / ASC 606)",
            "Project status reporting", "Project close-out and capitalisation",
        ],
        "erp_objects": {
            "SAP S/4HANA": "WBS elements, network activities, PS budgeting, project settlement (CJ2B), PS-CO-FI integration",
            "Microsoft Dynamics 365 F&O": "Project contracts, project stages, hour journals, expense categories, invoice proposals",
            "Oracle Fusion Cloud ERP": "Project numbers, tasks, budgets, expenditure items, invoice events, revenue recognition",
            "Workday": "Projects, project tasks, project budget, time tracking, expense reports, project billing",
            "Oracle NetSuite": "Projects, project tasks, project budgeting, project billing rules, PSA module",
        },
    },
    "Supply Chain Planning": {
        "process_areas": [
            "Demand planning and forecasting", "Sales & Operations Planning (S&OP)",
            "Master Production Schedule (MPS)", "Material Requirements Planning (MRP)",
            "Replenishment and min/max policies", "Supply network planning",
            "Procurement planning", "Exception management and planners' workbench",
        ],
        "erp_objects": {
            "SAP S/4HANA": "SAP IBP (demand, supply, response), MRP (MD01N), planned orders, SAP APO legacy",
            "Microsoft Dynamics 365 F&O": "Master planning, demand forecasting, planned orders, item coverage groups",
            "Oracle Fusion Cloud ERP": "Oracle ASCP / Planning Cloud, supply plans, demand plans, exception management",
            "Oracle NetSuite": "Demand planning module, min/max replenishment, supply allocation",
        },
    },
    "Reporting & Analytics": {
        "process_areas": [
            "Standard ERP reports (operational, financial, compliance)",
            "Custom report development", "Management dashboards",
            "Self-service analytics and data discovery",
            "Data warehouse and BI integration",
            "Scheduled report distribution", "Regulatory and statutory reports",
            "KPI framework and performance management",
        ],
        "erp_objects": {
            "SAP S/4HANA": "SAP Analytics Cloud (SAC), SAP BW/4HANA, Embedded Analytics (Fiori tiles), CDS views",
            "Microsoft Dynamics 365 F&O": "Financial Reporter, Power BI Embedded, Management Reporter, SSRS",
            "Oracle Fusion Cloud ERP": "OTBI (Oracle Transactional BI), Oracle Analytics Cloud, Smart View",
            "Workday": "Workday Prism Analytics, calculated fields, matrix reports, composite reports",
            "Oracle NetSuite": "SuiteAnalytics (saved searches, reports, workbooks), SuiteAnalytics Connect",
        },
    },
    "Security & Access Control": {
        "process_areas": [
            "Role-based access control (RBAC) design", "Segregation of duties (SoD) matrix",
            "User provisioning and deprovisioning", "Privileged access management",
            "Audit trail configuration", "Password and MFA policy",
            "Sensitive function protection (financial approvals, payment runs)",
            "SoD conflict remediation",
        ],
        "erp_objects": {
            "SAP S/4HANA": "Authorization objects, SAP roles (PFCG), SOD checks (SAP GRC), Fiori authorizations",
            "Microsoft Dynamics 365 F&O": "Security roles, duties, privileges, D365 role-based security, AAD integration",
            "Oracle Fusion Cloud ERP": "Job roles, data roles, security profiles, LDAP sync, Oracle IDCS",
            "Workday": "Security groups, domain security policies, business process security, user-based security",
            "Oracle NetSuite": "Roles, permissions, record level access, employee centre, login audit",
        },
    },
    "CRM & Sales": {
        "process_areas": [
            "Lead and opportunity management", "Account and contact management",
            "Sales pipeline and forecast", "Quote-to-cash integration",
            "Customer segmentation", "Marketing campaign tracking",
            "Customer service case management", "CRM analytics and dashboards",
        ],
        "erp_objects": {
            "SAP S/4HANA": "SAP CRM (C4C) or D365 integration, opportunity management, quotations (VA21)",
            "Microsoft Dynamics 365 F&O": "D365 Sales, opportunity, lead, quote, order integration with F&O",
            "Microsoft Dynamics 365 CRM (Customer Engagement)": "Leads, opportunities, accounts, contacts, cases, marketing lists, goals",
            "Oracle Fusion Cloud ERP": "Oracle Sales Cloud, accounts, contacts, opportunities, territories",
            "Workday": "CRM integration via connectors, customer account management",
            "Oracle NetSuite": "CRM module: leads, prospects, customers, opportunities, cases",
        },
    },
    "Service Management": {
        "process_areas": [
            "Service order and work order management", "Field engineer scheduling",
            "Service contract and SLA management", "Spare parts management",
            "Customer portal and self-service", "Service costing and billing",
            "Knowledge base management", "Service KPIs (CSAT, FCR, MTTR)",
        ],
        "erp_objects": {
            "SAP S/4HANA": "CS (Customer Service) module, service notifications, service orders, service contracts",
            "Microsoft Dynamics 365 F&O": "D365 Field Service, service agreements, service orders, work orders",
            "Oracle Fusion Cloud ERP": "Oracle Service Cloud, service requests, field service, parts orders",
            "Oracle NetSuite": "Support cases, issues, support contracts, service items",
        },
    },
    "Quality Management": {
        "process_areas": [
            "Inspection planning at goods receipt, in-process, final",
            "Non-conformance and defect management", "Corrective and preventive actions (CAPA)",
            "Quality certificates and COA", "Supplier quality monitoring",
            "Calibration management", "Batch recall procedures",
            "Quality reporting (first pass yield, defect rate, supplier scorecard)",
        ],
        "erp_objects": {
            "SAP S/4HANA": "QM inspection lots, inspection plans, control charts, defect recording, MIC (master inspection characteristics)",
            "Microsoft Dynamics 365 F&O": "Quality orders, non-conformances, quarantine orders, test groups",
            "Oracle Fusion Cloud ERP": "Quality management, inspection results, non-conformances, corrective actions",
            "Oracle NetSuite": "Quality management add-on, inspection records, NCR management",
        },
    },
    "Integration & Middleware": {
        "process_areas": [
            "API gateway design and management", "Message queue and event-driven architecture",
            "ETL / data integration processes", "ERP to CRM integration",
            "ERP to e-commerce / 3PL integration", "EDI (Electronic Data Interchange)",
            "Third-party app connectors", "Integration monitoring and error management",
        ],
        "erp_objects": {
            "SAP S/4HANA": "SAP Integration Suite (CPI), iFlows, OData APIs, BAPI/RFC, IDocs, SAP API Hub",
            "Microsoft Dynamics 365 F&O": "Power Platform connectors, Azure Logic Apps, Dataverse, D365 OData V4 APIs, Azure Service Bus",
            "Oracle Fusion Cloud ERP": "Oracle Integration Cloud (OIC), REST/SOAP adapters, file-based integration, Oracle Service Bus",
            "Workday": "Workday Studio, EIB (Enterprise Interface Builder), Workday API, ISSG connectors",
            "Oracle NetSuite": "SuiteIntegrator, RESTlets, SuiteScript, SuiteTalk (SOAP/REST), saved searches",
        },
    },
}

# ── Core Generator Functions ──────────────────────────────────────────────────

def generate_module_frd(module_name: str, business_process: str, erp_system: str,
                        modules: list, company_name: str, company_size: str, industry: str) -> dict:
    """Generate a module-specific Functional Requirements Document."""
    module_cfg = MODULE_CONFIG.get(module_name, {})
    process_areas = module_cfg.get("process_areas", [])
    erp_objects_map = module_cfg.get("erp_objects", {})
    erp_specific = erp_objects_map.get(erp_system, f"{erp_system} standard {module_name} objects")
    oob = _get_oob_context(erp_system, [module_name] + modules, industry)

    prompt = f"""Generate a comprehensive Functional Requirements Document (FRD) for the {module_name} module
of {company_name}'s {erp_system} ERP implementation.

COMPANY: {company_name} | INDUSTRY: {industry} | SIZE: {company_size}
ERP SYSTEM: {erp_system} | MODULE: {module_name}
FULL SCOPE MODULES: {', '.join(modules)}
BUSINESS CONTEXT: {business_process}

{erp_system} OBJECTS FOR {module_name}: {erp_specific}
KEY PROCESS AREAS TO COVER: {', '.join(process_areas)}
OOB KNOWLEDGE: {oob[:1200] if oob else ''}

This FRD must be specific to the {module_name} module. Requirements must reference exact {erp_system}
functionality, transaction codes, configuration objects, and OOB capabilities.
Classify each requirement: Standard Config | Extension/RICEFW | Gap.

Return structured JSON:
{{
  "document_title": "{module_name} Functional Requirements Document",
  "erp_system": "{erp_system}",
  "module": "{module_name}",
  "version": "1.0",
  "sections": {{
    "scope_and_objectives": {{
      "module_scope": "string — what is in scope for {module_name}",
      "objectives": ["list of 5-7 module-specific objectives"],
      "out_of_scope": ["list of exclusions"]
    }},
    "process_requirements": [{{
      "process_id": "",
      "process_area": "",
      "process_name": "",
      "process_description": "string",
      "functional_requirements": [{{
        "req_id": "",
        "requirement": "string — specific, testable, measurable",
        "erp_object": "",
        "classification": "Standard Config|Extension/RICEFW|Gap",
        "priority": "Must Have|Should Have|Nice to Have",
        "acceptance_criteria": "string"
      }}]
    }}],
    "data_requirements": [{{
      "data_object": "",
      "erp_entity": "",
      "mandatory_fields": [],
      "optional_fields": [],
      "validation_rules": [],
      "volume_estimate": ""
    }}],
    "integration_requirements": [{{
      "integration_point": "",
      "connected_module_or_system": "",
      "data_flow": "",
      "trigger": "",
      "frequency": ""
    }}],
    "reporting_requirements": [{{
      "report_name": "",
      "purpose": "",
      "audience": "",
      "frequency": "",
      "data_source": "",
      "erp_standard_report": ""
    }}],
    "access_control_requirements": [{{
      "role": "",
      "transactions_access": [],
      "data_restrictions": "",
      "sod_conflicts_to_avoid": []
    }}],
    "open_issues": [{{"issue": "", "owner": "", "target_date": ""}}]
  }}
}}

Include at least 6 process areas with 3-5 requirements each. Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_module_fdd(module_name: str, business_process: str, erp_system: str,
                        modules: list, company_name: str, company_size: str, industry: str) -> dict:
    """Generate a module-specific Functional Design Document."""
    module_cfg = MODULE_CONFIG.get(module_name, {})
    process_areas = module_cfg.get("process_areas", [])
    erp_objects_map = module_cfg.get("erp_objects", {})
    erp_specific = erp_objects_map.get(erp_system, f"{erp_system} standard {module_name} objects")
    oob = _get_oob_context(erp_system, [module_name] + modules, industry)

    prompt = f"""Generate a comprehensive Functional Design Document (FDD) for the {module_name} module
of {company_name}'s {erp_system} ERP implementation.

COMPANY: {company_name} | INDUSTRY: {industry} | SIZE: {company_size}
ERP SYSTEM: {erp_system} | MODULE: {module_name}
FULL SCOPE MODULES: {', '.join(modules)}
BUSINESS CONTEXT: {business_process}

{erp_system} OBJECTS FOR {module_name}: {erp_specific}
KEY PROCESS AREAS: {', '.join(process_areas)}
OOB KNOWLEDGE: {oob[:1200] if oob else ''}

The FDD translates FRD requirements into technical/functional design specifications.
Document the EXACT configuration steps, {erp_system} setup screens, field-by-field values,
workflow design, and any customisation specifications for each process area.

Return structured JSON:
{{
  "document_title": "{module_name} Functional Design Document",
  "erp_system": "{erp_system}",
  "module": "{module_name}",
  "version": "1.0",
  "sections": {{
    "design_overview": {{
      "approach": "string — OOB-first design approach",
      "key_design_decisions": ["list of 4-6 decisions"],
      "configuration_vs_custom_summary": {{"config_pct": 0, "custom_pct": 0, "gap_pct": 0}}
    }},
    "configuration_design": [{{
      "config_area": "",
      "erp_menu_path": "",
      "erp_transaction_code": "",
      "design_description": "string",
      "configuration_steps": [{{
        "step": 0,
        "action": "string",
        "field_name": "",
        "value": "",
        "notes": ""
      }}],
      "dependent_configs": []
    }}],
    "master_data_design": [{{
      "object": "",
      "erp_object_name": "",
      "field_design": [{{
        "field": "",
        "erp_field_name": "",
        "mandatory": true,
        "default_value": "",
        "validation": "",
        "naming_convention": ""
      }}],
      "template_provided": true
    }}],
    "workflow_design": [{{
      "workflow_name": "",
      "trigger": "",
      "erp_workflow_config": "",
      "approval_steps": [{{
        "step": 0,
        "approver_role": "",
        "condition": "",
        "escalation_hours": 0
      }}],
      "notification_config": ""
    }}],
    "ricef_design": [{{
      "ricef_id": "",
      "type": "Report|Interface|Conversion|Enhancement|Form|Workflow",
      "name": "",
      "functional_design": "string — paragraph describing logic",
      "technical_approach": "",
      "inputs": [],
      "outputs": [],
      "erp_objects_used": [],
      "test_criteria": []
    }}],
    "integration_design": [{{
      "interface_name": "",
      "connected_system": "",
      "design": "string",
      "erp_api_or_method": "",
      "data_mapping_summary": ""
    }}],
    "open_design_issues": [{{"issue": "", "owner": "", "impact": "", "target_date": ""}}]
  }}
}}

Include detailed config steps with specific {erp_system} field names and values. Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


# ── Module ID → Module Name mapping (for document_builder.py dispatch) ───────

MODULE_DOC_MAP = {
    # Finance
    "frd_finance_gl":   {"module": "Finance & General Ledger", "doc_type": "frd"},
    "fdd_finance_gl":   {"module": "Finance & General Ledger", "doc_type": "fdd"},
    # AP
    "frd_ap":           {"module": "Accounts Payable", "doc_type": "frd"},
    "fdd_ap":           {"module": "Accounts Payable", "doc_type": "fdd"},
    # AR
    "frd_ar":           {"module": "Accounts Receivable", "doc_type": "frd"},
    "fdd_ar":           {"module": "Accounts Receivable", "doc_type": "fdd"},
    # Fixed Assets
    "frd_fixed_assets": {"module": "Fixed Assets", "doc_type": "frd"},
    "fdd_fixed_assets": {"module": "Fixed Assets", "doc_type": "fdd"},
    # Cash
    "frd_cash_treasury":{"module": "Cash & Treasury Management", "doc_type": "frd"},
    "fdd_cash_treasury":{"module": "Cash & Treasury Management", "doc_type": "fdd"},
    # Procurement
    "frd_procurement":  {"module": "Procurement & Purchase Orders", "doc_type": "frd"},
    "fdd_procurement":  {"module": "Procurement & Purchase Orders", "doc_type": "fdd"},
    # Sales
    "frd_sales":        {"module": "Sales Order Management", "doc_type": "frd"},
    "fdd_sales":        {"module": "Sales Order Management", "doc_type": "fdd"},
    # Inventory
    "frd_inventory":    {"module": "Inventory Management", "doc_type": "frd"},
    "fdd_inventory":    {"module": "Inventory Management", "doc_type": "fdd"},
    # Warehouse
    "frd_warehouse":    {"module": "Warehouse Management", "doc_type": "frd"},
    "fdd_warehouse":    {"module": "Warehouse Management", "doc_type": "fdd"},
    # Manufacturing
    "frd_manufacturing":{"module": "Manufacturing", "doc_type": "frd"},
    "fdd_manufacturing":{"module": "Manufacturing", "doc_type": "fdd"},
    # HR/HCM
    "frd_hr_hcm":       {"module": "HR & HCM", "doc_type": "frd"},
    "fdd_hr_hcm":       {"module": "HR & HCM", "doc_type": "fdd"},
    # Payroll
    "frd_payroll":      {"module": "Payroll", "doc_type": "frd"},
    "fdd_payroll":      {"module": "Payroll", "doc_type": "fdd"},
    # Project
    "frd_project":      {"module": "Project Management", "doc_type": "frd"},
    "fdd_project":      {"module": "Project Management", "doc_type": "fdd"},
    # Supply Chain
    "frd_supply_chain": {"module": "Supply Chain Planning", "doc_type": "frd"},
    "fdd_supply_chain": {"module": "Supply Chain Planning", "doc_type": "fdd"},
    # Reporting
    "frd_reporting":    {"module": "Reporting & Analytics", "doc_type": "frd"},
    "fdd_reporting":    {"module": "Reporting & Analytics", "doc_type": "fdd"},
    # Security
    "frd_security":     {"module": "Security & Access Control", "doc_type": "frd"},
    "fdd_security":     {"module": "Security & Access Control", "doc_type": "fdd"},
    # CRM
    "frd_crm":          {"module": "CRM & Sales", "doc_type": "frd"},
    "fdd_crm":          {"module": "CRM & Sales", "doc_type": "fdd"},
    # Service
    "frd_service":      {"module": "Service Management", "doc_type": "frd"},
    "fdd_service":      {"module": "Service Management", "doc_type": "fdd"},
    # Quality
    "frd_quality":      {"module": "Quality Management", "doc_type": "frd"},
    "fdd_quality":      {"module": "Quality Management", "doc_type": "fdd"},
    # Integration
    "frd_integration":  {"module": "Integration & Middleware", "doc_type": "frd"},
    "fdd_integration":  {"module": "Integration & Middleware", "doc_type": "fdd"},
    # ── Pillar 17: New ERP Development ───────────────────────────────────────
    "frd_ai_copilot":        {"module": "AI & Copilot Features", "doc_type": "frd"},
    "fdd_ai_copilot":        {"module": "AI & Copilot Features", "doc_type": "fdd"},
    "frd_low_code":          {"module": "Low-Code / No-Code Extensions", "doc_type": "frd"},
    "fdd_low_code":          {"module": "Low-Code / No-Code Extensions", "doc_type": "fdd"},
    "frd_composable_erp":    {"module": "Composable ERP & API-First Architecture", "doc_type": "frd"},
    "fdd_composable_erp":    {"module": "Composable ERP & API-First Architecture", "doc_type": "fdd"},
    "frd_iot_sensors":       {"module": "IoT & Sensor Integration", "doc_type": "frd"},
    "fdd_iot_sensors":       {"module": "IoT & Sensor Integration", "doc_type": "fdd"},
    "frd_esg_sustainability": {"module": "ESG & Sustainability", "doc_type": "frd"},
    "fdd_esg_sustainability": {"module": "ESG & Sustainability", "doc_type": "fdd"},
    "frd_subscription_rev":  {"module": "Subscription & Revenue Recognition", "doc_type": "frd"},
    "fdd_subscription_rev":  {"module": "Subscription & Revenue Recognition", "doc_type": "fdd"},
    "frd_mobile_field":      {"module": "Mobile & Field Operations", "doc_type": "frd"},
    "fdd_mobile_field":      {"module": "Mobile & Field Operations", "doc_type": "fdd"},
    "frd_data_mesh":         {"module": "Data Mesh & Modern Analytics", "doc_type": "frd"},
    "fdd_data_mesh":         {"module": "Data Mesh & Modern Analytics", "doc_type": "fdd"},
    "frd_blockchain_trace":  {"module": "Blockchain & Supply Chain Traceability", "doc_type": "frd"},
    "fdd_blockchain_trace":  {"module": "Blockchain & Supply Chain Traceability", "doc_type": "fdd"},
    "frd_robotic_process":   {"module": "RPA & Hyperautomation", "doc_type": "frd"},
    "fdd_robotic_process":   {"module": "RPA & Hyperautomation", "doc_type": "fdd"},
}
