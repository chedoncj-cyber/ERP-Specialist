"""
Cross-ERP Integration Advisor
Generates integration architecture, data flow design, and middleware
recommendations for multi-ERP environments using the FIX SOR logic.
"""

import os
import json
import anthropic
from pathlib import Path

KB_DIR = Path(__file__).parent.parent / "knowledge_base"

MIDDLEWARE_MATRIX = {
    ("SAP S/4HANA", "Workday"):                          ["SAP Integration Suite (CPI)", "MuleSoft Anypoint", "Azure Logic Apps", "Dell Boomi"],
    ("SAP S/4HANA", "Microsoft Dynamics 365 F&O"):       ["Azure Integration Services", "MuleSoft", "SAP Integration Suite", "BizTalk Server"],
    ("SAP S/4HANA", "Oracle Fusion Cloud ERP"):          ["Oracle Integration Cloud (OIC)", "MuleSoft", "SAP Integration Suite"],
    ("SAP S/4HANA", "Oracle NetSuite"):                  ["MuleSoft", "Dell Boomi", "Celigo", "Azure Logic Apps"],
    ("SAP S/4HANA", "Microsoft Dynamics 365 Business Central"): ["Azure Integration Services", "MuleSoft", "Dell Boomi"],
    ("SAP S/4HANA", "Infor CloudSuite"):                 ["Infor ION", "MuleSoft", "Dell Boomi"],
    ("SAP S/4HANA", "IFS Cloud"):                       ["MuleSoft", "Dell Boomi", "Azure Logic Apps"],
    ("Workday", "Microsoft Dynamics 365 F&O"):           ["Azure Logic Apps", "Power Automate", "MuleSoft", "Dell Boomi"],
    ("Workday", "Oracle Fusion Cloud ERP"):              ["Oracle Integration Cloud (OIC)", "MuleSoft", "Workato"],
    ("Workday", "Oracle NetSuite"):                      ["Celigo", "Dell Boomi", "MuleSoft", "Workato"],
    ("Workday", "Microsoft Dynamics 365 Business Central"): ["Azure Logic Apps", "Power Automate", "Dell Boomi"],
    ("Workday", "Infor CloudSuite"):                     ["Infor ION", "MuleSoft", "Dell Boomi"],
    ("Workday", "IFS Cloud"):                           ["MuleSoft", "Dell Boomi", "Azure Logic Apps"],
    ("Microsoft Dynamics 365 F&O", "Oracle Fusion Cloud ERP"): ["Azure Integration Services", "Oracle Integration Cloud", "MuleSoft"],
    ("Microsoft Dynamics 365 F&O", "Oracle NetSuite"):   ["Azure Logic Apps", "Celigo", "Dell Boomi"],
    ("Microsoft Dynamics 365 F&O", "Salesforce"):        ["Azure Logic Apps", "MuleSoft", "Power Automate"],
    ("Oracle Fusion Cloud ERP", "Oracle NetSuite"):      ["Oracle Integration Cloud (OIC)", "MuleSoft"],
    ("Oracle NetSuite", "Salesforce"):                   ["Celigo (native)", "MuleSoft", "Dell Boomi", "Workato"],
    ("Microsoft Dynamics 365 Business Central", "Shopify"): ["Native BC Connector (built-in)", "Power Automate"],
    ("Infor CloudSuite", "IFS Cloud"):                  ["Infor ION BOD", "MuleSoft", "Dell Boomi"],
}

# Normalise pair lookup (order-independent)
def _get_middleware(erp_a: str, erp_b: str) -> list:
    pair = (erp_a, erp_b)
    rev  = (erp_b, erp_a)
    return MIDDLEWARE_MATRIX.get(pair) or MIDDLEWARE_MATRIX.get(rev) or ["MuleSoft Anypoint", "Dell Boomi", "Azure Integration Services", "Workato"]


INTEGRATION_OBJECTS = {
    "HR ↔ Finance": {
        "objects": ["Employee master", "Position", "Org unit / Cost centre", "Payroll journal entries", "Absence data", "Benefits costs"],
        "direction": "HR system → Finance system",
        "frequency": "Daily batch + real-time for new hires/terms",
        "risk": "Payroll journals must balance to GL; cost centre mapping errors cause posting failures",
    },
    "Finance ↔ Manufacturing": {
        "objects": ["Purchase Orders", "Goods receipts", "Production orders", "COGS / WIP postings", "Vendor master", "GL account mapping"],
        "direction": "Manufacturing (Procurement/Production) → Finance",
        "frequency": "Real-time for GR/IR; daily for period-end journals",
        "risk": "3-way match failures; timing differences between goods receipt and invoice",
    },
    "Finance ↔ CRM": {
        "objects": ["Customer master", "Sales orders", "Invoices", "Cash receipts", "Credit limits"],
        "direction": "CRM (opportunities) → Finance (orders/invoices); Finance → CRM (AR aging, credit)",
        "frequency": "Real-time for orders; daily for AR sync",
        "risk": "Duplicate customer master; revenue recognition timing",
    },
    "Manufacturing ↔ CRM": {
        "objects": ["Product catalog", "Pricing", "Available-to-promise (ATP)", "Order status", "Delivery dates"],
        "direction": "Manufacturing → CRM (ATP/pricing); CRM → Manufacturing (orders)",
        "frequency": "Real-time ATP; daily pricing",
        "risk": "Over-promising delivery dates; stale inventory data in CRM",
    },
    "HR ↔ Manufacturing": {
        "objects": ["Employee records", "Time and attendance", "Shift schedules", "Skills / certifications", "Labour costs"],
        "direction": "HR → Manufacturing (labour capacity); Manufacturing → HR (time actuals)",
        "frequency": "Daily for scheduling; real-time for time clock",
        "risk": "Incorrect labour cost allocation to work orders",
    },
}


def load_integration_kb() -> str:
    path = KB_DIR / "integrations" / "cross_erp_integrations.md"
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""


def recommend_integration_architecture(
    erp_systems: list,
    use_case: str,
    company_name: str,
    company_size: str,
    industry: str,
    business_context: str = "",
) -> dict:
    """
    Generate a complete cross-ERP integration architecture recommendation.

    erp_systems: list of ERP names in use (e.g. ["Workday", "SAP S/4HANA", "D365 F&O"])
    use_case:    short description (e.g. "Workday for HR, SAP for Manufacturing, D365 for Finance")
    """
    client  = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    kb_text = load_integration_kb()

    # Build middleware recommendations for each pair
    pairs_middleware = {}
    for i, erp_a in enumerate(erp_systems):
        for erp_b in erp_systems[i+1:]:
            key = f"{erp_a} ↔ {erp_b}"
            pairs_middleware[key] = _get_middleware(erp_a, erp_b)

    system_prompt = f"""You are a Senior Enterprise Architect with 20+ years of experience designing
cross-ERP integration architectures. You have deep expertise in:
- ERP-to-ERP integration patterns (hub-and-spoke, point-to-point, event-driven)
- Middleware platforms: MuleSoft, Azure Integration Services, Oracle OIC, SAP Integration Suite, Dell Boomi, Celigo
- API standards: OData, REST/JSON, SOAP, IDocs, EDI, BODs
- Data governance and master data management (MDM)
- Security: OAuth 2.0, SAML, certificate authentication
- Integration governance, monitoring, and error handling

INTEGRATION KNOWLEDGE BASE:
{kb_text[:6000] if kb_text else 'Use your expert knowledge of cross-ERP integrations.'}

You always:
1. Recommend a hub-and-spoke architecture over point-to-point for 3+ systems
2. Identify the System of Record (SoR) for each data domain
3. Address error handling, retry logic, and reconciliation
4. Flag compliance considerations (GDPR for employee data, SOX for financial data)
5. Provide realistic effort estimates and phasing
"""

    prompt = f"""Design a complete cross-ERP integration architecture for:

COMPANY: {company_name}
INDUSTRY: {industry}
SIZE: {company_size}
ERP SYSTEMS IN USE: {', '.join(erp_systems)}
USE CASE: {use_case}
BUSINESS CONTEXT: {business_context or 'Multi-system ERP landscape requiring seamless data flow'}

RECOMMENDED MIDDLEWARE BY PAIR:
{json.dumps(pairs_middleware, indent=2)}

Return ONLY valid JSON with this exact structure:

{{
  "integration_title": "...",
  "company": "{company_name}",
  "erp_systems": {json.dumps(erp_systems)},
  "architecture": {{
    "pattern": "Hub-and-Spoke | Point-to-Point | Event-Driven | Hybrid",
    "recommended_middleware": "...",
    "middleware_rationale": "...",
    "architecture_diagram_description": "..."
  }},
  "system_of_record_mapping": [
    {{
      "data_domain": "...",
      "system_of_record": "...",
      "consuming_systems": ["...", "..."],
      "rationale": "..."
    }}
  ],
  "integration_flows": [
    {{
      "flow_id": "INT-001",
      "name": "...",
      "source_system": "...",
      "target_system": "...",
      "data_objects": ["...", "..."],
      "direction": "One-way | Bidirectional",
      "trigger": "Event-driven | Scheduled | On-demand",
      "frequency": "...",
      "technology": "...",
      "api_method": "REST | SOAP | IDoc | File | BOD",
      "data_volume": "...",
      "transformation_required": "...",
      "error_handling": "...",
      "business_impact_if_fails": "High | Medium | Low",
      "estimated_effort_days": 0,
      "phase": "Phase 1 | Phase 2 | Phase 3"
    }}
  ],
  "data_mapping_highlights": [
    {{
      "field": "...",
      "source_system_field": "...",
      "target_system_field": "...",
      "transformation_logic": "...",
      "example": "..."
    }}
  ],
  "master_data_management": {{
    "approach": "...",
    "golden_record_system": "...",
    "sync_strategy": "...",
    "deduplication": "..."
  }},
  "compliance_considerations": [
    {{
      "regulation": "...",
      "impact": "...",
      "control_required": "..."
    }}
  ],
  "implementation_roadmap": [
    {{
      "phase": "Phase 1 — Foundation",
      "duration_weeks": 0,
      "integrations": ["INT-001", "..."],
      "key_activities": ["...", "..."],
      "dependencies": ["...", "..."]
    }}
  ],
  "monitoring_strategy": {{
    "tool": "...",
    "dashboards": ["...", "..."],
    "alerting": "...",
    "reconciliation_reports": ["...", "..."]
  }},
  "risk_register": [
    {{
      "risk": "...",
      "probability": "High | Medium | Low",
      "impact": "High | Medium | Low",
      "mitigation": "..."
    }}
  ],
  "estimated_total_effort": {{
    "integration_build_days": 0,
    "testing_days": 0,
    "go_live_support_days": 0,
    "total_days": 0
  }}
}}

Generate at least 8 specific integration flows. Make all API methods, field names, and technology choices
specific to the actual ERP systems listed. Return only valid JSON."""

    # Use Gemini (1M context) if available, else Claude
    _used_provider = "claude"
    try:
        from tools.providers import call, is_available as _prov_avail
        _prov_import_ok = True
    except ImportError:
        try:
            from providers import call, is_available as _prov_avail
            _prov_import_ok = True
        except ImportError:
            _prov_import_ok = False

    response_text = ""
    if _prov_import_ok and _prov_avail("gemini"):
        try:
            response_text = call("gemini", prompt, system=system_prompt, max_tokens=8192)
            _used_provider = "gemini"
        except Exception:
            response_text = ""

    if not response_text:
        message = client.messages.create(
            model=os.environ.get("CLAUDE_MODEL", "claude-opus-4-8"),
            max_tokens=8192,
            system=system_prompt,
            messages=[{"role": "user", "content": prompt}]
        )
        response_text = message.content[0].text

    try:
        start  = response_text.find('{')
        end    = response_text.rfind('}') + 1
        result = json.loads(response_text[start:end])
    except (json.JSONDecodeError, ValueError):
        result = {"raw_content": response_text, "error": "JSON parsing failed"}

    result["middleware_by_pair"] = pairs_middleware
    result["generated_by"] = _used_provider
    return result


def get_quick_integration_info(erp_a: str, erp_b: str) -> dict:
    """Return fast, non-AI integration info for a pair of ERPs."""
    middleware = _get_middleware(erp_a, erp_b)
    key_a = erp_a.split()[0]
    key_b = erp_b.split()[0]

    # Determine dominant integration objects based on ERP roles
    hr_erps      = {"Workday", "SAP S/4HANA"}
    finance_erps = {"Microsoft Dynamics 365 F&O", "Oracle Fusion Cloud ERP", "Sage Intacct / Sage X3", "Oracle NetSuite"}
    mfg_erps     = {"SAP S/4HANA", "Epicor ERP", "Infor CloudSuite", "IFS Cloud"}

    objects = []
    if erp_a in hr_erps or erp_b in hr_erps:
        objects += INTEGRATION_OBJECTS["HR ↔ Finance"]["objects"]
    if (erp_a in finance_erps and erp_b in mfg_erps) or (erp_b in finance_erps and erp_a in mfg_erps):
        objects += INTEGRATION_OBJECTS["Finance ↔ Manufacturing"]["objects"]
    if not objects:
        objects = ["Master data", "Transactional data", "Journals", "Reports"]

    return {
        "pair": f"{erp_a} ↔ {erp_b}",
        "recommended_middleware": middleware[:3],
        "typical_integration_objects": list(set(objects))[:8],
        "typical_effort_days": 15,
        "complexity": "High" if (erp_a in hr_erps and erp_b in mfg_erps) else "Medium",
    }
