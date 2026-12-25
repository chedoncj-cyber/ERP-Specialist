"""
ERP Vendor & Reseller Site Registry

Official vendor documentation URLs and top 3rd-party reseller/partner sites
for all 12 ERPs. Used by the Data Caucus v4 search layer to target
authoritative sources directly with site: search operators.
"""

# ── Official Vendor Sites ─────────────────────────────────────────────────────
# Format: { erp_name: { "docs": [...], "community": [...], "releases": [...] } }

ERP_VENDOR_SITES: dict[str, dict[str, list[str]]] = {

    "SAP S/4HANA": {
        "docs": [
            "help.sap.com",
            "community.sap.com",
            "support.sap.com",
        ],
        "releases": [
            "news.sap.com",
            "www.sap.com/products/erp/s4hana.html",
        ],
        "learning": [
            "learning.sap.com",
            "www.sap.com/training-certification.html",
        ],
        "partner_portal": [
            "partneredge.sap.com",
        ],
    },

    "Microsoft Dynamics 365 F&O": {
        "docs": [
            "learn.microsoft.com/en-us/dynamics365/finance",
            "learn.microsoft.com/en-us/dynamics365/supply-chain",
        ],
        "releases": [
            "learn.microsoft.com/en-us/dynamics365/finance/get-started/whats-new-changed",
            "aka.ms/d365releaseplan",
        ],
        "community": [
            "community.dynamics.com",
            "dynamicsax-fico.com",
        ],
        "partner_portal": [
            "partner.microsoft.com",
        ],
    },

    "Microsoft Dynamics 365 Business Central": {
        "docs": [
            "learn.microsoft.com/en-us/dynamics365/business-central",
        ],
        "releases": [
            "learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/whatsnew",
        ],
        "community": [
            "community.dynamics.com/forums/thread/?discussionforumid=e9b9d9d6",
            "www.mibuso.com",
            "forum.dynamicsuser.net",
        ],
        "partner_portal": [
            "partner.microsoft.com",
            "appsource.microsoft.com",
        ],
    },

    "Microsoft Dynamics 365 CRM (Customer Engagement)": {
        "docs": [
            "learn.microsoft.com/en-us/dynamics365/sales",
            "learn.microsoft.com/en-us/dynamics365/customer-service",
        ],
        "releases": [
            "aka.ms/d365releaseplan",
        ],
        "community": [
            "community.dynamics.com",
        ],
        "partner_portal": [
            "partner.microsoft.com",
            "appsource.microsoft.com",
        ],
    },

    "Microsoft Dynamics 365 Contact Centre (CCaaS)": {
        "docs": [
            "learn.microsoft.com/en-us/dynamics365/contact-center",
            "learn.microsoft.com/en-us/dynamics365/customer-service/implement/omnichannel-introduction",
        ],
        "releases": [
            "aka.ms/d365releaseplan",
        ],
        "community": [
            "community.dynamics.com",
        ],
        "partner_portal": [
            "partner.microsoft.com",
        ],
    },

    "Oracle Fusion Cloud ERP": {
        "docs": [
            "docs.oracle.com/en/cloud/saas/financials",
            "docs.oracle.com/en/cloud/saas/supply-chain-management",
            "docs.oracle.com/en/cloud/saas/procurement",
        ],
        "releases": [
            "www.oracle.com/applications/erp/cloud-erp",
        ],
        "community": [
            "community.oracle.com",
            "cloudcustomerconnect.oracle.com",
        ],
        "partner_portal": [
            "partnernetwork.oracle.com",
        ],
    },

    "Oracle NetSuite": {
        "docs": [
            "docs.oracle.com/en/cloud/saas/netsuite",
            "netsuite.custhelp.com",
        ],
        "releases": [
            "www.netsuite.com/portal/resource/articles/erp.shtml",
        ],
        "community": [
            "community.oracle.com/customerconnect/categories/netsuite",
            "www.netsuiteusers.com",
        ],
        "partner_portal": [
            "netsuite.com/portal/partners",
        ],
    },

    "Workday": {
        "docs": [
            "community.workday.com",
            "doc.workday.com",
        ],
        "releases": [
            "www.workday.com/en-us/pages/workday-release-highlights.html",
        ],
        "community": [
            "community.workday.com",
        ],
        "partner_portal": [
            "www.workday.com/en-us/ecosystem/services-partners.html",
        ],
    },

    "IFS Cloud": {
        "docs": [
            "docs.ifs.com",
            "support.ifs.com",
        ],
        "releases": [
            "www.ifs.com/solutions/ifs-cloud",
        ],
        "community": [
            "community.ifs.com",
        ],
        "partner_portal": [
            "www.ifs.com/partners",
        ],
    },

    "Sage Intacct / Sage X3": {
        "docs": [
            "developer.intacct.com",
            "www.intacct.com/ia/docs",
            "help.sage.com",
        ],
        "releases": [
            "www.sage.com/en-gb/news",
            "www.sageintacct.com",
        ],
        "community": [
            "community.sage.com",
            "intacctuser.com",
        ],
        "partner_portal": [
            "www.sage.com/en-gb/sage-business-cloud/accountants-and-bookkeepers/partner-programme",
        ],
    },

    "Epicor ERP": {
        "docs": [
            "erpdocs.epicor.com",
            "support.epicor.com",
        ],
        "releases": [
            "www.epicor.com/en/resources",
        ],
        "community": [
            "epicoruser.org",
            "epicorlive.com",
        ],
        "partner_portal": [
            "www.epicor.com/en/partners",
        ],
    },

    "Infor CloudSuite": {
        "docs": [
            "docs.infor.com",
            "support.infor.com",
        ],
        "releases": [
            "www.infor.com/solutions",
        ],
        "community": [
            "www.inforxtreme.com",
            "community.infor.com",
        ],
        "partner_portal": [
            "www.infor.com/partners",
        ],
    },

    "Unit4 ERP": {
        "docs": [
            "docs.unit4.com",
        ],
        "releases": [
            "www.unit4.com/resources",
        ],
        "community": [
            "community.unit4.com",
        ],
        "partner_portal": [
            "www.unit4.com/partners",
        ],
    },

    "Acumatica": {
        "docs": [
            "help.acumatica.com",
            "wiki.acumatica.com",
        ],
        "releases": [
            "www.acumatica.com/blog",
        ],
        "community": [
            "community.acumatica.com",
        ],
        "partner_portal": [
            "www.acumatica.com/partners",
        ],
    },

    "SYSPRO": {
        "docs": [
            "sysprodocs.syspro.com",
            "help.syspro.com",
        ],
        "releases": [
            "www.syspro.com/resources",
        ],
        "community": [
            "community.syspro.com",
        ],
        "partner_portal": [
            "www.syspro.com/partners",
        ],
    },

    "Odoo": {
        "docs": [
            "www.odoo.com/documentation",
            "www.odoo.com/slides",
        ],
        "releases": [
            "www.odoo.com/odoo-18",
        ],
        "community": [
            "www.odoo.com/forum",
            "www.odoo.com/odoo-community",
        ],
        "partner_portal": [
            "www.odoo.com/partners",
        ],
    },
}


# ── 3rd Party Reseller & System Integrator Sites ──────────────────────────────
# Top SIs/resellers per ERP with their public case study / blog URLs

ERP_RESELLER_SITES: dict[str, list[dict]] = {

    "SAP S/4HANA": [
        {"name": "Deloitte SAP Practice",    "url": "www2.deloitte.com/global/en/pages/technology/solutions/sap.html"},
        {"name": "Accenture SAP",             "url": "www.accenture.com/us-en/services/sap"},
        {"name": "IBM SAP",                   "url": "www.ibm.com/consulting/sap"},
        {"name": "Capgemini SAP",             "url": "www.capgemini.com/service/cloud-and-digital-infrastructure/sap"},
        {"name": "NTT DATA SAP",              "url": "nttdata.com/global/en/services/sap"},
        {"name": "Cognizant SAP",             "url": "www.cognizant.com/en-us/services/sap"},
        {"name": "Infosys SAP",               "url": "www.infosys.com/services/sap.html"},
        {"name": "Wipro SAP",                 "url": "www.wipro.com/sap"},
        {"name": "HCL SAP",                   "url": "www.hcltech.com/sap"},
        {"name": "Atos SAP",                  "url": "atos.net/en/solutions/erp-solutions/sap"},
        {"name": "SAP Gold Partner Blog",     "url": "blogs.sap.com"},
        {"name": "ERPScan",                   "url": "erpscan.io/resources"},
        {"name": "Navigator Business Solutions", "url": "www.nbs-us.com/sap-business-one"},
        {"name": "All for One Group",         "url": "www.all-for-one.com/en/sap-s4hana"},
        {"name": "Rimini Street SAP",         "url": "www.riministreet.com/solutions/sap"},
    ],

    "Microsoft Dynamics 365 F&O": [
        {"name": "Sunrise Technologies",     "url": "www.sunrisetech.com/resources/case-studies"},
        {"name": "Avanade Dynamics",          "url": "www.avanade.com/en/solutions/microsoft-technologies/dynamics-365"},
        {"name": "Hitachi Solutions D365",   "url": "global.hitachi-solutions.com/solutions/erp"},
        {"name": "DXC D365",                  "url": "dxc.com/us/en/services/analytics-and-engineering/sap-and-microsoft-dynamics"},
        {"name": "To-Increase",               "url": "www.to-increase.com/resources/case-studies"},
        {"name": "Stoneridge Software",       "url": "www.stoneridgesoftware.com/resources/case-studies"},
        {"name": "Mazars D365",               "url": "www.mazars.com/Home/Services/Technology/Microsoft-Dynamics"},
        {"name": "RSM D365",                  "url": "rsmus.com/services/technology/microsoft-dynamics.html"},
        {"name": "Argano Dynamics",           "url": "argano.com/services/microsoft-dynamics-365"},
        {"name": "Alithya D365",              "url": "www.alithya.com/en/solutions/microsoft-dynamics-365"},
        {"name": "K3 Business Technology",   "url": "www.k3btg.com/products/dynamics-365"},
        {"name": "Innovia Consulting",        "url": "www.innovia.com/resources/blog"},
        {"name": "PowerObjects D365",         "url": "www.powerobjects.com/resources"},
        {"name": "Sunrise Technologies",     "url": "www.sunrisetech.com/resources"},
        {"name": "Endeavour Solutions",       "url": "www.endeavoursolutions.com/resources"},
    ],

    "Microsoft Dynamics 365 Business Central": [
        {"name": "iFacto Business Solutions", "url": "www.ifacto.be/en/resources"},
        {"name": "Tectura Business Central",  "url": "www.tectura.com/resources"},
        {"name": "CatapultERP",               "url": "catapulterp.com/resources/blog"},
        {"name": "New Horizons CRM",          "url": "www.newhorizonscrm.ca/resources"},
        {"name": "Innovia Consulting BC",     "url": "www.innovia.com/resources"},
        {"name": "ERP Connect Consulting",    "url": "erpconnectconsulting.com/resources"},
        {"name": "Phocas Software + BC",      "url": "www.phocassoftware.com/resources"},
        {"name": "Bond Consulting",           "url": "bondconsultingservices.com/blog"},
        {"name": "Sunrise Technologies BC",  "url": "www.sunrisetech.com/resources"},
        {"name": "Vicinity Software BC",      "url": "www.vicinitysoftware.com/resources/blog"},
        {"name": "Plumbline Consulting",      "url": "www.plumblineconsulting.com/resources"},
        {"name": "Coretek Dynamics BC",       "url": "coretekservices.com/blog"},
    ],

    "Oracle Fusion Cloud ERP": [
        {"name": "Accenture Oracle",          "url": "www.accenture.com/us-en/services/oracle-index"},
        {"name": "Deloitte Oracle",           "url": "www2.deloitte.com/global/en/pages/technology/solutions/oracle.html"},
        {"name": "KPMG Oracle",               "url": "kpmg.com/xx/en/home/services/advisory/management-consulting/technology/oracle.html"},
        {"name": "PwC Oracle",                "url": "www.pwc.com/us/en/services/consulting/oracle.html"},
        {"name": "Capgemini Oracle",          "url": "www.capgemini.com/service/oracle"},
        {"name": "CGI Oracle",                "url": "www.cgi.com/en/oracle-services"},
        {"name": "Infosys Oracle",            "url": "www.infosys.com/services/oracle.html"},
        {"name": "Wipro Oracle",              "url": "www.wipro.com/oracle"},
        {"name": "Cognizant Oracle",          "url": "www.cognizant.com/en-us/services/oracle"},
        {"name": "Sierra Systems Oracle",     "url": "www.sierra-systems.com/oracle"},
        {"name": "Rimini Street Oracle",      "url": "www.riministreet.com/solutions/oracle"},
        {"name": "Hitachi Oracle",            "url": "global.hitachi-solutions.com/solutions/oracle"},
    ],

    "Oracle NetSuite": [
        {"name": "RSM NetSuite",              "url": "rsmus.com/services/technology/oracle-netsuite.html"},
        {"name": "BDO NetSuite",              "url": "www.bdo.com/services/advisory/technology-advisory/oracle-netsuite"},
        {"name": "Protelo NetSuite",          "url": "www.protelotech.com/resources/case-studies"},
        {"name": "Coretek NetSuite",          "url": "coretekservices.com/netsuite-erp"},
        {"name": "Blytheco NetSuite",         "url": "www.blytheco.com/netsuite-erp/resources"},
        {"name": "Big Bang ERP",              "url": "www.bigbangerp.com/resources/case-studies"},
        {"name": "ERP Research",              "url": "erp.today/category/erp-news/netsuite"},
        {"name": "Paapri NetSuite",           "url": "paapri.com/resources"},
        {"name": "Brainvire NetSuite",        "url": "www.brainvire.com/erp-solutions/netsuite"},
        {"name": "Anchanto NetSuite",         "url": "www.anchanto.com/integrations/netsuite"},
        {"name": "FMT Consultants",           "url": "www.fmtconsultants.com/netsuite/resources"},
    ],

    "Workday": [
        {"name": "Accenture Workday",         "url": "www.accenture.com/us-en/services/workday-index"},
        {"name": "Deloitte Workday",          "url": "www2.deloitte.com/global/en/pages/technology/solutions/workday.html"},
        {"name": "IBM Workday",               "url": "www.ibm.com/consulting/workday"},
        {"name": "Alight Solutions Workday",  "url": "alight.com/workday"},
        {"name": "Collaborative Solutions",   "url": "www.collaborativesolutions.com/resources/case-studies"},
        {"name": "Sierra-Cedar Workday",      "url": "www.sierra-cedar.com/workday"},
        {"name": "Cognizant Workday",         "url": "www.cognizant.com/en-us/services/workday"},
        {"name": "OneSource Virtual",         "url": "www.onesourcevirtual.com/resources"},
        {"name": "Kainos Workday",            "url": "www.kainos.com/workday"},
        {"name": "KPMG Workday",              "url": "kpmg.com/xx/en/home/services/advisory/management-consulting/technology/workday.html"},
        {"name": "PwC Workday",               "url": "www.pwc.com/us/en/services/consulting/workday.html"},
        {"name": "Mercer Workday",            "url": "www.mercer.com/solutions/workday"},
    ],

    "IFS Cloud": [
        {"name": "Novatek International IFS", "url": "www.novatekintl.com/solutions/ifs"},
        {"name": "Axios Systems IFS",         "url": "www.axosinternational.com/resources"},
        {"name": "DST Consulting IFS",        "url": "www.dstconsulting.com/solutions/ifs"},
        {"name": "Goldengate IFS",            "url": "www.goldengate.ie/ifs-cloud"},
        {"name": "Accenture IFS",             "url": "www.accenture.com/us-en/services/aerospace-defense/ifs"},
        {"name": "CGI IFS",                   "url": "www.cgi.com/en/ifs-erp"},
        {"name": "mplsystems IFS",            "url": "www.mplsystems.co.uk/ifs"},
        {"name": "IFS World",                 "url": "www.ifs.com/resources/customer-stories"},
        {"name": "Sunrise Technologies IFS", "url": "www.sunrisetech.com/resources"},
        {"name": "Waterstons IFS",            "url": "www.waterstons.com/ifs"},
    ],

    "Sage Intacct / Sage X3": [
        {"name": "RSM Sage",                  "url": "rsmus.com/services/technology/sage-intacct.html"},
        {"name": "Blytheco Sage",             "url": "www.blytheco.com/sage-intacct/resources"},
        {"name": "Acuity Sage",               "url": "www.acuitysage.com/resources"},
        {"name": "Citrin Cooperman Sage",     "url": "www.citrincooperman.com/services/technology-and-digital-transformation/sage-intacct"},
        {"name": "Withum Sage",               "url": "www.withum.com/services/technology-and-digital-transformation/sage-intacct"},
        {"name": "Baker Tilly Sage",          "url": "www.bakertilly.com/services/technology/sage-intacct"},
        {"name": "Plumbline Sage",            "url": "www.plumblineconsulting.com/sage"},
        {"name": "EBM Consulting Sage X3",    "url": "www.ebm.consulting/sage-x3"},
        {"name": "Effitrac Sage",             "url": "www.effitrac.com/sage-erp"},
        {"name": "Endeavour Solutions Sage",  "url": "www.endeavoursolutions.com/sage"},
    ],

    "Epicor ERP": [
        {"name": "cBiz Epicor",               "url": "cbiz.com/technology-solutions/epicor"},
        {"name": "Elliott Data Systems",      "url": "www.elliottdata.com/epicor"},
        {"name": "TWC Tech Epicor",           "url": "www.twctech.com/epicor"},
        {"name": "Encompass Solutions Epicor","url": "www.encompass-solutions.com/epicor"},
        {"name": "Bluestar Technology Epicor","url": "www.bluestar-inc.com/epicor"},
        {"name": "CertiK Epicor",             "url": "certik.com/epicor"},
        {"name": "Datapel Epicor",            "url": "www.datapel.com/solutions/epicor"},
        {"name": "Epicor Community Blog",     "url": "epicoruser.org/blog"},
        {"name": "MNJ Technologies Epicor",   "url": "www.mnjtechnologies.com/epicor"},
        {"name": "WM Synergy Epicor",         "url": "www.wmsynergy.com/epicor"},
    ],

    "Infor CloudSuite": [
        {"name": "Deloitte Infor",            "url": "www2.deloitte.com/global/en/pages/technology/solutions/infor.html"},
        {"name": "Accenture Infor",           "url": "www.accenture.com/us-en/services/infor"},
        {"name": "CGI Infor",                 "url": "www.cgi.com/en/infor"},
        {"name": "DXC Infor",                 "url": "dxc.com/infor"},
        {"name": "Hayes Management Infor",    "url": "www.hayesmanagement.com/resources"},
        {"name": "Godlan Infor",              "url": "www.godlan.com/infor"},
        {"name": "Visual South Infor",        "url": "www.visualsouth.com/resources"},
        {"name": "Fulton & Roark Infor",      "url": "www.fultonroark.com/infor"},
        {"name": "MicroEDGE Infor",           "url": "www.microedge.com/infor"},
        {"name": "Sunrise Infor",             "url": "www.sunrisetech.com/infor"},
    ],

    "Unit4 ERP": [
        {"name": "Deloitte Unit4",            "url": "www2.deloitte.com/global/en/pages/technology/solutions/unit4.html"},
        {"name": "Njoum Unit4",               "url": "www.njoum.com/unit4"},
        {"name": "Nexgen Unit4",              "url": "www.nexgen.co.uk/unit4"},
        {"name": "CPS Unit4",                 "url": "www.cpsit.com/unit4"},
        {"name": "Aspire Technology Unit4",   "url": "www.aspiretechnology.ie/unit4"},
        {"name": "Unit4 Partner Portal",      "url": "www.unit4.com/partners"},
    ],

    "Acumatica": [
        {"name": "RSM Acumatica",             "url": "rsmus.com/services/technology/acumatica.html"},
        {"name": "DataSelf Acumatica",        "url": "www.dataself.com/acumatica"},
        {"name": "Crestwood Acumatica",       "url": "www.crestwood.com/acumatica/resources"},
        {"name": "ICAN Acumatica",            "url": "www.ican.com.au/acumatica"},
        {"name": "Blytheco Acumatica",        "url": "www.blytheco.com/acumatica"},
        {"name": "New Vision Tech Acumatica", "url": "nvisiontech.com/acumatica"},
        {"name": "Sunrise Technologies Acumatica", "url": "www.sunrisetech.com/acumatica"},
        {"name": "Acumatica Partner Blog",    "url": "community.acumatica.com/blogs"},
    ],

    "SYSPRO": [
        {"name": "Godlan SYSPRO",             "url": "www.godlan.com/syspro"},
        {"name": "Visual South SYSPRO",       "url": "www.visualsouth.com/syspro-erp"},
        {"name": "Pronto Software SYSPRO",    "url": "www.pronto.net/syspro"},
        {"name": "MNJ Technologies SYSPRO",   "url": "www.mnjtechnologies.com/syspro"},
        {"name": "cBiz SYSPRO",               "url": "cbiz.com/syspro"},
        {"name": "Elliott SYSPRO",            "url": "www.elliottdata.com/syspro"},
        {"name": "SYSPRO Partner Blog",       "url": "community.syspro.com/blog"},
    ],

    "Odoo": [
        {"name": "Cybrosys Technologies",     "url": "www.cybrosys.com/resources/case-studies"},
        {"name": "Brainvire Odoo",            "url": "www.brainvire.com/odoo-erp"},
        {"name": "Mint System Odoo",          "url": "www.mint-system.ch/en/resources"},
        {"name": "Port Cities Odoo",          "url": "www.portcities.com.sg/resources"},
        {"name": "Syncoria Odoo",             "url": "www.syncoria.com/case-studies"},
        {"name": "Open Source Integrators",   "url": "www.opensourceintegrators.com/resources"},
        {"name": "Odoo Community Blog",       "url": "www.odoo.com/blog"},
        {"name": "Captivea Odoo",             "url": "www.captivea.com/resources"},
        {"name": "TechnoGroup Odoo",          "url": "www.technogroup.fr/resources"},
        {"name": "Lore Odoo",                 "url": "www.lore.it/odoo-erp"},
    ],
}


# ── Industry-Specific Reseller/SI Directories ─────────────────────────────────
# General ERP news/case study aggregators that cover all ERPs

ERP_GENERAL_SOURCES = [
    {"name": "ERP Today",          "url": "erp.today"},
    {"name": "ERP Focus",          "url": "www.erpfocus.com"},
    {"name": "G2 ERP Reviews",     "url": "www.g2.com/categories/erp"},
    {"name": "Capterra ERP",       "url": "www.capterra.com/erp-software"},
    {"name": "Gartner ERP",        "url": "www.gartner.com/reviews/market/cloud-core-financials"},
    {"name": "Forrester ERP",      "url": "go.forrester.com/research/erp"},
    {"name": "TrustRadius ERP",    "url": "www.trustradius.com/erp"},
    {"name": "Software Advice ERP","url": "www.softwareadvice.com/erp"},
    {"name": "SelectHub ERP",      "url": "www.selecthub.com/erp-software"},
    {"name": "ERP Research Blog",  "url": "blog.erpresearch.com"},
    {"name": "Panorama Consulting", "url": "www.panorama-consulting.com/resources"},
    {"name": "Nucleus Research",   "url": "nucleusresearch.com/research/erp"},
    {"name": "IDC ERP",            "url": "www.idc.com/research/erp"},
    {"name": "Aberdeen ERP",       "url": "www.aberdeen.com/research/erp"},
    {"name": "APQC ERP Benchmarks","url": "www.apqc.org/research-highlights/erp"},
]


def get_vendor_sites(erp_system: str) -> dict[str, list[str]]:
    """Return official vendor site URLs for the given ERP."""
    for key, sites in ERP_VENDOR_SITES.items():
        if key.lower() in erp_system.lower() or erp_system.lower() in key.lower():
            return sites
    return {}


def get_reseller_sites(erp_system: str) -> list[dict]:
    """Return 3rd party reseller/SI sites for the given ERP."""
    for key, resellers in ERP_RESELLER_SITES.items():
        if key.lower() in erp_system.lower() or erp_system.lower() in key.lower():
            return resellers
    return []


def get_all_site_urls(erp_system: str) -> list[str]:
    """Return flat list of all relevant site domains for an ERP."""
    urls = []
    for site_list in get_vendor_sites(erp_system).values():
        urls.extend(site_list)
    for reseller in get_reseller_sites(erp_system):
        if reseller.get("url"):
            urls.append(reseller["url"])
    return urls


def build_site_targeted_queries(erp_system: str, topic: str, modules: list[str]) -> list[str]:
    """
    Build site:-targeted search queries for official docs + top reseller blogs.
    Returns queries like: 'site:help.sap.com SAP S/4HANA Finance setup configuration'
    """
    queries = []
    vendor = get_vendor_sites(erp_system)
    mod_str = " ".join(modules[:2]) if modules else ""

    # Official docs queries
    for domain in vendor.get("docs", [])[:2]:
        queries.append(f"site:{domain} {erp_system} {mod_str} {topic}")

    # Releases / what's new
    for domain in vendor.get("releases", [])[:1]:
        queries.append(f"site:{domain} {erp_system} new features 2025 2026")

    # Community / forums
    for domain in vendor.get("community", [])[:1]:
        queries.append(f"site:{domain} {erp_system} {mod_str} implementation issue solution")

    # Top reseller case studies
    resellers = get_reseller_sites(erp_system)[:5]
    for r in resellers:
        domain = r["url"].split("/")[0]
        queries.append(f"site:{domain} {erp_system} case study implementation")

    # General ERP sources
    for s in ERP_GENERAL_SOURCES[:3]:
        queries.append(f"site:{s['url']} {erp_system} {mod_str} implementation")

    return queries
