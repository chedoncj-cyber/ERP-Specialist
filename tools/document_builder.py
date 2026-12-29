"""
Document Builder — Orchestrates the full document generation pipeline.
Reads the workflow, calls AI generator, then calls Word/Excel generators.
Follows WAT framework: Agent reads workflow → calls tools → produces output.
"""

import os
import json
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from tools.ai_generator import (
    generate_frd, generate_fdd, generate_solution_blueprint, generate_training_manual,
    generate_config_guide, generate_technical_spec,
    generate_project_charter, generate_gap_analysis,
    generate_uat_scripts, generate_change_management_plan,
    generate_golive_checklist,
    generate_migration_plan, generate_copilot_guide, generate_hypercare_plan,
    generate_consultation_report,
    generate_d365_crm_guide, generate_d365_ccaas_guide,
    generate_copilot_agents_playbook, generate_d365_ai_adoption,
    generate_d365_finance_blueprint,
    generate_vendor_erp_blueprint,
    # ── New: ERP Intelligence documents ──────────────────────────────────────
    generate_module_setup_config,
    generate_monetisation_playbook,
    generate_information_security_policy,
    # ── Pillar 18: Compliance & Security ─────────────────────────────────────
    generate_compliance_assessment,
    generate_gdpr_dpia,
    generate_soc2_readiness,
    generate_iso27001_mapping,
    generate_pci_dss_review,
    generate_security_risk_register,
)
from tools.transformation_generators import (
    # Discovery
    generate_business_case, generate_vendor_evaluation, generate_as_is_assessment,
    generate_to_be_process_design, generate_stakeholder_register,
    # Governance
    generate_project_management_plan, generate_raid_log_plan, generate_risk_register_plan,
    generate_steering_committee_pack, generate_status_report_template,
    # Design
    generate_solution_architecture, generate_integration_design, generate_data_architecture,
    generate_reporting_analytics_design, generate_security_architecture_design,
    generate_workflow_approval_design, generate_third_party_integration_spec,
    # Build/Test
    generate_ricef_specification, generate_unit_test_plan, generate_master_test_strategy,
    generate_sit_plan, generate_sit_test_scripts, generate_uat_test_plan,
    generate_performance_test_plan, generate_test_completion_report,
    generate_test_automation_scripts,
    # Data Migration
    generate_data_migration_strategy, generate_data_cleansing_mapping,
    generate_data_migration_runbook, generate_data_migration_test_results,
    generate_data_governance_policy,
    # Change & Training
    generate_org_change_impact, generate_communication_plan,
    generate_training_needs_analysis, generate_quick_reference_cards,
    generate_super_user_guide, generate_training_schedule,
    # Go-Live
    generate_cutover_plan, generate_post_golive_support_model,
    generate_operations_runbook, generate_post_implementation_review,
    generate_benefits_realisation,
    # Commercial
    generate_statement_of_work, generate_project_proposal,
    # Security
    generate_business_continuity_plan, generate_disaster_recovery_plan,
)
from tools.module_generators import generate_module_frd, generate_module_fdd, MODULE_DOC_MAP
from tools.template_generator import generate_template
from tools.word_generator import (
    create_frd_document, create_fdd_document, create_training_manual,
    create_project_charter, create_generic_document,
)
from tools.excel_generator import (
    create_project_plan, create_data_migration_template,
    create_gap_analysis_workbook, create_uat_workbook,
    create_config_workbook,
    create_raid_log_workbook, create_risk_register_workbook,
    create_access_control_matrix, create_sit_scripts_workbook,
    create_defect_log_workbook,
)

# Windows local → Downloads/ERP_Documents; Azure/Linux → .tmp or env var
_OUTPUT_DEFAULT = (
    str(Path.home() / "Downloads" / "ERP_Documents")
    if os.name == "nt" and not os.environ.get("OUTPUT_DIR")
    else ".tmp"
)
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", _OUTPUT_DEFAULT))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
JOBS_DIR = OUTPUT_DIR / ".jobs"
JOBS_DIR.mkdir(parents=True, exist_ok=True)

# ─── ERP System Registry ──────────────────────────────────────────────────────

ERP_SYSTEMS = {
    "SAP S/4HANA": {
        "modules": [
            "Financial Accounting (FI)", "Controlling (CO)", "Materials Management (MM)",
            "Sales and Distribution (SD)", "Production Planning (PP)", "Quality Management (QM)",
            "Plant Maintenance (PM)", "Human Capital Management (HCM)", "Project System (PS)",
            "Extended Warehouse Management (EWM)", "Transportation Management (TM)",
            "Governance, Risk and Compliance (GRC)", "SAP Analytics Cloud (SAC)",
            "Supply Chain Management (SCM)", "Real Estate Management",
        ],
        "methodology": "SAP Activate",
        "icon": "🔵",
        "logo": "/api/erp-logo/sap.svg",
        "logo_color1": "#1A3C5A",
        "logo_color2": "#003366",
        "logo_abbr": "SAP",
        "category": "Enterprise",
    },
    "Microsoft Dynamics 365 F&O": {
        "modules": [
            "Finance (General Ledger, AP, AR, Fixed Assets)",
            "Budgeting & Cost Management",
            "Cash & Bank Management",
            "Procurement and Sourcing",
            "Supply Chain Management",
            "Inventory Management",
            "Warehouse Management",
            "Transportation Management",
            "Manufacturing (Production Control, MRP)",
            "Quality Management",
            "Asset Management",
            "Project Operations",
            "Human Resources & Payroll",
            "Retail and Commerce",
            "Field Service",
            "Sales",
            "Marketing",
            "Subscription Billing & Revenue Recognition",
            "Direct Debit & Automated Collections",
            "Microsoft Power Automate Integration",
            "Power Platform / Power Apps",
            "Customer Engagement (CE) / Dataverse",
        ],
        "methodology": "Microsoft FastTrack",
        "icon": "🟦",
        "logo": "/api/erp-logo/d365-fo.svg",
        "logo_color1": "#F25022",
        "logo_color2": "#00A4EF",
        "logo_abbr": "F&O",
        "category": "Enterprise",
    },
    "Microsoft Dynamics 365 Business Central": {
        "modules": [
            "Financial Management (GL, AP, AR)",
            "Purchasing & Procurement",
            "Sales & Order Management",
            "Inventory Management",
            "Warehouse Management (WMS)",
            "Manufacturing (BOM, Routing, MRP)",
            "Project Management (Jobs & Resources)",
            "Service Management",
            "Fixed Assets",
            "Cash Management & Bank Reconciliation",
            "Cost Accounting",
            "Human Resources",
            "E-Commerce (Shopify Integration)",
            "Power BI Analytics",
            "Microsoft Power Automate Integration",
            "Power Apps (Custom Extensions)",
        ],
        "methodology": "Microsoft FastTrack for Business Central",
        "icon": "🟦",
        "logo": "/api/erp-logo/d365-bc.svg",
        "logo_color1": "#F25022",
        "logo_color2": "#00A4EF",
        "logo_abbr": "BC",
        "category": "Mid-Market",
    },
    "Oracle Fusion Cloud ERP": {
        "modules": [
            "General Ledger", "Accounts Payable", "Accounts Receivable",
            "Cash Management", "Fixed Assets", "Expenses", "Tax",
            "Procurement Cloud", "Project Management Cloud",
            "Supply Chain Management Cloud", "Manufacturing Cloud",
            "Human Capital Management (HCM) Cloud",
            "Enterprise Performance Management (EPM)",
            "Risk Management Cloud", "Order Management",
        ],
        "methodology": "Oracle Cloud Lift / OUM",
        "icon": "🔴",
        "logo": "/api/erp-logo/oracle-fusion.svg",
        "logo_color1": "#C74634",
        "logo_color2": "#8B2500",
        "logo_abbr": "OFC",
        "category": "Enterprise",
    },
    "Workday": {
        "modules": [
            "Financial Management", "Accounts Payable", "Accounts Receivable",
            "Procurement", "Expenses", "Fixed Assets", "Projects",
            "Human Capital Management (HCM)", "Payroll", "Talent Management",
            "Recruiting", "Learning", "Compensation", "Benefits",
            "Time Tracking", "Workday Adaptive Planning",
        ],
        "methodology": "Workday Deployment Methodology (WDM)",
        "icon": "🟡",
        "logo": "/api/erp-logo/workday.svg",
        "logo_color1": "#0875E1",
        "logo_color2": "#0556A8",
        "logo_abbr": "WD",
        "category": "Enterprise",
    },
    "Oracle NetSuite": {
        "modules": [
            "Financial Management", "Accounts Payable", "Accounts Receivable",
            "Order Management", "Inventory Management", "Purchasing",
            "Manufacturing", "Warehouse Management", "CRM",
            "Professional Services Automation (PSA)", "SuiteCommerce (E-Commerce)",
            "Human Resources", "Revenue Recognition", "Fixed Assets",
        ],
        "methodology": "SuiteSuccess",
        "icon": "🔴",
        "logo": "/api/erp-logo/netsuite.svg",
        "logo_color1": "#E05A2B",
        "logo_color2": "#C74634",
        "logo_abbr": "NS",
        "category": "Mid-Market",
    },
    "Infor CloudSuite": {
        "modules": [
            "Financial Management", "Accounts Payable", "Accounts Receivable",
            "Supply Chain Management", "Procurement", "Inventory Management",
            "Warehouse Management (WMS)", "Transportation Management (TMS)",
            "Manufacturing (Discrete and Process)", "Human Capital Management",
            "Customer Relationship Management", "Project Management",
            "Infor BIRST Analytics", "Infor ION Integration",
        ],
        "methodology": "Infor Implementation Methodology (IIM)",
        "icon": "🟠",
        "logo": "/api/erp-logo/infor.svg",
        "logo_color1": "#5C3D2E",
        "logo_color2": "#3D2416",
        "logo_abbr": "INF",
        "category": "Enterprise",
    },
    "Epicor ERP": {
        "modules": [
            "Financial Management", "Accounts Payable", "Accounts Receivable",
            "Cash Management", "Fixed Assets", "Job Management",
            "Manufacturing (BOM / Routing)", "Production Planning (MRP)",
            "Quality Assurance", "Inventory Management", "Purchasing",
            "Order Management / Sales", "Warehouse Management",
            "Field Service Management", "CRM", "Project Management",
        ],
        "methodology": "Epicor Signature",
        "icon": "🟤",
        "logo": "/api/erp-logo/epicor.svg",
        "logo_color1": "#1B3A5C",
        "logo_color2": "#0D2238",
        "logo_abbr": "EPI",
        "category": "Mid-Market",
    },
    "Sage Intacct / Sage X3": {
        "modules": [
            "Financial Management (Intacct)", "Accounts Payable (Intacct)",
            "Accounts Receivable (Intacct)", "Contract and Revenue Management",
            "Project Accounting", "Nonprofit / Grant Management",
            "Time and Expense Management", "Sage X3 — Finance",
            "Sage X3 — Manufacturing", "Sage X3 — Supply Chain",
            "Sage X3 — Sales and CRM", "Sage X3 — Purchasing",
            "Sage X3 — Inventory and WMS", "Sage X3 — HR",
        ],
        "methodology": "Partner-Led / Sage X3 Methodology",
        "icon": "🟢",
        "logo": "/api/erp-logo/sage.svg",
        "logo_color1": "#00B050",
        "logo_color2": "#007A35",
        "logo_abbr": "SAGE",
        "category": "Mid-Market",
    },
    "IFS Cloud": {
        "modules": [
            "Financial Management", "Accounts Payable", "Accounts Receivable",
            "Fixed Assets", "Treasury", "Cost Accounting",
            "Supply Chain Management", "Procurement", "Inventory",
            "Order Management", "Demand Planning",
            "Manufacturing (Discrete and Process)", "Project Management (ETO/MTO)",
            "Enterprise Asset Management (EAM)", "Field Service Management (FSM)",
            "Human Capital Management", "Quality Management",
        ],
        "methodology": "IFS Accelerated Value Program (AVP)",
        "icon": "🔷",
        "logo": "/api/erp-logo/ifs.svg",
        "logo_color1": "#0071CE",
        "logo_color2": "#005BA1",
        "logo_abbr": "IFS",
        "category": "Enterprise",
    },
    "Microsoft Dynamics 365 CRM (Customer Engagement)": {
        "modules": [
            "Dynamics 365 Sales",
            "Dynamics 365 Customer Service",
            "Dynamics 365 Customer Insights (CDP)",
            "Dynamics 365 Field Service",
            "Dynamics 365 Marketing / Customer Journeys",
            "Dynamics 365 Project Operations",
            "Microsoft Copilot for Sales",
            "Microsoft Copilot for Customer Service",
            "AI-Powered Lead Scoring & Forecasting",
            "Omnichannel Customer Engagement",
            "Power Platform / Power Apps / Power Automate",
            "Microsoft Dataverse (Unified Data Layer)",
            "Azure AI Services Integration",
            "Microsoft 365 Integration (Teams, Outlook, Excel)",
        ],
        "methodology": "Microsoft FastTrack for Dynamics 365",
        "icon": "🟦",
        "logo": "/api/erp-logo/d365-crm.svg",
        "logo_color1": "#F25022",
        "logo_color2": "#00A4EF",
        "logo_abbr": "CRM",
        "category": "CRM",
    },
    "Microsoft Dynamics 365 Contact Centre (CCaaS)": {
        "modules": [
            "Dynamics 365 Contact Center",
            "Omnichannel for Customer Service",
            "Intelligent IVR & Voice (Azure Communication Services)",
            "AI-Powered Agent Assist (Copilot)",
            "Autonomous AI Agents (Customer Self-Service)",
            "Real-Time Sentiment Analysis",
            "Unified Routing (Skills-Based & AI-Driven)",
            "Knowledge Management & Smart Search",
            "Supervisor Analytics & Dashboards",
            "Quality Management & Compliance Recording",
            "Customer Voice (Survey & Feedback)",
            "Power Virtual Agents (Chatbots & Voicebots)",
            "Integration with Dynamics 365 Customer Service",
            "Microsoft Teams Integration (Voice Channel)",
        ],
        "methodology": "Microsoft FastTrack for Dynamics 365",
        "icon": "📞",
        "logo": "/api/erp-logo/d365-cc.svg",
        "logo_color1": "#F25022",
        "logo_color2": "#00A4EF",
        "logo_abbr": "CC",
        "category": "CCaaS",
    },
    # ── Recommended additions ─────────────────────────────────────────────────
    "Unit4 ERP": {
        "modules": [
            "Financial Management", "Accounts Payable", "Accounts Receivable",
            "Project Management", "Procurement", "Inventory",
            "Human Capital Management", "Payroll", "Planning & Budgeting",
            "Expense Management", "Grant Management", "Revenue Recognition",
        ],
        "methodology": "Unit4 Implementation Methodology",
        "icon": "🟣",
        "logo": "/api/erp-logo/unit4.svg",
        "logo_color1": "#6B21A8",
        "logo_color2": "#4C1680",
        "logo_abbr": "U4",
        "category": "Mid-Market",
    },
    "Acumatica": {
        "modules": [
            "Financial Management", "Accounts Payable", "Accounts Receivable",
            "Cash Management", "Fixed Assets", "Payroll",
            "Distribution (Inventory & Order Management)", "Manufacturing",
            "CRM", "Project Accounting", "Construction Management",
            "Field Service", "Commerce (E-Commerce)", "Reporting & Analytics",
        ],
        "methodology": "Acumatica Implementation Methodology",
        "icon": "🔵",
        "logo": "/api/erp-logo/acumatica.svg",
        "logo_color1": "#0E76BD",
        "logo_color2": "#095A91",
        "logo_abbr": "ACU",
        "category": "Mid-Market",
    },
    "SYSPRO": {
        "modules": [
            "Financial Management", "Accounts Payable", "Accounts Receivable",
            "Bill of Materials", "Work in Progress (WIP)", "MRP / Demand Forecasting",
            "Inventory Management", "Purchase Orders", "Sales Orders",
            "Quality Control", "Factory Scheduling", "Lot Traceability",
            "Returns Management", "SYSPRO Espresso (Mobile)", "SYSPRO Analytics",
        ],
        "methodology": "SYSPRO Partner-Led Methodology",
        "icon": "🟠",
        "logo": "/api/erp-logo/syspro.svg",
        "logo_color1": "#E8600A",
        "logo_color2": "#B84800",
        "logo_abbr": "SYS",
        "category": "Mid-Market",
    },
    "Odoo": {
        "modules": [
            "Accounting & Finance", "Invoicing", "Inventory", "Manufacturing",
            "Purchase", "Sales", "CRM", "Project", "Helpdesk",
            "Website & E-Commerce", "HR & Recruitment", "Payroll",
            "Point of Sale (POS)", "Marketing Automation", "Subscriptions",
        ],
        "methodology": "Odoo Partner-Led / Odoo Success Packs",
        "icon": "🟣",
        "logo": "/api/erp-logo/odoo.svg",
        "logo_color1": "#714B9A",
        "logo_color2": "#52337A",
        "logo_abbr": "OD",
        "category": "SME",
    },
    "Oracle JD Edwards EnterpriseOne": {
        "modules": [
            "Financial Management (General Accounting)", "Accounts Payable", "Accounts Receivable",
            "Fixed Assets", "Cost Accounting", "Job Cost (ETO/MTO Projects)",
            "Manufacturing (Discrete & Repetitive)", "Bills of Material & Routing",
            "Inventory Management", "Procurement & Subcontracts",
            "Sales Order Management", "Transportation Management",
            "Plant Maintenance (EAM)", "Human Capital Management",
            "Payroll", "Real Estate Management",
        ],
        "methodology": "Oracle JDE Implementation Methodology / Accelerate",
        "icon": "🔴",
        "logo": "/api/erp-logo/jde.svg",
        "logo_color1": "#8B0000",
        "logo_color2": "#C74634",
        "logo_abbr": "JDE",
        "category": "Enterprise",
    },
    "Oracle PeopleSoft": {
        "modules": [
            "General Ledger", "Accounts Payable", "Accounts Receivable",
            "Asset Management", "Cash Management", "Treasury",
            "Human Capital Management (HCM)", "Payroll for North America",
            "Talent Acquisition (Recruiting)", "Learning Management",
            "Campus Solutions (Higher Education)", "Grants Management",
            "Procurement & eProcurement", "Project Costing",
            "Strategic Sourcing", "PeopleSoft Analytics",
        ],
        "methodology": "Oracle PeopleSoft Implementation Methodology / OUM",
        "icon": "🔴",
        "logo": "/api/erp-logo/peoplesoft.svg",
        "logo_color1": "#C74634",
        "logo_color2": "#8B2500",
        "logo_abbr": "PS",
        "category": "Enterprise",
    },
    "SAP Business One": {
        "modules": [
            "Financial Accounting & Banking", "Sales & Customer Management",
            "Purchasing & AP", "Inventory Management",
            "Production Planning & MRP", "Service Management",
            "Human Resources (Basic)", "Project Management",
            "CRM Opportunity Management", "Reporting & Analytics (Crystal Reports / HANA)",
            "SAP B1 Add-ons (ISV Ecosystem)", "eCommerce Integration",
        ],
        "methodology": "SAP Business One ASAP / Partner-Led Methodology",
        "icon": "🔵",
        "logo": "/api/erp-logo/sap-b1.svg",
        "logo_color1": "#1A3C5A",
        "logo_color2": "#003366",
        "logo_abbr": "B1",
        "category": "SME",
    },
    "Microsoft Dynamics GP (Great Plains)": {
        "modules": [
            "General Ledger", "Accounts Payable", "Accounts Receivable",
            "Fixed Assets", "Cash Management", "Payroll",
            "Purchase Order Processing", "Sales Order Processing",
            "Inventory Management", "Bill of Materials",
            "Manufacturing (Standard & Job Costing)", "Project Accounting",
            "Service Call Management", "Human Resources",
            "Report Writer / SQL Reporting Services", "Dynamics GP Web Client",
        ],
        "methodology": "Microsoft Dynamics GP Sure Step / Partner-Led",
        "icon": "🟦",
        "logo": "/api/erp-logo/dynamics-gp.svg",
        "logo_color1": "#F25022",
        "logo_color2": "#00A4EF",
        "logo_abbr": "GP",
        "category": "Mid-Market",
    },
    "Zoho ERP (Zoho Books / Zoho One)": {
        "modules": [
            "Zoho Books (Accounting & Finance)", "Accounts Payable", "Accounts Receivable",
            "Zoho Inventory (Inventory & Order Management)", "Zoho CRM (Sales & Customer Management)",
            "Zoho Projects (Project Management)", "Zoho Payroll",
            "Zoho Recruit (HR & Recruitment)", "Zoho People (HCM)",
            "Zoho Analytics (Business Intelligence)", "Zoho Flow (Integration / Automation)",
            "Zoho Commerce (eCommerce)", "Zoho Desk (Customer Support)",
        ],
        "methodology": "Zoho Partner-Led / Zoho Success Plan",
        "icon": "🔴",
        "logo": "/api/erp-logo/zoho.svg",
        "logo_color1": "#E8441A",
        "logo_color2": "#C0320A",
        "logo_abbr": "ZHO",
        "category": "SME",
    },
}

DOCUMENT_TYPES = {
    # ── Pillar 1: Consultation & Assessment ───────────────────────────────────
    "consultation_report": {
        "name": "ERP Consultation Report",
        "description": "Business assessment, ERP shortlist scoring, recommended solution, investment overview",
        "format": "word",
        "icon": "🎯",
        "pillar": "1_consultation",
        "pillar_label": "Pillar 1: Consultation & Assessment",
    },
    # ── Pillar 2: Implementation Delivery ─────────────────────────────────────
    "frd": {
        "name": "Functional Requirements Document (FRD)",
        "description": "Captures WHAT the business needs the system to do",
        "format": "word",
        "icon": "📋",
        "pillar": "2_implementation",
        "pillar_label": "Pillar 2: Implementation Delivery",
    },
    "fdd": {
        "name": "Functional Design Document (FDD)",
        "description": "Describes HOW the system will be configured to meet requirements",
        "format": "word",
        "icon": "📐",
        "pillar": "2_implementation",
        "pillar_label": "Pillar 2: Implementation Delivery",
    },
    "solution_blueprint": {
        "name": "Solution Blueprint (Solution Design)",
        "description": "The single authoritative solution design — synthesises FRD + FDD + architecture with business processes embedded and a phased delivery roadmap",
        "format": "word",
        "icon": "🧭",
        "pillar": "2_implementation",
        "pillar_label": "Pillar 2: Implementation Delivery",
    },
    "technical_spec": {
        "name": "Technical Specification Document",
        "description": "Technical architecture, development specs, and integration design",
        "format": "word",
        "icon": "⚙️",
        "pillar": "2_implementation",
        "pillar_label": "Pillar 2: Implementation Delivery",
    },
    "config_guide": {
        "name": "System Configuration Guide",
        "description": "Detailed step-by-step configuration instructions",
        "format": "word",
        "icon": "🔩",
        "pillar": "2_implementation",
        "pillar_label": "Pillar 2: Implementation Delivery",
    },
    "project_charter": {
        "name": "Project Charter",
        "description": "Authorizes the project; defines scope, team, timeline, and budget",
        "format": "word",
        "icon": "📜",
        "pillar": "2_implementation",
        "pillar_label": "Pillar 2: Implementation Delivery",
    },
    "gap_analysis": {
        "name": "Gap Analysis Report",
        "description": "Identifies gaps between requirements and standard ERP functionality",
        "format": "word",
        "icon": "🔍",
        "pillar": "2_implementation",
        "pillar_label": "Pillar 2: Implementation Delivery",
    },
    "change_management": {
        "name": "Change Management Plan",
        "description": "Strategy for managing organizational change during implementation",
        "format": "word",
        "icon": "🔄",
        "pillar": "2_implementation",
        "pillar_label": "Pillar 2: Implementation Delivery",
    },
    "golive_checklist": {
        "name": "Go-Live Readiness Checklist",
        "description": "Pre-cutover, cutover, go-live, and post go-live checklists",
        "format": "word",
        "icon": "✅",
        "pillar": "2_implementation",
        "pillar_label": "Pillar 2: Implementation Delivery",
    },
    # ── Pillar 3: Migration & AI Adoption ─────────────────────────────────────
    "migration_plan": {
        "name": "ERP Migration Plan",
        "description": "Legacy-to-cloud migration playbook: data scope, cutover, rollback, validation",
        "format": "word",
        "icon": "🚀",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "copilot_guide": {
        "name": "AI Copilot Integration Guide",
        "description": "Maps native ERP AI features to business processes with prompt library and ROI",
        "format": "word",
        "icon": "🤖",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "d365_crm_guide": {
        "name": "D365 CRM Implementation Blueprint",
        "description": "End-to-end D365 Sales, Customer Service & Customer Insights configuration and rollout guide",
        "format": "word",
        "icon": "🎯",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "d365_ccaas_guide": {
        "name": "D365 Contact Centre (CCaaS) Solution Guide",
        "description": "Omnichannel routing, AI Agent Assist, autonomous agents, IVR and quality management for D365 Contact Center",
        "format": "word",
        "icon": "📞",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "copilot_agents_playbook": {
        "name": "Microsoft Copilot & AI Agents Playbook",
        "description": "Strategy → readiness → design → implementation → adoption → optimisation for Microsoft 365 Copilot services",
        "format": "word",
        "icon": "🚀",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "d365_ai_adoption": {
        "name": "D365 Agentic AI Adoption Plan",
        "description": "AI-first transformation roadmap: autonomous agents, Copilot Studio, agent-driven workflows and governance",
        "format": "word",
        "icon": "🧠",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "d365_finance_blueprint": {
        "name": "D365 Finance Solution Blueprint",
        "description": "End-to-end D365 F&O Finance architecture: GL, AP, AR, FA, R2R, P2P, O2C, integrations, governance & QA",
        "format": "word",
        "icon": "💼",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    # ── SAP S/4HANA Special Focus Documents ──────────────────────────────────
    "sap_s4hana_finance_blueprint": {
        "name": "SAP S/4HANA Finance Blueprint",
        "description": "End-to-end SAP S/4HANA Finance architecture: Universal Journal (ACDOCA), New GL, AP, AR, AA, CO-PA, parallel ledgers, IFRS/GAAP, integrations",
        "format": "word",
        "icon": "💼",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "sap_rise_migration_guide": {
        "name": "SAP RISE with S/4HANA Migration Guide",
        "description": "Greenfield/brownfield/bluefield comparison, SUM tool, clean core strategy, BTP extensibility, migration factory approach and cutover timeline",
        "format": "word",
        "icon": "🚀",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "sap_ai_companion_guide": {
        "name": "SAP AI Companion & Joule Integration Guide",
        "description": "SAP Joule AI copilot activation, BTP AI services, embedded AI in S/4HANA Finance/SCM, SAP Analytics Cloud AI features, governance & data quality",
        "format": "word",
        "icon": "🤖",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "sap_grc_security_blueprint": {
        "name": "SAP GRC & Security Blueprint",
        "description": "SAP GRC Access Control role design, Fiori authorisation, SoD conflict matrix, emergency access management, SAP Security Audit Log configuration",
        "format": "word",
        "icon": "🔐",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "sap_scm_supply_chain_blueprint": {
        "name": "SAP Supply Chain & Operations Blueprint",
        "description": "SAP S/4HANA MM, SD, PP, EWM, TM, Planning Optimisation: configuration architecture, integration with Finance, go-live readiness, APS strategy",
        "format": "word",
        "icon": "🔗",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "sap_ecc_s4hana_assessment": {
        "name": "SAP ECC to S/4HANA Readiness Assessment",
        "description": "SAP ECC simplification catalogue review, mandatory conversion items, pre-checks, custom code impact analysis, estimated effort and timeline",
        "format": "word",
        "icon": "📋",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    # ── Oracle Special Focus Documents ───────────────────────────────────────
    "oracle_fusion_finance_blueprint": {
        "name": "Oracle Fusion Cloud Finance Blueprint",
        "description": "Oracle Fusion Financials architecture: CoA segments, SLA, AP/AR/FA, OTBI/FAW reporting, FBDI migration, intercompany, multi-GAAP, go-live checklist",
        "format": "word",
        "icon": "💼",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "oracle_fusion_ai_guide": {
        "name": "Oracle Fusion AI & Digital Assistant Guide",
        "description": "Oracle AI Apps, Oracle Digital Assistant (ODA) for Fusion, AI-powered transaction processing, Oracle Analytics Cloud AI features, GenAI integration",
        "format": "word",
        "icon": "🤖",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "oracle_ebs_migration_guide": {
        "name": "Oracle EBS to Fusion Cloud Migration Guide",
        "description": "EBS R12 to Oracle Fusion Cloud: lift-and-shift vs reimplementation, ODI/FBDI extractors, coexistence period, AIM methodology, timeline and risk",
        "format": "word",
        "icon": "🚀",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "oracle_scm_blueprint": {
        "name": "Oracle Fusion SCM & Procurement Blueprint",
        "description": "Oracle Fusion Supply Chain architecture: Inventory, Procurement, Order Management, Planning, Manufacturing, WMS, supplier portal configuration",
        "format": "word",
        "icon": "🔗",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    # ── Workday Special Focus Documents ──────────────────────────────────────
    "workday_financials_blueprint": {
        "name": "Workday Financials Architecture Blueprint",
        "description": "Workday Financial Management: tenant foundation, worktags, COA, AP, AR, revenue recognition (ASC 606), Adaptive Planning, reporting, go-live checklist",
        "format": "word",
        "icon": "💼",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "workday_hcm_blueprint": {
        "name": "Workday HCM & Payroll Blueprint",
        "description": "Workday HCM design: supervisory orgs, staffing models, compensation, US/UK payroll, recruiting, talent, learning, security roles, iLoad migration strategy",
        "format": "word",
        "icon": "👤",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "workday_ai_skills_guide": {
        "name": "Workday AI & Skills Cloud Guide",
        "description": "Workday AI features: Skills Cloud, AI-powered talent matching, Workday Extend serverless apps, People Analytics, Prism Data Catalog, ML model governance",
        "format": "word",
        "icon": "🤖",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "workday_integration_design": {
        "name": "Workday Integration Architecture Guide",
        "description": "Workday EIB, Studio, Core Connector, REST/SOAP APIs, Workday Extend, middleware (MuleSoft/Boomi/Workato) patterns, integration catalogue template",
        "format": "word",
        "icon": "🔀",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    # ── NetSuite Special Focus Documents ─────────────────────────────────────
    "netsuite_implementation_blueprint": {
        "name": "NetSuite SuiteSuccess Implementation Blueprint",
        "description": "NetSuite multi-subsidiary setup, COA segments, SuiteSuccess methodology, item master, Order Management, ARM revenue recognition, SuiteScript customisation",
        "format": "word",
        "icon": "💼",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "netsuite_ai_analytics_guide": {
        "name": "NetSuite Analytics Warehouse & AI Guide",
        "description": "NetSuite Analytics Warehouse (NSAW), SuiteAnalytics, AI-powered dashboards, saved searches automation, demand planning with AI, Brainware integration",
        "format": "word",
        "icon": "🤖",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    # ── Manufacturing ERP Special Focus Documents ─────────────────────────────
    "manufacturing_erp_blueprint": {
        "name": "Manufacturing ERP Implementation Blueprint",
        "description": "Best-practice manufacturing ERP design for Infor CloudSuite/IFS Cloud/Epicor Kinetic: BOM/routing, MRP/APS, shop floor, quality, costing, WIP accounting",
        "format": "word",
        "icon": "⚙️",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "ifs_cloud_eam_blueprint": {
        "name": "IFS Cloud EAM & Asset Management Blueprint",
        "description": "IFS Cloud Enterprise Asset Management: object hierarchy, preventive maintenance, work orders, condition monitoring, spare parts, integration with Finance",
        "format": "word",
        "icon": "🏭",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    # ── Security Architecture & ERP Setup Guides ─────────────────────────────
    "erp_security_architecture": {
        "name": "ERP Security Architecture Development Document",
        "description": "Full ERP security architecture: identity & access management, network security zones, data encryption, API security, audit logging, threat model, Zero Trust principles, SOX/GDPR/PCAOB compliance controls, penetration test scope, incident response",
        "format": "word",
        "icon": "🛡️",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "sap_setup_guide": {
        "name": "SAP S/4HANA System Setup & Configuration Guide",
        "description": "Step-by-step SAP S/4HANA initial setup: system landscape (DEV/QAS/PRD), client strategy, transport management, Fiori launchpad setup, basis configuration, number ranges, fiscal year variants, posting periods, company code setup",
        "format": "word",
        "icon": "⚙️",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "oracle_fusion_setup_guide": {
        "name": "Oracle Fusion Cloud Setup & Configuration Guide",
        "description": "Step-by-step Oracle Fusion Cloud initial setup: environment provisioning, enterprise structure, legal entities, business units, reference data sets, profile options, security console, ESS jobs, common lookup configuration",
        "format": "word",
        "icon": "⚙️",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "workday_setup_guide": {
        "name": "Workday Tenant Setup & Configuration Guide",
        "description": "Step-by-step Workday tenant setup: implementation tenant provisioning, Foundation Data Model (FDM), business process configuration, domain security setup, tenant move checklist, production cutover, post-migration validation steps",
        "format": "word",
        "icon": "⚙️",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "netsuite_setup_guide": {
        "name": "NetSuite Initial Setup & Configuration Guide",
        "description": "Step-by-step NetSuite account setup: account provisioning, subsidiary hierarchy, CoA setup, roles & permissions, SuiteSuccess activation, country localisation, tax configuration, payment methods, email templates, sandbox management",
        "format": "word",
        "icon": "⚙️",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "d365_setup_guide": {
        "name": "D365 Finance & Operations Initial Setup Guide",
        "description": "Step-by-step D365 F&O initial setup: LCS project setup, environment topology, AOT customisation lifecycle, number sequences, legal entities, fiscal calendars, chart of accounts, Fiori/Azure AD configuration, Power Platform environment linking",
        "format": "word",
        "icon": "⚙️",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    "manufacturing_erp_setup_guide": {
        "name": "Manufacturing ERP Setup & Configuration Guide",
        "description": "Step-by-step manufacturing ERP setup for Infor/IFS/Epicor: installation architecture, company/site structure, item master configuration, BOM/routing setup, MRP parameters, shop calendar, work centre setup, inventory parameters, costing method selection",
        "format": "word",
        "icon": "⚙️",
        "pillar": "3_migration",
        "pillar_label": "Pillar 3: Migration & AI Adoption",
    },
    # ── Pillar 4: Training & Support ──────────────────────────────────────────
    "training_manual_user": {
        "name": "End User Training Manual",
        "description": "Step-by-step guide for end users",
        "format": "word",
        "icon": "📚",
        "pillar": "4_training",
        "pillar_label": "Pillar 4: Training & Support",
    },
    "training_manual_admin": {
        "name": "Administrator Training Manual",
        "description": "System administration and configuration guide for admins",
        "format": "word",
        "icon": "🔧",
        "pillar": "4_training",
        "pillar_label": "Pillar 4: Training & Support",
    },
    "hypercare_plan": {
        "name": "Post Go-Live Hypercare Plan",
        "description": "90-day support model with SLAs, monitoring, triage, and BAU transition",
        "format": "word",
        "icon": "🏥",
        "pillar": "4_training",
        "pillar_label": "Pillar 4: Training & Support",
    },
    # ── Excel Workbooks ───────────────────────────────────────────────────────
    "project_plan": {
        "name": "Project Plan (Excel)",
        "description": "Detailed project plan with phases, tasks, and RACI matrix",
        "format": "excel",
        "icon": "📊",
        "pillar": "excel",
        "pillar_label": "Excel Workbooks",
    },
    "data_migration": {
        "name": "Data Migration Templates (Excel)",
        "description": "Migration templates for all data objects (customers, vendors, items, etc.)",
        "format": "excel",
        "icon": "🗂️",
        "pillar": "excel",
        "pillar_label": "Excel Workbooks",
    },
    "gap_analysis_xl": {
        "name": "Gap Analysis Workbook (Excel)",
        "description": "Interactive gap analysis tracking workbook with dashboard",
        "format": "excel",
        "icon": "📈",
        "pillar": "excel",
        "pillar_label": "Excel Workbooks",
    },
    "uat_scripts": {
        "name": "UAT Test Scripts (Excel)",
        "description": "User Acceptance Testing scripts with defect log and sign-off",
        "format": "excel",
        "icon": "🧪",
        "pillar": "excel",
        "pillar_label": "Excel Workbooks",
    },
    "config_workbook": {
        "name": "Configuration Workbook (Excel)",
        "description": "Configuration tracker workbook for all system settings",
        "format": "excel",
        "icon": "📋",
        "pillar": "excel",
        "pillar_label": "Excel Workbooks",
    },
    "raid_log_xl": {
        "name": "RAID Log (Excel)",
        "description": "Risks, Assumptions, Issues, Dependencies workbook with status tracking",
        "format": "excel", "icon": "⚠️", "pillar": "excel", "pillar_label": "Excel Workbooks",
    },
    "risk_register_xl": {
        "name": "Risk Register (Excel)",
        "description": "Risk register with 5×5 scoring heatmap and treatment tracking",
        "format": "excel", "icon": "🛡️", "pillar": "excel", "pillar_label": "Excel Workbooks",
    },
    "access_control_matrix": {
        "name": "Access Control / SoD Matrix (Excel)",
        "description": "Segregation of Duties matrix with role access grid and conflict register",
        "format": "excel", "icon": "🔐", "pillar": "excel", "pillar_label": "Excel Workbooks",
    },
    "sit_scripts_xl": {
        "name": "SIT Test Scripts (Excel)",
        "description": "System Integration Test scripts with execution tracker and defect links",
        "format": "excel", "icon": "🧪", "pillar": "excel", "pillar_label": "Excel Workbooks",
    },
    "defect_log_xl": {
        "name": "Defect Log (Excel)",
        "description": "Full defect log with severity tracking, SLA monitoring, and dashboard",
        "format": "excel", "icon": "🐛", "pillar": "excel", "pillar_label": "Excel Workbooks",
    },
    # ── Pillar 5: ERP Intelligence (Caucus v4 enriched) ──────────────────────
    "module_setup_config": {
        "name": "Module Setup & Configuration Guide",
        "description": "Step-by-step OOB setup and configuration for every in-scope module, enriched with live Data Caucus intelligence",
        "format": "word",
        "icon": "⚙️",
        "pillar": "5_intelligence",
        "pillar_label": "Pillar 5: ERP Intelligence",
    },
    "monetisation_playbook": {
        "name": "Monetisation Playbook",
        "description": "Revenue streams, packaging tiers, ISV add-on margins, managed services model, and go-to-market strategy for ERP partners",
        "format": "word",
        "icon": "💰",
        "pillar": "5_intelligence",
        "pillar_label": "Pillar 5: ERP Intelligence",
    },
    "information_security_policy": {
        "name": "Information Security Policy (WISP v1.0)",
        "description": "Written Information Security Policy for ERP Specialist — ISO 27001:2022, GDPR, UK NCSC Cyber Essentials, SOC 2 Type II",
        "format": "word",
        "icon": "🔐",
        "pillar": "5_intelligence",
        "pillar_label": "Pillar 5: ERP Intelligence",
    },
    # ── Pillar 6: Discovery & Strategy ───────────────────────────────────────
    "business_case": {
        "name": "Business Case",
        "description": "ROI, TCO, NPV, payback period, and go/no-go recommendation",
        "format": "word", "icon": "💼", "pillar": "6_discovery", "pillar_label": "Pillar 6: Discovery & Strategy",
    },
    "vendor_evaluation": {
        "name": "Vendor Evaluation Report",
        "description": "Weighted scoring matrix, demo findings, TCO comparison, and selection recommendation",
        "format": "word", "icon": "🏆", "pillar": "6_discovery", "pillar_label": "Pillar 6: Discovery & Strategy",
    },
    "as_is_assessment": {
        "name": "As-Is Current State Assessment",
        "description": "Current processes, system landscape, pain points, and transformation readiness score",
        "format": "word", "icon": "🔎", "pillar": "6_discovery", "pillar_label": "Pillar 6: Discovery & Strategy",
    },
    "to_be_process_design": {
        "name": "To-Be Future State Process Design",
        "description": "Future process designs, automation points, and KPI improvement targets",
        "format": "word", "icon": "🗺️", "pillar": "6_discovery", "pillar_label": "Pillar 6: Discovery & Strategy",
    },
    "stakeholder_register": {
        "name": "Stakeholder Register & Engagement Plan",
        "description": "Influence/interest matrix, engagement strategy, and resistance risk analysis",
        "format": "word", "icon": "👥", "pillar": "6_discovery", "pillar_label": "Pillar 6: Discovery & Strategy",
    },
    # ── Pillar 7: Project Governance ──────────────────────────────────────────
    "project_management_plan": {
        "name": "Project Management Plan",
        "description": "PM methodology, governance structure, escalation paths, and change control process",
        "format": "word", "icon": "📋", "pillar": "7_governance", "pillar_label": "Pillar 7: Project Governance",
    },
    "raid_log_plan": {
        "name": "RAID Log Framework",
        "description": "Risks, Assumptions, Issues, Dependencies register with ownership and escalation model",
        "format": "word", "icon": "⚠️", "pillar": "7_governance", "pillar_label": "Pillar 7: Project Governance",
    },
    "risk_register_plan": {
        "name": "Risk Register",
        "description": "Full risk register with 5×5 scoring matrix, treatment strategies, and residual risk analysis",
        "format": "word", "icon": "🛡️", "pillar": "7_governance", "pillar_label": "Pillar 7: Project Governance",
    },
    "steering_committee_pack": {
        "name": "Steering Committee Pack",
        "description": "Terms of Reference, agenda template, KPI dashboard, and decision log",
        "format": "word", "icon": "🏛️", "pillar": "7_governance", "pillar_label": "Pillar 7: Project Governance",
    },
    "status_report_template": {
        "name": "Project Status Report",
        "description": "Weekly RAG status report covering all workstreams, milestones, risks, and budget burn",
        "format": "word", "icon": "📊", "pillar": "7_governance", "pillar_label": "Pillar 7: Project Governance",
    },
    # ── Pillar 8: Solution Design ─────────────────────────────────────────────
    "solution_architecture": {
        "name": "Solution Architecture Document",
        "description": "Technical topology, infrastructure spec, security zones, DR architecture, and ADRs",
        "format": "word", "icon": "🏗️", "pillar": "8_design", "pillar_label": "Pillar 8: Solution Design",
    },
    "integration_design": {
        "name": "Integration Design Document (IDD)",
        "description": "Interface register with per-integration specs — protocol, mapping, error handling, tools",
        "format": "word", "icon": "🔗", "pillar": "8_design", "pillar_label": "Pillar 8: Solution Design",
    },
    "data_architecture": {
        "name": "Data Architecture & MDM Strategy",
        "description": "Master data entities, golden record rules, data standards, org hierarchy and CoA design",
        "format": "word", "icon": "🗄️", "pillar": "8_design", "pillar_label": "Pillar 8: Solution Design",
    },
    "reporting_analytics_design": {
        "name": "Reporting & Analytics Design",
        "description": "Full report catalogue, KPI framework, BI tool design, and self-service analytics approach",
        "format": "word", "icon": "📈", "pillar": "8_design", "pillar_label": "Pillar 8: Solution Design",
    },
    "security_architecture_design": {
        "name": "Security Architecture Design",
        "description": "IAM design, role hierarchy, SoD matrix, encryption, PAM, and compliance controls",
        "format": "word", "icon": "🔒", "pillar": "8_design", "pillar_label": "Pillar 8: Solution Design",
    },
    "workflow_approval_design": {
        "name": "Workflow & Approval Design",
        "description": "All approval workflows across modules: triggers, tiers, delegation, SLAs, escalation",
        "format": "word", "icon": "🔀", "pillar": "8_design", "pillar_label": "Pillar 8: Solution Design",
    },
    "third_party_integration_spec": {
        "name": "Third-Party Integration Specification",
        "description": "Per-app integration specs for Salesforce, Shopify, ADP, Power BI and 7+ more connectors",
        "format": "word", "icon": "🧩", "pillar": "8_design", "pillar_label": "Pillar 8: Solution Design",
    },
    # ── Pillar 9: Build & Test ────────────────────────────────────────────────
    "ricef_specification": {
        "name": "RICEF Specification Register",
        "description": "Full inventory of Reports, Interfaces, Conversions, Enhancements, Forms, Workflows",
        "format": "word", "icon": "🛠️", "pillar": "9_test", "pillar_label": "Pillar 9: Build & Test",
    },
    "unit_test_plan": {
        "name": "Unit Test Plan",
        "description": "Test coverage, scripts, defect classification, entry/exit criteria, and sign-off process",
        "format": "word", "icon": "🧪", "pillar": "9_test", "pillar_label": "Pillar 9: Build & Test",
    },
    "master_test_strategy": {
        "name": "Master Test Strategy",
        "description": "Full test lifecycle strategy: Unit → SIT → UAT → Performance → Regression → Smoke",
        "format": "word", "icon": "📐", "pillar": "9_test", "pillar_label": "Pillar 9: Build & Test",
    },
    "sit_plan": {
        "name": "System Integration Test Plan",
        "description": "End-to-end SIT scenarios crossing module and system boundaries",
        "format": "word", "icon": "🔄", "pillar": "9_test", "pillar_label": "Pillar 9: Build & Test",
    },
    "sit_test_scripts": {
        "name": "SIT Test Scripts",
        "description": "Step-by-step SIT test cases with ERP menu paths and expected results per module",
        "format": "word", "icon": "📝", "pillar": "9_test", "pillar_label": "Pillar 9: Build & Test",
    },
    "uat_test_plan": {
        "name": "UAT Test Plan",
        "description": "Business owner responsibilities, scenarios, sign-off criteria, and go/no-go framework",
        "format": "word", "icon": "✅", "pillar": "9_test", "pillar_label": "Pillar 9: Build & Test",
    },
    "performance_test_plan": {
        "name": "Performance Test Plan",
        "description": "Load, stress, soak, and spike test scenarios with KPI targets and escalation procedure",
        "format": "word", "icon": "⚡", "pillar": "9_test", "pillar_label": "Pillar 9: Build & Test",
    },
    "erp_test_automation": {
        "name": "ERP Test Automation Scripts",
        "description": "ERP-native and open-source automation scripts (RSAT, SAP TAO, ECATT, OATS, SuiteScript, etc.) covering all modules with real code templates",
        "format": "word", "icon": "🤖", "pillar": "9_test", "pillar_label": "Pillar 9: Build & Test",
    },
    "test_completion_report": {
        "name": "Test Completion Report",
        "description": "SIT + UAT summary: defect analysis, coverage, deferred items, and go-live recommendation",
        "format": "word", "icon": "📋", "pillar": "9_test", "pillar_label": "Pillar 9: Build & Test",
    },
    # ── Pillar 10: Data Migration ─────────────────────────────────────────────
    "data_migration_strategy": {
        "name": "Data Migration Strategy",
        "description": "Migration approach, data scope, ECTLV methodology, tooling, and cutover strategy",
        "format": "word", "icon": "🚚", "pillar": "10_data", "pillar_label": "Pillar 10: Data Migration",
    },
    "data_cleansing_mapping": {
        "name": "Data Cleansing & Mapping Document",
        "description": "Source-to-target field mappings, transformation rules, validation rules per data object",
        "format": "word", "icon": "🗂️", "pillar": "10_data", "pillar_label": "Pillar 10: Data Migration",
    },
    "data_migration_runbook": {
        "name": "Data Migration Execution Runbook",
        "description": "Step-by-step migration execution guide with SQL, sign-off checkpoints, and rollback triggers",
        "format": "word", "icon": "📖", "pillar": "10_data", "pillar_label": "Pillar 10: Data Migration",
    },
    "data_migration_test_results": {
        "name": "Data Migration Test Results",
        "description": "Mock migration results: extracted/loaded/rejected per object, reconciliation, sign-off",
        "format": "word", "icon": "✔️", "pillar": "10_data", "pillar_label": "Pillar 10: Data Migration",
    },
    "data_governance_policy": {
        "name": "Data Governance Policy",
        "description": "Data stewardship model, retention policy, classification tiers, and MDM lifecycle",
        "format": "word", "icon": "🏛️", "pillar": "10_data", "pillar_label": "Pillar 10: Data Migration",
    },
    # ── Pillar 11: Change & Training ──────────────────────────────────────────
    "org_change_impact": {
        "name": "Organisational Change Impact Assessment",
        "description": "Change impact by business unit and role, readiness scores, and resistance mitigation",
        "format": "word", "icon": "🔄", "pillar": "11_change", "pillar_label": "Pillar 11: Change & Training",
    },
    "communication_plan": {
        "name": "Communication Plan",
        "description": "Audience matrix, message library, channel strategy, and town hall framework",
        "format": "word", "icon": "📢", "pillar": "11_change", "pillar_label": "Pillar 11: Change & Training",
    },
    "training_needs_analysis": {
        "name": "Training Needs Analysis",
        "description": "Training gap by role, modality, timing, trainer source, and total training investment",
        "format": "word", "icon": "🎓", "pillar": "11_change", "pillar_label": "Pillar 11: Change & Training",
    },
    "quick_reference_cards": {
        "name": "Quick Reference Cards (Job Aids)",
        "description": "Role-specific job aids: navigation path, steps, tips, and common errors per daily task",
        "format": "word", "icon": "📌", "pillar": "11_change", "pillar_label": "Pillar 11: Change & Training",
    },
    "super_user_guide": {
        "name": "Super User Programme Guide",
        "description": "Super user selection, TTT programme, responsibilities, champion network, and recognition",
        "format": "word", "icon": "⭐", "pillar": "11_change", "pillar_label": "Pillar 11: Change & Training",
    },
    "training_schedule": {
        "name": "Training Delivery Schedule",
        "description": "Full training calendar with sessions, cohorts, materials, and logistics for go-live",
        "format": "word", "icon": "📅", "pillar": "11_change", "pillar_label": "Pillar 11: Change & Training",
    },
    # ── Pillar 12: Go-Live & Operations ──────────────────────────────────────
    "cutover_plan": {
        "name": "Go-Live Cutover Plan",
        "description": "Hour-by-hour cutover task list, go/no-go criteria, rollback trigger, and hypercare activation",
        "format": "word", "icon": "🚀", "pillar": "12_golive", "pillar_label": "Pillar 12: Go-Live & Operations",
    },
    "post_golive_support_model": {
        "name": "Post Go-Live Support Model",
        "description": "L1/L2/L3 tiers, P1-P4 SLAs, ticket management, hypercare model, and BAU transition",
        "format": "word", "icon": "🏥", "pillar": "12_golive", "pillar_label": "Pillar 12: Go-Live & Operations",
    },
    "operations_runbook": {
        "name": "IT Operations Runbook",
        "description": "Daily/weekly/monthly tasks, batch job schedule, monitoring checklist, and patch management",
        "format": "word", "icon": "⚙️", "pillar": "12_golive", "pillar_label": "Pillar 12: Go-Live & Operations",
    },
    "post_implementation_review": {
        "name": "Post-Implementation Review",
        "description": "Objectives vs achieved, lessons learned, vendor performance, and recommendations",
        "format": "word", "icon": "🔍", "pillar": "12_golive", "pillar_label": "Pillar 12: Go-Live & Operations",
    },
    "benefits_realisation": {
        "name": "Benefits Realisation Plan",
        "description": "2-year benefits tracking framework with quarterly targets, ownership, and governance model",
        "format": "word", "icon": "📈", "pillar": "12_golive", "pillar_label": "Pillar 12: Go-Live & Operations",
    },
    # ── Pillar 13: Commercial ─────────────────────────────────────────────────
    "statement_of_work": {
        "name": "Statement of Work (SoW)",
        "description": "Commercially binding engagement scope, deliverables, timeline, and payment milestones",
        "format": "word", "icon": "📄", "pillar": "13_commercial", "pillar_label": "Pillar 13: Commercial",
    },
    "project_proposal": {
        "name": "Project Proposal",
        "description": "Client proposal: solution overview, implementation approach, team, pricing, and case studies",
        "format": "word", "icon": "🎯", "pillar": "13_commercial", "pillar_label": "Pillar 13: Commercial",
    },
    # ── Pillar 14: Security & Continuity ─────────────────────────────────────
    "business_continuity_plan": {
        "name": "Business Continuity Plan (BCP)",
        "description": "BIA, disruption scenarios, recovery strategies, BCP team, and testing schedule",
        "format": "word", "icon": "🔄", "pillar": "14_security", "pillar_label": "Pillar 14: Security & Continuity",
    },
    "disaster_recovery_plan": {
        "name": "Disaster Recovery Plan (DRP)",
        "description": "DR architecture, RTO/RPO objectives, failover procedures, and annual DR test plan",
        "format": "word", "icon": "🚨", "pillar": "14_security", "pillar_label": "Pillar 14: Security & Continuity",
    },
    # ── Pillar 15: Module FRDs (20 modules) ──────────────────────────────────
    "frd_finance_gl":    {"name": "Finance & GL — FRD",        "description": "Functional Requirements: Finance & General Ledger", "format": "word", "icon": "💰", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_ap":            {"name": "Accounts Payable — FRD",    "description": "Functional Requirements: Accounts Payable", "format": "word", "icon": "💸", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_ar":            {"name": "Accounts Receivable — FRD", "description": "Functional Requirements: Accounts Receivable", "format": "word", "icon": "💵", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_fixed_assets":  {"name": "Fixed Assets — FRD",        "description": "Functional Requirements: Fixed Assets", "format": "word", "icon": "🏭", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_cash_treasury": {"name": "Cash & Treasury — FRD",     "description": "Functional Requirements: Cash & Treasury Management", "format": "word", "icon": "🏦", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_procurement":   {"name": "Procurement — FRD",         "description": "Functional Requirements: Procurement & Purchase Orders", "format": "word", "icon": "🛒", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_sales":         {"name": "Sales Order Mgmt — FRD",    "description": "Functional Requirements: Sales Order Management", "format": "word", "icon": "📦", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_inventory":     {"name": "Inventory — FRD",           "description": "Functional Requirements: Inventory Management", "format": "word", "icon": "📊", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_warehouse":     {"name": "Warehouse — FRD",           "description": "Functional Requirements: Warehouse Management", "format": "word", "icon": "🏪", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_manufacturing": {"name": "Manufacturing — FRD",       "description": "Functional Requirements: Manufacturing", "format": "word", "icon": "⚙️", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_hr_hcm":        {"name": "HR & HCM — FRD",            "description": "Functional Requirements: HR & HCM", "format": "word", "icon": "👤", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_payroll":       {"name": "Payroll — FRD",             "description": "Functional Requirements: Payroll", "format": "word", "icon": "💳", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_project":       {"name": "Project Management — FRD",  "description": "Functional Requirements: Project Management", "format": "word", "icon": "📋", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_supply_chain":  {"name": "Supply Chain — FRD",        "description": "Functional Requirements: Supply Chain Planning", "format": "word", "icon": "🔗", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_reporting":     {"name": "Reporting & Analytics — FRD","description": "Functional Requirements: Reporting & Analytics", "format": "word", "icon": "📈", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_security":      {"name": "Security & Access — FRD",   "description": "Functional Requirements: Security & Access Control", "format": "word", "icon": "🔐", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_crm":           {"name": "CRM & Sales — FRD",         "description": "Functional Requirements: CRM & Sales", "format": "word", "icon": "🤝", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_service":       {"name": "Service Management — FRD",  "description": "Functional Requirements: Service Management", "format": "word", "icon": "🛠️", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_quality":       {"name": "Quality Management — FRD",  "description": "Functional Requirements: Quality Management", "format": "word", "icon": "✅", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    "frd_integration":   {"name": "Integration & Middleware — FRD","description": "Functional Requirements: Integration & Middleware", "format": "word", "icon": "🔀", "pillar": "15_module_frd", "pillar_label": "Pillar 15: Module FRDs"},
    # ── Pillar 16: Module FDDs (20 modules) ──────────────────────────────────
    "fdd_finance_gl":    {"name": "Finance & GL — FDD",        "description": "Functional Design: Finance & General Ledger", "format": "word", "icon": "💰", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_ap":            {"name": "Accounts Payable — FDD",    "description": "Functional Design: Accounts Payable", "format": "word", "icon": "💸", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_ar":            {"name": "Accounts Receivable — FDD", "description": "Functional Design: Accounts Receivable", "format": "word", "icon": "💵", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_fixed_assets":  {"name": "Fixed Assets — FDD",        "description": "Functional Design: Fixed Assets", "format": "word", "icon": "🏭", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_cash_treasury": {"name": "Cash & Treasury — FDD",     "description": "Functional Design: Cash & Treasury Management", "format": "word", "icon": "🏦", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_procurement":   {"name": "Procurement — FDD",         "description": "Functional Design: Procurement & Purchase Orders", "format": "word", "icon": "🛒", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_sales":         {"name": "Sales Order Mgmt — FDD",    "description": "Functional Design: Sales Order Management", "format": "word", "icon": "📦", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_inventory":     {"name": "Inventory — FDD",           "description": "Functional Design: Inventory Management", "format": "word", "icon": "📊", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_warehouse":     {"name": "Warehouse — FDD",           "description": "Functional Design: Warehouse Management", "format": "word", "icon": "🏪", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_manufacturing": {"name": "Manufacturing — FDD",       "description": "Functional Design: Manufacturing", "format": "word", "icon": "⚙️", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_hr_hcm":        {"name": "HR & HCM — FDD",            "description": "Functional Design: HR & HCM", "format": "word", "icon": "👤", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_payroll":       {"name": "Payroll — FDD",             "description": "Functional Design: Payroll", "format": "word", "icon": "💳", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_project":       {"name": "Project Management — FDD",  "description": "Functional Design: Project Management", "format": "word", "icon": "📋", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_supply_chain":  {"name": "Supply Chain — FDD",        "description": "Functional Design: Supply Chain Planning", "format": "word", "icon": "🔗", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_reporting":     {"name": "Reporting & Analytics — FDD","description": "Functional Design: Reporting & Analytics", "format": "word", "icon": "📈", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_security":      {"name": "Security & Access — FDD",   "description": "Functional Design: Security & Access Control", "format": "word", "icon": "🔐", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_crm":           {"name": "CRM & Sales — FDD",         "description": "Functional Design: CRM & Sales", "format": "word", "icon": "🤝", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_service":       {"name": "Service Management — FDD",  "description": "Functional Design: Service Management", "format": "word", "icon": "🛠️", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_quality":       {"name": "Quality Management — FDD",  "description": "Functional Design: Quality Management", "format": "word", "icon": "✅", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    "fdd_integration":   {"name": "Integration & Middleware — FDD","description": "Functional Design: Integration & Middleware", "format": "word", "icon": "🔀", "pillar": "16_module_fdd", "pillar_label": "Pillar 16: Module FDDs"},
    # ── Pillar 17: New ERP Development — FRDs ────────────────────────────────
    "frd_ai_copilot":       {"name": "AI & Copilot Features — FRD",          "description": "Functional Requirements for ERP-native AI assistants, Copilot, predictive analytics & generative AI features (D365 Copilot, SAP AI, Workday AI, Oracle AI)", "format": "word", "icon": "🤖", "pillar": "17_new_dev_frd", "pillar_label": "Pillar 17: New Development FRDs"},
    "frd_low_code":         {"name": "Low-Code / No-Code Extensions — FRD",  "description": "Requirements for citizen-developer extensions: Power Apps, Power Automate, Mendix, AppGyver, and ERP vendor low-code platforms", "format": "word", "icon": "🔧", "pillar": "17_new_dev_frd", "pillar_label": "Pillar 17: New Development FRDs"},
    "frd_composable_erp":   {"name": "Composable ERP & API-First — FRD",     "description": "Requirements for API-first / headless ERP architecture — microservices, event-driven integration, and composable business capabilities", "format": "word", "icon": "🧩", "pillar": "17_new_dev_frd", "pillar_label": "Pillar 17: New Development FRDs"},
    "frd_iot_sensors":      {"name": "IoT & Sensor Integration — FRD",       "description": "Requirements for real-time IoT data ingestion into ERP: machine sensors, RFID, smart meters, and industrial telemetry for manufacturing & asset management", "format": "word", "icon": "📡", "pillar": "17_new_dev_frd", "pillar_label": "Pillar 17: New Development FRDs"},
    "frd_esg_sustainability":{"name": "ESG & Sustainability Module — FRD",   "description": "Requirements for carbon tracking, ESG reporting, Scope 1/2/3 emissions, sustainability dashboards, and regulatory ESG compliance within ERP", "format": "word", "icon": "🌱", "pillar": "17_new_dev_frd", "pillar_label": "Pillar 17: New Development FRDs"},
    "frd_subscription_rev": {"name": "Subscription & Revenue Recognition — FRD","description": "Requirements for SaaS billing, subscription lifecycle, deferred revenue, IFRS 15 / ASC 606 compliant revenue recognition inside ERP", "format": "word", "icon": "🔄", "pillar": "17_new_dev_frd", "pillar_label": "Pillar 17: New Development FRDs"},
    "frd_mobile_field":     {"name": "Mobile & Field Operations — FRD",      "description": "Requirements for ERP mobile apps, offline sync, field service technician workflows, barcode/QR scanning, and progressive web apps", "format": "word", "icon": "📱", "pillar": "17_new_dev_frd", "pillar_label": "Pillar 17: New Development FRDs"},
    "frd_data_mesh":        {"name": "Data Mesh & Modern Analytics — FRD",   "description": "Requirements for data mesh architecture, data products, real-time streaming analytics, Lakehouse integration, and self-service BI within ERP", "format": "word", "icon": "🗄️", "pillar": "17_new_dev_frd", "pillar_label": "Pillar 17: New Development FRDs"},
    "frd_blockchain_trace": {"name": "Blockchain & Supply Chain Traceability — FRD","description": "Requirements for blockchain-backed traceability, smart contracts, supplier provenance, and product lifecycle tracking in ERP supply chain", "format": "word", "icon": "⛓️", "pillar": "17_new_dev_frd", "pillar_label": "Pillar 17: New Development FRDs"},
    "frd_robotic_process":  {"name": "RPA & Hyperautomation — FRD",          "description": "Requirements for Robotic Process Automation within ERP: bot-driven AP invoice processing, automated reconciliation, HR onboarding, and cross-system workflows", "format": "word", "icon": "🤖", "pillar": "17_new_dev_frd", "pillar_label": "Pillar 17: New Development FRDs"},
    # ── Pillar 17: New ERP Development — FDDs ────────────────────────────────
    "fdd_ai_copilot":       {"name": "AI & Copilot Features — FDD",          "description": "Design spec for ERP AI assistants, Copilot configuration, model prompts, grounding data sources, and AI governance controls", "format": "word", "icon": "🤖", "pillar": "17_new_dev_fdd", "pillar_label": "Pillar 17: New Development FDDs"},
    "fdd_low_code":         {"name": "Low-Code / No-Code Extensions — FDD",  "description": "Design spec for custom Power Apps/Automate flows, canvas apps, model-driven apps, and ERP low-code platform configurations", "format": "word", "icon": "🔧", "pillar": "17_new_dev_fdd", "pillar_label": "Pillar 17: New Development FDDs"},
    "fdd_composable_erp":   {"name": "Composable ERP & API-First — FDD",     "description": "Design spec for API gateway configuration, event mesh topology, microservice boundaries, and headless ERP integration patterns", "format": "word", "icon": "🧩", "pillar": "17_new_dev_fdd", "pillar_label": "Pillar 17: New Development FDDs"},
    "fdd_iot_sensors":      {"name": "IoT & Sensor Integration — FDD",       "description": "Design spec for IoT device onboarding, telemetry pipelines, ERP data model mapping, alert rules, and real-time dashboard configuration", "format": "word", "icon": "📡", "pillar": "17_new_dev_fdd", "pillar_label": "Pillar 17: New Development FDDs"},
    "fdd_esg_sustainability":{"name": "ESG & Sustainability Module — FDD",   "description": "Design spec for emissions calculation engine, data collection workflows, ESG KPI dashboards, and regulatory reporting templates inside ERP", "format": "word", "icon": "🌱", "pillar": "17_new_dev_fdd", "pillar_label": "Pillar 17: New Development FDDs"},
    "fdd_subscription_rev": {"name": "Subscription & Revenue Recognition — FDD","description": "Design spec for subscription product catalogue, billing engine configuration, performance obligation mapping, and IFRS 15/ASC 606 schedule generation", "format": "word", "icon": "🔄", "pillar": "17_new_dev_fdd", "pillar_label": "Pillar 17: New Development FDDs"},
    "fdd_mobile_field":     {"name": "Mobile & Field Operations — FDD",      "description": "Design spec for ERP mobile app screens, offline data model, sync logic, push notification rules, and device management configuration", "format": "word", "icon": "📱", "pillar": "17_new_dev_fdd", "pillar_label": "Pillar 17: New Development FDDs"},
    "fdd_data_mesh":        {"name": "Data Mesh & Modern Analytics — FDD",   "description": "Design spec for data product definitions, Lakehouse schema, streaming pipeline topology, semantic layer, and BI tool connectivity", "format": "word", "icon": "🗄️", "pillar": "17_new_dev_fdd", "pillar_label": "Pillar 17: New Development FDDs"},
    "fdd_blockchain_trace": {"name": "Blockchain & Supply Chain Traceability — FDD","description": "Design spec for blockchain network setup, smart contract logic, ERP ledger integration, and traceability event schema", "format": "word", "icon": "⛓️", "pillar": "17_new_dev_fdd", "pillar_label": "Pillar 17: New Development FDDs"},
    "fdd_robotic_process":  {"name": "RPA & Hyperautomation — FDD",          "description": "Design spec for bot process flows, trigger conditions, exception handling, attended vs unattended RPA topology, and ERP API calls per automation", "format": "word", "icon": "🤖", "pillar": "17_new_dev_fdd", "pillar_label": "Pillar 17: New Development FDDs"},
    # ── Pillar 18: Compliance & Security ─────────────────────────────────────
    "compliance_assessment":  {"name": "ERP Compliance Assessment",              "description": "Multi-framework ERP compliance assessment: SOC 2, ISO 27001, GDPR, PCI-DSS, HIPAA, NIST CSF, Cyber Essentials, FCA — gap analysis, risk register, control matrix & roadmap", "format": "word", "icon": "🔒", "pillar": "18_compliance", "pillar_label": "Pillar 18: Compliance & Security"},
    "gdpr_dpia":              {"name": "GDPR Data Protection Impact Assessment", "description": "Full GDPR DPIA for ERP deployment: data inventory, lawful basis, risk assessment, data flows, subject rights, processor agreements, DPO consultation", "format": "word", "icon": "🛡️", "pillar": "18_compliance", "pillar_label": "Pillar 18: Compliance & Security"},
    "soc2_readiness":         {"name": "SOC 2 Type II Readiness Report",         "description": "SOC 2 readiness assessment covering all Trust Service Criteria, evidence requirements, testing programme, CUEC catalogue, and pre-audit remediation plan", "format": "word", "icon": "✅", "pillar": "18_compliance", "pillar_label": "Pillar 18: Compliance & Security"},
    "iso27001_mapping":       {"name": "ISO 27001 Controls Mapping",             "description": "ISO 27001:2022 Annex A controls mapping to ERP modules, Statement of Applicability, risk treatment plan, and certification roadmap", "format": "word", "icon": "📋", "pillar": "18_compliance", "pillar_label": "Pillar 18: Compliance & Security"},
    "pci_dss_review":         {"name": "PCI-DSS v4.0 Scope & Compliance Review", "description": "PCI-DSS v4.0 cardholder data environment scoping, requirements assessment, tokenisation strategy, and descoping opportunities for ERP payment processing", "format": "word", "icon": "💳", "pillar": "18_compliance", "pillar_label": "Pillar 18: Compliance & Security"},
    "security_risk_register": {"name": "ERP Security Risk Register",             "description": "Comprehensive ERP security risk register: threat catalogue, vulnerability assessment, likelihood/impact scoring, controls mapping, treatment plans, and KRI dashboard", "format": "word", "icon": "⚠️", "pillar": "18_compliance", "pillar_label": "Pillar 18: Compliance & Security"},
}

COMPANY_SIZES = [
    "Startup (< 50 employees)",
    "Small Business (50 - 200 employees)",
    "Mid-Market (200 - 1,000 employees)",
    "Large Enterprise (1,000 - 10,000 employees)",
    "Global Enterprise (> 10,000 employees)",
]

INDUSTRIES = [
    "Manufacturing — Discrete",
    "Manufacturing — Process",
    "Wholesale Distribution",
    "Retail",
    "Professional Services",
    "Technology / SaaS",
    "Healthcare",
    "Non-Profit / Public Sector",
    "Aerospace & Defense",
    "Financial Services",
    "Construction / Engineering",
    "Energy & Utilities",
    "Food & Beverage",
    "Education",
    "Hospitality",
]

# ─── Job Tracker ──────────────────────────────────────────────────────────────

_jobs: dict = {}
_jobs_lock = threading.Lock()


def _persist_job(job_id: str):
    """Write job dict to JOBS_DIR/<job_id>.json. Never called while holding _jobs_lock."""
    with _jobs_lock:
        job = _jobs.get(job_id)
    if not job or job.get("status") not in ("completed", "failed"):
        return
    try:
        job_path = JOBS_DIR / f"{job_id}.json"
        with open(str(job_path), "w", encoding="utf-8") as fh:
            json.dump(job, fh)
    except Exception:
        pass  # persistence failure is non-fatal


def _load_job_from_disk(job_id: str) -> dict:
    """Load a completed/failed job from disk. Returns empty dict if not found."""
    try:
        job_path = JOBS_DIR / f"{job_id}.json"
        if job_path.exists():
            with open(str(job_path), "r", encoding="utf-8") as fh:
                return json.load(fh)
    except Exception:
        pass
    return {}


def load_persisted_jobs():
    """Scan JOBS_DIR and load all completed/failed jobs into _jobs (call at startup)."""
    try:
        for job_path in JOBS_DIR.glob("*.json"):
            job_id = job_path.stem
            try:
                with open(str(job_path), "r", encoding="utf-8") as fh:
                    job = json.load(fh)
                if job.get("status") in ("completed", "failed"):
                    with _jobs_lock:
                        _jobs[job_id] = job
            except Exception:
                pass
    except Exception:
        pass


def create_job(job_id: str):
    with _jobs_lock:
        _jobs[job_id] = {
            "id": job_id,
            "status": "running",
            "progress": 0,
            "total": 0,
            "files": [],
            "errors": [],
            "started_at": datetime.now().isoformat(),
            "completed_at": None,
            "current_task": "Initializing...",
        }


def update_job(job_id: str, **kwargs):
    with _jobs_lock:
        if job_id in _jobs:
            _jobs[job_id].update(kwargs)


def get_job(job_id: str) -> dict:
    with _jobs_lock:
        job = _jobs.get(job_id)
        if job is not None:
            return job.copy()
    # Fallback: try disk
    return _load_job_from_disk(job_id)


def fail_job(job_id: str, error: str):
    with _jobs_lock:
        if job_id in _jobs:
            _jobs[job_id]["status"] = "failed"
            _jobs[job_id]["errors"].append(error)
            _jobs[job_id]["completed_at"] = datetime.now().isoformat()
    _persist_job(job_id)  # disk write outside the lock


def complete_job(job_id: str):
    with _jobs_lock:
        if job_id in _jobs:
            _jobs[job_id]["status"] = "completed"
            _jobs[job_id]["completed_at"] = datetime.now().isoformat()
            _jobs[job_id]["progress"] = _jobs[job_id]["total"]
    _persist_job(job_id)  # disk write outside the lock


# ─── Main Builder ─────────────────────────────────────────────────────────────

def build_documents_async(job_id: str, inputs: dict):
    """Run document generation in background thread."""
    def _safe_run():
        try:
            _build_documents(job_id, inputs)
        except Exception as exc:
            fail_job(job_id, f"Critical generation error: {exc}")

    thread = threading.Thread(target=_safe_run, daemon=True)
    thread.start()


# ─── Migration Builder ────────────────────────────────────────────────────────

def _build_migration_documents(job_id: str, inputs: dict):
    """Background worker: generates all requested migration documents in parallel."""
    from tools.migration_generators import generate_migration_document, MIGRATION_DOCUMENT_TYPES
    from tools.word_generator import create_migration_document

    from_erp     = inputs["from_erp"]
    to_erp       = inputs["to_erp"]
    modules      = inputs["modules"]
    doc_types    = inputs["document_types"]
    company      = inputs.get("company_name", "Client")
    company_size = inputs.get("company_size", "Mid-Market")
    industry     = inputs.get("industry", "General")
    business     = inputs.get("business_process", "")
    project_name = inputs.get("project_name") or f"{company} Migration: {from_erp} → {to_erp}"

    update_job(job_id, status="running", total=len(doc_types), progress=0,
               company_name=company)

    def _generate_one(doc_type: str):
        doc_name = MIGRATION_DOCUMENT_TYPES.get(doc_type, {}).get("name", doc_type)
        update_job(job_id, current_task=f"Generating: {doc_name}")
        try:
            content = generate_migration_document(
                doc_type, from_erp, to_erp, modules,
                company, company_size, industry, business,
            )
            if not content:
                raise ValueError("AI returned empty content")
            filename = create_migration_document(
                content, doc_type, from_erp, to_erp, modules, company, project_name,
            )
            # Save content JSON for preview (Word only)
            pdf_filename = None
            is_word_doc = filename.lower().endswith(".docx")
            if content and isinstance(content, dict) and is_word_doc:
                try:
                    stem = filename.rsplit(".", 1)[0]
                    content_path = OUTPUT_DIR / f"{stem}.content.json"
                    with open(str(content_path), "w", encoding="utf-8") as fh:
                        json.dump(content, fh)
                except Exception:
                    pass
                try:
                    from tools.pdf_generator import create_pdf_document
                    pdf_filename = create_pdf_document(
                        content, doc_type, to_erp, company, project_name
                    )
                except Exception:
                    pass
            file_entry = {
                "filename":  filename,
                "doc_type":  doc_type,
                "doc_name":  doc_name,
                "format":    "docx",
                "url":       f"/api/download/{filename}",
            }
            if pdf_filename:
                file_entry["pdf_filename"] = pdf_filename
            with _jobs_lock:
                _jobs[job_id]["files"].append(file_entry)
                _jobs[job_id]["progress"] += 1
            return filename
        except Exception as e:
            err = f"Error generating {doc_name}: {e}"
            with _jobs_lock:
                _jobs[job_id]["errors"].append(err)
                _jobs[job_id]["progress"] += 1
            return None

    MAX_WORKERS = min(5, len(doc_types))
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {pool.submit(_generate_one, dt): dt for dt in doc_types}
        for future in as_completed(futures):
            try:
                future.result()
            except Exception as e:
                dt = futures[future]
                name = MIGRATION_DOCUMENT_TYPES.get(dt, {}).get("name", dt)
                with _jobs_lock:
                    _jobs[job_id]["errors"].append(f"Error generating {name}: {e}")

    complete_job(job_id)


def build_migration_docs_async(job_id: str, inputs: dict):
    """Run migration document generation in background thread."""
    thread = threading.Thread(
        target=_build_migration_documents,
        args=(job_id, inputs),
        daemon=True,
        name=f"migration-{job_id[:8]}",
    )
    thread.start()


def _is_auth_error(err_str: str) -> bool:
    s = err_str.lower()
    return (
        "401" in err_str
        or "authentication_error" in s
        or "invalid x-api-key" in s
        or "invalid_api_key" in s
        or "could not resolve authentication" in s
        or "not configured" in s
        or ("api_key" in s and "must be set" in s)
        or ("api_key" in s and "not set" in s)
        or ("api_key" in s and "required" in s)
        or "no api key" in s
        or "api key" in s and "missing" in s
    )


def _get_ai_content(doc_type: str, business: str, erp_system: str, modules: list,
                    company: str, company_size: str, industry: str, frd_content=None) -> dict:
    """Call the appropriate AI generator. Raises on any error."""
    if doc_type == "frd":
        return generate_frd(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "fdd":
        return generate_fdd(business, erp_system, modules, company, company_size, industry, frd_content)
    elif doc_type == "solution_blueprint":
        return generate_solution_blueprint(business, erp_system, modules, company, company_size, industry, frd_content)
    elif doc_type == "technical_spec":
        return generate_technical_spec(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "training_manual_user":
        return generate_training_manual(business, erp_system, modules, company, company_size, industry, "End User")
    elif doc_type == "training_manual_admin":
        return generate_training_manual(business, erp_system, modules, company, company_size, industry, "Administrator")
    elif doc_type == "config_guide":
        return generate_config_guide(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "project_charter":
        return generate_project_charter(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "gap_analysis":
        return generate_gap_analysis(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "change_management":
        return generate_change_management_plan(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "golive_checklist":
        return generate_golive_checklist(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "gap_analysis_xl":
        return generate_gap_analysis(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "uat_scripts":
        return generate_uat_scripts(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "config_workbook":
        return generate_config_guide(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "migration_plan":
        return generate_migration_plan(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "copilot_guide":
        return generate_copilot_guide(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "hypercare_plan":
        return generate_hypercare_plan(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "consultation_report":
        return generate_consultation_report(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "d365_crm_guide":
        return generate_d365_crm_guide(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "d365_ccaas_guide":
        return generate_d365_ccaas_guide(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "copilot_agents_playbook":
        return generate_copilot_agents_playbook(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "d365_ai_adoption":
        return generate_d365_ai_adoption(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "d365_finance_blueprint":
        return generate_d365_finance_blueprint(business, erp_system, modules, company, company_size, industry)
    # ── Vendor-Specific ERP Blueprints (SAP/Oracle/Workday/NetSuite/Mfg) ─────
    elif doc_type in (
        "sap_s4hana_finance_blueprint", "sap_rise_migration_guide",
        "sap_ai_companion_guide", "sap_grc_security_blueprint",
        "sap_scm_supply_chain_blueprint", "sap_ecc_s4hana_assessment",
        "oracle_fusion_finance_blueprint", "oracle_fusion_ai_guide",
        "oracle_ebs_migration_guide", "oracle_scm_blueprint",
        "workday_financials_blueprint", "workday_hcm_blueprint",
        "workday_ai_skills_guide", "workday_integration_design",
        "netsuite_implementation_blueprint", "netsuite_ai_analytics_guide",
        "manufacturing_erp_blueprint", "ifs_cloud_eam_blueprint",
        "erp_security_architecture",
        "sap_setup_guide", "oracle_fusion_setup_guide", "workday_setup_guide",
        "netsuite_setup_guide", "d365_setup_guide", "manufacturing_erp_setup_guide",
    ):
        return generate_vendor_erp_blueprint(doc_type, business, erp_system, modules, company, company_size, industry)
    # ── ERP Intelligence (Pillar 5) ───────────────────────────────────────────
    elif doc_type == "module_setup_config":
        return generate_module_setup_config(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "monetisation_playbook":
        return generate_monetisation_playbook(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "information_security_policy":
        return generate_information_security_policy(business, erp_system, modules, company, company_size, industry)
    # ── Pillar 18: Compliance & Security ─────────────────────────────────────
    elif doc_type == "compliance_assessment":
        return generate_compliance_assessment(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "gdpr_dpia":
        return generate_gdpr_dpia(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "soc2_readiness":
        return generate_soc2_readiness(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "iso27001_mapping":
        return generate_iso27001_mapping(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "pci_dss_review":
        return generate_pci_dss_review(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "security_risk_register":
        return generate_security_risk_register(business, erp_system, modules, company, company_size, industry)
    # ── Pillar 6: Discovery & Strategy ───────────────────────────────────────
    elif doc_type == "business_case":
        return generate_business_case(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "vendor_evaluation":
        return generate_vendor_evaluation(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "as_is_assessment":
        return generate_as_is_assessment(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "to_be_process_design":
        return generate_to_be_process_design(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "stakeholder_register":
        return generate_stakeholder_register(business, erp_system, modules, company, company_size, industry)
    # ── Pillar 7: Governance ──────────────────────────────────────────────────
    elif doc_type == "project_management_plan":
        return generate_project_management_plan(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "raid_log_plan":
        return generate_raid_log_plan(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "risk_register_plan":
        return generate_risk_register_plan(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "steering_committee_pack":
        return generate_steering_committee_pack(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "status_report_template":
        return generate_status_report_template(business, erp_system, modules, company, company_size, industry)
    # ── Pillar 8: Design ──────────────────────────────────────────────────────
    elif doc_type == "solution_architecture":
        return generate_solution_architecture(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "integration_design":
        return generate_integration_design(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "data_architecture":
        return generate_data_architecture(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "reporting_analytics_design":
        return generate_reporting_analytics_design(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "security_architecture_design":
        return generate_security_architecture_design(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "workflow_approval_design":
        return generate_workflow_approval_design(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "third_party_integration_spec":
        return generate_third_party_integration_spec(business, erp_system, modules, company, company_size, industry)
    # ── Pillar 9: Build & Test ────────────────────────────────────────────────
    elif doc_type == "ricef_specification":
        return generate_ricef_specification(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "unit_test_plan":
        return generate_unit_test_plan(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "master_test_strategy":
        return generate_master_test_strategy(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "sit_plan":
        return generate_sit_plan(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "sit_test_scripts":
        return generate_sit_test_scripts(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "uat_test_plan":
        return generate_uat_test_plan(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "performance_test_plan":
        return generate_performance_test_plan(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "erp_test_automation":
        return generate_test_automation_scripts(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "test_completion_report":
        return generate_test_completion_report(business, erp_system, modules, company, company_size, industry)
    # ── Pillar 10: Data Migration ─────────────────────────────────────────────
    elif doc_type == "data_migration_strategy":
        return generate_data_migration_strategy(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "data_cleansing_mapping":
        return generate_data_cleansing_mapping(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "data_migration_runbook":
        return generate_data_migration_runbook(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "data_migration_test_results":
        return generate_data_migration_test_results(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "data_governance_policy":
        return generate_data_governance_policy(business, erp_system, modules, company, company_size, industry)
    # ── Pillar 11: Change & Training ──────────────────────────────────────────
    elif doc_type == "org_change_impact":
        return generate_org_change_impact(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "communication_plan":
        return generate_communication_plan(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "training_needs_analysis":
        return generate_training_needs_analysis(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "quick_reference_cards":
        return generate_quick_reference_cards(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "super_user_guide":
        return generate_super_user_guide(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "training_schedule":
        return generate_training_schedule(business, erp_system, modules, company, company_size, industry)
    # ── Pillar 12: Go-Live ────────────────────────────────────────────────────
    elif doc_type == "cutover_plan":
        return generate_cutover_plan(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "post_golive_support_model":
        return generate_post_golive_support_model(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "operations_runbook":
        return generate_operations_runbook(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "post_implementation_review":
        return generate_post_implementation_review(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "benefits_realisation":
        return generate_benefits_realisation(business, erp_system, modules, company, company_size, industry)
    # ── Pillar 13: Commercial ─────────────────────────────────────────────────
    elif doc_type == "statement_of_work":
        return generate_statement_of_work(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "project_proposal":
        return generate_project_proposal(business, erp_system, modules, company, company_size, industry)
    # ── Pillar 14: Security & Continuity ─────────────────────────────────────
    elif doc_type == "business_continuity_plan":
        return generate_business_continuity_plan(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "disaster_recovery_plan":
        return generate_disaster_recovery_plan(business, erp_system, modules, company, company_size, industry)
    # ── Pillars 15/16: Module FRDs and FDDs ──────────────────────────────────
    elif doc_type.startswith("frd_") and doc_type not in ("frd",) and doc_type in MODULE_DOC_MAP:
        module_name = MODULE_DOC_MAP[doc_type]["module"]
        return generate_module_frd(module_name, business, erp_system, modules, company, company_size, industry)
    elif doc_type.startswith("fdd_") and doc_type not in ("fdd",) and doc_type in MODULE_DOC_MAP:
        module_name = MODULE_DOC_MAP[doc_type]["module"]
        return generate_module_fdd(module_name, business, erp_system, modules, company, company_size, industry)
    # project_plan and data_migration have no AI call — return empty sentinel
    return None


def _get_template_content(doc_type: str, business: str, erp_system: str, modules: list,
                          company: str, company_size: str, industry: str, frd_content=None) -> dict:
    """Return template content for docs that normally use AI."""
    extra = {"frd_content": frd_content} if doc_type in ("fdd", "solution_blueprint") else {}
    return generate_template(doc_type, business, erp_system, modules, company, company_size, industry, extra)


def _build_file(doc_type: str, content: dict, erp_system: str, company: str,
                project: str, modules: list) -> str | None:
    """Pass content to the appropriate Word/Excel builder. Returns filename."""
    if doc_type == "frd":
        return create_frd_document(content, erp_system, company, project)
    elif doc_type == "fdd":
        return create_fdd_document(content, erp_system, company, project)
    elif doc_type == "solution_blueprint":
        return create_generic_document(content, "Solution_Blueprint", erp_system, company, project)
    elif doc_type == "technical_spec":
        return create_generic_document(content, "Technical_Specification", erp_system, company, project)
    elif doc_type == "training_manual_user":
        return create_training_manual(content, erp_system, company, project, "End User")
    elif doc_type == "training_manual_admin":
        return create_training_manual(content, erp_system, company, project, "Administrator")
    elif doc_type == "config_guide":
        return create_generic_document(content, "Configuration_Guide", erp_system, company, project)
    elif doc_type == "project_charter":
        return create_project_charter(content, erp_system, company, project)
    elif doc_type == "gap_analysis":
        return create_generic_document(content, "Gap_Analysis", erp_system, company, project)
    elif doc_type == "change_management":
        return create_generic_document(content, "Change_Management_Plan", erp_system, company, project)
    elif doc_type == "golive_checklist":
        return create_generic_document(content, "GoLive_Checklist", erp_system, company, project)
    elif doc_type == "project_plan":
        static = {"sections": {"project_timeline": {"phases": [], "go_live_date": "TBD"}}}
        return create_project_plan(static, erp_system, company, project)
    elif doc_type == "data_migration":
        return create_data_migration_template({}, erp_system, company, project, modules)
    elif doc_type == "gap_analysis_xl":
        return create_gap_analysis_workbook(content, erp_system, company, project)
    elif doc_type == "uat_scripts":
        return create_uat_workbook(content, erp_system, company, project)
    elif doc_type == "config_workbook":
        return create_config_workbook(content, erp_system, company, project)
    elif doc_type == "migration_plan":
        return create_generic_document(content, "Migration_Plan", erp_system, company, project)
    elif doc_type == "copilot_guide":
        return create_generic_document(content, "AI_Copilot_Guide", erp_system, company, project)
    elif doc_type == "hypercare_plan":
        return create_generic_document(content, "Hypercare_Plan", erp_system, company, project)
    elif doc_type == "consultation_report":
        return create_generic_document(content, "Consultation_Report", erp_system, company, project)
    elif doc_type == "d365_crm_guide":
        return create_generic_document(content, "D365_CRM_Blueprint", erp_system, company, project)
    elif doc_type == "d365_ccaas_guide":
        return create_generic_document(content, "D365_CCaaS_Guide", erp_system, company, project)
    elif doc_type == "copilot_agents_playbook":
        return create_generic_document(content, "Copilot_Agents_Playbook", erp_system, company, project)
    elif doc_type == "d365_ai_adoption":
        return create_generic_document(content, "D365_AI_Adoption_Plan", erp_system, company, project)
    elif doc_type == "d365_finance_blueprint":
        return create_generic_document(content, "D365_Finance_Blueprint", erp_system, company, project)
    # ── Vendor-Specific ERP Blueprints ────────────────────────────────────────
    elif doc_type == "sap_s4hana_finance_blueprint":
        return create_generic_document(content, "SAP_S4HANA_Finance_Blueprint", erp_system, company, project)
    elif doc_type == "sap_rise_migration_guide":
        return create_generic_document(content, "SAP_RISE_Migration_Guide", erp_system, company, project)
    elif doc_type == "sap_ai_companion_guide":
        return create_generic_document(content, "SAP_Joule_AI_Companion_Guide", erp_system, company, project)
    elif doc_type == "sap_grc_security_blueprint":
        return create_generic_document(content, "SAP_GRC_Security_Blueprint", erp_system, company, project)
    elif doc_type == "sap_scm_supply_chain_blueprint":
        return create_generic_document(content, "SAP_Supply_Chain_Blueprint", erp_system, company, project)
    elif doc_type == "sap_ecc_s4hana_assessment":
        return create_generic_document(content, "SAP_ECC_S4HANA_Assessment", erp_system, company, project)
    elif doc_type == "oracle_fusion_finance_blueprint":
        return create_generic_document(content, "Oracle_Fusion_Finance_Blueprint", erp_system, company, project)
    elif doc_type == "oracle_fusion_ai_guide":
        return create_generic_document(content, "Oracle_Fusion_AI_Guide", erp_system, company, project)
    elif doc_type == "oracle_ebs_migration_guide":
        return create_generic_document(content, "Oracle_EBS_Migration_Guide", erp_system, company, project)
    elif doc_type == "oracle_scm_blueprint":
        return create_generic_document(content, "Oracle_Fusion_SCM_Blueprint", erp_system, company, project)
    elif doc_type == "workday_financials_blueprint":
        return create_generic_document(content, "Workday_Financials_Blueprint", erp_system, company, project)
    elif doc_type == "workday_hcm_blueprint":
        return create_generic_document(content, "Workday_HCM_Payroll_Blueprint", erp_system, company, project)
    elif doc_type == "workday_ai_skills_guide":
        return create_generic_document(content, "Workday_AI_Skills_Cloud_Guide", erp_system, company, project)
    elif doc_type == "workday_integration_design":
        return create_generic_document(content, "Workday_Integration_Architecture_Guide", erp_system, company, project)
    elif doc_type == "netsuite_implementation_blueprint":
        return create_generic_document(content, "NetSuite_SuiteSuccess_Blueprint", erp_system, company, project)
    elif doc_type == "netsuite_ai_analytics_guide":
        return create_generic_document(content, "NetSuite_Analytics_AI_Guide", erp_system, company, project)
    elif doc_type == "manufacturing_erp_blueprint":
        return create_generic_document(content, "Manufacturing_ERP_Blueprint", erp_system, company, project)
    elif doc_type == "ifs_cloud_eam_blueprint":
        return create_generic_document(content, "IFS_Cloud_EAM_Blueprint", erp_system, company, project)
    elif doc_type == "erp_security_architecture":
        return create_generic_document(content, "ERP_Security_Architecture", erp_system, company, project)
    elif doc_type == "sap_setup_guide":
        return create_generic_document(content, "SAP_S4HANA_Setup_Configuration_Guide", erp_system, company, project)
    elif doc_type == "oracle_fusion_setup_guide":
        return create_generic_document(content, "Oracle_Fusion_Setup_Configuration_Guide", erp_system, company, project)
    elif doc_type == "workday_setup_guide":
        return create_generic_document(content, "Workday_Tenant_Setup_Guide", erp_system, company, project)
    elif doc_type == "netsuite_setup_guide":
        return create_generic_document(content, "NetSuite_Setup_Configuration_Guide", erp_system, company, project)
    elif doc_type == "d365_setup_guide":
        return create_generic_document(content, "D365_FO_Setup_Configuration_Guide", erp_system, company, project)
    elif doc_type == "manufacturing_erp_setup_guide":
        return create_generic_document(content, "Manufacturing_ERP_Setup_Guide", erp_system, company, project)
    elif doc_type == "module_setup_config":
        return create_generic_document(content, "Module_Setup_Config_Guide", erp_system, company, project)
    elif doc_type == "monetisation_playbook":
        return create_generic_document(content, "Monetisation_Playbook", erp_system, company, project)
    elif doc_type == "information_security_policy":
        return create_generic_document(content, "Information_Security_Policy_WISP", erp_system, company, project)
    # ── Pillar 18: Compliance & Security ─────────────────────────────────────
    elif doc_type == "compliance_assessment":
        return create_generic_document(content, "Compliance_Assessment_Multi_Framework", erp_system, company, project)
    elif doc_type == "gdpr_dpia":
        return create_generic_document(content, "GDPR_Data_Protection_Impact_Assessment", erp_system, company, project)
    elif doc_type == "soc2_readiness":
        return create_generic_document(content, "SOC2_Type_II_Readiness_Report", erp_system, company, project)
    elif doc_type == "iso27001_mapping":
        return create_generic_document(content, "ISO27001_Controls_Mapping", erp_system, company, project)
    elif doc_type == "pci_dss_review":
        return create_generic_document(content, "PCI_DSS_v4_Scope_Compliance_Review", erp_system, company, project)
    elif doc_type == "security_risk_register":
        return create_generic_document(content, "ERP_Security_Risk_Register", erp_system, company, project)
    # ── Pillar 6: Discovery & Strategy ───────────────────────────────────────
    elif doc_type == "business_case":
        return create_generic_document(content, "Business_Case", erp_system, company, project)
    elif doc_type == "vendor_evaluation":
        return create_generic_document(content, "Vendor_Evaluation_Report", erp_system, company, project)
    elif doc_type == "as_is_assessment":
        return create_generic_document(content, "As_Is_Assessment", erp_system, company, project)
    elif doc_type == "to_be_process_design":
        return create_generic_document(content, "To_Be_Process_Design", erp_system, company, project)
    elif doc_type == "stakeholder_register":
        return create_generic_document(content, "Stakeholder_Register", erp_system, company, project)
    # ── Pillar 7: Governance ──────────────────────────────────────────────────
    elif doc_type == "project_management_plan":
        return create_generic_document(content, "Project_Management_Plan", erp_system, company, project)
    elif doc_type == "raid_log_plan":
        return create_generic_document(content, "RAID_Log_Framework", erp_system, company, project)
    elif doc_type == "risk_register_plan":
        return create_generic_document(content, "Risk_Register", erp_system, company, project)
    elif doc_type == "steering_committee_pack":
        return create_generic_document(content, "Steering_Committee_Pack", erp_system, company, project)
    elif doc_type == "status_report_template":
        return create_generic_document(content, "Project_Status_Report", erp_system, company, project)
    # ── Pillar 8: Design ──────────────────────────────────────────────────────
    elif doc_type == "solution_architecture":
        return create_generic_document(content, "Solution_Architecture", erp_system, company, project)
    elif doc_type == "integration_design":
        return create_generic_document(content, "Integration_Design_Document", erp_system, company, project)
    elif doc_type == "data_architecture":
        return create_generic_document(content, "Data_Architecture_MDM", erp_system, company, project)
    elif doc_type == "reporting_analytics_design":
        return create_generic_document(content, "Reporting_Analytics_Design", erp_system, company, project)
    elif doc_type == "security_architecture_design":
        return create_generic_document(content, "Security_Architecture_Design", erp_system, company, project)
    elif doc_type == "workflow_approval_design":
        return create_generic_document(content, "Workflow_Approval_Design", erp_system, company, project)
    elif doc_type == "third_party_integration_spec":
        return create_generic_document(content, "Third_Party_Integration_Spec", erp_system, company, project)
    # ── Pillar 9: Build & Test ────────────────────────────────────────────────
    elif doc_type == "ricef_specification":
        return create_generic_document(content, "RICEF_Specification", erp_system, company, project)
    elif doc_type == "unit_test_plan":
        return create_generic_document(content, "Unit_Test_Plan", erp_system, company, project)
    elif doc_type == "master_test_strategy":
        return create_generic_document(content, "Master_Test_Strategy", erp_system, company, project)
    elif doc_type == "sit_plan":
        return create_generic_document(content, "SIT_Plan", erp_system, company, project)
    elif doc_type == "sit_test_scripts":
        return create_generic_document(content, "SIT_Test_Scripts", erp_system, company, project)
    elif doc_type == "uat_test_plan":
        return create_generic_document(content, "UAT_Test_Plan", erp_system, company, project)
    elif doc_type == "performance_test_plan":
        return create_generic_document(content, "Performance_Test_Plan", erp_system, company, project)
    elif doc_type == "erp_test_automation":
        return create_generic_document(content, "ERP_Test_Automation_Scripts", erp_system, company, project)
    elif doc_type == "test_completion_report":
        return create_generic_document(content, "Test_Completion_Report", erp_system, company, project)
    # ── Pillar 10: Data Migration ─────────────────────────────────────────────
    elif doc_type == "data_migration_strategy":
        return create_generic_document(content, "Data_Migration_Strategy", erp_system, company, project)
    elif doc_type == "data_cleansing_mapping":
        return create_generic_document(content, "Data_Cleansing_Mapping", erp_system, company, project)
    elif doc_type == "data_migration_runbook":
        return create_generic_document(content, "Data_Migration_Runbook", erp_system, company, project)
    elif doc_type == "data_migration_test_results":
        return create_generic_document(content, "Data_Migration_Test_Results", erp_system, company, project)
    elif doc_type == "data_governance_policy":
        return create_generic_document(content, "Data_Governance_Policy", erp_system, company, project)
    # ── Pillar 11: Change & Training ──────────────────────────────────────────
    elif doc_type == "org_change_impact":
        return create_generic_document(content, "Org_Change_Impact_Assessment", erp_system, company, project)
    elif doc_type == "communication_plan":
        return create_generic_document(content, "Communication_Plan", erp_system, company, project)
    elif doc_type == "training_needs_analysis":
        return create_generic_document(content, "Training_Needs_Analysis", erp_system, company, project)
    elif doc_type == "quick_reference_cards":
        return create_generic_document(content, "Quick_Reference_Cards", erp_system, company, project)
    elif doc_type == "super_user_guide":
        return create_generic_document(content, "Super_User_Programme_Guide", erp_system, company, project)
    elif doc_type == "training_schedule":
        return create_generic_document(content, "Training_Delivery_Schedule", erp_system, company, project)
    # ── Pillar 12: Go-Live ────────────────────────────────────────────────────
    elif doc_type == "cutover_plan":
        return create_generic_document(content, "Cutover_Plan", erp_system, company, project)
    elif doc_type == "post_golive_support_model":
        return create_generic_document(content, "Post_GoLive_Support_Model", erp_system, company, project)
    elif doc_type == "operations_runbook":
        return create_generic_document(content, "Operations_Runbook", erp_system, company, project)
    elif doc_type == "post_implementation_review":
        return create_generic_document(content, "Post_Implementation_Review", erp_system, company, project)
    elif doc_type == "benefits_realisation":
        return create_generic_document(content, "Benefits_Realisation_Plan", erp_system, company, project)
    # ── Pillar 13: Commercial ─────────────────────────────────────────────────
    elif doc_type == "statement_of_work":
        return create_generic_document(content, "Statement_of_Work", erp_system, company, project)
    elif doc_type == "project_proposal":
        return create_generic_document(content, "Project_Proposal", erp_system, company, project)
    # ── Pillar 14: Security & Continuity ─────────────────────────────────────
    elif doc_type == "business_continuity_plan":
        return create_generic_document(content, "Business_Continuity_Plan", erp_system, company, project)
    elif doc_type == "disaster_recovery_plan":
        return create_generic_document(content, "Disaster_Recovery_Plan", erp_system, company, project)
    # ── Pillars 15/16: Module FRDs and FDDs ──────────────────────────────────
    elif doc_type.startswith("frd_") and doc_type not in ("frd",) and doc_type in MODULE_DOC_MAP:
        module_label = MODULE_DOC_MAP[doc_type]["module"].replace(" ", "_").replace("&", "and").replace("/", "_")
        return create_frd_document(content, erp_system, company, project)
    elif doc_type.startswith("fdd_") and doc_type not in ("fdd",) and doc_type in MODULE_DOC_MAP:
        module_label = MODULE_DOC_MAP[doc_type]["module"].replace(" ", "_").replace("&", "and").replace("/", "_")
        return create_fdd_document(content, erp_system, company, project)
    # ── New Excel Workbooks ───────────────────────────────────────────────────
    elif doc_type == "raid_log_xl":
        return create_raid_log_workbook({}, erp_system, company, project)
    elif doc_type == "risk_register_xl":
        return create_risk_register_workbook({}, erp_system, company, project)
    elif doc_type == "access_control_matrix":
        return create_access_control_matrix({}, erp_system, company, project)
    elif doc_type == "sit_scripts_xl":
        return create_sit_scripts_workbook({}, erp_system, company, project)
    elif doc_type == "defect_log_xl":
        return create_defect_log_workbook({}, erp_system, company, project)
    return None


_NO_AI_TYPES = {
    "project_plan", "data_migration",
    "raid_log_xl", "risk_register_xl", "access_control_matrix",
    "sit_scripts_xl", "defect_log_xl",
}
_MAX_PARALLEL_WORKERS = 5


def _generate_one(
    job_id: str,
    doc_type: str,
    business: str,
    erp_system: str,
    modules: list,
    company: str,
    company_size: str,
    industry: str,
    project: str,
    use_template_flag: threading.Event,
    frd_content=None,
) -> tuple:
    """Generate one document. Returns (file_info_dict | None, raw_content | None).
    raw_content is only returned for 'frd' so the caller can pass it to FDD.
    All errors are caught and logged to the job; never raises."""
    doc_info = DOCUMENT_TYPES.get(doc_type, {})
    doc_name = doc_info.get("name", doc_type)
    mode_label = " [TEMPLATE]" if use_template_flag.is_set() else ""
    update_job(job_id, current_task=f"Generating{mode_label}: {doc_name}")

    try:
        content = None

        if doc_type in _NO_AI_TYPES:
            pass  # no content needed; builder uses static data
        elif use_template_flag.is_set():
            content = _get_template_content(
                doc_type, business, erp_system, modules,
                company, company_size, industry, frd_content
            )
        else:
            try:
                content = _get_ai_content(
                    doc_type, business, erp_system, modules,
                    company, company_size, industry, frd_content
                )
            except Exception as ai_err:
                use_template_flag.set()
                err_str = str(ai_err)
                if _is_auth_error(err_str):
                    msg = (
                        "⚠️ API key invalid — switching to Template Mode. "
                        "Documents will be generated as professional templates. "
                        "Enter a valid Anthropic API key to generate AI-personalised content."
                    )
                else:
                    msg = (
                        f"⚠️ AI generation failed ({type(ai_err).__name__}: {err_str[:120]}) "
                        "— switching to Template Mode for all remaining documents."
                    )
                with _jobs_lock:
                    _jobs[job_id]["errors"].append(msg)
                content = _get_template_content(
                    doc_type, business, erp_system, modules,
                    company, company_size, industry, frd_content
                )

        filename = _build_file(doc_type, content, erp_system, company, project, modules)
        if not filename:
            return None, None

        # Save content JSON alongside the file for preview and PDF generation (Word only)
        pdf_filename = None
        is_word_doc = filename.lower().endswith(".docx")
        if content and isinstance(content, dict) and is_word_doc:
            try:
                stem = filename.rsplit(".", 1)[0]
                content_path = OUTPUT_DIR / f"{stem}.content.json"
                with open(str(content_path), "w", encoding="utf-8") as fh:
                    json.dump(content, fh)
            except Exception:
                pass
            # Generate PDF alongside Word file
            try:
                from tools.pdf_generator import create_pdf_document
                pdf_filename = create_pdf_document(
                    content, doc_type, erp_system, company, project
                )
            except Exception:
                pass

        is_template = use_template_flag.is_set() and doc_type not in _NO_AI_TYPES
        file_info = {
            "filename": filename,
            "doc_type": doc_type,
            "doc_name": doc_name + (" [TEMPLATE]" if is_template else ""),
            "format": doc_info.get("format", "word"),
            "icon": doc_info.get("icon", "📄"),
            "size": _get_file_size(filename),
        }
        if pdf_filename:
            file_info["pdf_filename"] = pdf_filename
        return file_info, (content if doc_type == "frd" else None)

    except Exception as e:
        with _jobs_lock:
            _jobs[job_id]["errors"].append(f"Error generating {doc_name}: {e}")
        return None, None


def _build_documents(job_id: str, inputs: dict):
    """Parallel document generation with automatic template fallback on auth failure.

    All documents that have no dependencies run concurrently in a thread pool.
    FRD is generated first (sequentially) only when FDD is also requested,
    since FDD takes FRD content as input.
    """
    erp_system   = inputs.get("erp_system", "")
    modules      = inputs.get("modules", [])
    doc_types    = inputs.get("document_types", [])
    company      = inputs.get("company_name", "Client Company")
    company_size = inputs.get("company_size", "Mid-Market")
    industry     = inputs.get("industry", "General")
    business     = inputs.get("business_process", "")
    project      = inputs.get("project_name", f"{company} {erp_system} Implementation")

    OUTPUT_DIR.mkdir(exist_ok=True)
    update_job(job_id, total=len(doc_types), progress=0, current_task="Starting generation...")

    use_template_flag = threading.Event()
    frd_content = None

    def _submit_and_record(doc_type, frd_c=None):
        """Run _generate_one and immediately update job progress + files."""
        file_info, raw_content = _generate_one(
            job_id, doc_type, business, erp_system, modules,
            company, company_size, industry, project, use_template_flag, frd_c
        )
        with _jobs_lock:
            if file_info:
                _jobs[job_id]["files"].append(file_info)
            _jobs[job_id]["progress"] = _jobs[job_id].get("progress", 0) + 1
        return raw_content

    # ── Phase 1: FRD must finish before FDD / Solution Blueprint can start ──────
    # Both the FDD and the Solution Blueprint are richer when they can read the
    # generated FRD, so generate the FRD first whenever either is also requested.
    _frd_dependents = {"fdd", "solution_blueprint"}
    need_frd_first = "frd" in doc_types and bool(_frd_dependents & set(doc_types))
    if need_frd_first:
        frd_content = _submit_and_record("frd")
        parallel_types = [d for d in doc_types if d != "frd"]
    else:
        parallel_types = list(doc_types)

    # ── Phase 2: All remaining docs in parallel ─────────────────────────────────
    if parallel_types:
        workers = min(_MAX_PARALLEL_WORKERS, len(parallel_types))
        update_job(job_id, current_task=f"Generating {len(parallel_types)} documents in parallel...")
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {
                pool.submit(
                    _submit_and_record,
                    dt,
                    frd_content if dt in ("fdd", "solution_blueprint") else None,
                ): dt
                for dt in parallel_types
            }
            try:
                for future in as_completed(futures, timeout=360):
                    try:
                        future.result()
                    except Exception as e:
                        doc_type = futures[future]
                        doc_name = DOCUMENT_TYPES.get(doc_type, {}).get("name", doc_type)
                        with _jobs_lock:
                            _jobs[job_id]["errors"].append(f"Error generating {doc_name}: {e}")
            except TimeoutError:
                pending = [
                    DOCUMENT_TYPES.get(futures[f], {}).get("name", futures[f])
                    for f in futures if not f.done()
                ]
                with _jobs_lock:
                    _jobs[job_id]["errors"].append(
                        f"Generation timed out. These documents did not complete: {', '.join(pending)}"
                    )

    # ── Finish ──────────────────────────────────────────────────────────────────
    # Read state WITHOUT holding lock before calling complete/fail
    # (complete_job/fail_job each acquire _jobs_lock — calling them inside a
    #  with-_jobs_lock block causes a deadlock on non-reentrant threading.Lock)
    with _jobs_lock:
        job = _jobs.get(job_id, {})
        has_files  = bool(job.get("files"))
        has_errors = bool(job.get("errors"))

    if not has_files and has_errors:
        with _jobs_lock:
            if job_id in _jobs:
                _jobs[job_id]["status"] = "failed"
                _jobs[job_id]["completed_at"] = datetime.now().isoformat()
                _jobs[job_id]["progress"] = _jobs[job_id].get("total", 0)
        _persist_job(job_id)
    else:
        complete_job(job_id)  # acquires lock internally


def _get_file_size(filename: str) -> str:
    """Return human-readable file size."""
    filepath = OUTPUT_DIR / filename
    if filepath.exists():
        size_bytes = filepath.stat().st_size
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024*1024):.1f} MB"
    return "Unknown"
