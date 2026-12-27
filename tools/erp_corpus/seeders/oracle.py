"""
Oracle ERP Corpus Seeder
Covers: Oracle Fusion Cloud ERP, Oracle E-Business Suite (EBS), Oracle JD Edwards,
        Oracle NetSuite (see cloud_erp.py for standalone NetSuite)
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from tools.erp_corpus.seeder_base import ERPVendorSeeder


class OracleFusionSeeder(ERPVendorSeeder):
    vendor = "Oracle Fusion Cloud"

    @property
    def seed_queries(self):
        return [
            # ── Financials ────────────────────────────────────────────────────
            ("Oracle Fusion GL Chart of Accounts",
             "Oracle Fusion Cloud Financials chart of accounts (COA): segment design (company, cost centre, "
             "account, intercompany, project, future use), account hierarchies, value sets, cross-validation "
             "rules, secondary ledgers for GAAP/statutory reporting",
             "Configuration", "FRD,FDD,Config", "Financials / General Ledger", "Critical",
             "oracle,fusion,financials,coa,segments,ledger,account_hierarchy"),

            ("Oracle Fusion Subledger Accounting",
             "Oracle Fusion Subledger Accounting (SLA): accounting methods, journal line rules, account derivation "
             "rules, mapping sets, subledger journal entry rule sets, impact on AR/AP/FA/Projects",
             "Configuration", "FRD,FDD,Config", "Financials / Subledger Accounting", "Critical",
             "oracle,fusion,sla,subledger,accounting_rules,journal"),

            ("Oracle Fusion Accounts Payable",
             "Oracle Fusion Cloud Accounts Payable: invoice types, approval workflows (BPM), payment formats "
             "(ACH, BACS, SEPA), bank charges, payment process request, supplier portal setup",
             "Configuration", "FRD,FDD,Config", "Financials / Accounts Payable", "Critical",
             "oracle,fusion,ap,accounts_payable,payment,bpm,supplier"),

            ("Oracle Fusion Accounts Receivable",
             "Oracle Fusion Accounts Receivable: AutoInvoice (import process), transaction types, receipt methods, "
             "lockbox processing, aging buckets, collections workbench, dunning, customer management",
             "Configuration", "FRD,FDD,Config", "Financials / Accounts Receivable", "Critical",
             "oracle,fusion,ar,accounts_receivable,autoinvoice,lockbox,collections"),

            ("Oracle Fusion Fixed Assets",
             "Oracle Fusion Fixed Assets: asset books (corporate and tax), depreciation methods, asset categories, "
             "mass additions from AP, CIP capitalisation, retirement processing, IFRS 16 lease accounting",
             "Configuration", "FRD,FDD,Config", "Financials / Fixed Assets", "Critical",
             "oracle,fusion,fixed_assets,depreciation,ifrs16,lease,cip"),

            ("Oracle Fusion Data Migration",
             "Oracle Fusion Cloud Financials data migration: FBDI (File-Based Data Import) templates, Oracle Data "
             "Integrator (ODI), AIM methodology migration waves, GL opening balances, AR/AP open transactions, "
             "reconciliation approach, common rejection errors",
             "Data Migration", "Migration", "Financials / Data Migration", "Critical",
             "oracle,fusion,migration,fbdi,odi,cutover,opening_balances"),

            # ── Procurement / SCM ─────────────────────────────────────────────
            ("Oracle Fusion Procurement",
             "Oracle Fusion Cloud Procurement: purchasing document types, approval workflows, supplier qualification "
             "management, Oracle Procurement Contracts, self-service procurement (iProcurement), supplier portal",
             "Configuration", "FRD,FDD,Config", "Procurement", "Critical",
             "oracle,fusion,procurement,purchasing,approval,supplier,contracts"),

            ("Oracle Fusion Inventory SCM",
             "Oracle Fusion Supply Chain Management Inventory: organisation structures, item master setup, "
             "costing organisations, subinventories, lot and serial number tracking, cycle counts, min-max planning",
             "Configuration", "FRD,FDD,Config", "Supply Chain / Inventory", "Critical",
             "oracle,fusion,scm,inventory,item_master,costing,serial_lot"),

            # ── HCM ──────────────────────────────────────────────────────────
            ("Oracle Fusion HCM Core HR",
             "Oracle Fusion HCM Core HR: enterprise structure (legal entity, business unit, department), job "
             "and position management, person model, assignment model, payroll integration, security profiles",
             "Configuration", "FRD,FDD,Config", "Human Capital Management", "Critical",
             "oracle,fusion,hcm,core_hr,enterprise_structure,payroll,security"),

            # ── Reporting / OTBI ──────────────────────────────────────────────
            ("Oracle OTBI and Fusion Analytics",
             "Oracle Transactional Business Intelligence (OTBI) and Oracle Fusion Analytics Warehouse (FAW): "
             "pre-built subject areas, ad-hoc reporting, Security Manager roles, FAW data pipeline, "
             "best practices for financial and operational reporting",
             "Best Practice", "FRD,FDD", "Reporting / Analytics", "Important",
             "oracle,fusion,otbi,faw,reporting,analytics,bi"),

            # ── Go-Live ───────────────────────────────────────────────────────
            ("Oracle Fusion Go-Live Checklist",
             "Oracle Fusion Cloud go-live checklist: production environment provisioning, user provisioning, "
             "scheduled processes, data masking in non-prod, cutover activities by module, hypercare plan",
             "Go-Live", "Go-Live Checklist", "Go-Live", "Critical",
             "oracle,fusion,go-live,cutover,hypercare,production"),
        ]


class OracleEBSSeeder(ERPVendorSeeder):
    vendor = "Oracle E-Business Suite"

    @property
    def seed_queries(self):
        return [
            ("Oracle EBS to Fusion Migration",
             "Oracle EBS to Oracle Fusion Cloud migration strategy: lift-and-shift vs reimplementation, "
             "Oracle Adoption Readiness Assessment, data migration tools (EBS-to-Fusion extractors), "
             "timeline estimation, coexistence period considerations",
             "Data Migration", "Migration,FRD", "Migration Planning", "Critical",
             "oracle,ebs,fusion,migration,reimplementation,lift_shift"),

            ("Oracle EBS R12 Key Configurations",
             "Oracle EBS R12 key configuration items: multi-org structure (operating units, inventory orgs), "
             "MOAC (multi-org access control), SOB (set of books), chart of accounts segments, "
             "profile options critical for finance",
             "Configuration", "Config,FRD", "Core Configuration", "Critical",
             "oracle,ebs,r12,multi_org,moac,sob,profile_options"),
        ]


class OracleJDEdwardsSeeder(ERPVendorSeeder):
    vendor = "Oracle JD Edwards"

    @property
    def seed_queries(self):
        return [
            ("JDE EnterpriseOne Finance Setup",
             "JD Edwards EnterpriseOne Financial Management: business unit / account / sub-account / subledger "
             "account structure, AAI (automatic accounting instructions), fiscal date pattern, company setup, "
             "multi-currency setup, common configuration gotchas",
             "Configuration", "FRD,FDD,Config", "Financial Management", "Critical",
             "jde,jd_edwards,enterpriseone,finance,aai,business_unit,multi_currency"),

            ("JDE Distribution and Manufacturing",
             "JD Edwards EnterpriseOne Distribution and Manufacturing: branch/plant structure, item master "
             "(F4101), inventory costing (actual, standard, weighted average), work orders, MRP/MPS, "
             "manufacturing accounting, go-live sequence",
             "Configuration", "FRD,FDD,Config", "Distribution / Manufacturing", "Critical",
             "jde,jd_edwards,distribution,manufacturing,item_master,mrp,costing"),
        ]
