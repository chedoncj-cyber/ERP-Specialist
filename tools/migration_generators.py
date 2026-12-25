"""
ERP-to-ERP Migration document generators.
Generates 10 migration document types for any source → target ERP pair.
Covers all 12 × 11 = 132 possible ERP migration paths with all modules.
"""

from tools.ai_generator import _call_claude, _extract_json

# ── Deep ERP data for migration context ──────────────────────────────────────

ERP_MIGRATION_DATA = {
    "SAP S/4HANA": {
        "short": "SAP",
        "data_model": "Universal Journal (ACDOCA), SAP HANA in-memory, ABAP/X stack, New Asset Accounting",
        "key_objects": "Company Code, Chart of Accounts, Cost Center, Profit Center, Material Master, Business Partner (unified vendor/customer), WBS Element, Functional Location, Asset Master",
        "migration_tools": "SAP LTMC/LTMOM (Legacy Transfer Migration Cockpit), BAPI, IDOC, ABAP custom programs, SAP Data Services, SAP HANA SDI",
        "modules": "FI, CO, MM, SD, PP, PM, QM, HR/HCM (SuccessFactors), PS, SCM, SRM, EWM, TM",
        "methodology": "SAP Activate (Explore → Realize → Deploy → Run)",
        "strengths": "Deepest manufacturing/process industry functionality; best large enterprise TCO; ABAP extensibility",
    },
    "Microsoft Dynamics 365 F&O": {
        "short": "D365 F&O",
        "data_model": "Azure SQL Database, X++ object model, AOT (Application Object Tree), Dataverse integration",
        "key_objects": "Legal Entity, Chart of Accounts, Financial Dimension Framework, Vendor, Customer, Released Product, Worker, Project, Site/Warehouse",
        "migration_tools": "Data Management Framework (DMF), Data Entities, Azure Data Factory (ADF), DIXF, Power Platform Dataflows",
        "modules": "Finance, Supply Chain Management, Manufacturing, Commerce, HR, Project Operations, Field Service, Asset Management",
        "methodology": "Microsoft FastTrack / Success by Design (Initiate → Implement → Prepare → Operate)",
        "strengths": "Deepest Microsoft ecosystem integration; Power Platform extensibility; strong discrete manufacturing",
    },
    "Microsoft Dynamics 365 Business Central": {
        "short": "D365 BC",
        "data_model": "Azure SQL, AL (Application Language), Extension model, Business Central APIs",
        "key_objects": "Company, G/L Account, Customer, Vendor, Item, Resource, Job, Employee, Fixed Asset, Bank Account",
        "migration_tools": "RapidStart Services, Configuration Packages, Excel import/export, AL data upgrade codeunits, Dataverse sync",
        "modules": "Finance, Sales & Receivables, Purchasing, Inventory, Manufacturing, Projects, HR (basic), Service Management, Warehouse",
        "methodology": "Microsoft RapidStart / Success by Design",
        "strengths": "Best SMB ERP value; rapid deployment; deep Microsoft 365 integration; large ISV ecosystem",
    },
    "Microsoft Dynamics 365 CRM (Customer Engagement)": {
        "short": "D365 CE",
        "data_model": "Microsoft Dataverse (Common Data Service), Dynamics model-driven Power Apps",
        "key_objects": "Account, Contact, Lead, Opportunity, Case, Activity (Task/Email/Phone), Quote, Order, Invoice, Knowledge Article",
        "migration_tools": "Data Import Wizard, Power Platform Dataflows, Azure Data Factory, KingswaySoft, Scribe Insight",
        "modules": "Sales Hub, Customer Service Hub, Field Service, Marketing (Customer Insights - Journeys), Project Service Automation",
        "methodology": "Microsoft Success by Design",
        "strengths": "Native Microsoft 365/Teams integration; Copilot AI throughout; Power Platform extensibility",
    },
    "Microsoft Dynamics 365 Contact Centre (CCaaS)": {
        "short": "D365 CC",
        "data_model": "Microsoft Dataverse + Azure Communication Services + Nuance AI",
        "key_objects": "Queue, Agent, Conversation, Workstream, Case, Knowledge Article, Routing Rule, Escalation Path, Sentiment Score",
        "migration_tools": "Power Platform Dataflows, Omnichannel config export/import, REST API, Azure Logic Apps",
        "modules": "Voice Channel, Digital Messaging (Chat/SMS/Social), AI Insights, Supervisor Dashboard, Knowledge Management, IVR",
        "methodology": "Microsoft Success by Design + Nuance deployment methodology",
        "strengths": "Native Azure AI/Copilot; Teams-native agent experience; unified with D365 CE CRM",
    },
    "Oracle Fusion Cloud ERP": {
        "short": "Oracle Fusion",
        "data_model": "Oracle Cloud Infrastructure (OCI), Fusion Data Model, Oracle Analytics Cloud (OAC)",
        "key_objects": "Business Unit, Ledger, Chart of Accounts (COA), Legal Entity, Supplier, Customer, Asset Book, Cost Center, Project",
        "migration_tools": "FBDI (File-Based Data Import), ADFdi (ADF Desktop Integrator), Oracle Integration Cloud (OIC), SOAP/REST APIs, HDL (HCM Data Loader)",
        "modules": "Financials, Procurement, SCM, Manufacturing, HCM, Payroll, Project Management, EPM (Planning & Budgeting), Risk Management",
        "methodology": "Oracle Cloud Implementation Methodology (Oracle Unified Method / Rapid Implementation)",
        "strengths": "Best global multi-currency/multi-ledger; strongest financial controls; native EPM planning",
    },
    "Workday": {
        "short": "Workday",
        "data_model": "Workday object-oriented cloud (no traditional DB tables), Prism Analytics, Workday Extend",
        "key_objects": "Supervisory Organization, Cost Center, Company, Worker, Position, Compensation Grade/Plan, Supplier, Customer Account, Grant",
        "migration_tools": "EIB (Enterprise Interface Builder), iLoad templates, Workday Studio, REST/SOAP APIs, Workday Integration Cloud",
        "modules": "Financial Management, Human Capital Management (HCM), Payroll, Student (HE/Research), Recruiting, Learning, Planning (Adaptive), Expenses",
        "methodology": "Workday Deployment Methodology (WDM: Plan → Architect → Configure → Test → Deploy)",
        "strengths": "Best unified HCM+Finance; strongest workforce planning; unmatched HR analytics; continuous innovation releases",
    },
    "Oracle NetSuite": {
        "short": "NetSuite",
        "data_model": "SuiteCloud platform (Oracle infrastructure), SuiteAnalytics, SuiteCommerce",
        "key_objects": "Subsidiary, Account, Vendor, Customer, Item/Inventory, Employee, Project, Transaction, Class/Department/Location",
        "migration_tools": "CSV Import Tool, SuiteScript 2.x, SuiteTalk REST/SOAP, Boomi/MuleSoft connectors, OpenAir PSA",
        "modules": "Financial Management, Order Management, Inventory & Warehouse, Manufacturing (Basic), CRM, HR (SuitePeople), PSA (OpenAir), SuiteCommerce",
        "methodology": "SuiteSuccess (Industry Cloud for fast deployment)",
        "strengths": "Best true multi-subsidiary cloud ERP for mid-market; rapid deployment via SuiteSuccess; built-in e-commerce",
    },
    "Infor CloudSuite": {
        "short": "Infor",
        "data_model": "Multi-tenant Infor OS (Infor Operating Service), ION messaging bus, Landmark GTM framework",
        "key_objects": "Accounting Entity, Chart of Accounts, Vendor Group, Customer Group, Item, Payroll Group, HR Person, Asset",
        "migration_tools": "Infor ION API, Landmark CSV templates, Infor Data Lake (IDL), Ming.le document management, Infor d/EPM",
        "modules": "Financial Management, Supply Management, Demand Management, Manufacturing (SyteLine/LN), HR & Payroll (Lawson), Asset Management (EAM), CRM",
        "methodology": "Infor Deployment Methodology (IDM: Assess → Design → Configure → Deploy → Operate)",
        "strengths": "Deep industry verticals (healthcare, manufacturing, distribution); strong Lawson HR in public sector",
    },
    "Epicor ERP": {
        "short": "Epicor",
        "data_model": "Microsoft SQL Server, Epicor Service Connect, ICE (Intelligent Configuration Engine), Epicor Framework",
        "key_objects": "Company, Chart of Accounts, Supplier, Customer, Part Master, Employee, Project (WBS), Equipment, Job (Production Order)",
        "migration_tools": "Epicor DMT (Data Migration Tool), BAQ (Business Activity Queries), REST API, Integration Studio, Kinetic REST",
        "modules": "Financial Management, Supply Chain, Manufacturing (MES/Kinetic), HR & Payroll, Service Management, Field Service, Quality Management",
        "methodology": "Epicor Signature (Epicor's deployment methodology)",
        "strengths": "Best discrete/mixed-mode manufacturer mid-market; deep shop floor MES; strong job costing",
    },
    "Sage Intacct / Sage X3": {
        "short": "Sage",
        "data_model": "Sage Intacct: AWS cloud multi-entity; Sage X3: SQL Server / Progress database",
        "key_objects": "Entity/Site, Account (COA), Vendor, Customer, Item, Project, Employee, Fixed Asset, Statistical Account",
        "migration_tools": "Sage Intacct XML/CSV imports, Sage X3 Interim Import Tool, Sage Data & Analytics (SDA), REST API, Sage Integration Hub",
        "modules": "General Ledger, AP/AR/Cash Management, Fixed Assets, Inventory, Order Management, Projects (Intacct), Manufacturing (X3), Payroll (via integration)",
        "methodology": "Sage Implementation Methodology (AVP for X3; Intacct FastStart)",
        "strengths": "Best cloud financial management for professional services/nonprofits; strong multi-entity consolidation",
    },
    "IFS Cloud": {
        "short": "IFS",
        "data_model": "IFS Application Framework, Oracle Database / SQL Server, REST/SOAP APIs, IFS Connect",
        "key_objects": "Company, Chart of Accounts, Supplier, Customer, Part, Work Order, Person, Asset (Equipment), Project Activity, Serial Number",
        "migration_tools": "IFS Connect (integration framework), IFS Data Migration Workbench, REST Batch APIs, Crystal Reports exports, IFS Connect Adapters",
        "modules": "Financial Management, Supply Chain, Manufacturing (Discrete/Process), HR & Payroll, Asset Management (EAM), Field Service, Projects",
        "methodology": "IFS Implementation Methodology (IIM / FastStart)",
        "strengths": "Best asset/maintenance management; strongest field service; excellent aerospace & defence / utilities vertical depth",
    },
}

# ── All 20 ERP modules (used for scope definition) ────────────────────────────

ALL_ERP_MODULES = [
    "Finance & General Ledger",
    "Accounts Payable",
    "Accounts Receivable",
    "Fixed Assets",
    "Cash & Treasury Management",
    "Procurement & Purchasing",
    "Sales Order Management",
    "Inventory Management",
    "Warehouse Management",
    "Manufacturing & Production",
    "Human Resources / HCM",
    "Payroll",
    "Project Management",
    "Supply Chain Management",
    "Reporting & Analytics",
    "Security & Compliance",
    "CRM / Sales Automation",
    "Customer Service",
    "Quality Management",
    "Integration & APIs",
]

# ── Migration document types ───────────────────────────────────────────────────

MIGRATION_DOCUMENT_TYPES = {
    "migration_assessment":    {"name": "Migration Assessment Report",     "icon": "🔍"},
    "migration_process_map":   {"name": "Business Process Mapping",        "icon": "🗺️"},
    "migration_data_map":      {"name": "Data Migration Mapping",          "icon": "📋"},
    "migration_tech_spec":     {"name": "Technical Migration Specification","icon": "⚙️"},
    "migration_cutover_plan":  {"name": "Cutover Plan",                    "icon": "✂️"},
    "migration_parallel_run":  {"name": "Parallel Run Plan",               "icon": "⚖️"},
    "migration_training_plan": {"name": "Migration Training Plan",         "icon": "🎓"},
    "migration_post_support":  {"name": "Post-Migration Support Plan",     "icon": "🛡️"},
    "migration_risk_register": {"name": "Migration Risk Register",         "icon": "⚠️"},
    "migration_change_mgmt":   {"name": "Change Management Plan",          "icon": "🔄"},
}


# ── Shared helpers ─────────────────────────────────────────────────────────────

def _migration_system_prompt(from_erp: str, to_erp: str, modules: list,
                              company_name: str, company_size: str, industry: str) -> str:
    fr = ERP_MIGRATION_DATA.get(from_erp, {})
    to = ERP_MIGRATION_DATA.get(to_erp, {})
    return f"""You are a Senior ERP Migration Consultant with 20+ years of experience leading complex ERP-to-ERP replacements. You have personally led over 50 migrations including multiple {fr.get('short', from_erp)} → {to.get('short', to_erp)} projects.

PROJECT CONTEXT:
- Client: {company_name} ({company_size}, {industry} industry)
- Migration: {from_erp} → {to_erp}
- Modules in scope ({len(modules)}): {', '.join(modules)}

SOURCE SYSTEM — {from_erp}:
- Architecture: {fr.get('data_model', 'Standard ERP')}
- Core Objects: {fr.get('key_objects', 'Standard ERP objects')}
- Extract Tools: {fr.get('migration_tools', 'Standard export tools')}
- Modules Available: {fr.get('modules', 'Standard modules')}
- Methodology: {fr.get('methodology', 'Standard')}

TARGET SYSTEM — {to_erp}:
- Architecture: {to.get('data_model', 'Standard ERP')}
- Core Objects: {to.get('key_objects', 'Standard ERP objects')}
- Load Tools: {to.get('migration_tools', 'Standard import tools')}
- Modules Available: {to.get('modules', 'Standard modules')}
- Methodology: {to.get('methodology', 'Standard')}
- Key Strengths: {to.get('strengths', 'Standard ERP strengths')}

MANDATE:
1. Be SPECIFIC to this exact {from_erp} → {to_erp} migration path — name actual objects, transaction codes, field names from both systems
2. Cover ALL {len(modules)} in-scope modules comprehensively: {', '.join(modules)}
3. Where objects differ between systems, provide explicit transformation / mapping rules
4. Include realistic effort estimates (days/hours), risk ratings (H/M/L), and owners (by role) for all activities
5. Write deliverable-quality content that a migration team can use on day one
6. Identify the specific risks unique to the {from_erp} → {to_erp} migration path
7. Reference vendor-recommended tooling (LTMC, DMF, FBDI, EIB, etc.) explicitly
8. For every module in scope, provide module-specific migration guidance — do not use generic placeholders
"""


def _gen(from_erp: str, to_erp: str, modules: list, company_name: str,
         company_size: str, industry: str, prompt: str, max_tokens: int = 8192) -> dict:
    sys_prompt = _migration_system_prompt(from_erp, to_erp, modules, company_name, company_size, industry)
    return _extract_json(_call_claude(sys_prompt, prompt, max_tokens=max_tokens))


# ── 10 Migration Document Generators ─────────────────────────────────────────

def generate_migration_assessment(from_erp, to_erp, modules, company_name, company_size, industry):
    prompt = f"""Generate a comprehensive ERP Migration Assessment Report for the {from_erp} → {to_erp} migration at {company_name}.

Return valid JSON:
{{
  "executive_summary": "...",
  "migration_drivers": ["top 5 business reasons for migrating"],
  "current_state": {{
    "erp_system": "{from_erp}",
    "modules_live": {modules},
    "customisations": [{{"module": "...", "customisation": "...", "complexity": "High/Med/Low", "replicable_in_target": true}}],
    "integrations": [{{"system": "...", "type": "...", "frequency": "...", "migration_action": "Rebuild/Retain/Decommission"}}],
    "data_volumes": [{{"object": "...", "approx_records": 0, "years_of_history": 0}}],
    "pain_points": ["specific pain points in {from_erp} driving migration"]
  }},
  "target_state": {{
    "erp_system": "{to_erp}",
    "modules_target": {modules},
    "oob_coverage": [{{"module": "...", "oob_feature": "...", "addresses_pain": "..."}}],
    "gaps": [{{"gap": "...", "severity": "High/Med/Low", "resolution": "Config/Custom/3rd-party/Accept"}}],
    "new_capabilities": ["capabilities gained in {to_erp} not available in {from_erp}"]
  }},
  "readiness_assessment": {{
    "overall_rag": "Red/Amber/Green",
    "data_quality": {{"rag": "R/A/G", "issues": ["specific data quality issues by module"]}},
    "process_readiness": {{"rag": "R/A/G", "issues": ["process gaps requiring redesign"]}},
    "technical_readiness": {{"rag": "R/A/G", "issues": ["technical blockers"]}},
    "people_readiness": {{"rag": "R/A/G", "issues": ["change resistance, skills gaps"]}}
  }},
  "scope_summary": {{
    "modules_in_scope": {modules},
    "modules_out_of_scope": [],
    "data_objects_to_migrate": ["one per module in scope"],
    "estimated_total_records": 0,
    "cutover_complexity": "High/Medium/Low",
    "recommended_migration_strategy": "Big Bang / Phased / Parallel Run",
    "estimated_project_duration_weeks": 0
  }},
  "phased_approach": [
    {{"phase": "Phase 1", "scope": "...", "modules": ["..."], "duration_weeks": 0, "dependencies": ["..."]}}
  ],
  "effort_estimate": {{
    "discovery_days": 0,
    "data_mapping_days": 0,
    "data_cleansing_days": 0,
    "technical_migration_days": 0,
    "testing_days": 0,
    "cutover_days": 0,
    "total_days": 0,
    "recommended_team": [{{"role": "...", "fte": 0.0, "phase": "..."}}]
  }},
  "top_risks": [
    {{"risk_id": "R-001", "risk": "...", "likelihood": "H/M/L", "impact": "H/M/L", "mitigation": "..."}}
  ],
  "key_decisions": [{{"decision": "...", "owner": "...", "deadline": "...", "options": ["..."]}}],
  "recommendations": ["top 5 actionable recommendations"],
  "next_steps": [{{"action": "...", "owner": "...", "timeline": "...", "deliverable": "..."}}]
}}"""
    return _gen(from_erp, to_erp, modules, company_name, company_size, industry, prompt)


def generate_migration_process_map(from_erp, to_erp, modules, company_name, company_size, industry):
    prompt = f"""Generate a detailed Business Process Mapping document for the {from_erp} → {to_erp} migration at {company_name}.
Map EVERY module in scope: {', '.join(modules)}.

Return valid JSON:
{{
  "document_purpose": "...",
  "methodology": "...",
  "process_maps": [
    {{
      "module": "module name from: {', '.join(modules)}",
      "process_area": "e.g. Procure-to-Pay",
      "source": {{
        "erp": "{from_erp}",
        "process_name": "...",
        "transaction_codes_or_paths": ["exact codes/menus in {from_erp}"],
        "process_steps": ["step 1", "step 2"],
        "key_fields": ["field names"],
        "automation_level": "Manual/Semi/Full"
      }},
      "target": {{
        "erp": "{to_erp}",
        "process_name": "...",
        "transaction_codes_or_paths": ["exact codes/menus in {to_erp}"],
        "process_steps": ["step 1", "step 2"],
        "key_fields": ["corresponding field names"],
        "automation_level": "Manual/Semi/Full"
      }},
      "delta": {{
        "process_changes": ["what changes between source and target"],
        "new_capabilities": ["OOB gains in {to_erp}"],
        "lost_capabilities": ["capabilities lost from {from_erp}"],
        "reengineering_required": true,
        "reengineering_effort_days": 0
      }},
      "fit_classification": "Green/Amber/Red",
      "config_actions": ["configuration needed in {to_erp}"]
    }}
  ],
  "summary": {{
    "total_processes": 0,
    "green": 0,
    "amber": 0,
    "red": 0,
    "total_reengineering_days": 0
  }},
  "quick_wins": ["process improvements available immediately in {to_erp}"],
  "training_implications": ["processes requiring significant retraining"],
  "configuration_register": [{{"module": "...", "config_item": "...", "effort_days": 0, "owner": "..."}}]
}}"""
    return _gen(from_erp, to_erp, modules, company_name, company_size, industry, prompt)


def generate_migration_data_map(from_erp, to_erp, modules, company_name, company_size, industry):
    prompt = f"""Generate a comprehensive Data Migration Mapping document for the {from_erp} → {to_erp} migration at {company_name}.
Cover ALL modules in scope: {', '.join(modules)}. Include every data object per module.

Return valid JSON:
{{
  "document_purpose": "...",
  "migration_scope_summary": "...",
  "data_objects": [
    {{
      "module": "module name",
      "object_name": "e.g. Chart of Accounts",
      "source_entity": "exact {from_erp} table/object name",
      "target_entity": "exact {to_erp} table/object name",
      "migration_type": "Master Data / Transactional / Configuration / Historical",
      "volume_estimate": "approx record count",
      "migration_method": "LTMC/DMF/FBDI/EIB/CSV/API/Manual",
      "open_balances_required": true,
      "historical_data_years": 0,
      "field_mappings": [
        {{
          "source_field": "field name in {from_erp}",
          "source_type": "data type",
          "target_field": "field name in {to_erp}",
          "target_type": "data type",
          "transformation": "Direct / Lookup / Concat / Split / Derive / Default / Discard",
          "transformation_logic": "e.g. CONCAT(first, ' ', last) or lookup table name",
          "mandatory": true,
          "validation": "..."
        }}
      ],
      "data_cleansing": ["specific cleansing steps required"],
      "dependencies": ["objects that must load before this one"],
      "load_sequence": 0,
      "delta_migration_required": true,
      "reconciliation_method": "..."
    }}
  ],
  "data_quality_rules": [
    {{"rule_id": "DQ-001", "rule": "...", "applies_to": "...", "action": "Reject/Default/Warn"}}
  ],
  "load_sequence": [{{"seq": 1, "object": "...", "rationale": "..."}}],
  "legacy_archival": {{
    "archive_recommended": true,
    "archive_years": 0,
    "archive_method": "...",
    "regulatory_requirement": "..."
  }},
  "reconciliation_approach": "...",
  "sign_off_criteria": [{{"object": "...", "criterion": "...", "threshold": "..."}}]
}}"""
    return _gen(from_erp, to_erp, modules, company_name, company_size, industry, prompt)


def generate_migration_tech_spec(from_erp, to_erp, modules, company_name, company_size, industry):
    prompt = f"""Generate a Technical Migration Specification for the {from_erp} → {to_erp} migration at {company_name}.

Return valid JSON:
{{
  "document_purpose": "...",
  "architecture": {{
    "landscape_description": "...",
    "source_connectivity": "how to extract from {from_erp}",
    "target_connectivity": "how to load into {to_erp}",
    "middleware": "recommended ETL/middleware",
    "staging_design": "staging DB/environment design",
    "network_requirements": ["VPN, firewall, bandwidth"],
    "security": ["encryption, access control, audit"]
  }},
  "extraction": {{
    "method": "BAPI/API/DB query/CSV/etc from {from_erp}",
    "sequence": ["ordered extraction steps"],
    "delta_capture": "how to capture changes between migration runs",
    "scripts": [{{"object": "...", "tool": "...", "script_type": "...", "runtime_est": "..."}}]
  }},
  "transformation": {{
    "engine": "ABAP/Python/SSIS/ADF/etc",
    "key_transforms": [{{"from_field": "...", "to_field": "...", "logic": "...", "complexity": "Low/Med/High"}}],
    "code_mapping": [{{"source_set": "...", "target_set": "...", "rows": 0}}],
    "currency_handling": "...",
    "date_handling": "...",
    "null_handling": "..."
  }},
  "load": {{
    "method": "exact tool for {to_erp} (LTMC/DMF/FBDI/EIB/etc)",
    "sequence": ["ordered load steps"],
    "error_handling": "...",
    "rollback_procedure": "...",
    "reconciliation": [{{"object": "...", "source_query": "...", "target_query": "..."}}]
  }},
  "environments": [
    {{"name": "DEV/SIT/UAT/PROD", "purpose": "...", "migration_cycles": ["Cycle 1", "Cycle 2"]}}
  ],
  "migration_cycles": [
    {{"cycle": "Cycle 1", "scope": "...", "date": "...", "go_no_go": ["criteria"]}}
  ],
  "nfr": {{
    "throughput_target": "X records/hour",
    "downtime_window": "X hours for final cutover",
    "total_data_volume_gb": 0,
    "parallel_processing": true
  }},
  "technical_risks": [{{"risk": "...", "likelihood": "H/M/L", "mitigation": "..."}}]
}}"""
    return _gen(from_erp, to_erp, modules, company_name, company_size, industry, prompt)


def generate_migration_cutover_plan(from_erp, to_erp, modules, company_name, company_size, industry):
    prompt = f"""Generate a detailed Cutover Plan for the {from_erp} → {to_erp} migration at {company_name}.
Cover all modules: {', '.join(modules)}.

Return valid JSON:
{{
  "document_purpose": "...",
  "strategy": {{
    "approach": "Big Bang / Phased",
    "go_live_date_placeholder": "DD-MMM-YYYY",
    "cutover_window_start": "Friday HH:MM",
    "cutover_window_end": "Monday HH:MM",
    "total_hours": 0,
    "rollback_decision_point": "...",
    "rollback_time_estimate": "X hours"
  }},
  "pre_cutover_checklist": [
    {{"id": "PC-001", "task": "...", "owner": "Role", "due_days_before": 0, "dependency": "..."}}
  ],
  "cutover_runbook": [
    {{
      "seq": 1,
      "activity": "...",
      "owner": "Role",
      "system": "{from_erp} / {to_erp} / Both",
      "duration_hours": 0.0,
      "cumulative_hours": 0.0,
      "go_no_go_checkpoint": false,
      "rollback_if_fail": "..."
    }}
  ],
  "data_load_sequence": [
    {{"step": 1, "object": "...", "tool": "...", "owner": "...", "hours": 0.0, "validation": "..."}}
  ],
  "system_freeze": {{
    "source_freeze_datetime": "...",
    "freeze_exceptions": ["transactions allowed during freeze"],
    "user_communication": "..."
  }},
  "go_no_go_criteria": [
    {{"criterion": "...", "threshold": "...", "owner": "...", "assessment_time": "..."}}
  ],
  "hypercare": {{
    "weeks": 0,
    "support_model": "...",
    "escalation": ["L1 → L2 → L3"],
    "daily_standup": "..."
  }},
  "stakeholder_comms": [
    {{"audience": "...", "message": "...", "channel": "...", "timing": "..."}}
  ],
  "rollback_plan": {{
    "trigger_criteria": ["conditions triggering rollback"],
    "steps": [{{"step": 1, "action": "...", "owner": "...", "hours": 0.0}}],
    "data_recovery": "...",
    "comms_on_rollback": "..."
  }}
}}"""
    return _gen(from_erp, to_erp, modules, company_name, company_size, industry, prompt)


def generate_migration_parallel_run(from_erp, to_erp, modules, company_name, company_size, industry):
    prompt = f"""Generate a Parallel Run Plan for the {from_erp} → {to_erp} migration at {company_name}.

Return valid JSON:
{{
  "document_purpose": "...",
  "rationale": "why parallel run is recommended for this {from_erp} → {to_erp} path",
  "parameters": {{
    "duration_weeks": 0,
    "start_placeholder": "...",
    "end_placeholder": "...",
    "modules_in_parallel": {modules},
    "transactions_both_systems": ["transaction types run in both"],
    "transactions_target_only": ["transactions run only in {to_erp}"],
    "dual_entry_management": "how duplicate entry will be managed"
  }},
  "reconciliation": {{
    "frequency": "Daily / Weekly",
    "points": [
      {{
        "area": "module/process",
        "source_report": "report in {from_erp}",
        "target_report": "report in {to_erp}",
        "tolerance_pct": 0.0,
        "owner": "Role",
        "escalation": "..."
      }}
    ],
    "sign_off_process": "..."
  }},
  "resources": {{
    "extra_fte": 0.0,
    "overtime_days": 0,
    "pre_training": ["training required before parallel run"],
    "it_support": "..."
  }},
  "risks": [{{"risk": "...", "mitigation": "..."}}],
  "exit_criteria": [{{"criterion": "...", "measure": "...", "threshold": "...", "owner": "..."}}],
  "daily_schedule": [{{"time": "HH:MM", "activity": "...", "system": "source/target/both", "owner": "..."}}],
  "issue_process": {{
    "tool": "...",
    "severity": [{{"level": "P1", "definition": "...", "response_hours": 0}}],
    "daily_review": "...",
    "escalation": [{{"level": "...", "trigger": "...", "escalate_to": "..."}}]
  }}
}}"""
    return _gen(from_erp, to_erp, modules, company_name, company_size, industry, prompt)


def generate_migration_training_plan(from_erp, to_erp, modules, company_name, company_size, industry):
    prompt = f"""Generate a Migration Training Plan for transitioning users from {from_erp} to {to_erp} at {company_name}.
Cover ALL modules: {', '.join(modules)}.

Return valid JSON:
{{
  "document_purpose": "...",
  "strategy": {{
    "approach": "Train-the-Trainer / Direct / Blended",
    "rationale": "...",
    "total_users": 0,
    "timeline_weeks": 0
  }},
  "audience_analysis": [
    {{
      "role": "...",
      "current_proficiency": "Expert/Intermediate/Basic in {from_erp}",
      "modules_affected": ["list"],
      "user_count": 0,
      "priority": "High/Med/Low",
      "key_process_changes": ["what changes for this role going to {to_erp}"]
    }}
  ],
  "curriculum": [
    {{
      "module": "module from: {', '.join(modules)}",
      "course_title": "...",
      "audience": ["roles"],
      "delivery": "Classroom/eLearning/On-the-job/Virtual",
      "duration_hours": 0,
      "outline": ["Topic 1", "Topic 2"],
      "from_erp_comparison": "how this differs from {from_erp}",
      "exercises": ["exercise descriptions"],
      "assessment": "Quiz/Practical/Sign-off"
    }}
  ],
  "super_user_programme": {{
    "per_module": 0,
    "extra_training_days": 0,
    "responsibilities": ["..."],
    "ongoing_role": "..."
  }},
  "training_environment": {{
    "type": "sandbox/training client",
    "data": "anonymised production data",
    "setup_lead_time_weeks": 0,
    "access_period": "X weeks before go-live"
  }},
  "schedule": [
    {{"week": "Week 1", "audience": "...", "modules": ["..."], "trainer": "Internal/Partner/Vendor", "location": "On-site/Virtual"}}
  ],
  "readiness": {{
    "pre_assessment": "...",
    "post_assessment": "...",
    "pass_threshold_pct": 0,
    "remedial_plan": "...",
    "go_live_sign_off": "..."
  }},
  "change_impact": [
    {{"role": "...", "impact": "High/Med/Low", "key_changes": ["..."], "support": "..."}}
  ]
}}"""
    return _gen(from_erp, to_erp, modules, company_name, company_size, industry, prompt)


def generate_migration_post_support(from_erp, to_erp, modules, company_name, company_size, industry):
    prompt = f"""Generate a Post-Migration Support Plan for the {from_erp} → {to_erp} migration at {company_name}.

Return valid JSON:
{{
  "document_purpose": "...",
  "support_model": {{
    "hypercare_weeks": 0,
    "stabilisation_weeks": 0,
    "steady_state_date": "...",
    "team": [{{"role": "...", "fte": 0.0, "responsibilities": ["..."]}}]
  }},
  "hypercare_schedule": [
    {{
      "week": "Week 1",
      "daily_activities": ["..."],
      "weekly_activities": ["..."],
      "metrics_to_monitor": ["..."],
      "escalation_criteria": ["..."]
    }}
  ],
  "issue_management": {{
    "tracker": "...",
    "severity": [{{"level": "P1/P2/P3/P4", "definition": "...", "sla_hours": 0}}],
    "known_issues_at_go_live": [{{"issue": "...", "workaround": "...", "fix_eta": "..."}}],
    "triage_process": "..."
  }},
  "legacy_decommission": {{
    "decommission_date": "...",
    "archival_plan": "...",
    "licences_to_cancel": ["...", "..."],
    "infrastructure_to_retire": ["..."],
    "read_only_period_months": 0
  }},
  "performance_monitoring": {{
    "kpis": [{{"kpi": "...", "baseline": "...", "target": "...", "method": "..."}}],
    "reporting_frequency": "...",
    "review_cadence": "...",
    "escalation": "..."
  }},
  "lessons_learned": {{
    "retrospective_timing": "X weeks post go-live",
    "participants": ["..."],
    "areas": ["Data quality", "Training effectiveness", "Cutover execution", "System performance"]
  }},
  "continuous_improvement": [{{"area": "...", "recommendation": "...", "owner": "...", "timeline": "..."}}],
  "vendor_contacts": [{{"vendor": "{to_erp}", "tier": "...", "method": "...", "sla": "..."}}]
}}"""
    return _gen(from_erp, to_erp, modules, company_name, company_size, industry, prompt)


def generate_migration_risk_register(from_erp, to_erp, modules, company_name, company_size, industry):
    prompt = f"""Generate a comprehensive Migration Risk Register for the {from_erp} → {to_erp} migration at {company_name}.
Include 20+ risks specific to this ERP pairing across ALL modules: {', '.join(modules)}.

Return valid JSON:
{{
  "document_purpose": "...",
  "methodology": "Risk Score = Likelihood (1-5) × Impact (1-5). Red ≥ 15, Amber 8-14, Green < 8.",
  "risks": [
    {{
      "id": "R-001",
      "category": "Data/Technical/Process/People/Vendor/Commercial/Compliance",
      "module": "module name or All",
      "description": "...",
      "root_cause": "...",
      "consequence": "...",
      "likelihood": 0,
      "impact": 0,
      "score": 0,
      "rating": "Red/Amber/Green",
      "owner": "Role",
      "mitigations": ["action 1", "action 2"],
      "contingency": "what to do if risk materialises",
      "residual_likelihood": 0,
      "residual_impact": 0,
      "residual_score": 0,
      "status": "Open"
    }}
  ],
  "summary": {{
    "total": 0,
    "red": 0,
    "amber": 0,
    "green": 0,
    "top_3": ["R-001", "R-002", "R-003"]
  }},
  "path_specific_risks": ["narrative of top risks unique to {from_erp} → {to_erp}"],
  "assumptions": [{{"id": "A-001", "assumption": "...", "owner": "...", "if_wrong": "...", "review_date": "..."}}],
  "issues": [{{"id": "I-001", "issue": "...", "raised_by": "...", "owner": "...", "resolution": "...", "status": "Open/Closed"}}]
}}"""
    return _gen(from_erp, to_erp, modules, company_name, company_size, industry, prompt)


def generate_migration_change_mgmt(from_erp, to_erp, modules, company_name, company_size, industry):
    prompt = f"""Generate a Change Management Plan for the {from_erp} → {to_erp} ERP replacement at {company_name}.

Return valid JSON:
{{
  "document_purpose": "...",
  "change_vision": {{
    "statement": "...",
    "case_for_change": ["top 5 reasons for migrating from {from_erp} to {to_erp}"],
    "benefits": [{{"benefit": "...", "measure": "...", "target": "...", "timeline": "..."}}]
  }},
  "stakeholder_analysis": [
    {{
      "group": "...",
      "size": 0,
      "current_erp_usage": "Heavy/Moderate/Light user of {from_erp}",
      "impact": "High/Med/Low",
      "resistance_risk": "High/Med/Low",
      "resistance_reason": "...",
      "engagement_strategy": "...",
      "champion_identified": true
    }}
  ],
  "communication_plan": [
    {{
      "message": "...",
      "audience": "...",
      "channel": "Email/Town Hall/Training/Intranet/Manager Briefing",
      "timing": "...",
      "owner": "...",
      "frequency": "One-off/Weekly/Monthly"
    }}
  ],
  "resistance_management": {{
    "anticipated_resistance": ["..."],
    "mitigations": ["..."],
    "quick_wins": ["features in {to_erp} users will love immediately vs {from_erp}"]
  }},
  "change_network": {{
    "exec_sponsor": "Role",
    "change_manager": "Role",
    "champions": [{{"dept": "...", "role": "...", "responsibilities": ["..."]}}],
    "super_users": [{{"module": "...", "count": 0, "selection_criteria": ["..."]}}]
  }},
  "readiness_assessment": {{
    "pre_migration_weeks_before": 0,
    "post_go_live_weeks_after": 0,
    "dimensions": ["Awareness", "Understanding", "Willingness", "Ability"],
    "target_score": "X% green before go-live"
  }},
  "sustainment": {{
    "post_go_live_weeks": 0,
    "feedback_mechanism": "...",
    "continuous_improvement": "...",
    "benefits_tracking": "..."
  }}
}}"""
    return _gen(from_erp, to_erp, modules, company_name, company_size, industry, prompt)


# ── Dispatcher ────────────────────────────────────────────────────────────────

MIGRATION_GENERATOR_MAP = {
    "migration_assessment":    generate_migration_assessment,
    "migration_process_map":   generate_migration_process_map,
    "migration_data_map":      generate_migration_data_map,
    "migration_tech_spec":     generate_migration_tech_spec,
    "migration_cutover_plan":  generate_migration_cutover_plan,
    "migration_parallel_run":  generate_migration_parallel_run,
    "migration_training_plan": generate_migration_training_plan,
    "migration_post_support":  generate_migration_post_support,
    "migration_risk_register": generate_migration_risk_register,
    "migration_change_mgmt":   generate_migration_change_mgmt,
}


def generate_migration_document(doc_type: str, from_erp: str, to_erp: str, modules: list,
                                 company_name: str, company_size: str, industry: str,
                                 business_process: str = "") -> dict:
    """Dispatch to the correct generator for a migration document type."""
    fn = MIGRATION_GENERATOR_MAP.get(doc_type)
    if not fn:
        raise ValueError(f"Unknown migration document type: {doc_type}")
    return fn(from_erp, to_erp, modules, company_name, company_size, industry)
