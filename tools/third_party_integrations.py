"""
Third-Party Application Integration Registry — ERP Data Caucus v4

Top 30 most-used third-party applications that integrate with ERP systems.
Covers all 16 ERP platforms across all modules: documentation, setup guides,
and case studies for every app × ERP combination.

Used by:
  caucus_refresh.py   — daily web scan for new integration docs
  case_studies.py     — live query enrichment per caucus call
  erp_caucus.py       — 3rd party context block injected into synthesis prompt
"""

# ── Top 30 Third-Party Applications ──────────────────────────────────────────

THIRD_PARTY_APPS = [
    # ── CRM ───────────────────────────────────────────────────────────────────
    {
        "id":          "salesforce",
        "name":        "Salesforce",
        "category":    "CRM",
        "docs_domain": "developer.salesforce.com",
        "help_domain": "help.salesforce.com",
        "community":   "trailhead.salesforce.com",
        "description": "World's #1 CRM — lead/opportunity/account management, CPQ, Service Cloud",
        "modules":     ["CRM", "Sales", "Service", "Marketing", "Finance", "Order Management"],
        "key_integration_patterns": ["Bi-directional account sync", "Quote-to-Cash", "Order-to-Invoice"],
    },
    {
        "id":          "hubspot",
        "name":        "HubSpot",
        "category":    "CRM / Marketing Automation",
        "docs_domain": "developers.hubspot.com",
        "help_domain": "knowledge.hubspot.com",
        "community":   "community.hubspot.com",
        "description": "SME CRM, marketing, sales, and service hub with native ERP connectors",
        "modules":     ["CRM", "Sales", "Marketing", "Finance", "Service"],
        "key_integration_patterns": ["Contact/deal sync", "Invoice push", "Marketing ROI"],
    },
    {
        "id":          "zoho_crm",
        "name":        "Zoho CRM",
        "category":    "CRM",
        "docs_domain": "www.zoho.com/crm/developer",
        "help_domain": "help.zoho.com",
        "community":   "help.zoho.com/portal/en/community",
        "description": "SME CRM suite with ERP bridge via Zoho Flow and Deluge",
        "modules":     ["CRM", "Sales", "Finance"],
        "key_integration_patterns": ["Account/contact sync", "Invoice creation", "Pipeline→Order"],
    },
    # ── eCommerce ────────────────────────────────────────────────────────────
    {
        "id":          "shopify",
        "name":        "Shopify",
        "category":    "eCommerce",
        "docs_domain": "shopify.dev",
        "help_domain": "help.shopify.com",
        "community":   "community.shopify.com",
        "description": "Leading eCommerce platform — order, inventory, fulfilment sync with ERP",
        "modules":     ["Finance", "Inventory", "Order Management", "Accounts Receivable", "Warehousing"],
        "key_integration_patterns": ["Order-to-Invoice", "Inventory sync", "Customer sync", "Returns"],
    },
    {
        "id":          "woocommerce",
        "name":        "WooCommerce",
        "category":    "eCommerce",
        "docs_domain": "developer.woocommerce.com",
        "help_domain": "woocommerce.com/document",
        "community":   "wordpress.org/support/plugin/woocommerce",
        "description": "WordPress-based eCommerce — open API for ERP sync",
        "modules":     ["Finance", "Inventory", "Order Management"],
        "key_integration_patterns": ["Order sync", "Product/price sync", "Stock levels"],
    },
    {
        "id":          "magento",
        "name":        "Adobe Commerce (Magento)",
        "category":    "eCommerce",
        "docs_domain": "developer.adobe.com/commerce",
        "help_domain": "experienceleague.adobe.com/docs/commerce",
        "community":   "community.magento.com",
        "description": "Enterprise eCommerce platform with deep ERP integration marketplace",
        "modules":     ["Finance", "Inventory", "Order Management", "Pricing", "Customer"],
        "key_integration_patterns": ["ERP price/catalogue push", "Order flow", "Customer data"],
    },
    {
        "id":          "bigcommerce",
        "name":        "BigCommerce",
        "category":    "eCommerce",
        "docs_domain": "developer.bigcommerce.com",
        "help_domain": "support.bigcommerce.com",
        "community":   "support.bigcommerce.com/s/group/0F913000000HLjECAW",
        "description": "SaaS eCommerce with native ERP connector apps and REST API",
        "modules":     ["Finance", "Inventory", "Order Management"],
        "key_integration_patterns": ["Order-to-ERP", "Inventory sync", "Customer accounts"],
    },
    {
        "id":          "amazon",
        "name":        "Amazon Seller Central / Vendor Central",
        "category":    "Marketplace",
        "docs_domain": "developer-docs.amazon.com/sp-api",
        "help_domain": "sellercentral.amazon.com/help",
        "community":   "sellercentral.amazon.com/forums",
        "description": "Amazon marketplace orders, fulfilment (FBA/MFN) and invoicing into ERP",
        "modules":     ["Finance", "Inventory", "Order Management", "Warehousing", "Accounts Receivable"],
        "key_integration_patterns": ["SP-API order pull", "Inventory sync", "Invoice reconciliation"],
    },
    # ── Payments ─────────────────────────────────────────────────────────────
    {
        "id":          "stripe",
        "name":        "Stripe",
        "category":    "Payments",
        "docs_domain": "stripe.com/docs",
        "help_domain": "support.stripe.com",
        "community":   "stripe.com/docs/changelog",
        "description": "Payment processing, subscriptions, invoicing — sync to ERP AR/GL",
        "modules":     ["Finance", "Accounts Receivable", "Cash Management", "Subscriptions"],
        "key_integration_patterns": ["Payment reconciliation", "Invoice sync", "Subscription billing"],
    },
    {
        "id":          "paypal",
        "name":        "PayPal / Braintree",
        "category":    "Payments",
        "docs_domain": "developer.paypal.com",
        "help_domain": "www.paypal.com/us/smarthelp/home",
        "community":   "www.paypal-community.com",
        "description": "PayPal and Braintree payment gateway with ERP cash reconciliation",
        "modules":     ["Finance", "Accounts Receivable", "Cash Management"],
        "key_integration_patterns": ["Payment posting", "Reconciliation", "Refund handling"],
    },
    {
        "id":          "square",
        "name":        "Square",
        "category":    "Payments / POS",
        "docs_domain": "developer.squareup.com",
        "help_domain": "squareup.com/help",
        "community":   "www.sellercommunity.com",
        "description": "POS and payment processing with ERP sales/inventory sync",
        "modules":     ["Finance", "Inventory", "Sales", "Accounts Receivable"],
        "key_integration_patterns": ["POS-to-ERP sales", "Inventory deduction", "Payment posting"],
    },
    # ── HR / Payroll ──────────────────────────────────────────────────────────
    {
        "id":          "adp",
        "name":        "ADP Workforce Now / ADP Global Payroll",
        "category":    "HR / Payroll",
        "docs_domain": "developers.adp.com",
        "help_domain": "adp.com/resources",
        "community":   "community.adp.com",
        "description": "Global payroll processing with journal entry and GL integration to ERP",
        "modules":     ["HR", "Payroll", "Finance", "General Ledger", "Project Accounting"],
        "key_integration_patterns": ["Payroll journal to GL", "Employee master sync", "Cost centre mapping"],
    },
    {
        "id":          "bamboohr",
        "name":        "BambooHR",
        "category":    "HR",
        "docs_domain": "documentation.bamboohr.com",
        "help_domain": "help.bamboohr.com",
        "community":   "community.bamboohr.com",
        "description": "SME HRIS with employee lifecycle and ERP headcount/cost integration",
        "modules":     ["HR", "Finance", "Payroll"],
        "key_integration_patterns": ["Employee sync", "Cost centre", "Leave accruals to ERP"],
    },
    {
        "id":          "ceridian",
        "name":        "Ceridian Dayforce",
        "category":    "HR / Payroll / WFM",
        "docs_domain": "developers.ceridian.com",
        "help_domain": "help.ceridian.com",
        "community":   "community.ceridian.com",
        "description": "Full HCM/payroll/workforce management with real-time ERP GL posting",
        "modules":     ["HR", "Payroll", "Finance", "General Ledger", "Project Accounting"],
        "key_integration_patterns": ["Real-time GL posting", "Employee master", "Time & attendance"],
    },
    {
        "id":          "paychex",
        "name":        "Paychex Flex",
        "category":    "HR / Payroll",
        "docs_domain": "developer.paychex.com",
        "help_domain": "www.paychex.com/articles",
        "community":   "community.paychex.com",
        "description": "SME US payroll with general ledger export to ERP",
        "modules":     ["HR", "Payroll", "Finance", "General Ledger"],
        "key_integration_patterns": ["GL journal export", "Employee sync", "Tax filings"],
    },
    # ── Business Intelligence / Analytics ────────────────────────────────────
    {
        "id":          "power_bi",
        "name":        "Microsoft Power BI",
        "category":    "Business Intelligence",
        "docs_domain": "learn.microsoft.com/en-us/power-bi",
        "help_domain": "powerbi.microsoft.com/en-us/support",
        "community":   "community.powerbi.com",
        "description": "Microsoft BI with native ERP connectors — OData, Direct Query, dataflows",
        "modules":     ["Finance", "Sales", "Operations", "HR", "Supply Chain", "All Modules"],
        "key_integration_patterns": ["OData ERP feed", "Direct Query", "Automated refresh"],
    },
    {
        "id":          "tableau",
        "name":        "Tableau / Tableau Cloud",
        "category":    "Business Intelligence",
        "docs_domain": "help.tableau.com",
        "help_domain": "help.tableau.com",
        "community":   "community.tableau.com",
        "description": "Enterprise analytics with JDBC/ODBC, native ERP connectors",
        "modules":     ["Finance", "Sales", "Operations", "Supply Chain"],
        "key_integration_patterns": ["JDBC live query", "Scheduled extracts", "ERP data source"],
    },
    {
        "id":          "qlik",
        "name":        "Qlik Sense / QlikView",
        "category":    "Business Intelligence",
        "docs_domain": "help.qlik.com",
        "help_domain": "community.qlik.com",
        "community":   "community.qlik.com",
        "description": "Associative analytics with native SAP, Oracle, and Dynamics connectors",
        "modules":     ["Finance", "Sales", "Supply Chain", "Operations"],
        "key_integration_patterns": ["SAP BW connector", "ODBC extract", "Real-time streaming"],
    },
    # ── Integration / iPaaS ───────────────────────────────────────────────────
    {
        "id":          "boomi",
        "name":        "Dell Boomi / Boomi AtomSphere",
        "category":    "Integration Platform (iPaaS)",
        "docs_domain": "help.boomi.com",
        "help_domain": "community.boomi.com",
        "community":   "community.boomi.com",
        "description": "Leading iPaaS with pre-built ERP connectors for all major platforms",
        "modules":     ["All Modules", "Finance", "HR", "CRM", "eCommerce", "Supply Chain"],
        "key_integration_patterns": ["Pre-built ERP connectors", "EDI", "Master data sync", "Process automation"],
    },
    {
        "id":          "mulesoft",
        "name":        "MuleSoft Anypoint Platform",
        "category":    "Integration Platform (iPaaS)",
        "docs_domain": "docs.mulesoft.com",
        "help_domain": "help.mulesoft.com",
        "community":   "help.mulesoft.com/s",
        "description": "Salesforce-owned iPaaS with Exchange marketplace of ERP connectors",
        "modules":     ["All Modules", "Finance", "HR", "CRM", "Supply Chain"],
        "key_integration_patterns": ["Anypoint Exchange connectors", "API-led connectivity", "CDC"],
    },
    {
        "id":          "power_automate",
        "name":        "Microsoft Power Automate / Azure Logic Apps",
        "category":    "Integration / RPA",
        "docs_domain": "learn.microsoft.com/en-us/power-automate",
        "help_domain": "powerautomate.microsoft.com/en-us/support",
        "community":   "powerusers.microsoft.com/t5/Microsoft-Power-Automate",
        "description": "Microsoft low-code automation with 1000+ connectors including all D365 modules",
        "modules":     ["All Modules", "Finance", "HR", "CRM", "Operations"],
        "key_integration_patterns": ["D365 native connector", "Approval workflows", "Data sync flows"],
    },
    {
        "id":          "workato",
        "name":        "Workato",
        "category":    "Integration Platform (iPaaS)",
        "docs_domain": "docs.workato.com",
        "help_domain": "support.workato.com",
        "community":   "community.workato.com",
        "description": "Enterprise iPaaS with ERP recipe library for SAP, Oracle, D365, NetSuite",
        "modules":     ["Finance", "HR", "CRM", "eCommerce", "Supply Chain", "All Modules"],
        "key_integration_patterns": ["Recipe library", "Real-time sync", "Smart connectors"],
    },
    {
        "id":          "zapier",
        "name":        "Zapier",
        "category":    "Integration / Automation",
        "docs_domain": "zapier.com/developer",
        "help_domain": "help.zapier.com",
        "community":   "community.zapier.com",
        "description": "SME automation connecting 6000+ apps including ERP modules",
        "modules":     ["Finance", "CRM", "HR", "eCommerce"],
        "key_integration_patterns": ["Trigger-action automation", "Multi-step Zaps", "ERP data push"],
    },
    # ── Document / eSignature ─────────────────────────────────────────────────
    {
        "id":          "docusign",
        "name":        "DocuSign",
        "category":    "eSignature / Contract Management",
        "docs_domain": "developers.docusign.com",
        "help_domain": "support.docusign.com",
        "community":   "community.docusign.com",
        "description": "eSignature and CLM integrated into ERP procurement, sales, and HR workflows",
        "modules":     ["Procurement", "Sales", "HR", "Finance", "Legal"],
        "key_integration_patterns": ["PO approval signature", "Contract lifecycle", "HR onboarding forms"],
    },
    # ── Expense / Travel ──────────────────────────────────────────────────────
    {
        "id":          "concur",
        "name":        "SAP Concur",
        "category":    "Expense / Travel Management",
        "docs_domain": "developer.concur.com",
        "help_domain": "www.concurtraining.com",
        "community":   "community.concur.com",
        "description": "Expense and travel management with native ERP AP/GL posting",
        "modules":     ["Finance", "Accounts Payable", "General Ledger", "Project Accounting", "HR"],
        "key_integration_patterns": ["Expense-to-AP posting", "GL mapping", "Project cost allocation"],
    },
    {
        "id":          "expensify",
        "name":        "Expensify / Ramp",
        "category":    "Expense Management",
        "docs_domain": "integrations.expensify.com",
        "help_domain": "help.expensify.com",
        "community":   "community.expensify.com",
        "description": "SME expense management with ERP export and GL coding",
        "modules":     ["Finance", "Accounts Payable", "General Ledger"],
        "key_integration_patterns": ["GL export", "AP integration", "Receipt capture to ERP"],
    },
    # ── Procurement / BSM ─────────────────────────────────────────────────────
    {
        "id":          "coupa",
        "name":        "Coupa",
        "category":    "Procurement / BSM",
        "docs_domain": "success.coupa.com",
        "help_domain": "success.coupa.com/Support",
        "community":   "success.coupa.com/Community",
        "description": "Business spend management with ERP PO/invoice/supplier master integration",
        "modules":     ["Procurement", "Finance", "Accounts Payable", "Supply Chain", "Contracts"],
        "key_integration_patterns": ["PO sync", "Invoice matching", "Supplier portal", "GL coding"],
    },
    # ── Tax Compliance ────────────────────────────────────────────────────────
    {
        "id":          "avalara",
        "name":        "Avalara AvaTax",
        "category":    "Tax Compliance",
        "docs_domain": "developer.avalara.com",
        "help_domain": "help.avalara.com",
        "community":   "community.avalara.com",
        "description": "Automated sales tax / VAT / GST calculation in real-time for all ERP transactions",
        "modules":     ["Finance", "Sales", "Accounts Receivable", "eCommerce", "Order Management"],
        "key_integration_patterns": ["Real-time tax calc", "Tax return filing", "Nexus determination"],
    },
    {
        "id":          "vertex",
        "name":        "Vertex Tax",
        "category":    "Tax Compliance",
        "docs_domain": "developer.vertexinc.com",
        "help_domain": "helpcenter.vertexinc.com",
        "community":   "community.vertexinc.com",
        "description": "Enterprise tax engine for complex global tax in ERP transactions",
        "modules":     ["Finance", "Sales", "Procurement", "Accounts Receivable", "Accounts Payable"],
        "key_integration_patterns": ["ERP tax plug-in", "Global VAT/GST", "Tax jurisdiction mapping"],
    },
    # ── Shipping / Logistics ──────────────────────────────────────────────────
    {
        "id":          "shipstation",
        "name":        "ShipStation",
        "category":    "Shipping / Logistics",
        "docs_domain": "help.shipstation.com/hc/en-us/categories/360001188991",
        "help_domain": "help.shipstation.com",
        "community":   "community.shipstation.com",
        "description": "Multi-carrier shipping with ERP order/fulfilment sync",
        "modules":     ["Warehousing", "Inventory", "Order Management", "Finance"],
        "key_integration_patterns": ["Order pull from ERP", "Shipment confirmation back to ERP", "Carrier rates"],
    },
    # ── Customer Support ──────────────────────────────────────────────────────
    {
        "id":          "zendesk",
        "name":        "Zendesk",
        "category":    "Customer Support",
        "docs_domain": "developer.zendesk.com",
        "help_domain": "support.zendesk.com",
        "community":   "support.zendesk.com/hc/en-us/community/topics",
        "description": "Customer service platform with ERP order/account data surfaced in support tickets",
        "modules":     ["CRM", "Sales", "Service", "Finance", "Order Management"],
        "key_integration_patterns": ["Order lookup in tickets", "Customer 360", "Case-to-ERP escalation"],
    },
]

# ── ERP → 3rd Party Application Integration Affinity Map ─────────────────────
# Which apps are most commonly integrated with which ERPs (top 10 per ERP)

ERP_INTEGRATION_AFFINITY: dict[str, list[str]] = {
    "SAP S/4HANA": [
        "salesforce", "concur", "avalara", "vertex", "power_bi",
        "docusign", "coupa", "boomi", "mulesoft", "tableau",
    ],
    "Microsoft Dynamics 365 F&O": [
        "power_bi", "power_automate", "docusign", "avalara", "salesforce",
        "adp", "ceridian", "coupa", "boomi", "shopify",
    ],
    "Microsoft Dynamics 365 Business Central": [
        "shopify", "power_bi", "power_automate", "stripe", "avalara",
        "hubspot", "docusign", "adp", "zapier", "woocommerce",
    ],
    "Microsoft Dynamics 365 CRM (Customer Engagement)": [
        "power_bi", "power_automate", "docusign", "mailchimp", "linkedin",
        "salesforce", "hubspot", "zapier", "stripe", "zendesk",
    ],
    "Microsoft Dynamics 365 Contact Centre (CCaaS)": [
        "power_bi", "power_automate", "zendesk", "salesforce", "hubspot",
        "docusign", "zapier", "stripe", "mulesoft", "workato",
    ],
    "Oracle Fusion Cloud ERP": [
        "salesforce", "avalara", "vertex", "coupa", "power_bi",
        "tableau", "boomi", "mulesoft", "docusign", "ceridian",
    ],
    "Oracle NetSuite": [
        "salesforce", "shopify", "stripe", "avalara", "hubspot",
        "adp", "power_bi", "boomi", "workato", "amazon",
    ],
    "Workday": [
        "salesforce", "adp", "ceridian", "power_bi", "tableau",
        "docusign", "boomi", "mulesoft", "concur", "bamboohr",
    ],
    "IFS Cloud": [
        "salesforce", "power_bi", "docusign", "boomi", "avalara",
        "shipstation", "coupa", "workato", "stripe", "mulesoft",
    ],
    "Sage Intacct / Sage X3": [
        "salesforce", "hubspot", "stripe", "avalara", "adp",
        "shopify", "power_bi", "zapier", "docusign", "bamboohr",
    ],
    "Epicor ERP": [
        "salesforce", "shopify", "power_bi", "avalara", "adp",
        "docusign", "boomi", "shipstation", "hubspot", "stripe",
    ],
    "Infor CloudSuite": [
        "salesforce", "power_bi", "avalara", "boomi", "docusign",
        "adp", "coupa", "mulesoft", "concur", "tableau",
    ],
    "Unit4 ERP": [
        "salesforce", "power_bi", "docusign", "adp", "ceridian",
        "hubspot", "boomi", "avalara", "workato", "bamboohr",
    ],
    "Acumatica": [
        "salesforce", "shopify", "stripe", "avalara", "hubspot",
        "adp", "power_bi", "zapier", "shipstation", "woocommerce",
    ],
    "SYSPRO": [
        "salesforce", "shopify", "power_bi", "avalara", "adp",
        "docusign", "boomi", "stripe", "hubspot", "shipstation",
    ],
    "Odoo": [
        "stripe", "paypal", "shopify", "woocommerce", "hubspot",
        "salesforce", "avalara", "amazon", "zapier", "power_bi",
    ],
}

# ── App lookup by ID ──────────────────────────────────────────────────────────

_APP_INDEX: dict[str, dict] = {app["id"]: app for app in THIRD_PARTY_APPS}


def get_app(app_id: str) -> dict:
    return _APP_INDEX.get(app_id, {})


def get_all_apps() -> list[dict]:
    return THIRD_PARTY_APPS


def get_apps_by_category(category: str) -> list[dict]:
    cat_lower = category.lower()
    return [a for a in THIRD_PARTY_APPS if cat_lower in a["category"].lower()]


def get_top_integrations_for_erp(erp_system: str, limit: int = 10) -> list[dict]:
    """Return top N 3rd-party app dicts most relevant to this ERP."""
    for key, app_ids in ERP_INTEGRATION_AFFINITY.items():
        if key.lower() in erp_system.lower() or erp_system.lower() in key.lower():
            return [_APP_INDEX[aid] for aid in app_ids[:limit] if aid in _APP_INDEX]
    # Default: return first 10 apps in the global list
    return THIRD_PARTY_APPS[:limit]


# ── Query Builders ────────────────────────────────────────────────────────────

def build_integration_queries(erp_system: str, modules: list[str], industry: str = "") -> list[str]:
    """
    Build data caucus search queries for 3rd party app integration documentation,
    setup guides, and case studies — covering all 30 apps × ERP × modules.
    """
    top_apps = get_top_integrations_for_erp(erp_system, limit=10)
    queries = []
    mod_str = " ".join(modules[:3]) if modules else "all modules"
    ind_str = industry or "enterprise"

    for app in top_apps:
        name = app["name"]
        docs = app["docs_domain"]
        # Official integration documentation (site-targeted)
        queries.append(f"site:{docs} {erp_system} integration setup guide")
        # Case study query
        queries.append(
            f"{erp_system} {name} integration case study success {ind_str} {mod_str}"
        )
        # Setup and configuration
        queries.append(
            f"{erp_system} {name} integration setup configuration step-by-step guide API connector"
        )

    # Additional broad integration queries
    all_app_names = " ".join(a["name"].split()[0] for a in top_apps[:8])
    queries.extend([
        f"{erp_system} third-party application integration documentation {mod_str} {ind_str}",
        f"{erp_system} iPaaS integration Boomi MuleSoft Power Automate Workato connector guide",
        f"{erp_system} {mod_str} API integration documentation webhook connector middleware",
        f"{erp_system} eCommerce CRM payroll BI integration setup all modules",
        f"{erp_system} integration marketplace AppSource app store {all_app_names[:80]}",
    ])

    return queries


def build_site_integration_queries(erp_system: str, modules: list[str]) -> list[str]:
    """
    Build site:-targeted queries against official 3rd party app documentation
    domains for the top integrations with this ERP.
    """
    top_apps = get_top_integrations_for_erp(erp_system, limit=15)
    queries = []
    mod_str = " ".join(modules[:2]) if modules else ""

    for app in top_apps:
        for domain in [app["docs_domain"], app.get("help_domain", "")]:
            if domain:
                queries.append(
                    f"site:{domain} {erp_system} integration {mod_str}".strip()
                )
    return queries[:20]  # cap


def build_category_integration_queries(
    erp_system: str, category: str, modules: list[str]
) -> list[str]:
    """
    Build queries focused on a specific 3rd party category (e.g., 'CRM', 'eCommerce').
    """
    apps = get_apps_by_category(category)[:5]
    mod_str = " ".join(modules[:2]) if modules else ""
    queries = []
    for app in apps:
        queries.append(
            f"{erp_system} {app['name']} {category} integration {mod_str} setup documentation case study"
        )
    return queries


def get_integration_context_block(erp_system: str, modules: list[str]) -> str:
    """
    Returns a formatted text block of the top 10 integration apps for this ERP,
    ready to inject into the caucus synthesis prompt.
    """
    top_apps = get_top_integrations_for_erp(erp_system, limit=10)
    if not top_apps:
        return ""

    lines = [
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        f"CAUCUS v4 — TOP 3RD PARTY INTEGRATIONS FOR {erp_system.upper()}",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "Consider these common 3rd party integrations in your documentation:",
    ]

    for app in top_apps:
        # Filter to only apps relevant to the requested modules (if any)
        if modules:
            relevant = any(
                any(m.lower() in mod.lower() or mod.lower() in m.lower() for m in modules)
                for mod in app.get("modules", [])
            )
            if not relevant and "All Modules" not in app.get("modules", []):
                continue

        lines.append(
            f"• {app['name']} [{app['category']}] — {app['description']}"
        )
        patterns = app.get("key_integration_patterns", [])
        if patterns:
            lines.append(f"  Key patterns: {', '.join(patterns[:3])}")
        lines.append(f"  Docs: https://{app['docs_domain']}")

    lines.append(
        "For each module in scope, describe how these integrations are set up, "
        "configured, and tested in a standard ERP implementation."
    )

    return "\n".join(lines)


# ── Refresh query builder for caucus_refresh.py ───────────────────────────────

def build_integration_refresh_queries(erp_system: str) -> list[str]:
    """
    Build the full set of integration refresh queries for one ERP —
    covers documentation, setup, case studies for all 30 apps.
    """
    queries = []

    for app in THIRD_PARTY_APPS:
        name = app["name"]
        docs = app["docs_domain"]
        queries.extend([
            f"{erp_system} {name} integration setup documentation 2025 2026",
            f"site:{docs} {erp_system} integration",
            f"{erp_system} {name} integration case study success story {app['category']}",
        ])

    # Category-level queries
    categories = ["CRM", "eCommerce", "Payments", "HR Payroll", "Business Intelligence",
                  "Integration iPaaS", "Tax Compliance", "Procurement", "Expense Management"]
    for cat in categories:
        queries.append(
            f"{erp_system} {cat} third-party integration setup documentation guide"
        )

    return queries
