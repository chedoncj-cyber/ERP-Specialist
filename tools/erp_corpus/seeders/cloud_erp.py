"""
Cloud ERP Corpus Seeder
Covers: NetSuite, Acumatica, Odoo, Sage Intacct, Xero (accounting), QuickBooks Enterprise
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from tools.erp_corpus.seeder_base import ERPVendorSeeder


class NetSuiteSeeder(ERPVendorSeeder):
    vendor = "NetSuite"

    @property
    def seed_queries(self):
        return [
            ("NetSuite Subsidiary and Account Setup",
             "Oracle NetSuite multi-subsidiary setup: legal entity structure, intercompany transactions, "
             "consolidation, chart of accounts segments (account, department, class, location, custom), "
             "account types, opening balances migration approach",
             "Configuration", "FRD,FDD,Config", "Financials / Setup", "Critical",
             "netsuite,financials,subsidiary,chart_of_accounts,consolidation,segments"),

            ("NetSuite Order Management",
             "NetSuite order management: sales order types, fulfilment, pick-pack-ship workflow, "
             "customer payment processing, item types (inventory, non-inventory, service, assembly), "
             "advanced revenue recognition (ARM/ASC 606)",
             "Configuration", "FRD,FDD,Config", "Order Management / Sales", "Critical",
             "netsuite,order_management,sales_order,fulfillment,revenue_recognition,arm"),

            ("NetSuite SuiteScript and Customisation",
             "NetSuite SuiteScript 2.x customisation: script types (client, user event, scheduled, Suitelet, "
             "RESTlet, workflow action), SuiteFlow workflows, SuiteBuilder custom records, SuiteApp deployment, "
             "performance considerations and governor limits",
             "Best Practice", "FRD,FDD", "Customisation / SuiteScript", "Important",
             "netsuite,suitescript,customisation,suitelet,restlet,suitebuilderm,workflow"),

            ("NetSuite Data Migration",
             "NetSuite data migration: CSV import, SuiteCloud Data Import, Import Assistant, "
             "migration sequence (chart of accounts → items → customers/vendors → open transactions), "
             "reconciliation, go-live cutover approach",
             "Data Migration", "Migration", "Data Migration", "Critical",
             "netsuite,migration,csv_import,cutover,opening_balances,items,customers"),

            ("NetSuite Go-Live Checklist",
             "NetSuite go-live checklist: user role and permission review, saved searches audit, "
             "scheduled scripts, email alerts, payment processing setup, bank feeds activation, "
             "beginning balances locked, smoke test script",
             "Go-Live", "Go-Live Checklist", "Go-Live", "Critical",
             "netsuite,go-live,cutover,permissions,bank_feeds,smoke_test"),
        ]


class AcumaticaSeeder(ERPVendorSeeder):
    vendor = "Acumatica"

    @property
    def seed_queries(self):
        return [
            ("Acumatica Financial Management",
             "Acumatica Cloud ERP Financial Management: company and branch setup, chart of accounts, "
             "sub-accounts (segments), financial periods, tax zones and categories, currency setup, "
             "posting classes and journal transaction flow",
             "Configuration", "FRD,FDD,Config", "Financials", "Critical",
             "acumatica,financials,chart_of_accounts,sub_accounts,tax,currency,branch"),

            ("Acumatica Customisation Framework",
             "Acumatica customisation framework: Customisation Projects, DAC extension (data access class), "
             "BLC (business logic controller) extension, screen-based workflows, push notifications, "
             "low-code workflow and approval maps",
             "Best Practice", "FRD,FDD", "Customisation", "Important",
             "acumatica,customisation,dac,blc,workflow,approval,low_code"),
        ]


class OdooSeeder(ERPVendorSeeder):
    vendor = "Odoo"

    @property
    def seed_queries(self):
        return [
            ("Odoo Module Selection and Setup",
             "Odoo ERP module selection for SMEs: recommended module sequence (Accounting → Inventory → "
             "Purchase → Sales → Manufacturing → HR → CRM), chart of accounts localisation packages, "
             "fiscal positions, payment terms, company currency",
             "Configuration", "FRD,FDD,Config", "Setup / Module Selection", "Critical",
             "odoo,modules,accounting,inventory,sales,manufacturing,localisation"),

            ("Odoo Accounting Configuration",
             "Odoo Accounting: chart of accounts (UK, EU, US), journal types, payment methods, reconciliation "
             "models, bank feed integration (Ponto, Yodlee), tax groups and fiscal positions, "
             "deferred revenue/expense automation",
             "Configuration", "FRD,FDD,Config", "Accounting", "Critical",
             "odoo,accounting,chart_of_accounts,bank_feed,tax,reconciliation,deferred"),

            ("Odoo Manufacturing MRP",
             "Odoo Manufacturing (MRP): Bill of Materials types (storable product vs kit vs phantom), "
             "work centres, routings, work orders, manufacturing orders, inventory replenishment rules, "
             "make-to-order vs make-to-stock",
             "Configuration", "FRD,FDD,Config", "Manufacturing", "Critical",
             "odoo,manufacturing,mrp,bom,work_centre,routing,mto,mts"),

            ("Odoo Data Migration",
             "Odoo data migration: import CSV via UI, xmlrpc/JSON-RPC API bulk import, OpenUpgrade for "
             "version migration, data cleaning checklist, sequence of master data imports, common errors",
             "Data Migration", "Migration", "Data Migration", "Critical",
             "odoo,migration,csv_import,api,xmlrpc,openupgrade,cutover"),
        ]


class SageIntacctSeeder(ERPVendorSeeder):
    vendor = "Sage Intacct"

    @property
    def seed_queries(self):
        return [
            ("Sage Intacct Dimensions and COA",
             "Sage Intacct financial setup: chart of accounts (account type, normal balance), "
             "dimensions (department, location, project, class, customer, vendor, employee — up to 12 user-defined), "
             "statistical accounts, multi-entity and intercompany consolidation",
             "Configuration", "FRD,FDD,Config", "Financials / Setup", "Critical",
             "intacct,sage,chart_of_accounts,dimensions,multi_entity,consolidation"),

            ("Sage Intacct Project Accounting",
             "Sage Intacct project accounting: project types, project billing (time & materials, fixed bid, "
             "milestone), revenue recognition (percent complete, completed contract), project resource management, "
             "integration with Salesforce CRM",
             "Configuration", "FRD,FDD,Config", "Project Accounting", "Critical",
             "intacct,sage,project_accounting,billing,revenue_recognition,salesforce"),
        ]
