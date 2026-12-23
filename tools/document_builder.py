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
    generate_frd, generate_fdd, generate_training_manual,
    generate_config_guide, generate_technical_spec,
    generate_project_charter, generate_gap_analysis,
    generate_uat_scripts, generate_change_management_plan,
    generate_golive_checklist,
    generate_migration_plan, generate_copilot_guide, generate_hypercare_plan,
    generate_consultation_report,
    generate_d365_crm_guide, generate_d365_ccaas_guide,
    generate_copilot_agents_playbook, generate_d365_ai_adoption,
    generate_d365_finance_blueprint,
)
from tools.template_generator import generate_template
from tools.word_generator import (
    create_frd_document, create_fdd_document, create_training_manual,
    create_project_charter, create_generic_document,
)
from tools.excel_generator import (
    create_project_plan, create_data_migration_template,
    create_gap_analysis_workbook, create_uat_workbook,
    create_config_workbook,
)

OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", ".tmp"))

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
        "category": "Enterprise",
    },
    "Microsoft Dynamics 365 F&O": {
        "modules": [
            "Finance", "Supply Chain Management", "Manufacturing",
            "Project Operations", "Human Resources", "Retail and Commerce",
            "Asset Management", "Transportation Management", "Warehouse Management",
            "Power Platform / Power Apps", "Customer Engagement (CE)",
            "Field Service", "Sales", "Marketing",
        ],
        "methodology": "Microsoft FastTrack",
        "icon": "🟦",
        "category": "Enterprise",
    },
    "Microsoft Dynamics 365 Business Central": {
        "modules": [
            "Financial Management", "Sales", "Purchasing", "Inventory Management",
            "Warehouse Management", "Manufacturing", "Project Management (Jobs)",
            "Service Management", "Human Resources", "Fixed Assets", "Cash Management",
            "Cost Accounting", "E-Commerce (Shopify)", "Power BI Analytics",
        ],
        "methodology": "Microsoft FastTrack for Business Central",
        "icon": "🟦",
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
        "category": "CCaaS",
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
        return _jobs.get(job_id, {}).copy()


def fail_job(job_id: str, error: str):
    with _jobs_lock:
        if job_id in _jobs:
            _jobs[job_id]["status"] = "failed"
            _jobs[job_id]["errors"].append(error)
            _jobs[job_id]["completed_at"] = datetime.now().isoformat()


def complete_job(job_id: str):
    with _jobs_lock:
        if job_id in _jobs:
            _jobs[job_id]["status"] = "completed"
            _jobs[job_id]["completed_at"] = datetime.now().isoformat()
            _jobs[job_id]["progress"] = _jobs[job_id]["total"]


# ─── Main Builder ─────────────────────────────────────────────────────────────

def build_documents_async(job_id: str, inputs: dict):
    """Run document generation in background thread."""
    thread = threading.Thread(
        target=_build_documents,
        args=(job_id, inputs),
        daemon=True
    )
    thread.start()


def _is_auth_error(err_str: str) -> bool:
    return (
        "401" in err_str
        or "authentication_error" in err_str
        or "invalid x-api-key" in err_str
        or "invalid_api_key" in err_str
        or "Could not resolve authentication" in err_str
    )


def _get_ai_content(doc_type: str, business: str, erp_system: str, modules: list,
                    company: str, company_size: str, industry: str, frd_content=None) -> dict:
    """Call the appropriate AI generator. Raises on any error."""
    if doc_type == "frd":
        return generate_frd(business, erp_system, modules, company, company_size, industry)
    elif doc_type == "fdd":
        return generate_fdd(business, erp_system, modules, company, company_size, industry, frd_content)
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
    # project_plan and data_migration have no AI call — return empty sentinel
    return None


def _get_template_content(doc_type: str, business: str, erp_system: str, modules: list,
                          company: str, company_size: str, industry: str, frd_content=None) -> dict:
    """Return template content for docs that normally use AI."""
    extra = {"frd_content": frd_content} if doc_type == "fdd" else {}
    return generate_template(doc_type, business, erp_system, modules, company, company_size, industry, extra)


def _build_file(doc_type: str, content: dict, erp_system: str, company: str,
                project: str, modules: list) -> str | None:
    """Pass content to the appropriate Word/Excel builder. Returns filename."""
    if doc_type == "frd":
        return create_frd_document(content, erp_system, company, project)
    elif doc_type == "fdd":
        return create_fdd_document(content, erp_system, company, project)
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
    return None


_NO_AI_TYPES = {"project_plan", "data_migration"}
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
                if _is_auth_error(str(ai_err)):
                    use_template_flag.set()
                    with _jobs_lock:
                        _jobs[job_id]["errors"].append(
                            "⚠️ API key invalid — switching to Template Mode. "
                            "Documents will be generated as professional templates. "
                            "Enter a valid Anthropic API key to generate AI-personalised content."
                        )
                    content = _get_template_content(
                        doc_type, business, erp_system, modules,
                        company, company_size, industry, frd_content
                    )
                else:
                    raise

        filename = _build_file(doc_type, content, erp_system, company, project, modules)
        if not filename:
            return None, None

        is_template = use_template_flag.is_set() and doc_type not in _NO_AI_TYPES
        file_info = {
            "filename": filename,
            "doc_type": doc_type,
            "doc_name": doc_name + (" [TEMPLATE]" if is_template else ""),
            "format": doc_info.get("format", "word"),
            "icon": doc_info.get("icon", "📄"),
            "size": _get_file_size(filename),
        }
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

    # ── Phase 1: FRD must finish before FDD can start ──────────────────────────
    need_frd_first = "frd" in doc_types and "fdd" in doc_types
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
                    frd_content if dt == "fdd" else None,
                ): dt
                for dt in parallel_types
            }
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    doc_type = futures[future]
                    doc_name = DOCUMENT_TYPES.get(doc_type, {}).get("name", doc_type)
                    with _jobs_lock:
                        _jobs[job_id]["errors"].append(f"Error generating {doc_name}: {e}")

    # ── Finish ──────────────────────────────────────────────────────────────────
    with _jobs_lock:
        job = _jobs.get(job_id, {})
        if not job.get("files") and job.get("errors"):
            _jobs[job_id]["status"] = "failed"
            _jobs[job_id]["completed_at"] = datetime.now().isoformat()
            _jobs[job_id]["progress"] = _jobs[job_id]["total"]
        else:
            complete_job(job_id)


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
