"""
Workday Corpus Seeder
Covers: Workday Financial Management, HCM, Payroll, Adaptive Planning, Procurement
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from tools.erp_corpus.seeder_base import ERPVendorSeeder


class WorkdaySeeder(ERPVendorSeeder):
    vendor = "Workday"

    @property
    def seed_queries(self):
        return [
            # ── Tenant / Foundation ────────────────────────────────────────────
            ("Workday Tenant Foundation Setup",
             "Workday tenant foundation data setup: company hierarchy (top-level org / subsidiary), "
             "worktags (cost centres, regions, funds, grants, programs, custom), financial dimensions, "
             "currency setup, fiscal year calendar — sequencing and dependencies for a new implementation",
             "Configuration", "FRD,FDD,Config", "Foundation / Tenant Setup", "Critical",
             "workday,financials,tenant,foundation,worktags,company_hierarchy,fiscal_year"),

            # ── Financials ────────────────────────────────────────────────────
            ("Workday Chart of Accounts",
             "Workday Financial Management chart of accounts (account worktag): account types, account posting "
             "rules, revenue and expense recognition, intercompany framework, ledger accounts vs balance sheet "
             "accounts, best practices for a clean account structure",
             "Configuration", "FRD,FDD,Config", "Financials / General Ledger", "Critical",
             "workday,financials,coa,chart_of_accounts,ledger,worktags,account_posting"),

            ("Workday Accounts Payable",
             "Workday Accounts Payable: supplier invoice processing (manual + integrated), payment election "
             "rules, payment runs, ACH/BACS/SEPA payment formats, supplier payment preferences, "
             "purchase order matching (2-way, 3-way), accruals",
             "Configuration", "FRD,FDD,Config", "Financials / Accounts Payable", "Critical",
             "workday,ap,accounts_payable,payment,supplier,po_matching,accruals"),

            ("Workday Revenue Recognition",
             "Workday Revenue Management and ASC 606/IFRS 15 revenue recognition: revenue contracts, "
             "performance obligations, revenue schedules, contract modifications, variable consideration, "
             "deferred revenue handling, disclosures",
             "Configuration", "FRD,FDD", "Financials / Revenue", "Critical",
             "workday,revenue_recognition,asc606,ifrs15,performance_obligations,deferred_revenue"),

            ("Workday Financial Reporting",
             "Workday financial reporting: Workday-delivered financial statements, custom report types (simple, "
             "matrix, composite, search), calculated fields, report sharing, Workday Prism Analytics, "
             "BIRT report scheduling",
             "Best Practice", "FRD,FDD", "Financials / Reporting", "Important",
             "workday,reporting,financial_statements,prism,birt,analytics"),

            # ── HCM ──────────────────────────────────────────────────────────
            ("Workday HCM Organisation Structure",
             "Workday HCM organisation hierarchy: supervisory organisations, cost centres, company hierarchies, "
             "matrix management, position management vs headcount vs job management model, staffing models "
             "comparison and when to use each",
             "Configuration", "FRD,FDD,Config", "HCM / Organisation", "Critical",
             "workday,hcm,organisation,supervisory_org,position_management,staffing_model"),

            ("Workday Payroll Configuration",
             "Workday Payroll (US, UK, Canada): pay groups, pay periods, compensation elements, deductions, "
             "earnings, tax withholding setup, payroll accounting, year-end processing, retro pay processing",
             "Configuration", "FRD,FDD,Config", "HCM / Payroll", "Critical",
             "workday,payroll,us_payroll,uk_payroll,compensation,deductions,year_end"),

            ("Workday Recruiting and Talent",
             "Workday Recruiting and Talent Management: job requisition workflow, candidate stages, offer "
             "management, onboarding, performance review cycles, goal alignment, succession planning, "
             "talent calibration",
             "Configuration", "FRD,FDD,Config", "HCM / Talent", "Important",
             "workday,recruiting,talent,performance,onboarding,succession"),

            # ── Integration ───────────────────────────────────────────────────
            ("Workday Integration Patterns",
             "Workday integration framework: EIB (Enterprise Interface Builder), Studio integrations, "
             "Core Connector, Workday Web Services (WWS) SOAP/REST APIs, Workday Extend (serverless), "
             "real-time vs batch patterns, middleware options (MuleSoft, Boomi, Workato)",
             "Integration", "Integration Design", "Integration", "Critical",
             "workday,integration,eib,studio,wws,api,mulesoft,boomi,rest"),

            # ── Data Migration ────────────────────────────────────────────────
            ("Workday Data Migration",
             "Workday data migration: EIB inbound (spreadsheet load), iLoad for HR data, Foundation Data "
             "migration sequencing, conversion object methodology, historical payroll conversion, "
             "testing phases and reconciliation approach",
             "Data Migration", "Migration", "Data Migration", "Critical",
             "workday,migration,eib,iload,foundation_data,conversion,cutover"),

            # ── Go-Live ───────────────────────────────────────────────────────
            ("Workday Go-Live Checklist",
             "Workday go-live checklist: tenant provisioning for production, iLoad final cutover, "
             "security group review, business process finalisation, parallel payroll run, "
             "help text and notifications, change management, hypercare plan",
             "Go-Live", "Go-Live Checklist", "Go-Live", "Critical",
             "workday,go-live,cutover,security,payroll,hypercare,change_management"),

            # ── Adaptive Planning ──────────────────────────────────────────────
            ("Workday Adaptive Planning",
             "Workday Adaptive Planning (budgeting and forecasting): dimension structure, model sheets, "
             "cube sheets, assumptions sheets, GL import from Workday Financials, driver-based modelling, "
             "workflow approvals for budget cycle, integration with OfficeConnect",
             "Configuration", "FRD,FDD,Config", "Planning / Budgeting", "Important",
             "workday,adaptive_planning,budgeting,forecasting,cube_sheets,driver_based"),
        ]
