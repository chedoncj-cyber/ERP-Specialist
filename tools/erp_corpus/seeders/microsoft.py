"""
Microsoft Dynamics 365 Corpus Seeder
Covers: D365 F&O, D365 Business Central, D365 CRM (Sales/Service/Marketing),
        D365 Customer Service / Contact Centre (CCaaS), Copilot Studio
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from tools.erp_corpus.seeder_base import ERPVendorSeeder


class D365FOSeeder(ERPVendorSeeder):
    vendor = "Microsoft D365 F&O"

    @property
    def seed_queries(self):
        return [
            # ── Finance ────────────────────────────────────────────────────────
            ("D365 FO Chart of Accounts",
             "Microsoft Dynamics 365 Finance & Operations chart of accounts design: main account types, "
             "financial dimension structure (business unit, department, cost centre), account structures, "
             "advanced rules, shared chart of accounts vs per-entity, best practices for multi-entity deployments",
             "Configuration", "FRD,FDD,Config", "Finance / General Ledger", "Critical",
             "d365,fo,finance,chart_of_accounts,financial_dimensions,gl"),

            ("D365 FO Financial Reporting",
             "D365 Finance financial reporting: Financial Reporter (Management Reporter), account categories, "
             "row definitions, column definitions, reporting trees, Consolidation module, comparison to Power BI integration",
             "Best Practice", "FRD,FDD", "Finance / Financial Reporting", "Important",
             "d365,fo,financial_reporting,management_reporter,consolidation"),

            ("D365 FO Bank Reconciliation",
             "D365 Finance bank reconciliation: advanced bank reconciliation setup, reconciliation worksheet, "
             "bank statement import (BAI2, MT940, OFX), matching rules, automation, go-live checklist",
             "Configuration", "Config,Go-Live Checklist", "Finance / Treasury", "Important",
             "d365,fo,bank_reconciliation,treasury,bai2,mt940"),

            ("D365 FO Fixed Assets",
             "D365 Finance & Operations fixed assets: asset groups, depreciation profiles (SL, reducing balance, "
             "MACRS), books, value models, IFRS 16 right-of-use assets, disposal, mass creation, migration approach",
             "Configuration", "FRD,FDD,Config", "Finance / Fixed Assets", "Critical",
             "d365,fo,fixed_assets,depreciation,ifrs16,rou"),

            ("D365 FO Data Migration Finance",
             "D365 Finance data migration: Data Management Framework (DMF), composite entities for GL balances, "
             "customer/vendor opening transactions, cutover approach, reconciliation steps, common errors",
             "Data Migration", "Migration", "Finance / Data Migration", "Critical",
             "d365,fo,migration,dmf,data_management,cutover,finance"),

            # ── Supply Chain / Procurement ─────────────────────────────────────
            ("D365 FO Procurement and Sourcing",
             "D365 Finance & Operations Procurement and Sourcing: purchase order workflow, vendor approval, "
             "purchasing policies, procurement hierarchy, three-way matching, vendor payment terms, charges setup",
             "Configuration", "FRD,FDD,Config", "Supply Chain / Procurement", "Critical",
             "d365,fo,procurement,purchase_order,vendor,p2p"),

            ("D365 FO Inventory Management",
             "D365 F&O Inventory Management: inventory dimensions (site, warehouse, batch, serial), costing methods "
             "(FIFO, LIFO, moving average, standard cost), item model groups, inventory posting profiles",
             "Configuration", "FRD,FDD,Config", "Supply Chain / Inventory", "Critical",
             "d365,fo,inventory,costing,warehouse,dimensions"),

            ("D365 FO MRP Master Planning",
             "D365 F&O Master Planning: planned orders, coverage groups, item coverage settings, Planning Optimization "
             "add-in vs deprecated engine, pegging, demand forecasting, intercompany planning",
             "Configuration", "FRD,FDD,Config", "Supply Chain / Planning", "Critical",
             "d365,fo,mrp,master_planning,planning_optimization,demand"),

            # ── Project Accounting ─────────────────────────────────────────────
            ("D365 FO Project Management Accounting",
             "D365 F&O Project Management and Accounting (PMA): project types (time & material, fixed price, "
             "investment), project contracts, project groups, revenue recognition methods, integration with Finance",
             "Configuration", "FRD,FDD,Config", "Project Management Accounting", "Critical",
             "d365,fo,project,pma,time_material,revenue_recognition"),

            # ── Manufacturing ──────────────────────────────────────────────────
            ("D365 FO Manufacturing",
             "D365 F&O Manufacturing: discrete vs process vs lean manufacturing setup, production orders, "
             "BOM and formula management, routes and operations, production costing, shop floor control, "
             "integration with Supply Chain Management (SCM)",
             "Configuration", "FRD,FDD,Config", "Manufacturing", "Critical",
             "d365,fo,manufacturing,bom,production_orders,costing"),

            # ── Security / LCS ─────────────────────────────────────────────────
            ("D365 FO Security Roles",
             "D365 Finance & Operations security: role-based access control, duties, privileges, entry points, "
             "segregation of duties conflict rules, Security Configuration Tool, LCS implementation",
             "Security", "FRD,Config", "Security & Compliance", "Critical",
             "d365,fo,security,rbac,sod,lcs,roles"),

            ("D365 FO LCS Deployment",
             "Microsoft Lifecycle Services (LCS) for D365 F&O: environment types (sandbox, UAT, production), "
             "package deployment, database refresh, cloud-hosted environments, go-live checklist and Azure DevOps integration",
             "Go-Live", "Go-Live Checklist,Config", "Infrastructure / LCS", "Critical",
             "d365,fo,lcs,deployment,azure_devops,go-live,uat"),

            # ── Integration ────────────────────────────────────────────────────
            ("D365 FO Integration Patterns",
             "D365 F&O integration patterns: dual-write (Dataverse sync), Data Management Framework file-based, "
             "OData services, batch API, Logic Apps connectors, ISV middleware (KingswaySoft, Scribe), "
             "event-driven BYOD (bring your own database)",
             "Integration", "Integration Design", "Integration", "Critical",
             "d365,fo,integration,dual_write,dataverse,odata,logic_apps"),
        ]


class D365BCSeeder(ERPVendorSeeder):
    vendor = "Microsoft D365 BC"

    @property
    def seed_queries(self):
        return [
            ("D365 BC Chart of Accounts Setup",
             "Microsoft Dynamics 365 Business Central chart of accounts: account categories, account subcategories, "
             "posting groups (customer, vendor, inventory, general), dimension setup, best practice for SME deployments",
             "Configuration", "FRD,FDD,Config", "Finance / General Ledger", "Critical",
             "d365,bc,business_central,chart_of_accounts,posting_groups,dimensions"),

            ("D365 BC Data Migration",
             "D365 Business Central data migration using Configuration Packages (RapidStart): package templates, "
             "Excel import, migration sequence (master data first, then transactions), validation, common errors",
             "Data Migration", "Migration", "Data Migration", "Critical",
             "d365,bc,migration,rapidstart,configuration_packages,cutover"),

            ("D365 BC Manufacturing Setup",
             "D365 Business Central manufacturing: production BOM, routing, work centres, machine centres, "
             "production orders (simulated, planned, firm planned, released), capacity planning, MRP, costing",
             "Configuration", "FRD,FDD,Config", "Manufacturing", "Critical",
             "d365,bc,manufacturing,bom,routing,production,mrp"),

            ("D365 BC Extensions and AL Development",
             "D365 Business Central customisation via AL extensions: extension vs modification model, "
             "per-tenant extensions (PTEs), AppSource apps, event-driven programming, table extensions, "
             "page extensions, upgrade considerations",
             "Best Practice", "FRD,FDD", "Development / Extensions", "Important",
             "d365,bc,al,extension,customisation,appsource,development"),

            ("D365 BC Go-Live Checklist",
             "D365 Business Central go-live checklist: permission sets review, number series, payment terms, "
             "bank account reconciliation, opening balances, item tracking, posting date lock, smoke tests",
             "Go-Live", "Go-Live Checklist", "Go-Live", "Critical",
             "d365,bc,go-live,cutover,permissions,opening_balances"),
        ]


class D365CRMSeeder(ERPVendorSeeder):
    vendor = "Microsoft D365 CRM"

    @property
    def seed_queries(self):
        return [
            ("D365 CRM Sales Configuration",
             "Microsoft Dynamics 365 Sales configuration: lead and opportunity management, sales process stages, "
             "product catalogue and price lists, quote-to-order-to-invoice, sales territories, forecasting",
             "Configuration", "FRD,FDD,Config", "Sales", "Critical",
             "d365,crm,sales,opportunity,lead,forecasting,price_list"),

            ("D365 CRM Customer Service",
             "D365 Customer Service configuration: case management, queues, routing rules, SLA (service level "
             "agreements), entitlements, knowledge base, email-to-case, Omnichannel for Customer Service",
             "Configuration", "FRD,FDD,Config", "Customer Service", "Critical",
             "d365,crm,customer_service,case,queue,sla,omnichannel"),

            ("D365 CRM Power Platform Integration",
             "D365 CRM and Microsoft Power Platform integration: Power Apps embedded, Power Automate flows, "
             "Power BI dashboards within CRM, Dataverse as shared data layer, Common Data Model considerations",
             "Integration", "Integration Design,FRD", "Power Platform", "Important",
             "d365,crm,power_platform,dataverse,power_automate,power_apps"),

            ("D365 CRM Data Migration",
             "D365 Customer Engagement (CRM) data migration: Data Import Wizard, Kingswaysoft SSIS, Dataverse "
             "Web API bulk operations, duplicate detection rules, cutover plan, test migration approach",
             "Data Migration", "Migration", "Data Migration", "Critical",
             "d365,crm,migration,dataverse,import,cutover"),
        ]


class D365CCaaSSeeder(ERPVendorSeeder):
    vendor = "Microsoft D365 CCaaS"

    @property
    def seed_queries(self):
        return [
            ("D365 CCaaS Omnichannel Setup",
             "Microsoft D365 Customer Service Omnichannel (CCaaS): workstream configuration, channel setup "
             "(chat, voice, SMS, social), routing rules, skill-based routing, agent capacity profiles, "
             "supervisor dashboards, integration with Azure Communication Services",
             "Configuration", "FRD,FDD,Config", "Contact Centre / Omnichannel", "Critical",
             "d365,ccaas,omnichannel,routing,workstream,voice,chat,azure_communication"),

            ("D365 Copilot Studio Bot Integration",
             "Microsoft Copilot Studio (Power Virtual Agents) integration with D365 Omnichannel: bot handoff "
             "to human agents, context variable passing, topic design, authentication, escalation triggers, "
             "Azure Bot Service fallback",
             "Integration", "Integration Design,FRD", "Contact Centre / Bot", "Critical",
             "d365,ccaas,copilot_studio,pva,bot,handoff,azure_bot"),
        ]
