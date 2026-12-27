"""
Global ERP Best Practices Seeder
Vendor-agnostic implementation knowledge: project management, data migration,
testing, change management, go-live, security, integration, and more.
Applies to ALL ERP implementations worldwide.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from tools.erp_corpus.seeder_base import ERPVendorSeeder


class GlobalBestPracticesSeeder(ERPVendorSeeder):
    vendor = "Global ERP Best Practices"
    region = "Global"

    @property
    def seed_queries(self):
        return [
            # ── Project Management ─────────────────────────────────────────────
            ("ERP Project Management Methodology",
             "ERP implementation project management best practices: waterfall vs agile vs hybrid methodology "
             "for ERP, sprint vs phase-gate approaches, steering committee structure, RACI matrix, "
             "change request management, budget contingency, vendor management",
             "Best Practice", "FRD,FDD", "Project Management", "Critical",
             "erp,project_management,agile,waterfall,hybrid,steering_committee,raci"),

            ("ERP Business Case and ROI",
             "ERP business case and ROI calculation: total cost of ownership (TCO) framework, "
             "benefit categories (efficiency, accuracy, compliance, scalability), "
             "payback period calculation, intangible benefits, risk quantification approach",
             "Best Practice", "FRD", "Business Case / ROI", "Important",
             "erp,business_case,roi,tco,payback,benefit_realisation"),

            ("ERP Vendor Selection Process",
             "ERP vendor selection best practices: RFI/RFP process, evaluation scoring matrix, "
             "demo script design, reference site visits, TCO comparison methodology, "
             "contract negotiation tactics (licence, implementation, support), red flags during demos",
             "Best Practice", "FRD", "Vendor Selection", "Important",
             "erp,vendor_selection,rfp,rfi,evaluation,scoring,demo,contract"),

            # ── Fit-Gap Analysis ───────────────────────────────────────────────
            ("ERP Fit-Gap Analysis",
             "ERP fit-gap analysis methodology: business process decomposition, process-level gap scoring "
             "(configuration, customisation, manual workaround, 3rd-party add-on), "
             "gap prioritisation by business criticality, gap resolution decision tree, documentation approach",
             "Best Practice", "FRD,FDD", "Fit-Gap Analysis", "Critical",
             "erp,fit_gap,business_process,customisation,gap_analysis,process_decomposition"),

            # ── Data Migration ────────────────────────────────────────────────
            ("ERP Data Migration Strategy",
             "ERP data migration strategy: data scope decisions (what to migrate vs retire), data quality "
             "assessment, data cleansing approach, migration waves planning, reconciliation controls, "
             "mock migration cycles (3+ cycles), big-bang vs parallel-run cutover strategy",
             "Data Migration", "Migration", "Data Migration", "Critical",
             "erp,data_migration,data_quality,cleansing,cutover,mock_migration,reconciliation"),

            ("ERP Master Data Governance",
             "ERP master data governance during and after implementation: data ownership assignment, "
             "data stewardship model, golden record approach, duplicate detection strategy, "
             "ongoing MDM (master data management) processes post go-live",
             "Data Migration", "Migration,FRD", "Master Data Governance", "Critical",
             "erp,master_data,mdm,governance,data_steward,golden_record,duplicates"),

            ("ERP Data Cleansing Techniques",
             "ERP data cleansing techniques before migration: deduplication methods, referential integrity "
             "checks, mandatory field enrichment, format standardisation (phone, address, country codes), "
             "data profiling tools, sign-off criteria for clean data",
             "Data Migration", "Migration", "Data Cleansing", "Important",
             "erp,data_cleansing,deduplication,referential_integrity,profiling,format_standardisation"),

            # ── Testing ───────────────────────────────────────────────────────
            ("ERP UAT Strategy",
             "ERP User Acceptance Testing strategy: test script design principles, end-to-end scenario selection "
             "based on business criticality, UAT environment management, defect triage and severity classification, "
             "sign-off criteria, regression testing for fixes",
             "Best Practice", "UAT Script,Config", "Testing / UAT", "Critical",
             "erp,uat,user_acceptance_testing,test_scripts,defect_management,regression,sign_off"),

            ("ERP Performance and Stress Testing",
             "ERP performance and stress testing for go-live readiness: volume testing (peak transaction loads), "
             "concurrent user testing, batch processing runtime benchmarks, database query optimisation, "
             "infrastructure sizing recommendations",
             "Best Practice", "Config,Go-Live Checklist", "Testing / Performance", "Important",
             "erp,performance_testing,stress_test,volume_testing,concurrent_users,infrastructure"),

            # ── Change Management ─────────────────────────────────────────────
            ("ERP Change Management",
             "ERP change management framework: stakeholder impact analysis, communication plan structure, "
             "resistance management techniques, super-user network design, change champion model, "
             "readiness assessment, measuring adoption post go-live",
             "Best Practice", "FRD", "Change Management", "Critical",
             "erp,change_management,stakeholder,communication,super_user,adoption,readiness"),

            ("ERP Training Strategy",
             "ERP end-user training strategy: training needs analysis, role-based curriculum design, "
             "train-the-trainer model, training environment management, eLearning vs classroom vs job aids, "
             "refresher training schedule post go-live",
             "Best Practice", "FRD", "Training", "Critical",
             "erp,training,end_user,curriculum,train_the_trainer,elearning,job_aids"),

            # ── Go-Live ───────────────────────────────────────────────────────
            ("ERP Cutover Planning",
             "ERP cutover planning best practices: cutover task register (with owner, duration, predecessor), "
             "mock cutover rehearsals, freeze period for legacy data entry, go/no-go decision criteria, "
             "command centre structure on cutover weekend, rollback plan",
             "Go-Live", "Go-Live Checklist", "Go-Live / Cutover", "Critical",
             "erp,cutover,go-live,task_register,mock_cutover,freeze,rollback,command_centre"),

            ("ERP Hypercare Support Model",
             "ERP hypercare (hyper-support) model for first 90 days post go-live: command centre staffing, "
             "escalation paths, issue triage process, daily stand-up rhythm, "
             "stabilisation KPIs, transition to BAU support, documentation handover",
             "Go-Live", "Go-Live Checklist", "Go-Live / Hypercare", "Critical",
             "erp,hypercare,post_go-live,support,stabilisation,bau,escalation"),

            # ── Integration ───────────────────────────────────────────────────
            ("ERP Integration Architecture",
             "ERP integration architecture best practices: point-to-point vs middleware hub, ESB vs iPaaS "
             "comparison (MuleSoft, Azure Integration Services, Boomi, Workato), API-first design, "
             "event-driven integration patterns, integration governance",
             "Integration", "Integration Design", "Integration Architecture", "Critical",
             "erp,integration,middleware,esb,ipaas,mulesoft,boomi,api_first,event_driven"),

            ("ERP Integration Testing",
             "ERP integration testing strategy: system integration testing (SIT) scope, interface catalogue "
             "and test matrix, mock services vs live sandbox testing, error handling validation, "
             "reconciliation controls between systems, go-live integration smoke tests",
             "Integration", "Integration Design,UAT Script", "Integration / Testing", "Critical",
             "erp,integration_testing,sit,interface,mock_services,reconciliation,smoke_test"),

            # ── Security ──────────────────────────────────────────────────────
            ("ERP Security Design Principles",
             "ERP security design principles applicable across all platforms: role-based access control "
             "(RBAC), principle of least privilege, segregation of duties (SoD) matrix, privileged access "
             "management, audit logging requirements, pen testing before go-live",
             "Security", "FRD,Config", "Security", "Critical",
             "erp,security,rbac,least_privilege,sod,audit_log,pen_testing"),

            # ── Industry Specific ─────────────────────────────────────────────
            ("ERP for Manufacturing Industries",
             "ERP implementation considerations for discrete and process manufacturing: shop floor integration "
             "requirements, quality management (ISO 9001, GMP, FDA 21 CFR Part 11), traceability "
             "(lot and serial), OEE (overall equipment effectiveness), MES integration",
             "Best Practice", "FRD,FDD", "Industry / Manufacturing", "Important",
             "erp,manufacturing,quality,gmp,fda,traceability,mes,oee"),

            ("ERP for Professional Services",
             "ERP implementation for professional services firms: project-centric design (time entry, "
             "expense management, project billing, revenue recognition per ASC 606), resource utilisation "
             "reporting, integration with CRM for opportunity-to-project handoff",
             "Best Practice", "FRD,FDD", "Industry / Professional Services", "Important",
             "erp,professional_services,project_billing,time_expense,revenue_recognition,crm"),

            ("ERP for Retail and Distribution",
             "ERP implementation for retail and distribution: omnichannel order management, warehouse "
             "management system (WMS) integration, demand forecasting, vendor managed inventory (VMI), "
             "POS integration, promotions and pricing engine",
             "Best Practice", "FRD,FDD", "Industry / Retail Distribution", "Important",
             "erp,retail,distribution,omnichannel,wms,demand_forecasting,pos,pricing"),

            ("ERP for Public Sector and Non-Profit",
             "ERP implementation for public sector and non-profit: fund accounting principles, grant "
             "management, encumbrance accounting, IPSAS/GASB compliance, procurement compliance "
             "(public tender rules), budget controls and commitment accounting",
             "Best Practice", "FRD,FDD", "Industry / Public Sector", "Important",
             "erp,public_sector,non_profit,fund_accounting,grants,encumbrance,ipsas,gasb"),

            # ── Post Go-Live ──────────────────────────────────────────────────
            ("ERP Continuous Improvement Post Go-Live",
             "ERP continuous improvement programme after go-live: benefit realisation tracking, quarterly "
             "review cadence, change request governance, upgrade planning (cloud vs on-premise), "
             "user satisfaction surveys, expanding scope to additional modules",
             "Best Practice", "FRD", "Post Go-Live / Continuous Improvement", "Important",
             "erp,post_go-live,continuous_improvement,benefit_realisation,upgrade,change_governance"),
        ]
