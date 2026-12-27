"""
Manufacturing ERP Corpus Seeder
Covers: Infor CloudSuite Industrial (SyteLine), Infor LN, Epicor Kinetic (ERP10),
        Sage X3, IFS Cloud, SYSPRO
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from tools.erp_corpus.seeder_base import ERPVendorSeeder


class InforCloudSuiteSeeder(ERPVendorSeeder):
    vendor = "Infor CloudSuite"

    @property
    def seed_queries(self):
        return [
            ("Infor CloudSuite Industrial SyteLine Finance",
             "Infor CloudSuite Industrial (SyteLine) financial setup: chart of accounts, unit codes "
             "(profit centre equivalent), journal types, AR/AP configuration, multi-site and multi-company "
             "setup, intercompany transactions, financial close process",
             "Configuration", "FRD,FDD,Config", "Financial Management", "Critical",
             "infor,cloudsuite,syteline,finance,chart_of_accounts,unit_codes,multi_site"),

            ("Infor CloudSuite Manufacturing",
             "Infor CloudSuite Industrial (SyteLine) manufacturing: item master setup, BOM/routing creation, "
             "job orders vs production schedules, APS (advanced planning and scheduling), "
             "shop floor data collection, costing (standard vs actual), WIP accounting",
             "Configuration", "FRD,FDD,Config", "Manufacturing", "Critical",
             "infor,cloudsuite,syteline,manufacturing,bom,routing,aps,wip,costing"),

            ("Infor LN Manufacturing",
             "Infor LN ERP manufacturing configuration: item types and groups, BOM and routing, "
             "project-based manufacturing (ETO), production orders, MRP/MPS, kanban, "
             "enterprise planning (EP), LN BOD messaging for integration",
             "Configuration", "FRD,FDD,Config", "Manufacturing / Infor LN", "Critical",
             "infor,ln,manufacturing,bom,eto,mrp,kanban,bod"),

            ("Infor CloudSuite Go-Live Checklist",
             "Infor CloudSuite go-live checklist: ION integration setup, Mongoose application framework "
             "settings, user provisioning via Infor OS, master data final load, batch job scheduling, "
             "reporting (Birst) go-live steps, cutover timeline",
             "Go-Live", "Go-Live Checklist", "Go-Live", "Critical",
             "infor,cloudsuite,go-live,ion,infor_os,birst,cutover"),
        ]


class EpicorKineticSeeder(ERPVendorSeeder):
    vendor = "Epicor Kinetic"

    @property
    def seed_queries(self):
        return [
            ("Epicor Kinetic Financial Setup",
             "Epicor Kinetic (ERP10) financial management setup: chart of accounts (account, segment1-5), "
             "GL controls and posting rules, company configuration, fiscal calendar, currency setup, "
             "inter-company trading, financial reports (Crystal Reports vs SSRS)",
             "Configuration", "FRD,FDD,Config", "Financial Management", "Critical",
             "epicor,kinetic,erp10,finance,chart_of_accounts,gl_controls,multi_company"),

            ("Epicor Kinetic Manufacturing",
             "Epicor Kinetic manufacturing: part master (non-stock, manufactured, purchased), engineering "
             "workbench (BOM and methods of manufacturing), job management (MFG-STK, MFG-CUS, MFG-WIP), "
             "MRP processing, job costing, outside processing (subcontracting)",
             "Configuration", "FRD,FDD,Config", "Manufacturing", "Critical",
             "epicor,kinetic,manufacturing,bom,job_management,mrp,subcontracting,costing"),

            ("Epicor Kinetic Data Migration",
             "Epicor Kinetic data migration: DMT (Data Migration Tool) for master data, conversion "
             "programs for opening balances and open orders, BEP (business entity process) for "
             "automated imports, testing approach and common errors",
             "Data Migration", "Migration", "Data Migration", "Critical",
             "epicor,kinetic,migration,dmt,conversion,bep,opening_balances"),
        ]


class SageX3Seeder(ERPVendorSeeder):
    vendor = "Sage X3"

    @property
    def seed_queries(self):
        return [
            ("Sage X3 Financial Management",
             "Sage X3 (Sage Enterprise Management) financial management: chart of accounts, analytical "
             "dimensions (cost centres up to 9), accounting codes and automatic journals, payment terms, "
             "bank setup, multi-company and multi-currency, period closing",
             "Configuration", "FRD,FDD,Config", "Financial Management", "Critical",
             "sage_x3,financials,chart_of_accounts,analytical_dimensions,multi_company,period_close"),

            ("Sage X3 Manufacturing and Distribution",
             "Sage X3 manufacturing: product categories, BOM (single-level, multi-level, variant), "
             "work order management, routing operations, production tracking, MRP, inventory sites "
             "and locations, intersite transfers, batch tracking",
             "Configuration", "FRD,FDD,Config", "Manufacturing / Distribution", "Critical",
             "sage_x3,manufacturing,distribution,bom,work_order,mrp,batch_tracking"),
        ]


class IFSCloudSeeder(ERPVendorSeeder):
    vendor = "IFS Cloud"

    @property
    def seed_queries(self):
        return [
            ("IFS Cloud Financial Management",
             "IFS Cloud Financial Management: code part setup (company, cost centre, object, project, "
             "quantity, text — up to 20 code parts), accounting rules, voucher types, "
             "multiple accounting currencies, group consolidation module",
             "Configuration", "FRD,FDD,Config", "Financial Management", "Critical",
             "ifs,cloud,financials,code_parts,cost_centre,accounting_rules,consolidation"),

            ("IFS Cloud Asset Management",
             "IFS Cloud Enterprise Asset Management (EAM): object structure (top objects/functional objects), "
             "preventive maintenance plans, work order types, maintenance programs, spare parts management, "
             "condition monitoring, integration with Finance for cost capture",
             "Configuration", "FRD,FDD,Config", "Asset Management (EAM)", "Critical",
             "ifs,cloud,eam,asset_management,work_order,preventive_maintenance,cost"),

            ("IFS Cloud Manufacturing",
             "IFS Cloud Manufacturing: manufacturing order types (shop order, project-based), product structures "
             "(BOM), routing and operations, MRP/DOP (demand-driven planning), "
             "production planning board, batch lot tracking, quality inspections",
             "Configuration", "FRD,FDD,Config", "Manufacturing", "Critical",
             "ifs,cloud,manufacturing,shop_order,bom,routing,mrp,dop,quality"),

            ("IFS Cloud Go-Live Checklist",
             "IFS Cloud go-live checklist: IFS lifecycle management (ILM) checklist, tenant activation, "
             "user provisioning via IFS Cloud Portal, permission set review, background jobs, "
             "data migration final validation, smoke test scenarios by module",
             "Go-Live", "Go-Live Checklist", "Go-Live", "Critical",
             "ifs,cloud,go-live,cutover,ilm,permission_sets,background_jobs"),
        ]
