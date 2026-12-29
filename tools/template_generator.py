"""
Template-based document content generator.
Produces the same JSON structure as ai_generator.py but without any Claude API call.
Used automatically when the Anthropic API key is missing or invalid.
Documents are labelled [TEMPLATE MODE] — content is structured but not AI-personalised.
"""

from datetime import datetime, timedelta

DATE = datetime.now().strftime("%B %d, %Y")
YEAR = datetime.now().year


def _modules_str(modules: list) -> str:
    return ", ".join(modules) if modules else "General ERP Modules"


def _req_id(prefix: str, n: int) -> str:
    return f"{prefix}-{n:03d}"


def _phases(erp: str) -> list:
    """Return standard implementation phases for the ERP."""
    methods = {
        "SAP S/4HANA":    ["Discover", "Prepare", "Explore", "Realize", "Deploy", "Run"],
        "Microsoft Dynamics 365 F&O": ["Initiate", "Design", "Build", "Test", "Deploy", "Operate"],
        "Microsoft Dynamics 365 Business Central": ["Initiate", "Analyse", "Build", "Test", "Deploy", "Operate"],
        "Oracle Fusion Cloud ERP": ["Inception", "Elaboration", "Construction", "Transition", "Production"],
        "Workday": ["Plan", "Architect", "Configure & Prototype", "Test", "Deploy"],
        "Oracle NetSuite": ["Discover", "Prepare", "Build", "Test", "Deploy", "Operate"],
    }
    return methods.get(erp, ["Initiate", "Plan", "Design", "Build", "Test", "Deploy", "Operate"])


def generate_frd_template(business_process, erp_system, modules, company_name, company_size, industry):
    reqs = []
    for i, mod in enumerate(modules or ["Financial Management"], 1):
        reqs.append({
            "module": mod,
            "requirement_id": _req_id("FR", i),
            "title": f"{mod} — Core Business Process Configuration",
            "description": f"Configure {erp_system} {mod} to support {company_name}'s standard {industry} business processes including standard workflows, approvals, and reporting.",
            "business_justification": f"Required to support core {mod} operations within {company_name}'s {industry} environment.",
            "priority": "Must Have",
            "type": "Standard Config",
            "oob_mapping": f"{erp_system} standard {mod} configuration",
            "acceptance_criteria": f"{mod} processes execute end-to-end without errors; reports produce accurate output.",
        })
        reqs.append({
            "module": mod,
            "requirement_id": _req_id("FR", 100 + i),
            "title": f"{mod} — Reporting & Analytics",
            "description": f"Standard {mod} reports and dashboards configured for {company_name} management and operational users.",
            "business_justification": "Management visibility and compliance reporting required.",
            "priority": "Must Have",
            "type": "Standard Config",
            "oob_mapping": f"{erp_system} standard {mod} report library",
            "acceptance_criteria": "All standard reports run successfully with correct data.",
        })

    return {
        "document_title": "Functional Requirements Document",
        "project_name": f"{company_name} {erp_system} Implementation",
        "version": "1.0 [TEMPLATE MODE]",
        "sections": {
            "executive_summary": {
                "content": (
                    f"This Functional Requirements Document (FRD) defines the business requirements for the "
                    f"{erp_system} implementation at {company_name}, a {company_size} organisation in the "
                    f"{industry} sector. The implementation covers {len(modules or [])} functional modules: "
                    f"{_modules_str(modules)}. All requirements are classified against the {erp_system} "
                    f"out-of-box (OOB) baseline using Standard Config / Extension / Gap methodology."
                ),
                "key_points": [
                    f"ERP Platform: {erp_system}",
                    f"Modules in Scope: {_modules_str(modules)}",
                    f"Company Size: {company_size} — {industry}",
                    "OOB-First approach — minimise custom development",
                    "MoSCoW prioritisation applied to all requirements",
                ],
            },
            "project_background": {
                "current_state": f"{company_name} currently operates with existing systems that require replacement or enhancement. The {erp_system} implementation will consolidate core {industry} business processes onto a single platform.",
                "business_objectives": [
                    f"Implement {erp_system} to support {company_size} {industry} operations",
                    "Standardise business processes across all departments",
                    "Improve reporting accuracy and management visibility",
                    "Reduce manual workarounds and data re-entry",
                    "Achieve OOB-first configuration to minimise TCO",
                ],
                "success_criteria": [
                    "All must-have requirements delivered at go-live",
                    "User acceptance testing sign-off achieved",
                    "Data migration validated with < 0.1% error rate",
                    "End-user training completed for all roles",
                    "System performance meets agreed SLAs",
                ],
                "out_of_scope": [
                    "Legacy system decommissioning",
                    "Third-party integrations not listed in scope",
                    "Modules not listed in the selected scope",
                    "Historical data migration beyond agreed cutover date",
                ],
            },
            "stakeholders": [
                {"role": "Project Sponsor", "department": "Executive", "responsibility": "Strategic oversight and budget approval"},
                {"role": "Project Manager", "department": "PMO", "responsibility": "Day-to-day project coordination and reporting"},
                {"role": "Business Process Owner", "department": "Finance", "responsibility": "Requirements sign-off for Finance modules"},
                {"role": "IT Lead", "department": "IT", "responsibility": "Technical architecture and infrastructure"},
                {"role": "Change Manager", "department": "HR", "responsibility": "Change management and training coordination"},
                {"role": "Key User", "department": "Operations", "responsibility": "UAT execution and process validation"},
            ],
            "functional_requirements": reqs,
            "reporting_requirements": [
                {
                    "report_name": "Management Financial Dashboard",
                    "description": "Real-time financial KPIs and P&L summary",
                    "module": modules[0] if modules else "Finance",
                    "frequency": "Daily",
                    "audience": "Executive Management",
                    "type": "Standard",
                },
                {
                    "report_name": "Month-End Close Report Pack",
                    "description": "Standard month-end financial statements and trial balance",
                    "module": modules[0] if modules else "Finance",
                    "frequency": "Monthly",
                    "audience": "Finance Team",
                    "type": "Standard",
                },
                {
                    "report_name": "Statutory & Tax Reporting",
                    "description": "VAT/MTD and statutory submissions for the operating jurisdictions",
                    "module": modules[0] if modules else "Finance",
                    "frequency": "Periodic",
                    "audience": "Finance / Compliance",
                    "type": "Standard",
                },
            ],
            "integration_requirements": [
                {
                    "integration_name": "HR & Payroll (Workday → ERP GL)",
                    "source_system": "Workday HCM",
                    "target_system": erp_system,
                    "data_exchanged": "Payroll journals, cost centres, employee master, org structure",
                    "oob_mechanism": "OOB API / certified connector (Workday Financials-to-ERP accounting integration or iPaaS template)",
                    "frequency": "Per pay run / daily",
                    "direction": "Inbound to ERP",
                    "priority": "Must Have",
                },
                {
                    "integration_name": "CRM to ERP (Quote-to-Cash)",
                    "source_system": "Salesforce",
                    "target_system": erp_system,
                    "data_exchanged": "Accounts, orders, pricing, invoices status",
                    "oob_mechanism": "OOB connector / REST API (e.g. Salesforce ↔ ERP prebuilt integration)",
                    "frequency": "Real-time",
                    "direction": "Bidirectional",
                    "priority": "Must Have",
                },
                {
                    "integration_name": "Procurement / Spend Management",
                    "source_system": "Coupa / SAP Ariba",
                    "target_system": erp_system,
                    "data_exchanged": "Requisitions, POs, invoices, supplier master",
                    "oob_mechanism": "OOB cXML / API connector",
                    "frequency": "Real-time / batch",
                    "direction": "Bidirectional",
                    "priority": "Should Have",
                },
                {
                    "integration_name": "Expense Management",
                    "source_system": "SAP Concur",
                    "target_system": erp_system,
                    "data_exchanged": "Expense claims, approvals, GL postings",
                    "oob_mechanism": "OOB Concur financial integration / API",
                    "frequency": "Daily",
                    "direction": "Inbound to ERP",
                    "priority": "Should Have",
                },
                {
                    "integration_name": "Banking & Payments",
                    "source_system": erp_system,
                    "target_system": "Bank (BACS / SEPA / SWIFT)",
                    "data_exchanged": "Payment files, bank statements (reconciliation)",
                    "oob_mechanism": "OOB host-to-host / API banking connector, ISO 20022",
                    "frequency": "Daily",
                    "direction": "Bidirectional",
                    "priority": "Must Have",
                },
                {
                    "integration_name": "Middleware / iPaaS backbone",
                    "source_system": erp_system,
                    "target_system": "Dell Boomi / MuleSoft / Azure Logic Apps",
                    "data_exchanged": "All cross-system master & transactional data",
                    "oob_mechanism": "OOB iPaaS templates & prebuilt connectors",
                    "frequency": "Real-time",
                    "direction": "Bidirectional",
                    "priority": "Must Have",
                },
                {
                    "integration_name": "Tax Engine",
                    "source_system": erp_system,
                    "target_system": "Avalara / Vertex",
                    "data_exchanged": "Transaction tax determination and returns",
                    "oob_mechanism": "OOB certified tax connector / API",
                    "frequency": "Real-time",
                    "direction": "Bidirectional",
                    "priority": "Should Have",
                },
                {
                    "integration_name": "EDI (Trading Partners)",
                    "source_system": erp_system,
                    "target_system": "EDI VAN / partners",
                    "data_exchanged": "Orders, ASNs, invoices (EDI 850/856/810)",
                    "oob_mechanism": "OOB EDI connector / B2B gateway",
                    "frequency": "Real-time / batch",
                    "direction": "Bidirectional",
                    "priority": "Could Have",
                },
            ],
            "data_migration_requirements": [
                {"object": "Chart of Accounts", "source": "Legacy GL", "volume_estimate": "Low", "historical_data": "Current structure", "notes": "Map to ERP OOB CoA ranges"},
                {"object": "Customer Master", "source": "Legacy / CRM", "volume_estimate": "Medium", "historical_data": "Open items only", "notes": "Deduplicate before load"},
                {"object": "Vendor Master", "source": "Legacy AP", "volume_estimate": "Medium", "historical_data": "Active vendors", "notes": "Validate bank details"},
                {"object": "Open AR/AP", "source": "Legacy sub-ledgers", "volume_estimate": "Medium", "historical_data": "Open balances", "notes": "Reconcile to trial balance"},
                {"object": "Item / Material Master", "source": "Legacy ERP", "volume_estimate": "High", "historical_data": "Active SKUs", "notes": "Cleanse units & categories"},
                {"object": "Opening Balances", "source": "Legacy GL", "volume_estimate": "Low", "historical_data": "Period-end balances", "notes": "Post as opening journal, reconcile"},
            ],
            "non_functional_requirements": {
                "performance": "System response time < 3 seconds for standard transactions.",
                "security": "Role-based access control aligned with Segregation of Duties policy. MFA required for all users.",
                "availability": "99.5% uptime during business hours (07:00–19:00 local time). Planned maintenance windows on weekends.",
                "data_retention": "7-year financial data retention in line with statutory requirements. Backups retained for 90 days.",
                "scalability": f"System must support {company_size} growth over a 3-year horizon without re-implementation.",
            },
            "constraints_assumptions": {
                "constraints": [
                    f"Go-live must align with {company_name}'s financial year-end schedule",
                    f"{erp_system} licences must be procured before build phase commences",
                    "Existing integrations to third-party systems must remain operational during cut-over",
                ],
                "assumptions": [
                    "Business process owners are available for requirements workshops and UAT",
                    "Data cleansing of legacy data is completed before migration cutover",
                    "Hardware/cloud infrastructure is provisioned prior to build phase",
                    f"{erp_system} licences are procured and available for the project team",
                    "All key users are available for training in the 4 weeks before go-live",
                ],
            },
            "open_issues": [
                {"id": "OI-001", "description": "Confirm Workday↔ERP integration mechanism (certified connector vs iPaaS) and ownership", "owner": "Integration Lead", "priority": "High"},
                {"id": "OI-002", "description": "Finalise intercompany netting and consolidation approach across legal entities", "owner": "Finance Lead", "priority": "High"},
                {"id": "OI-003", "description": "Agree data residency / sovereignty requirements per region", "owner": "IT Security", "priority": "Medium"},
                {"id": "OI-004", "description": "Confirm statutory/tax reporting formats (VAT/MTD) for all jurisdictions", "owner": "Compliance", "priority": "Medium"},
                {"id": "OI-005", "description": "Confirm cutover window alignment with financial year-end", "owner": "Project Manager", "priority": "Medium"},
            ],
        },
    }


def generate_fdd_template(business_process, erp_system, modules, company_name, company_size, industry, frd_content=None):
    phases = _phases(erp_system)
    return {
        "document_title": "Functional Design Document",
        "project_name": f"{company_name} {erp_system} Implementation",
        "version": "1.0 [TEMPLATE MODE]",
        "sections": {
            "executive_summary": {
                "content": f"This Functional Design Document (FDD) defines the functional design and configuration approach for the {erp_system} implementation at {company_name}. It translates the requirements in the FRD into specific configuration decisions, workflow designs, and RICEFW specifications.",
                "design_principles": [
                    "OOB-First: Use standard configuration before custom development",
                    f"Follow {erp_system} implementation best practices",
                    "Minimise custom code to reduce TCO and upgrade risk",
                    "Design for scalability to support future growth",
                ],
            },
            "business_process_design": [
                {
                    "process_name": f"{mod} Core Process",
                    "module": mod,
                    "process_description": f"Standard {erp_system} {mod} process flow for {company_name} {industry} operations.",
                    "process_steps": [
                        {"step": 1, "action": "Initiate transaction", "actor": "Business User", "system": erp_system, "oob": True},
                        {"step": 2, "action": "System validation", "actor": "System", "system": erp_system, "oob": True},
                        {"step": 3, "action": "Approval workflow (if required)", "actor": "Approver", "system": erp_system, "oob": True},
                        {"step": 4, "action": "Post / Confirm", "actor": "Business User", "system": erp_system, "oob": True},
                        {"step": 5, "action": "Reporting & Audit trail", "actor": "System", "system": erp_system, "oob": True},
                    ],
                }
                for mod in (modules or ["Financial Management"])[:4]
            ],
            "configuration_design": [
                {
                    "module": mod,
                    "config_area": f"{mod} Setup",
                    "decision": f"Use {erp_system} standard {mod} OOB configuration",
                    "rationale": "OOB configuration meets requirements; no customisation required",
                    "config_type": "Standard",
                    "effort_days": 2,
                }
                for mod in (modules or ["Financial Management"])
            ],
            "ricefw_log": [
                {
                    "id": "RICE-001",
                    "type": "Report",
                    "name": "Management Summary Dashboard",
                    "module": modules[0] if modules else "Finance",
                    "description": "Executive financial summary report — OOB standard report",
                    "complexity": "Low",
                    "effort_days": 1,
                    "priority": "Must Have",
                    "oob_available": "Yes",
                },
                {
                    "id": "RICE-002",
                    "type": "Interface",
                    "name": f"{erp_system} Data Export",
                    "module": "Integrations",
                    "description": "Standard data export interface to downstream systems",
                    "complexity": "Medium",
                    "effort_days": 5,
                    "priority": "Should Have",
                    "oob_available": "Partial",
                },
            ],
            "cutover_design": {
                "approach": "Big-bang cutover with parallel run for first month-end",
                "cutover_weekend": "TBD — confirm with project manager",
                "key_activities": [
                    "Final data migration run",
                    "Data validation and sign-off",
                    "Smoke testing of critical transactions",
                    "Go / No-Go decision gate",
                    "Hypercare support activation",
                ],
            },
            "security_design": {
                "approach": f"Role-based access control using {erp_system} standard security model",
                "key_roles": [
                    {"role": "Finance Manager", "access": "Full read/write for Finance modules", "sod": "Cannot approve own transactions"},
                    {"role": "Finance User", "access": "Transactional entry only", "sod": "Cannot approve or post to GL directly"},
                    {"role": "Read-Only User", "access": "Reports and enquiries only", "sod": "No posting rights"},
                    {"role": "System Administrator", "access": "Config and admin functions", "sod": "No transactional posting rights"},
                ],
            },
        },
    }


def generate_technical_spec_template(business_process, erp_system, modules, company_name, company_size, industry):
    return {
        "document_title": "Technical Specification Document",
        "project_name": f"{company_name} {erp_system} Implementation",
        "version": "1.0 [TEMPLATE MODE]",
        "sections": {
            "executive_summary": {
                "content": f"This Technical Specification defines the technical architecture, infrastructure, integrations, and data migration approach for the {erp_system} implementation at {company_name}.",
            },
            "architecture": {
                "deployment_model": "Cloud SaaS" if erp_system in ["Workday", "Oracle NetSuite", "Oracle Fusion Cloud ERP", "Sage Intacct / Sage X3"] else "Cloud / On-Premise",
                "components": [
                    {"component": erp_system, "role": "Core ERP Platform", "hosting": "Vendor Cloud"},
                    {"component": "Integration Layer", "role": "Data exchange with third-party systems", "hosting": "Customer choice"},
                    {"component": "Reporting Layer", "role": "Analytics and BI", "hosting": "Vendor Cloud"},
                ],
            },
            "data_migration": {
                "approach": "ETL extract from legacy systems, cleanse, load via vendor migration tooling",
                "data_objects": [
                    {"object": "Chart of Accounts", "volume": "TBD", "approach": "Full load", "tool": "Vendor data migration tool"},
                    {"object": "Customers / Business Partners", "volume": "TBD", "approach": "Full load", "tool": "Vendor data migration tool"},
                    {"object": "Vendors / Suppliers", "volume": "TBD", "approach": "Full load", "tool": "Vendor data migration tool"},
                    {"object": "Open Balances", "volume": "TBD", "approach": "Cutover load", "tool": "Vendor data migration tool"},
                ],
            },
            "integrations": [
                {
                    "integration": f"{erp_system} ↔ Banking",
                    "description": "Bank statement import and payment file export",
                    "direction": "Bi-directional",
                    "frequency": "Daily",
                    "method": "SFTP / API",
                }
            ],
            "security_architecture": {
                "authentication": "SSO via Azure AD / SAML 2.0",
                "authorisation": f"{erp_system} role-based access control",
                "encryption": "TLS 1.3 in transit; AES-256 at rest",
                "audit_logging": "Full transaction audit trail retained 7 years",
            },
        },
    }


def generate_training_template(business_process, erp_system, modules, company_name, company_size, industry, audience="End User"):
    chapters = []
    for i, mod in enumerate(modules or ["Financial Management"], 1):
        chapters.append({
            "chapter_number": i,
            "chapter_title": f"Module {i}: {mod}",
            "learning_objectives": [
                f"Navigate {erp_system} {mod} screens and menus",
                f"Enter and process standard {mod} transactions",
                f"Run standard {mod} reports",
                f"Understand {mod} workflow and approval processes",
            ],
            "sections": [
                {"title": "System Navigation", "content": f"Introduction to {erp_system} interface and {mod} menu structure."},
                {"title": "Core Transactions", "content": f"Step-by-step guide to entering and posting standard {mod} transactions in {erp_system}."},
                {"title": "Reports & Enquiries", "content": f"Running standard {mod} reports and interpreting output."},
                {"title": "Exercises", "content": f"Hands-on practice scenarios for {mod} in the {erp_system} training environment."},
            ],
            "quick_reference": [
                {"task": f"Create {mod} record", "shortcut": "Menu > {mod} > New"},
                {"task": f"Search {mod} records", "shortcut": "Menu > {mod} > Search"},
                {"task": f"Run {mod} report", "shortcut": "Reports > {mod}"},
            ],
        })
    return {
        "document_title": f"{audience} Training Manual",
        "project_name": f"{company_name} {erp_system} Implementation",
        "version": "1.0 [TEMPLATE MODE]",
        "sections": {
            "introduction": {
                "purpose": f"This {audience} Training Manual provides step-by-step guidance for using {erp_system} at {company_name}.",
                "audience": audience,
                "prerequisites": ["Access to the training environment", "Completion of role-based access request", "Attendance at system overview session"],
                "support_contacts": [{"name": "Helpdesk", "email": "helpdesk@company.com", "hours": "08:00–18:00 Mon–Fri"}],
            },
            "chapters": chapters,
            "quick_reference_guide": {
                "common_tasks": [
                    {"task": "Log in to system", "steps": ["Open browser", "Navigate to system URL", "Enter credentials", "Click Sign In"]},
                    {"task": "Log out", "steps": ["Click user icon (top right)", "Select Sign Out"]},
                ],
            },
        },
    }


def generate_config_guide_template(business_process, erp_system, modules, company_name, company_size, industry):
    configs = []
    for mod in (modules or ["Financial Management"]):
        configs.append({
            "module": mod,
            "config_area": f"{mod} — General Settings",
            "setting": "Default configuration",
            "value": "Per OOB baseline",
            "notes": f"Use {erp_system} standard {mod} configuration. Refer to vendor documentation for menu path.",
            "status": "To Configure",
        })
    return {
        "document_title": "System Configuration Guide",
        "project_name": f"{company_name} {erp_system} Implementation",
        "version": "1.0 [TEMPLATE MODE]",
        "sections": {
            "introduction": {
                "purpose": f"This guide documents all configuration decisions for the {erp_system} implementation at {company_name}.",
                "scope": f"Modules: {_modules_str(modules)}",
            },
            "configuration_register": configs,
            "number_series": [
                {"object": "Invoices", "series": "INV-00001", "format": "INV-#####", "module": modules[0] if modules else "Finance"},
                {"object": "Purchase Orders", "series": "PO-00001", "format": "PO-#####", "module": modules[0] if modules else "Finance"},
                {"object": "Journal Entries", "series": "JNL-00001", "format": "JNL-#####", "module": modules[0] if modules else "Finance"},
            ],
            "workflow_configuration": [
                {"workflow": "Invoice Approval", "trigger": "Invoice value > £5,000", "approver": "Finance Manager", "escalation": "Finance Director after 48h"},
                {"workflow": "Purchase Order Approval", "trigger": "PO value > £1,000", "approver": "Department Manager", "escalation": "Director after 24h"},
            ],
        },
    }


def generate_solution_blueprint_template(business_process, erp_system, modules, company_name, company_size, industry, frd_content=None, fdd_content=None):
    """Template-mode Solution Blueprint (no AI). Structure mirrors the AI output
    so the Word renderer and preview are identical in both modes."""
    mods = modules or ["Core ERP Modules"]
    phases = _phases(erp_system)
    roadmap = [{
        "phase": ph,
        "weeks": f"{i*4+1}-{i*4+4}",
        "objectives": [f"{ph} activities for {_modules_str(mods)}"],
        "exit_criteria": [f"{ph} sign-off obtained"],
    } for i, ph in enumerate(phases)]

    return {
        "document_title": "Solution Blueprint",
        "project_name": f"{company_name} {erp_system} Implementation",
        "version": "1.0 [TEMPLATE MODE]",
        "sections": {
            "document_control": {"author": "TBD", "status": "Draft", "reviewers": ["Solution Architect", "Business Owner"], "source_documents": ["FRD", "FDD"]},
            "executive_summary": {
                "content": f"{company_name} is implementing {erp_system} to standardise and modernise {industry} operations across {_modules_str(mods)}. This blueprint is the single authoritative solution design, synthesising functional requirements and design decisions into one end-to-end solution with business processes embedded.",
                "key_outcomes": ["Standardised processes on a single platform", "Improved data accuracy and reporting", "Scalable, compliant architecture"],
                "business_value": ["Lower operating cost", "Faster close and reporting cycles", "Audit-ready controls"],
            },
            "business_context": {
                "organisation_overview": f"{company_name} — {company_size} organisation in the {industry} sector.",
                "business_drivers": ["Replace fragmented legacy systems", "Standardise core processes", "Strengthen compliance and controls"],
                "current_state_pain_points": ["Manual, disconnected processes", "Limited real-time visibility", "Inconsistent master data"],
                "target_state_vision": f"A unified {erp_system} solution with integrated modules, automated workflows and a single source of truth.",
            },
            "solution_architecture": {
                "overview": f"{erp_system} as the core platform, integrated with supporting systems via a managed integration layer.",
                "components": [{"name": m, "role": "Core module", "is_master_for": m, "key_capabilities": [f"{m} processing"]} for m in mods],
                "integration_hub": {"name": "Integration Layer", "pattern": "Real-time + batch", "entities_synced": ["Customers", "Vendors", "Financials"], "activation_point": "After core data validated"},
                "foundation_platform": ["Identity & access management", "Secrets management", "Collaboration & document management", "Analytics"],
            },
            "solution_scope": {"in_scope": mods, "out_of_scope": ["Legacy decommissioning", "Non-agreed integrations"], "assumptions": ["Standard functionality favoured over customisation"]},
            "functional_solution_design": [
                {"module": m, "solution_summary": f"Standard {erp_system} {m} configured to {company_name} requirements.", "key_configuration": [f"{m} baseline configuration"], "oob_vs_custom": "Standard config preferred", "requirements_covered": ["FR-xxx"]}
                for m in mods
            ],
            "business_process_flows": [
                {"process_name": "Procure to Pay", "trigger": "Purchase requisition raised", "actors": ["Requester", "Approver", "AP Clerk"], "systems_touched": [erp_system], "steps": ["1. Raise requisition", "2. Approve per authority matrix", "3. Issue purchase order", "4. Receive goods/services", "5. 3-way match invoice", "6. Post and pay"], "controls_and_approvals": ["Tiered approval limits", "3-way match"], "outputs": ["Posted vendor invoice", "Payment"]},
                {"process_name": "Order to Cash", "trigger": "Customer order received", "actors": ["Sales", "Finance", "AR Clerk"], "systems_touched": [erp_system], "steps": ["1. Create sales order", "2. Confirm and fulfil", "3. Generate invoice", "4. Post to AR", "5. Collect payment", "6. Reconcile"], "controls_and_approvals": ["Credit limit check", "Pricing approval"], "outputs": ["Customer invoice", "Cash receipt"]},
                {"process_name": "Record to Report", "trigger": "Period-end", "actors": ["Finance", "Controller"], "systems_touched": [erp_system], "steps": ["1. Capture transactions", "2. Run reconciliations", "3. Post adjustments", "4. Close sub-ledgers", "5. Close GL", "6. Produce statements"], "controls_and_approvals": ["Reconciliation sign-off", "Journal approval"], "outputs": ["Financial statements", "Management reports"]},
                {"process_name": "Period-End Close", "trigger": "Month/quarter end", "actors": ["Finance team"], "systems_touched": [erp_system], "steps": ["1. Freeze sub-ledgers", "2. Accruals and prepayments", "3. Intercompany reconciliation", "4. Management review", "5. Final close"], "controls_and_approvals": ["Close checklist sign-off"], "outputs": ["Closed period", "Variance analysis"]},
            ],
            "data_and_entity_design": {"master_data": ["Customers", "Vendors", "Items", "Chart of Accounts"], "key_entities": mods, "ownership_model": "Master data owned by functional data stewards"},
            "integration_design": [
                {"interface_id": "INT-001", "name": "Master data sync", "source": erp_system, "target": "Downstream systems", "direction": "Bidirectional", "frequency": "Real-time", "data": "Customers, Vendors", "technology": "Managed integration"},
            ],
            "security_and_compliance": {"role_model": ["Segregation-of-duties aligned roles"], "data_residency": "Per regional policy", "compliance_controls": ["Audit logging", "Access reviews"], "sod_controls": ["No single user can both create and approve payments"]},
            "automation_design": [
                {"automation": "Approval routing", "trigger": "Transaction submitted", "action": "Route by authority matrix", "platform": f"{erp_system} workflow"},
            ],
            "data_migration_strategy": {"approach": "Extract-transform-load with validation gates", "objects": ["Open balances", "Master data", "Open transactions"], "sequencing": ["Master data first", "Then open items"], "validation": "Reconcile to source before go-live"},
            "reporting_and_analytics": [
                {"report_name": "Financial statements", "audience": "Finance leadership", "platform": "Analytics", "type": "Standard"},
            ],
            "non_functional_requirements": {"performance": "Sub-second UI for standard transactions", "availability": "99.9% target", "scalability": "Supports projected growth", "security": "MFA + role-based access"},
            "implementation_roadmap": roadmap,
            "risks_assumptions_dependencies": {"risks": [{"risk": "Data quality", "mitigation": "Early data audit and cleansing"}, {"risk": "Scope creep", "mitigation": "Formal change control"}], "dependencies": ["Foundation platform ready before configuration"]},
            "acceptance_criteria": ["All in-scope processes pass UAT", "Reconciliations balance to source", "Sign-off from business owners"],
        },
    }


def generate_project_charter_template(business_process, erp_system, modules, company_name, company_size, industry):
    phases = _phases(erp_system)
    start = datetime.now()
    timeline = []
    w = 0
    for ph in phases:
        timeline.append({
            "phase": ph,
            "start_date": (start + timedelta(weeks=w)).strftime("%d %b %Y"),
            "end_date": (start + timedelta(weeks=w + 4)).strftime("%d %b %Y"),
            "duration": "4 weeks",
            "key_deliverables": [f"{ph} phase deliverables", "Phase sign-off"],
        })
        w += 4
    return {
        "document_title": "Project Charter",
        "project_name": f"{company_name} {erp_system} Implementation",
        "version": "1.0 [TEMPLATE MODE]",
        "sections": {
            "project_overview": {
                "background": f"{company_name} is implementing {erp_system} to modernise and standardise {industry} business processes across {_modules_str(modules)} functions.",
                "objectives": [
                    f"Implement {erp_system} as the core ERP platform",
                    "Standardise and optimise key business processes",
                    "Improve management reporting and data accuracy",
                    "Achieve go-live within agreed timeline and budget",
                ],
                "scope": {"in_scope": modules or ["Core ERP Modules"], "out_of_scope": ["Legacy system decommissioning", "Out-of-scope integrations"]},
            },
            "project_timeline": {"phases": timeline, "go_live_date": (start + timedelta(weeks=w)).strftime("%d %b %Y")},
            "budget": {
                "total_budget": "TBD",
                "categories": [
                    {"category": "Software Licences", "budget": "TBD"},
                    {"category": "Implementation Services", "budget": "TBD"},
                    {"category": "Training", "budget": "TBD"},
                    {"category": "Data Migration", "budget": "TBD"},
                    {"category": "Contingency (10%)", "budget": "TBD"},
                ],
            },
            "team_structure": {
                "steering_committee": [{"role": "Executive Sponsor", "name": "TBD", "organisation": company_name}],
                "project_team": [
                    {"role": "Project Manager", "name": "TBD", "organisation": company_name},
                    {"role": "Business Analyst", "name": "TBD", "organisation": "Implementation Partner"},
                    {"role": f"{erp_system} Consultant", "name": "TBD", "organisation": "Implementation Partner"},
                ],
            },
            "governance": {
                "steering_committee_frequency": "Monthly",
                "project_team_meetings": "Weekly",
                "change_control": "All scope changes require Steering Committee approval",
                "escalation": "Project Manager → Project Sponsor → Steering Committee",
            },
            "risks": [
                {"risk": "Resource availability", "impact": "High", "probability": "Medium", "owner": "Project Manager", "mitigation": "Resource plan agreed upfront"},
                {"risk": "Data quality", "impact": "High", "probability": "Medium", "owner": "IT Lead", "mitigation": "Early data audit"},
                {"risk": "Scope creep", "impact": "Medium", "probability": "High", "owner": "Project Sponsor", "mitigation": "Formal change control"},
            ],
        },
    }


def generate_gap_analysis_template(business_process, erp_system, modules, company_name, company_size, industry):
    gaps = []
    for i, mod in enumerate(modules or ["Financial Management"], 1):
        gaps.append({
            "gap_id": f"GAP-{i:03d}",
            "module": mod,
            "requirement": f"{mod} standard business process",
            "oob_capability": f"{erp_system} provides standard {mod} capability OOB",
            "gap_description": "Full OOB fit — no gap identified",
            "fit_percentage": 95,
            "classification": "Standard Config",
            "resolution": "Configure OOB functionality",
            "effort_days": 2,
            "priority": "Must Have",
        })
    return {
        "document_title": "Gap Analysis Report",
        "project_name": f"{company_name} {erp_system} Implementation",
        "version": "1.0 [TEMPLATE MODE]",
        "sections": {
            "executive_summary": {
                "content": f"Gap analysis for {erp_system} implementation at {company_name}. Overall OOB fit assessed across {len(modules or [])} modules.",
                "overall_fit": "90%",
                "standard_config": len(modules or []),
                "extensions": 0,
                "gaps": 0,
            },
            "methodology": {
                "approach": "OOB-First assessment — each requirement mapped to standard ERP configuration capability before any custom development is considered.",
                "classification": [
                    {"type": "Standard Config", "definition": "Requirement met by OOB configuration with no development"},
                    {"type": "Extension", "definition": "Requirement met with configuration outside OOB but within vendor framework"},
                    {"type": "Gap", "definition": "Requirement not achievable OOB; custom development or third-party solution required"},
                ],
            },
            "gap_register": gaps,
            "recommendations": [
                "Proceed with OOB-first configuration approach",
                "Conduct detailed fit-gap workshops for each module",
                "Review Extension items with vendor to confirm OOB options",
                "Obtain business sign-off on Gap resolution approach before build",
            ],
        },
    }


def generate_change_management_template(business_process, erp_system, modules, company_name, company_size, industry):
    return {
        "document_title": "Change Management Plan",
        "project_name": f"{company_name} {erp_system} Implementation",
        "version": "1.0 [TEMPLATE MODE]",
        "sections": {
            "executive_summary": {
                "content": f"This Change Management Plan outlines the approach to managing the people, process, and organisational changes associated with the {erp_system} implementation at {company_name}.",
            },
            "stakeholder_analysis": [
                {"stakeholder_group": "Executive Leadership", "impact": "Medium", "influence": "High", "change_readiness": "High", "engagement_approach": "Steering Committee, monthly updates"},
                {"stakeholder_group": "Finance Team", "impact": "High", "influence": "Medium", "change_readiness": "Medium", "engagement_approach": "Workshops, key user involvement, training"},
                {"stakeholder_group": "IT Team", "impact": "High", "influence": "High", "change_readiness": "High", "engagement_approach": "Technical sessions, testing involvement"},
                {"stakeholder_group": "End Users", "impact": "High", "influence": "Low", "change_readiness": "Low", "engagement_approach": "Training, communication, super user network"},
            ],
            "communication_plan": [
                {"audience": "All Staff", "message": "Why we are implementing a new ERP system", "channel": "Email / Town Hall", "timing": "Project kick-off", "owner": "Project Sponsor"},
                {"audience": "Finance Team", "message": "How your day-to-day processes will change", "channel": "Workshop", "timing": "Design phase", "owner": "Business Analyst"},
                {"audience": "End Users", "message": "Training dates and what to expect", "channel": "Email / Manager briefing", "timing": "4 weeks before go-live", "owner": "Training Lead"},
                {"audience": "All Staff", "message": "Go-live announcement and support contacts", "channel": "Email / Intranet", "timing": "Go-live day", "owner": "Project Manager"},
            ],
            "training_plan": [
                {"audience": "Key Users / Super Users", "content": f"In-depth {erp_system} configuration and admin training", "format": "Instructor-led", "duration": "3 days", "timing": "Build phase"},
                {"audience": "Finance Team", "content": "Finance module end-user training", "format": "Instructor-led + e-learning", "duration": "1 day", "timing": "4 weeks before go-live"},
                {"audience": "All Users", "content": "System navigation and basic tasks", "format": "e-learning", "duration": "2 hours", "timing": "2 weeks before go-live"},
            ],
            "resistance_management": [
                {"risk": "Resistance to new processes", "mitigation": "Involve key users in design; communicate benefits early"},
                {"risk": "Fear of job changes", "mitigation": "Clear communication about role impacts; retraining support"},
                {"risk": "Low adoption post go-live", "mitigation": "Super user network; hypercare support; performance monitoring"},
            ],
        },
    }


def generate_golive_checklist_template(business_process, erp_system, modules, company_name, company_size, industry):
    return {
        "document_title": "Go-Live Readiness Checklist",
        "project_name": f"{company_name} {erp_system} Implementation",
        "version": "1.0 [TEMPLATE MODE]",
        "sections": {
            "pre_golive_checklist": [
                {"category": "Technical", "item": "All environments (Production) provisioned and tested", "owner": "IT Lead", "status": "Pending", "due": "T-14 days"},
                {"category": "Technical", "item": "Final data migration load completed and validated", "owner": "IT Lead", "status": "Pending", "due": "T-3 days"},
                {"category": "Technical", "item": "Interfaces tested end-to-end in Production", "owner": "IT Lead", "status": "Pending", "due": "T-7 days"},
                {"category": "Functional", "item": "UAT sign-off obtained from all business process owners", "owner": "Business Analyst", "status": "Pending", "due": "T-14 days"},
                {"category": "Functional", "item": "All critical defects resolved or deferred with business approval", "owner": "Business Analyst", "status": "Pending", "due": "T-7 days"},
                {"category": "Training", "item": "All end-user training completed", "owner": "Training Lead", "status": "Pending", "due": "T-5 days"},
                {"category": "Training", "item": "Quick reference guides distributed", "owner": "Training Lead", "status": "Pending", "due": "T-3 days"},
                {"category": "Governance", "item": "Go/No-Go decision gate completed and approved", "owner": "Project Manager", "status": "Pending", "due": "T-1 day"},
                {"category": "Support", "item": "Hypercare support team briefed and available", "owner": "Project Manager", "status": "Pending", "due": "T-1 day"},
            ],
            "cutover_plan": [
                {"time": "T-24h", "activity": "Freeze legacy system — no new transactions", "owner": "Business Owner"},
                {"time": "T-12h", "activity": "Final data extract from legacy system", "owner": "IT Lead"},
                {"time": "T-8h", "activity": "Data load into Production — run migration scripts", "owner": "IT Lead"},
                {"time": "T-4h", "activity": "Data validation — reconcile balances and record counts", "owner": "Business Analyst"},
                {"time": "T-2h", "activity": "Smoke testing of critical transactions in Production", "owner": "Key Users"},
                {"time": "T-0", "activity": "Go-live declaration — users granted access", "owner": "Project Sponsor"},
            ],
            "golive_day_checklist": [
                {"time": "08:00", "activity": "Confirm all users can log in", "owner": "IT Lead"},
                {"time": "08:30", "activity": "First live transactions entered and posted", "owner": "Key Users"},
                {"time": "09:00", "activity": "Hypercare stand-up — all support team available", "owner": "Project Manager"},
                {"time": "12:00", "activity": "Midday status check — issue log reviewed", "owner": "Project Manager"},
                {"time": "17:00", "activity": "End-of-day review — all critical issues resolved or escalated", "owner": "Project Sponsor"},
            ],
            "hypercare_plan": {
                "duration": "4 weeks post go-live",
                "support_model": "On-site key user support + helpdesk",
                "escalation": "Issues > 4 hours unresolved escalate to Project Manager",
                "exit_criteria": "No critical open defects; < 5 minor issues per week; user adoption > 85%",
            },
            "rollback_plan": {
                "trigger": "Critical system failure preventing core business operations",
                "decision_authority": "Project Sponsor + IT Director",
                "steps": [
                    "Suspend go-live and revert user access to legacy system",
                    "Assess root cause and resolution timeline",
                    "Communicate to all stakeholders",
                    "Reschedule go-live with revised risk assessment",
                ],
            },
        },
    }


def generate_uat_scripts_template(business_process, erp_system, modules, company_name, company_size, industry):
    scripts = []
    for i, mod in enumerate(modules or ["Financial Management"], 1):
        scripts.append({
            "script_id": f"UAT-{i:03d}",
            "module": mod,
            "scenario": f"{mod} — Standard Process End-to-End",
            "description": f"Validate the standard {mod} process in {erp_system} from entry through to posting and reporting.",
            "steps": [
                {"step": 1, "action": f"Log in to {erp_system}", "expected_result": "User successfully logged in", "actual_result": "", "pass_fail": ""},
                {"step": 2, "action": f"Navigate to {mod} module", "expected_result": f"{mod} menu visible", "actual_result": "", "pass_fail": ""},
                {"step": 3, "action": "Enter standard transaction", "expected_result": "Transaction accepted without errors", "actual_result": "", "pass_fail": ""},
                {"step": 4, "action": "Submit for approval (if applicable)", "expected_result": "Approval workflow triggered correctly", "actual_result": "", "pass_fail": ""},
                {"step": 5, "action": "Post / Confirm transaction", "expected_result": "Transaction posted; confirmation message displayed", "actual_result": "", "pass_fail": ""},
                {"step": 6, "action": "Run standard report", "expected_result": "Report displays transaction correctly", "actual_result": "", "pass_fail": ""},
            ],
            "test_data": f"Use {company_name} test data set from training environment",
            "tester": "TBD",
            "date": "",
            "status": "Not Started",
        })
    return {
        "document_title": "UAT Test Scripts",
        "project_name": f"{company_name} {erp_system} Implementation",
        "version": "1.0 [TEMPLATE MODE]",
        "sections": {
            "uat_approach": {
                "objective": f"Validate that {erp_system} meets {company_name} business requirements as defined in the FRD.",
                "scope": f"Modules: {_modules_str(modules)}",
                "environment": f"{erp_system} UAT environment",
                "entry_criteria": ["Build phase completed", "Unit testing signed off", "Test data loaded"],
                "exit_criteria": ["All must-have test scripts pass", "No critical defects open", "Business sign-off obtained"],
            },
            "test_scripts": scripts,
            "defect_process": {
                "logging": "Defects logged in project defect tracker",
                "severity": ["Critical — system unusable", "High — major process blocked", "Medium — workaround available", "Low — minor cosmetic issue"],
                "resolution_sla": {"Critical": "Same day", "High": "2 business days", "Medium": "5 business days", "Low": "Next release"},
            },
        },
    }


# ── dispatch ───────────────────────────────────────────────────────────────────

TEMPLATE_MAP = {
    "frd":                  generate_frd_template,
    "fdd":                  generate_fdd_template,
    "solution_blueprint":   generate_solution_blueprint_template,
    "technical_spec":       generate_technical_spec_template,
    "training_manual_user": lambda *a, **kw: generate_training_template(*a, audience="End User"),
    "training_manual_admin":lambda *a, **kw: generate_training_template(*a, audience="Administrator"),
    "config_guide":         generate_config_guide_template,
    "project_charter":      generate_project_charter_template,
    "gap_analysis":         generate_gap_analysis_template,
    "change_management":    generate_change_management_template,
    "golive_checklist":     generate_golive_checklist_template,
    "uat_scripts":          generate_uat_scripts_template,
}


def generate_template(doc_type: str, business_process: str, erp_system: str, modules: list,
                      company_name: str, company_size: str, industry: str,
                      extra: dict = None) -> dict:
    """Return template JSON content for the given document type."""
    fn = TEMPLATE_MAP.get(doc_type)
    if fn is None:
        return {
            "document_title": doc_type.replace("_", " ").title(),
            "project_name": f"{company_name} {erp_system} Implementation",
            "version": "1.0 [TEMPLATE MODE]",
            "sections": {
                "note": {"content": f"Template content for {doc_type}. Configure your Anthropic API key to generate AI-personalised content."},
            },
        }
    if doc_type == "fdd" and extra:
        return fn(business_process, erp_system, modules, company_name, company_size, industry, extra.get("frd_content"))
    if doc_type == "solution_blueprint" and extra:
        return fn(business_process, erp_system, modules, company_name, company_size, industry,
                  extra.get("frd_content"), extra.get("fdd_content"))
    return fn(business_process, erp_system, modules, company_name, company_size, industry)
