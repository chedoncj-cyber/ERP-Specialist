"""
SAP S/4HANA Corpus Seeder
Covers: S/4HANA Cloud (RISE/GROW) + S/4HANA on-premise
Modules: FI, CO, MM, SD, PP, QM, PM, HCM, PS, EWM, TM, GRC, SAC, SCM
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from tools.erp_corpus.seeder_base import ERPVendorSeeder


class SAPSeeder(ERPVendorSeeder):
    vendor = "SAP S/4HANA"

    @property
    def seed_queries(self):
        return [
            # ── Financial Accounting (FI) ──────────────────────────────────────
            ("SAP FI Universal Journal",
             "SAP S/4HANA Universal Journal (ACDOCA table) implementation: what it replaces, how it works, "
             "migration from ECC, impact on reporting and financial close for implementation consultants",
             "Configuration", "FRD,FDD,Config", "Financial Accounting (FI)", "Critical",
             "sap,s4hana,finance,universal_journal,acdoca,migration"),

            ("SAP FI New Asset Accounting",
             "SAP S/4HANA New Asset Accounting: parallel ledgers, depreciation areas, migration from classic "
             "asset accounting in ECC, IFRS and local GAAP configuration, common pitfalls",
             "Configuration", "FRD,FDD,Config", "Financial Accounting (FI)", "Critical",
             "sap,s4hana,asset_accounting,ifrs,depreciation,parallel_ledgers"),

            ("SAP FI Payment Programme",
             "SAP S/4HANA automatic payment programme (F110) configuration: payment methods, house banks, "
             "SEPA BACS SWIFT setup, dunning, cash management integration, go-live checklist",
             "Configuration", "Config,Go-Live Checklist", "Financial Accounting (FI)", "Important",
             "sap,s4hana,payment,f110,sepa,bacs,treasury"),

            ("SAP FI Tax Configuration",
             "SAP S/4HANA tax configuration: tax codes (FTXP), jurisdiction codes, US sales tax, EU VAT, "
             "withholding tax, country-specific requirements, tax determination procedure",
             "Configuration", "Config,FDD", "Financial Accounting (FI)", "Critical",
             "sap,s4hana,tax,vat,withholding,jurisdiction"),

            ("SAP FI Data Migration",
             "SAP S/4HANA Financial Accounting data migration best practices: G/L balance migration, "
             "AR/AP open item migration, asset takeover values, cutover strategy, reconciliation approach",
             "Data Migration", "Migration", "Financial Accounting (FI)", "Critical",
             "sap,s4hana,migration,cutover,finance,ar,ap,gl"),

            # ── Controlling (CO) ──────────────────────────────────────────────
            ("SAP CO Cost Centre Accounting",
             "SAP S/4HANA Controlling: cost centre hierarchy design, profit centre structure, internal orders, "
             "cost element categories, assessment cycles, allocations — implementation best practices",
             "Configuration", "FRD,FDD,Config", "Controlling (CO)", "Critical",
             "sap,s4hana,controlling,cost_centre,profit_centre,co"),

            ("SAP CO Product Costing",
             "SAP S/4HANA Product Cost Planning and Cost Object Controlling: standard cost vs actual cost, "
             "BOM/routing integration, WIP calculation, variance settlement, MTO vs MTS scenarios",
             "Configuration", "FRD,FDD", "Controlling (CO)", "Critical",
             "sap,s4hana,product_costing,manufacturing,bom,variance"),

            ("SAP CO Profitability Analysis",
             "SAP S/4HANA Profitability Analysis (CO-PA): account-based vs costing-based CO-PA, "
             "characteristics, value fields, derivation rules, migration considerations in S/4HANA",
             "Configuration", "FRD,FDD,Config", "Controlling (CO)", "Important",
             "sap,s4hana,copa,profitability,costing"),

            # ── Materials Management (MM) ──────────────────────────────────────
            ("SAP MM Procurement to Pay",
             "SAP S/4HANA Materials Management P2P: purchasing organisation structure, purchasing groups, "
             "material master setup, info records, source lists, automatic PO creation, three-way match",
             "Configuration", "FRD,FDD,Config", "Materials Management (MM)", "Critical",
             "sap,s4hana,mm,procurement,p2p,purchase_order,goods_receipt"),

            ("SAP MM Inventory Management",
             "SAP S/4HANA inventory management: storage location determination, movement types, special stocks "
             "(consignment, project, pipeline), physical inventory, inventory valuation FIFO MAVC",
             "Configuration", "FRD,FDD,Config", "Materials Management (MM)", "Critical",
             "sap,s4hana,inventory,warehouse,movement_types,valuation"),

            ("SAP MM Data Migration",
             "SAP S/4HANA Materials Management data migration: material master migration (LSMW/LTMC), "
             "open purchase order migration, vendor master data, batch migration, common errors and fixes",
             "Data Migration", "Migration", "Materials Management (MM)", "Critical",
             "sap,s4hana,mm,migration,material_master,vendor,ltmc"),

            # ── Sales and Distribution (SD) ────────────────────────────────────
            ("SAP SD Order to Cash",
             "SAP S/4HANA Sales and Distribution O2C: sales organisation structure, distribution channel, "
             "division, sales area, pricing procedure, condition types, output determination",
             "Configuration", "FRD,FDD,Config", "Sales and Distribution (SD)", "Critical",
             "sap,s4hana,sd,o2c,sales,pricing,order_management"),

            ("SAP SD Credit Management",
             "SAP S/4HANA credit management (FSCM): credit segments, credit rules, automatic credit check, "
             "risk classes, credit exposure calculation, integration with FI, go-live steps",
             "Configuration", "Config,FDD", "Sales and Distribution (SD)", "Important",
             "sap,s4hana,credit_management,fscm,risk"),

            # ── Production Planning (PP) ──────────────────────────────────────
            ("SAP PP MRP and Demand Planning",
             "SAP S/4HANA Production Planning MRP: material requirements planning setup, MRP types, lot sizing, "
             "planning horizon, MRP areas, MPS, pMRP for high-volume manufacturing",
             "Configuration", "FRD,FDD,Config", "Production Planning (PP)", "Critical",
             "sap,s4hana,pp,mrp,manufacturing,demand_planning,bom"),

            # ── HCM / SuccessFactors ───────────────────────────────────────────
            ("SAP HCM Payroll Integration",
             "SAP S/4HANA HCM and SuccessFactors integration: payroll posting to FI, cost centre assignments, "
             "employee master data replication, side-by-side deployment scenarios, middleware options",
             "Integration", "Integration Design,FRD", "Human Capital Management (HCM)", "Critical",
             "sap,s4hana,hcm,payroll,successfactors,integration"),

            # ── RISE / Cloud Migration ─────────────────────────────────────────
            ("SAP RISE with S/4HANA",
             "SAP RISE with S/4HANA: what is included, BTP (Business Technology Platform), clean core "
             "strategy, extensibility guidelines, side-by-side extension vs in-app modification, "
             "migration factory approach and tools",
             "Configuration", "FRD,FDD", "SAP RISE / Cloud", "Critical",
             "sap,rise,s4hana,cloud,btp,clean_core,migration"),

            ("SAP S/4HANA System Conversion",
             "SAP S/4HANA system conversion from ECC (brownfield): SUM tool, SPDD/SPAU, simplification "
             "catalogue items, pre-checks, mandatory simplification items, project phases, timeline",
             "Data Migration", "Migration,Config", "SAP RISE / Cloud", "Critical",
             "sap,s4hana,conversion,ecc,brownfield,sum,migration"),

            # ── Integration / BTP ─────────────────────────────────────────────
            ("SAP BTP Integration Suite",
             "SAP BTP Integration Suite (formerly SAP Integration Suite / CPI): connecting S/4HANA to "
             "third-party systems, pre-built integration packages, iFlow design, error handling, monitoring",
             "Integration", "Integration Design", "SAP BTP / Integration", "Important",
             "sap,btp,integration_suite,cpi,api,iflow"),

            # ── Go-Live ────────────────────────────────────────────────────────
            ("SAP S/4HANA Go-Live Checklist",
             "SAP S/4HANA go-live checklist: cutover plan activities, batch job scheduling, authorisation "
             "testing, smoke test scenarios, hyper-care plan, production support model, rollback criteria",
             "Go-Live", "Go-Live Checklist", "Go-Live", "Critical",
             "sap,s4hana,go-live,cutover,hypercare,uat"),

            # ── Security / Authorisations ──────────────────────────────────────
            ("SAP GRC Access Control",
             "SAP GRC Access Control for S/4HANA: role design methodology, Fiori app authorisation, "
             "segregation of duties (SoD) conflicts, emergency access management, role mining approach",
             "Security", "FRD,FDD,Config", "GRC / Security", "Critical",
             "sap,s4hana,grc,access_control,authorisation,sod,fiori"),

            # ── EWM Warehousing ────────────────────────────────────────────────
            ("SAP EWM Configuration",
             "SAP S/4HANA Extended Warehouse Management (EWM) embedded vs decentralised: warehouse structure, "
             "storage types, sections, bins, handling unit management, process orientated storage control",
             "Configuration", "FRD,FDD,Config", "Extended Warehouse Management (EWM)", "Critical",
             "sap,s4hana,ewm,warehouse,wm,goods_receipt,putaway"),
        ]


class SAPECCSeeder(ERPVendorSeeder):
    vendor = "SAP ECC"

    @property
    def seed_queries(self):
        return [
            ("SAP ECC to S/4HANA migration planning",
             "SAP ECC 6.0 to S/4HANA migration planning: greenfield vs brownfield vs bluefield comparison, "
             "readiness checks, simplification catalogue, timeline estimation, risk factors",
             "Data Migration", "Migration,FRD", "Migration Planning", "Critical",
             "sap,ecc,s4hana,migration,greenfield,brownfield,bluefield"),

            ("SAP ECC FI GL year-end close",
             "SAP ECC Financial Accounting year-end closing procedure: document types lock, depreciation run, "
             "GR/IR clearing, forex revaluation, financial statement creation, common errors and fixes",
             "Best Practice", "Config,FDD", "Financial Accounting (FI)", "Critical",
             "sap,ecc,finance,year_end,close,depreciation,forex"),
        ]
