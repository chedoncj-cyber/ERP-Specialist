"""
AI content generation tool using Anthropic Claude API.
Generates structured ERP implementation document content from business process inputs.
"""

import os
import json
import re
import anthropic
from pathlib import Path

try:
    from tools.web_knowledge import build_web_knowledge_prompt_addition
except ImportError:
    try:
        from web_knowledge import build_web_knowledge_prompt_addition
    except ImportError:
        def build_web_knowledge_prompt_addition(erp_system: str, modules: list) -> str:
            return ""

# ── ERP Data Caucus v4 — lazy import to avoid circular deps ──────────────────
def _get_oob_context(erp_system: str, modules: list, industry: str = "") -> str:
    try:
        from tools.erp_oob_knowledge import get_oob_context
        return get_oob_context(erp_system, modules, industry)
    except Exception:
        return ""

def _get_case_studies_text(erp_system: str, industry: str = "") -> str:
    try:
        from tools.case_studies import find_case_studies, format_case_studies_for_prompt
        cs = find_case_studies(erp_system=erp_system, industry=industry, max_results=3)
        return format_case_studies_for_prompt(cs)
    except Exception:
        return ""

def _caucus_enrich(erp_system: str, modules: list, topic: str,
                   industry: str, company_name: str, max_tokens: int = 2000) -> str:
    """Run Data Caucus v4 search layer and return enriched context snippet."""
    try:
        from tools.erp_caucus import caucus_generate
        result = caucus_generate(
            erp_system   = erp_system,
            modules      = modules,
            topic        = topic,
            industry     = industry,
            company_name = company_name,
            max_tokens   = max_tokens,
            use_cache    = True,
        )
        return result.get("content", "")
    except Exception:
        return ""

ERP_FILE_MAP = {
    "SAP S/4HANA":                                           ("sap_s4hana.md",             "sap_s4hana_oob.md"),
    "Microsoft Dynamics 365 F&O":                            ("microsoft_dynamics_365_fo.md","dynamics365_fo_oob.md"),
    "Microsoft Dynamics 365 Business Central":               ("microsoft_dynamics_365_bc.md","dynamics365_bc_oob.md"),
    "Microsoft Dynamics 365 CRM (Customer Engagement)":      ("microsoft_dynamics_365_fo.md","dynamics365_fo_oob.md"),
    "Microsoft Dynamics 365 Contact Centre (CCaaS)":         ("microsoft_dynamics_365_fo.md","dynamics365_fo_oob.md"),
    "Oracle Fusion Cloud ERP":                               ("oracle_fusion_cloud.md",    "oracle_fusion_oob.md"),
    "Workday":                                               ("workday.md",                "workday_oob.md"),
    "Oracle NetSuite":                                       ("netsuite.md",               "netsuite_oob.md"),
    "Infor CloudSuite":                                      ("infor_cloudsuite.md",       "infor_oob.md"),
    "Epicor ERP":                                            ("epicor_erp.md",             "epicor_oob.md"),
    "Sage Intacct / Sage X3":                                ("sage.md",                   "sage_oob.md"),
    "IFS Cloud":                                             ("ifs_cloud.md",              "ifs_oob.md"),
}

D365_COPILOT_KNOWLEDGE = """
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MICROSOFT DYNAMICS 365 — COPILOT & AGENTIC AI KNOWLEDGE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PLATFORM PILLARS (replicate in all D365 documents):
1. AI-First Intelligent Business Applications
   - Every D365 module ships with embedded Microsoft Copilot
   - Copilot understands natural language and ERP/CRM context
   - Generative AI for drafting emails, summarising records, predicting outcomes

2. Modular, Scalable & Customisable
   - Deploy only the modules needed; scale when ready
   - Extensible via Power Platform (Power Apps, Power Automate, Power BI)
   - Custom Copilots built in Copilot Studio (no-code / low-code)

3. Lower Total Cost of Ownership (Cloud Advantage)
   - Microsoft-managed infrastructure on Azure (no on-prem servers)
   - Automatic updates (2x/year wave releases)
   - Pay-per-use licensing; consolidate legacy point solutions

4. Agent-Driven Experiences & Autonomous Execution
   - Copilot Studio: design, deploy, and govern custom AI agents
   - Pre-built autonomous agents: Sales Agent, Customer Service Agent, Finance Agent
   - Agents can: research prospects, qualify leads, resolve tier-1 support, close POs
   - Multi-agent orchestration: agents hand off to each other and to humans
   - Human-in-the-loop approvals for high-stakes decisions

5. Enterprise-Grade Security & Compliance
   - Azure AI Content Safety filters on all Copilot outputs
   - Microsoft Purview data governance and sensitivity labels
   - Role-based access control (RBAC) on all AI features
   - SOC 2, ISO 27001, GDPR, FedRAMP compliance inherited from Azure

6. Seamless Microsoft Ecosystem Integration
   - Microsoft 365 Copilot: Teams, Outlook, Word, Excel, SharePoint
   - D365 ↔ M365: meeting summaries, email drafts, CRM updates from Teams
   - Power BI: embedded analytics and Copilot-powered insights
   - Azure OpenAI Service: powers all Copilot LLM capabilities
   - Microsoft Dataverse: unified data layer shared across all apps

MICROSOFT COPILOT IN D365 — MODULE-LEVEL FEATURES:
• D365 Sales: AI lead scoring, deal intelligence, pipeline summaries, email assist, call intelligence (Teams calls)
• D365 Customer Service: Case summaries, knowledge article drafts, suggested replies, agent assist, sentiment analysis
• D365 Field Service: Work order summaries, predictive maintenance alerts, scheduling copilot
• D365 Finance: Invoice processing automation, payment prediction, cash flow forecasting
• D365 Supply Chain: Demand forecasting, stockout prediction, disruption alerts
• D365 Contact Center: Real-time agent assist, sentiment analysis, autonomous customer service bots

AUTONOMOUS AGENTS (COPILOT AGENTS) — KEY CONCEPTS:
• Agent types: Retrieval (search KB), Action (execute tasks), Orchestrator (coordinate other agents)
• Channels: Chat (Teams/web widget), Voice (IVR), Email, API
• Tool use: Web search, CRM record reads/writes, database queries, workflow triggers
• Governance: Usage policies, content filters, audit logs (all stored in Microsoft Purview)
• Deployment: Copilot Studio → publish to channel → monitor via analytics dashboard

COPILOT SERVICES DELIVERY FRAMEWORK (6-PHASE):
Phase 1 — Strategy & Readiness: Business case, use-case prioritisation, AI readiness assessment, governance policy design
Phase 2 — Design & Solution Architecture: Copilot activation plan, Dataverse data model review, agent architecture, integration design
Phase 3 — Implementation & Configuration: Copilot feature enablement, Copilot Studio agent build, connector configuration, security setup
Phase 4 — Custom Copilot Development: Custom agents in Copilot Studio, Power Automate flows, custom connectors, plugin development
Phase 5 — Adoption & Change Enablement: Role-based training, prompt library, super-user programme, communication plan
Phase 6 — Optimisation & Ongoing Support: Usage analytics review, agent performance tuning, new use-case discovery, wave release planning
"""


def load_compliance_knowledge() -> str:
    """Load ISO/Regulations/Policies knowledge."""
    path = Path(__file__).parent.parent / "knowledge_base" / "compliance" / "iso_regulations.md"
    if path.exists():
        content = path.read_text(encoding="utf-8")
        return content[:4000]  # First 4000 chars — SOX, GDPR, ISO 9001 core sections
    return ""


def load_knowledge(erp_system: str) -> str:
    """Load ERP knowledge base + OOB configuration for the given system."""
    base_dir  = Path(__file__).parent.parent / "knowledge_base" / "erp_systems"
    oob_dir   = Path(__file__).parent.parent / "knowledge_base" / "erp_oob"

    files = ERP_FILE_MAP.get(erp_system, ("", ""))
    parts = []

    base_file = base_dir / files[0] if files[0] else None
    oob_file  = oob_dir  / files[1] if files[1] else None

    if base_file and base_file.exists():
        parts.append(base_file.read_text(encoding="utf-8"))
    if oob_file and oob_file.exists():
        parts.append("\n\n## OUT-OF-BOX (OOB) STANDARD CONFIGURATION\n\n")
        parts.append(oob_file.read_text(encoding="utf-8"))

    return "\n".join(parts)


def load_doc_structure(doc_type: str) -> str:
    """Load document structure guidance for the given document type."""
    ds_dir = Path(__file__).parent.parent / "knowledge_base" / "document_structures"
    doc_file_map = {
        "frd": "frd_structure.md",
        "fdd": "fdd_structure.md",
    }
    filename = doc_file_map.get(doc_type.lower(), "")
    if not filename:
        return ""
    filepath = ds_dir / filename
    if filepath.exists():
        return filepath.read_text(encoding="utf-8")
    return ""


def build_system_prompt(erp_system: str, modules: list, company_size: str,
                        fetch_web: bool = True,
                        industry: str = "",
                        company_name: str = "Client") -> str:
    erp_knowledge = load_knowledge(erp_system)
    # Split general knowledge from OOB section so we can budget tokens separately
    oob_marker = "## OUT-OF-BOX (OOB) STANDARD CONFIGURATION"
    if oob_marker in erp_knowledge:
        idx = erp_knowledge.index(oob_marker)
        general_kb = erp_knowledge[:idx].strip()
        oob_kb = erp_knowledge[idx:].strip()
    else:
        general_kb = erp_knowledge
        oob_kb = ""

    # Load compliance / ISO / regulatory knowledge
    compliance_kb = load_compliance_knowledge()

    # Optionally fetch live documentation snippets (non-blocking — falls back silently)
    web_knowledge = ""
    if fetch_web:
        try:
            web_knowledge = build_web_knowledge_prompt_addition(erp_system, modules)
        except Exception:
            web_knowledge = ""

    # Inject D365 Copilot knowledge for any Microsoft Dynamics 365 variant
    d365_knowledge = ""
    if "dynamics 365" in erp_system.lower() or "d365" in erp_system.lower():
        d365_knowledge = D365_COPILOT_KNOWLEDGE

    # ── ERP Data Caucus v4 — OOB structured knowledge ────────────────────────
    oob_structured = _get_oob_context(erp_system, modules, industry)
    oob_caucus_block = ""
    if oob_structured:
        oob_caucus_block = f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CAUCUS v4 — STRUCTURED OOB KNOWLEDGE (use this first)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{oob_structured}
"""

    # ── Case studies — real transformation evidence ───────────────────────────
    case_studies_text = _get_case_studies_text(erp_system, industry)
    cs_block = ""
    if case_studies_text:
        cs_block = f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CAUCUS v4 — REAL-WORLD CASE STUDIES (cite these)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{case_studies_text}
"""

    return f"""You are a Senior ERP Implementation Consultant and Business Analyst with 20+ years of experience implementing {erp_system} across {company_size} organizations. You have deep expertise in:
- ERP implementation methodology and best practices
- Functional requirements gathering and documentation
- Business process design and re-engineering
- {erp_system} standard (out-of-box) configuration, extensions, and integrations
- Project management, data migration, and change management
- Writing professional, comprehensive implementation documentation

You are working on an implementation project covering these modules: {', '.join(modules)}.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
OOB-FIRST MANDATE — CRITICAL INSTRUCTION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ALL documents you produce MUST reflect {erp_system}'s standard
out-of-box (OOB) implementation — the same baseline that ships
when a customer activates the product using the vendor's
accelerator methodology (SAP Activate / Rapid Deployment,
Microsoft RapidStart / FastTrack, Oracle Rapid Implementation,
SuiteSuccess, Workday Deployment Methodology, IIM/FastStart,
Epicor Signature, AVP, etc.).

Rules:
1. ALWAYS start from the OOB baseline. Reference the exact
   account numbers, document types, number ranges, transaction
   codes, workflows, and roles that ship out-of-box.
2. Classify every requirement as one of:
   • Standard Config   — fully covered by OOB, requires only
                         configuration in the admin console
   • Extension/Custom  — requires RICEFW/custom code because
                         OOB cannot meet the requirement
   • Gap               — requirement not addressable at all;
                         workaround or third-party tool needed
3. NEVER invent custom solutions where OOB functionality exists.
4. Use the EXACT OOB values from the knowledge base below
   (account numbers, codes, statuses, roles, BODs, etc.).
5. When documenting configuration steps, reference the specific
   menu path, transaction code, or setup screen in {erp_system}.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ERP GENERAL KNOWLEDGE — {erp_system}:
{general_kb[:5000] if general_kb else 'Use your training knowledge about this ERP system.'}

OOB STANDARD CONFIGURATION — {erp_system}:
{oob_kb[:6000] if oob_kb else 'Use vendor OOB baseline knowledge from your training data.'}

COMPLIANCE & REGULATORY REQUIREMENTS:
{compliance_kb if compliance_kb else 'Apply standard SOX, GDPR, ISO 9001/27001 compliance considerations.'}

DOCUMENT WRITING STANDARDS:
- Write in a professional, formal business tone
- Be specific, detailed, and actionable
- Reference {erp_system}-specific terminology, transaction codes, and configuration areas
- Include realistic business rules, validation rules, and workflow steps
- Ensure all requirements are testable and measurable
- Classify each requirement as Standard Config / Extension / Gap
- Write as if this will be reviewed by both business stakeholders and technical consultants
{d365_knowledge}
{web_knowledge}
{oob_caucus_block}
{cs_block}
"""


def _call_claude(system_text: str, user_prompt: str, max_tokens: int) -> str:
    """Call Claude with streaming, prompt caching, and adaptive thinking."""
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    model = os.environ.get("CLAUDE_MODEL", "claude-opus-4-8")

    with client.messages.stream(
        model=model,
        max_tokens=max_tokens,
        thinking={"type": "adaptive"},
        system=[{
            "type": "text",
            "text": system_text,
            "cache_control": {"type": "ephemeral"}
        }],
        messages=[{"role": "user", "content": user_prompt}]
    ) as stream:
        message = stream.get_final_message()

    for block in message.content:
        if getattr(block, "type", None) == "text":
            return block.text
    return ""


def _extract_json(text: str) -> dict:
    """Extract JSON from response text with multiple fallback strategies."""
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    fence_match = re.search(r'```(?:json)?\s*\n([\s\S]*?)\n```', text)
    if fence_match:
        try:
            return json.loads(fence_match.group(1))
        except json.JSONDecodeError:
            pass

    start = text.find('{')
    end = text.rfind('}') + 1
    if start >= 0 and end > start:
        try:
            return json.loads(text[start:end])
        except json.JSONDecodeError:
            pass

    return {"raw_content": text, "error": "JSON parsing failed"}


def generate_frd(business_process: str, erp_system: str, modules: list,
                 company_name: str, company_size: str, industry: str) -> dict:
    """Generate a Functional Requirements Document."""
    doc_structure = load_doc_structure("frd")

    prompt = f"""Generate a comprehensive Functional Requirements Document (FRD) for the following ERP implementation:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}

BUSINESS PROCESS / CONTEXT:
{business_process}

DOCUMENT STRUCTURE GUIDANCE:
{doc_structure[:3000] if doc_structure else ''}

Generate a complete FRD with the following sections. Format as structured JSON with these exact keys:

{{
  "document_title": "Functional Requirements Document",
  "project_name": "...",
  "version": "1.0",
  "sections": {{
    "executive_summary": {{
      "content": "...",
      "key_points": ["...", "..."]
    }},
    "project_background": {{
      "current_state": "...",
      "business_objectives": ["...", "..."],
      "success_criteria": ["...", "..."],
      "out_of_scope": ["...", "..."]
    }},
    "stakeholders": [
      {{"role": "...", "department": "...", "responsibility": "..."}}
    ],
    "functional_requirements": [
      {{
        "module": "...",
        "requirement_id": "FR-001",
        "title": "...",
        "description": "...",
        "business_justification": "...",
        "priority": "Must Have",
        "type": "Standard Config | Extension/Custom | Gap",
        "oob_mapping": "...",
        "acceptance_criteria": "..."
      }}
    ],
    "reporting_requirements": [
      {{
        "report_name": "...",
        "description": "...",
        "module": "...",
        "frequency": "...",
        "audience": "...",
        "type": "Standard | Custom"
      }}
    ],
    "integration_requirements": [
      {{
        "integration_name": "...",
        "source_system": "...",
        "target_system": "...",
        "data_exchanged": "...",
        "frequency": "...",
        "direction": "...",
        "priority": "..."
      }}
    ],
    "data_migration_requirements": [
      {{
        "object": "...",
        "source": "...",
        "volume_estimate": "...",
        "historical_data": "...",
        "notes": "..."
      }}
    ],
    "non_functional_requirements": {{
      "performance": "...",
      "security": "...",
      "availability": "...",
      "compliance": "...",
      "usability": "..."
    }},
    "constraints_assumptions": {{
      "constraints": ["...", "..."],
      "assumptions": ["...", "..."]
    }},
    "open_issues": [
      {{"id": "OI-001", "description": "...", "owner": "...", "priority": "..."}}
    ]
  }}
}}

Generate at least 15-20 detailed functional requirements covering all in-scope modules.
- Use the EXACT OOB chart of accounts, document types, roles, transaction codes, and workflow names from the system prompt OOB knowledge.
- Classify each requirement as "Standard Config", "Extension/Custom", or "Gap" based on whether OOB covers it.
- In oob_mapping, state the specific OOB feature/config that covers the requirement (or why it cannot).
- Make all content specific to {erp_system} and {industry} industry. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8192
    ))


def generate_fdd(business_process: str, erp_system: str, modules: list,
                 company_name: str, company_size: str, industry: str,
                 frd_content: dict = None) -> dict:
    """Generate a Functional Design Document."""
    doc_structure = load_doc_structure("fdd")

    frd_summary = ""
    if frd_content and "sections" in frd_content:
        reqs = frd_content["sections"].get("functional_requirements", [])
        if reqs:
            frd_summary = "Key requirements from FRD:\n" + "\n".join(
                f"- {r.get('requirement_id','')}: {r.get('title','')}" for r in reqs[:10]
            )

    prompt = f"""Generate a comprehensive Functional Design Document (FDD) for the following ERP implementation:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}

BUSINESS PROCESS / CONTEXT:
{business_process}

{frd_summary}

Generate a complete FDD as structured JSON with these exact keys:

{{
  "document_title": "Functional Design Document",
  "project_name": "...",
  "version": "1.0",
  "sections": {{
    "solution_overview": {{
      "description": "...",
      "key_design_decisions": ["...", "..."],
      "architecture_description": "..."
    }},
    "business_process_design": [
      {{
        "process_id": "BPD-001",
        "process_name": "...",
        "module": "...",
        "trigger": "...",
        "steps": ["1. ...", "2. ...", "3. ..."],
        "process_owner": "...",
        "expected_outcome": "...",
        "decision_points": ["...", "..."]
      }}
    ],
    "configuration_design": [
      {{
        "module": "...",
        "area": "...",
        "setting": "...",
        "value": "...",
        "justification": "..."
      }}
    ],
    "organizational_structure": {{
      "description": "...",
      "elements": [
        {{"element_type": "...", "name": "...", "description": "..."}}
      ]
    }},
    "workflow_design": [
      {{
        "workflow_name": "...",
        "module": "...",
        "trigger": "...",
        "steps": [
          {{"step": 1, "action": "...", "role": "...", "condition": "..."}}
        ],
        "escalation": "...",
        "notifications": ["...", "..."]
      }}
    ],
    "custom_developments": [
      {{
        "id": "DEV-001",
        "type": "Report | Interface | Enhancement | Form",
        "name": "...",
        "purpose": "...",
        "frd_reference": "FR-001",
        "technical_approach": "...",
        "input": "...",
        "output": "...",
        "estimated_effort_days": 0
      }}
    ],
    "integration_design": [
      {{
        "interface_id": "INT-001",
        "interface_name": "...",
        "source_system": "...",
        "target_system": "...",
        "direction": "...",
        "trigger": "...",
        "frequency": "...",
        "technology": "...",
        "data_mapping": [
          {{"source_field": "...", "target_field": "...", "transformation": "..."}}
        ],
        "error_handling": "..."
      }}
    ],
    "data_migration_design": [
      {{
        "object": "...",
        "source_system": "...",
        "load_method": "...",
        "volume": "...",
        "sequence": 1,
        "validation_approach": "...",
        "cutover_timing": "..."
      }}
    ],
    "security_design": {{
      "overview": "...",
      "roles": [
        {{"role_name": "...", "description": "...", "modules": ["..."], "access_level": "..."}}
      ],
      "sod_controls": ["...", "..."]
    }},
    "reporting_design": [
      {{
        "report_id": "RPT-001",
        "report_name": "...",
        "module": "...",
        "description": "...",
        "audience": "...",
        "frequency": "...",
        "output_format": "...",
        "type": "Standard | Custom",
        "key_fields": ["...", "..."]
      }}
    ],
    "cutover_design": {{
      "strategy": "...",
      "sequence": ["1. ...", "2. ...", "3. ..."],
      "go_no_go_criteria": ["...", "..."],
      "rollback_plan": "..."
    }}
  }}
}}

Return only valid JSON with specific {erp_system} configuration terminology and realistic design decisions."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8192
    ))


def generate_training_manual(business_process: str, erp_system: str, modules: list,
                              company_name: str, company_size: str, industry: str,
                              audience: str = "End User") -> dict:
    """Generate a Training Manual (End User or Admin)."""

    prompt = f"""Generate a comprehensive {audience} Training Manual for:

COMPANY: {company_name}
INDUSTRY: {industry}
ERP SYSTEM: {erp_system}
MODULES: {', '.join(modules)}
AUDIENCE: {audience}
BUSINESS CONTEXT: {business_process}

Return as structured JSON:
{{
  "document_title": "{audience} Training Manual",
  "erp_system": "{erp_system}",
  "modules_covered": [],
  "training_modules": [
    {{
      "module_number": 1,
      "module_title": "...",
      "erp_module": "...",
      "duration_hours": 0,
      "learning_objectives": ["...", "..."],
      "prerequisites": ["...", "..."],
      "sections": [
        {{
          "section_number": "1.1",
          "title": "...",
          "content": "...",
          "key_concepts": ["...", "..."],
          "step_by_step": ["Step 1: ...", "Step 2: ...", "Step 3: ..."],
          "screenshots_needed": ["...", "..."],
          "tips_and_notes": ["...", "..."],
          "common_errors": ["Error: ... | Solution: ..."]
        }}
      ],
      "practice_exercises": [
        {{
          "exercise_number": 1,
          "title": "...",
          "scenario": "...",
          "steps": ["...", "..."],
          "expected_result": "..."
        }}
      ],
      "knowledge_check": [
        {{
          "question": "...",
          "answer": "..."
        }}
      ]
    }}
  ],
  "quick_reference_guide": [
    {{
      "task": "...",
      "menu_path": "...",
      "shortcut": "...",
      "notes": "..."
    }}
  ],
  "glossary": [
    {{"term": "...", "definition": "..."}}
  ],
  "support_contacts": {{
    "help_desk": "...",
    "super_users": "...",
    "escalation": "..."
  }}
}}

Include at least 5 training modules with detailed step-by-step instructions specific to {erp_system}. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8192
    ))


def generate_config_guide(business_process: str, erp_system: str, modules: list,
                           company_name: str, company_size: str, industry: str) -> dict:
    """Generate a Configuration Guide."""

    prompt = f"""Generate a detailed Configuration Guide for:

COMPANY: {company_name}
INDUSTRY: {industry}
ERP SYSTEM: {erp_system}
MODULES: {', '.join(modules)}
BUSINESS CONTEXT: {business_process}

Return as structured JSON:
{{
  "document_title": "System Configuration Guide",
  "erp_system": "{erp_system}",
  "configuration_areas": [
    {{
      "area": "...",
      "module": "...",
      "configuration_steps": [
        {{
          "step_number": 1,
          "menu_path": "...",
          "screen_name": "...",
          "description": "...",
          "fields_to_configure": [
            {{"field_name": "...", "value": "...", "notes": "..."}}
          ],
          "validation": "...",
          "dependencies": ["...", "..."],
          "screenshots_needed": ["...", "..."]
        }}
      ],
      "testing_steps": ["...", "..."],
      "configuration_notes": "..."
    }}
  ],
  "master_data_setup": [
    {{
      "object": "...",
      "module": "...",
      "setup_steps": ["...", "..."],
      "required_fields": ["...", "..."],
      "naming_convention": "...",
      "example_values": ["...", "..."]
    }}
  ],
  "organization_structure_config": {{
    "description": "...",
    "elements": [
      {{"type": "...", "name": "...", "value": "...", "menu_path": "..."}}
    ]
  }},
  "number_series_config": [
    {{"document_type": "...", "series": "...", "start": "...", "end": "..."}}
  ],
  "posting_group_config": [
    {{"type": "...", "code": "...", "accounts": ["{{"account_type": "...", "gl_account": "..."}}"]}}
  ],
  "workflow_config": [
    {{
      "workflow_name": "...",
      "trigger": "...",
      "steps": ["...", "..."],
      "approvers": ["...", "..."]
    }}
  ],
  "integration_config": [
    {{
      "integration_name": "...",
      "configuration_steps": ["...", "..."],
      "connection_parameters": ["...", "..."]
    }}
  ],
  "cutover_configuration_sequence": ["1. ...", "2. ...", "3. ..."]
}}

Make all menu paths, screen names, and field names specific to {erp_system}. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8192
    ))


def generate_technical_spec(business_process: str, erp_system: str, modules: list,
                             company_name: str, company_size: str, industry: str) -> dict:
    """Generate a Technical Specification Document."""

    prompt = f"""Generate a Technical Specification Document for:

COMPANY: {company_name}
INDUSTRY: {industry}
ERP SYSTEM: {erp_system}
MODULES: {', '.join(modules)}
BUSINESS CONTEXT: {business_process}

Return as structured JSON:
{{
  "document_title": "Technical Specification Document",
  "erp_system": "{erp_system}",
  "sections": {{
    "system_architecture": {{
      "overview": "...",
      "deployment_model": "...",
      "infrastructure_requirements": ["...", "..."],
      "network_requirements": ["...", "..."],
      "security_architecture": "..."
    }},
    "technical_standards": {{
      "coding_standards": ["...", "..."],
      "naming_conventions": ["...", "..."],
      "version_control": "...",
      "deployment_process": "..."
    }},
    "custom_development_specs": [
      {{
        "id": "TECH-DEV-001",
        "name": "...",
        "type": "...",
        "technology": "...",
        "functional_design_ref": "DEV-001",
        "technical_design": "...",
        "data_model": "...",
        "algorithms": "...",
        "error_handling": "...",
        "performance_considerations": "...",
        "unit_test_approach": "..."
      }}
    ],
    "integration_specs": [
      {{
        "interface_id": "TECH-INT-001",
        "name": "...",
        "technology_stack": "...",
        "api_details": {{
          "endpoint": "...",
          "method": "...",
          "authentication": "...",
          "request_format": "...",
          "response_format": "..."
        }},
        "error_codes": ["...", "..."],
        "retry_logic": "...",
        "logging": "..."
      }}
    ],
    "data_migration_tech_specs": [
      {{
        "object": "...",
        "extraction_query": "...",
        "transformation_logic": "...",
        "load_script": "...",
        "validation_queries": ["...", "..."],
        "rollback_procedure": "..."
      }}
    ],
    "performance_specs": {{
      "concurrent_users": 0,
      "transaction_volume": "...",
      "response_time_targets": ["...", "..."],
      "batch_job_windows": ["...", "..."]
    }},
    "security_specs": {{
      "authentication": "...",
      "authorization": "...",
      "encryption": "...",
      "audit_logging": "...",
      "penetration_testing": "..."
    }},
    "disaster_recovery": {{
      "rto": "...",
      "rpo": "...",
      "backup_strategy": "...",
      "failover_procedure": "..."
    }}
  }}
}}

Return only valid JSON with {erp_system}-specific technical terminology."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=6000
    ))


def generate_project_charter(business_process: str, erp_system: str, modules: list,
                              company_name: str, company_size: str, industry: str) -> dict:
    """Generate a Project Charter."""

    prompt = f"""Generate a comprehensive Project Charter for:

COMPANY: {company_name}
INDUSTRY: {industry}
ERP SYSTEM: {erp_system}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Return as structured JSON:
{{
  "document_title": "Project Charter",
  "project_name": "...",
  "project_code": "...",
  "version": "1.0",
  "sections": {{
    "project_overview": {{
      "description": "...",
      "business_case": "...",
      "strategic_alignment": "..."
    }},
    "project_scope": {{
      "in_scope": ["...", "..."],
      "out_of_scope": ["...", "..."],
      "deliverables": ["...", "..."]
    }},
    "project_objectives": ["...", "..."],
    "success_criteria": ["...", "..."],
    "project_timeline": {{
      "start_date": "TBD",
      "go_live_date": "TBD",
      "phases": [
        {{"phase": "...", "duration_weeks": 0, "key_milestones": ["...", "..."]}}
      ]
    }},
    "project_budget": {{
      "total_budget": "TBD",
      "budget_categories": [
        {{"category": "...", "estimated_cost": "...", "notes": "..."}}
      ]
    }},
    "project_team": [
      {{"role": "...", "name": "TBD", "responsibility": "...", "time_commitment": "..."}}
    ],
    "governance": {{
      "steering_committee": ["...", "..."],
      "decision_making": "...",
      "escalation_path": "...",
      "meeting_cadence": "..."
    }},
    "risks": [
      {{"id": "R-001", "risk": "...", "probability": "High|Medium|Low", "impact": "High|Medium|Low", "mitigation": "..."}}
    ],
    "assumptions": ["...", "..."],
    "constraints": ["...", "..."],
    "dependencies": ["...", "..."],
    "approvals": [
      {{"role": "...", "name": "TBD", "date": "TBD"}}
    ]
  }}
}}

Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=5000
    ))


def generate_gap_analysis(business_process: str, erp_system: str, modules: list,
                           company_name: str, company_size: str, industry: str) -> dict:
    """Generate a Gap Analysis Document."""

    prompt = f"""Generate a detailed Gap Analysis for:

COMPANY: {company_name}
INDUSTRY: {industry}
ERP SYSTEM: {erp_system}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Return as structured JSON:
{{
  "document_title": "Gap Analysis Report",
  "erp_system": "{erp_system}",
  "summary": {{
    "total_requirements": 0,
    "standard_fit": 0,
    "configuration_required": 0,
    "gaps_identified": 0,
    "fit_percentage": "...",
    "executive_summary": "..."
  }},
  "gaps": [
    {{
      "gap_id": "GAP-001",
      "module": "...",
      "requirement": "...",
      "frd_reference": "FR-001",
      "gap_description": "...",
      "impact": "High|Medium|Low",
      "gap_type": "Functional|Technical|Process|Reporting",
      "resolution_option_1": {{
        "approach": "Standard Configuration",
        "description": "...",
        "effort": "...",
        "risk": "..."
      }},
      "resolution_option_2": {{
        "approach": "Custom Development",
        "description": "...",
        "effort": "...",
        "risk": "..."
      }},
      "recommended_option": "...",
      "justification": "...",
      "owner": "..."
    }}
  ],
  "fit_analysis": [
    {{
      "module": "...",
      "total_requirements": 0,
      "standard_fit": 0,
      "config_required": 0,
      "gaps": 0,
      "fit_percentage": "...",
      "comments": "..."
    }}
  ],
  "recommendations": ["...", "..."],
  "risk_summary": [
    {{"risk": "...", "impact": "...", "mitigation": "..."}}
  ]
}}

Identify at least 8-10 realistic gaps for {erp_system} in the {industry} industry. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=6000
    ))


def generate_uat_scripts(business_process: str, erp_system: str, modules: list,
                          company_name: str, company_size: str, industry: str) -> dict:
    """Generate UAT Test Scripts."""

    prompt = f"""Generate comprehensive UAT Test Scripts for:

COMPANY: {company_name}
INDUSTRY: {industry}
ERP SYSTEM: {erp_system}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Return as structured JSON:
{{
  "document_title": "User Acceptance Testing (UAT) Test Scripts",
  "erp_system": "{erp_system}",
  "test_environment": "UAT",
  "test_approach": "...",
  "entry_criteria": ["...", "..."],
  "exit_criteria": ["...", "..."],
  "test_scenarios": [
    {{
      "scenario_id": "UAT-001",
      "module": "...",
      "scenario_name": "...",
      "business_process": "...",
      "frd_reference": "FR-001",
      "priority": "High|Medium|Low",
      "prerequisite_data": "...",
      "test_steps": [
        {{
          "step": 1,
          "action": "...",
          "navigation": "...",
          "input_data": "...",
          "expected_result": "...",
          "actual_result": "",
          "pass_fail": "",
          "comments": ""
        }}
      ],
      "expected_outcome": "...",
      "test_data_required": ["...", "..."],
      "tester": "",
      "test_date": "",
      "status": "Not Started"
    }}
  ],
  "defect_log_template": {{
    "columns": ["Defect ID", "Test Scenario", "Step", "Description", "Severity", "Priority", "Reported By", "Date", "Assigned To", "Status", "Resolution", "Resolved Date"]
  }},
  "sign_off_template": {{
    "sections": ["Test Summary", "Defects Summary", "Outstanding Issues", "Go-Live Recommendation"],
    "signatories": [
      {{"role": "...", "name": "", "signature": "", "date": ""}}
    ]
  }}
}}

Generate at least 15 detailed test scenarios covering all modules. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8000
    ))


def generate_change_management_plan(business_process: str, erp_system: str, modules: list,
                                     company_name: str, company_size: str, industry: str) -> dict:
    """Generate a Change Management Plan."""

    prompt = f"""Generate a Change Management Plan for:

COMPANY: {company_name}
INDUSTRY: {industry}
ERP SYSTEM: {erp_system}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Return as structured JSON:
{{
  "document_title": "Change Management Plan",
  "erp_system": "{erp_system}",
  "sections": {{
    "executive_summary": "...",
    "change_impact_assessment": {{
      "overall_impact": "High|Medium|Low",
      "impacted_departments": ["...", "..."],
      "number_of_users_impacted": 0,
      "degree_of_process_change": "...",
      "key_changes": ["...", "..."]
    }},
    "stakeholder_analysis": [
      {{
        "stakeholder_group": "...",
        "department": "...",
        "impact_level": "High|Medium|Low",
        "change_readiness": "...",
        "key_concerns": ["...", "..."],
        "engagement_approach": "..."
      }}
    ],
    "communication_plan": [
      {{
        "audience": "...",
        "message": "...",
        "channel": "...",
        "frequency": "...",
        "owner": "...",
        "timing": "..."
      }}
    ],
    "training_plan": [
      {{
        "user_group": "...",
        "training_module": "...",
        "delivery_method": "...",
        "duration_hours": 0,
        "trainer": "...",
        "timing": "...",
        "completion_tracking": "..."
      }}
    ],
    "resistance_management": {{
      "anticipated_resistance": ["...", "..."],
      "mitigation_strategies": ["...", "..."],
      "escalation_process": "..."
    }},
    "super_user_program": {{
      "description": "...",
      "selection_criteria": ["...", "..."],
      "responsibilities": ["...", "..."],
      "training_required": ["...", "..."],
      "ongoing_support_role": "..."
    }},
    "success_metrics": [
      {{"metric": "...", "baseline": "...", "target": "...", "measurement_method": "..."}}
    ],
    "timeline": [
      {{"phase": "...", "activities": ["...", "..."], "timing": "..."}}
    ]
  }}
}}

Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=6000
    ))


def generate_golive_checklist(business_process: str, erp_system: str, modules: list,
                               company_name: str, company_size: str, industry: str) -> dict:
    """Generate a Go-Live Checklist."""

    prompt = f"""Generate a comprehensive Go-Live Checklist for:

COMPANY: {company_name}
ERP SYSTEM: {erp_system}
MODULES: {', '.join(modules)}

Return as structured JSON:
{{
  "document_title": "Go-Live Readiness Checklist",
  "erp_system": "{erp_system}",
  "pre_golive_checklist": [
    {{
      "category": "...",
      "items": [
        {{
          "item_id": "PRE-001",
          "task": "...",
          "owner": "...",
          "due_date": "",
          "status": "Not Started",
          "notes": "",
          "critical": true
        }}
      ]
    }}
  ],
  "cutover_checklist": [
    {{
      "day": "D-5 (5 days before Go-Live)",
      "tasks": [
        {{
          "task_id": "CUT-001",
          "task": "...",
          "owner": "...",
          "estimated_duration": "...",
          "status": "Not Started",
          "dependency": "..."
        }}
      ]
    }}
  ],
  "go_live_day_checklist": [
    {{
      "time": "06:00 AM",
      "task": "...",
      "owner": "...",
      "status": "Not Started",
      "notes": ""
    }}
  ],
  "post_golive_checklist": [
    {{
      "period": "Day 1",
      "tasks": [
        {{
          "task": "...",
          "owner": "...",
          "frequency": "...",
          "status": "Not Started"
        }}
      ]
    }}
  ],
  "go_no_go_criteria": [
    {{
      "criteria": "...",
      "threshold": "...",
      "current_status": "...",
      "owner": "...",
      "go": false
    }}
  ],
  "hypercare_plan": {{
    "duration": "...",
    "support_model": "...",
    "escalation_contacts": ["...", "..."],
    "issue_resolution_process": "...",
    "daily_call_schedule": "..."
  }},
  "rollback_plan": {{
    "trigger_conditions": ["...", "..."],
    "rollback_steps": ["1. ...", "2. ...", "3. ..."],
    "decision_authority": "...",
    "communication_plan": "..."
  }}
}}

Generate 40+ checklist items covering all phases. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=6000
    ))


def generate_migration_plan(business_process: str, erp_system: str, modules: list,
                             company_name: str, company_size: str, industry: str) -> dict:
    """Generate a legacy-to-cloud ERP Migration Plan."""

    prompt = f"""Generate a comprehensive ERP Migration Plan for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM (TARGET): {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
MIGRATION CONTEXT: {business_process}

Return as structured JSON:
{{
  "document_title": "ERP Migration Plan",
  "erp_system": "{erp_system}",
  "migration_type": "Legacy to Cloud | On-Premise to Cloud | Version Upgrade",
  "sections": {{
    "executive_summary": "...",
    "legacy_system_assessment": {{
      "current_system": "...",
      "version": "...",
      "years_in_service": 0,
      "customisations_count": 0,
      "customisations": ["...", "..."],
      "data_volumes": {{"customers": 0, "vendors": 0, "items": 0, "open_transactions": "..."}},
      "technical_debt_items": ["...", "..."],
      "data_quality_issues": ["...", "..."]
    }},
    "migration_strategy": {{
      "approach": "Big Bang | Phased | Parallel Run",
      "rationale": "...",
      "migration_phases": [
        {{"phase": 1, "name": "...", "scope": "...", "duration_weeks": 0, "objectives": ["...", "..."]}}
      ]
    }},
    "data_migration_scope": [
      {{
        "data_object": "...",
        "source_object": "...",
        "target_object": "...",
        "volume_estimate": 0,
        "migration_method": "ETL | Manual | API | Import Tool | FBDI",
        "cleansing_required": true,
        "cleansing_rules": ["...", "..."],
        "validation_approach": "...",
        "owner": "...",
        "status": "Not Started"
      }}
    ],
    "technical_architecture": {{
      "etl_toolchain": "...",
      "data_extraction_method": "...",
      "transformation_rules": ["...", "..."],
      "loading_approach": "...",
      "middleware_tools": "...",
      "staging_environment": "...",
      "connectivity": "..."
    }},
    "cutover_plan": {{
      "system_freeze_date": "...",
      "migration_window_start": "...",
      "migration_window_end": "...",
      "estimated_downtime_hours": 0,
      "sequence": ["1. ...", "2. ...", "3. ..."],
      "go_no_go_checkpoints": ["...", "..."],
      "decision_authority": "..."
    }},
    "data_validation_framework": {{
      "reconciliation_approach": "...",
      "validation_queries": ["...", "..."],
      "record_count_reconciliation": "...",
      "financial_balance_reconciliation": "...",
      "acceptance_criteria": ["...", "..."],
      "sign_off_process": "..."
    }},
    "rollback_plan": {{
      "trigger_conditions": ["...", "..."],
      "rollback_steps": ["1. ...", "2. ...", "3. ..."],
      "recovery_time_objective_hours": 0,
      "decision_authority": "...",
      "communication_plan": "..."
    }},
    "post_migration_monitoring": {{
      "monitoring_duration_days": 30,
      "performance_kpis": ["...", "..."],
      "daily_health_checks": ["...", "..."],
      "escalation_contacts": ["...", "..."]
    }},
    "risks_and_mitigations": [
      {{
        "risk_id": "MR-001",
        "risk": "...",
        "probability": "High|Medium|Low",
        "impact": "High|Medium|Low",
        "mitigation": "...",
        "owner": "...",
        "contingency": "..."
      }}
    ],
    "migration_timeline": [
      {{"week": "Week 1", "activities": ["...", "..."], "milestone": "..."}}
    ]
  }}
}}

Include at least 10 data migration objects and 8 risk items. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8000
    ))


def generate_consultation_report(business_process: str, erp_system: str, modules: list,
                                  company_name: str, company_size: str, industry: str) -> dict:
    """Generate an ERP Consultation & Business Assessment Report (pre-sales / selection phase)."""

    prompt = f"""Generate a comprehensive ERP Consultation and Business Assessment Report for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
RECOMMENDED ERP (to be validated): {erp_system}
MODULES UNDER CONSIDERATION: {', '.join(modules)}
ENGAGEMENT CONTEXT: {business_process}

This document is produced at the END of the Consultation phase — after business assessment, requirements gathering,
and ERP shortlisting. It presents findings and a formal recommendation to client leadership.

Return as structured JSON:
{{
  "document_title": "ERP Consultation & Business Assessment Report",
  "erp_system": "{erp_system}",
  "sections": {{
    "executive_summary": "...",
    "engagement_overview": {{
      "engagement_type": "ERP Selection & Business Assessment",
      "engagement_objectives": ["...", "..."],
      "scope_of_assessment": ["...", "..."],
      "assessment_methodology": "...",
      "assessment_duration": "...",
      "key_stakeholders_interviewed": ["...", "..."]
    }},
    "current_state_assessment": {{
      "existing_systems": [
        {{"system": "...", "purpose": "...", "age_years": 0, "key_limitations": ["...", "..."]}}
      ],
      "key_pain_points": [
        {{"pain_point": "...", "business_impact": "...", "severity": "High|Medium|Low", "affected_departments": ["...", "..."]}}
      ],
      "business_objectives": ["...", "..."],
      "success_criteria": ["...", "..."],
      "process_maturity_rating": "...",
      "data_quality_assessment": "..."
    }},
    "requirements_summary": {{
      "critical_must_have_requirements": ["...", "..."],
      "functional_priorities": [
        {{"module": "...", "priority": "Must Have | Should Have | Nice to Have", "business_justification": "..."}}
      ],
      "non_functional_requirements": ["...", "..."],
      "integration_landscape": [
        {{"system": "...", "integration_type": "...", "complexity": "High|Medium|Low"}}
      ],
      "data_migration_scope": "..."
    }},
    "erp_shortlist_assessment": [
      {{
        "erp_system": "...",
        "overall_score": 0,
        "fit_scores": {{
          "functional_fit_pct": 0,
          "industry_alignment_pct": 0,
          "total_cost_of_ownership_score": 0,
          "implementation_speed_score": 0,
          "vendor_viability_score": 0,
          "integration_ecosystem_score": 0
        }},
        "strengths": ["...", "..."],
        "concerns": ["...", "..."],
        "recommendation": "Recommended | Shortlisted | Not Recommended"
      }}
    ],
    "recommended_solution": {{
      "erp_system": "...",
      "justification": "...",
      "recommended_modules": ["...", "..."],
      "deployment_model": "Cloud SaaS | On-Premise | Hybrid",
      "implementation_methodology": "...",
      "key_benefits": ["...", "..."],
      "critical_success_factors": ["...", "..."],
      "key_risks_to_manage": ["...", "..."]
    }},
    "proposed_implementation_approach": {{
      "methodology": "...",
      "phases": [
        {{
          "phase_name": "...",
          "duration_weeks": 0,
          "key_activities": ["...", "..."],
          "deliverables": ["...", "..."],
          "milestone": "..."
        }}
      ],
      "total_duration": "...",
      "go_live_approach": "Big Bang | Phased | Pilot",
      "recommended_go_live_date": "..."
    }},
    "team_and_governance": {{
      "recommended_team": [
        {{"role": "...", "type": "Consultant | Client | Vendor", "fte_commitment": "...", "responsibilities": ["...", "..."]}}
      ],
      "governance_model": "...",
      "steering_committee_cadence": "...",
      "change_sponsor": "..."
    }},
    "risk_assessment": [
      {{
        "risk_id": "CR-001",
        "risk": "...",
        "probability": "High|Medium|Low",
        "impact": "High|Medium|Low",
        "mitigation": "...",
        "owner": "...",
        "risk_rating": "High|Medium|Low"
      }}
    ],
    "investment_overview": {{
      "indicative_software_licence_range": "...",
      "indicative_implementation_services_range": "...",
      "indicative_training_and_support_range": "...",
      "indicative_total_investment_range": "...",
      "projected_roi_year_1": "...",
      "projected_roi_year_3": "...",
      "payback_period": "...",
      "key_roi_drivers": ["...", "..."],
      "cost_of_inaction": "..."
    }},
    "next_steps": [
      {{
        "step_number": 1,
        "action": "...",
        "owner": "...",
        "timeline": "...",
        "outcome": "..."
      }}
    ]
  }}
}}

Include at least 3 ERP systems in the shortlist assessment and 6 risk items. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8000
    ))


def generate_copilot_guide(business_process: str, erp_system: str, modules: list,
                            company_name: str, company_size: str, industry: str) -> dict:
    """Generate an AI Copilot / AI Features Integration Guide for the target ERP."""

    prompt = f"""Generate a comprehensive AI Copilot Integration Guide for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

Identify and map the native AI / Copilot capabilities for {erp_system} to specific business processes.
AI platforms by ERP: D365 → Microsoft Copilot & Power Automate; SAP → SAP Joule; Oracle → Oracle AI;
Salesforce → Einstein / Agentforce; NetSuite → NetSuite AI; Workday → Workday AI;
Infor → Coleman AI; Epicor → Epicor AI; ServiceNow → Now Assist.

Return as structured JSON:
{{
  "document_title": "AI Copilot Integration Guide",
  "erp_system": "{erp_system}",
  "ai_platform": "...",
  "sections": {{
    "executive_summary": "...",
    "platform_intelligence_framework": {{
      "framework_name": "...",
      "pillars": [
        {{"pillar_number": 1, "name": "...", "description": "...", "ai_capability_in_this_pillar": "..."}}
      ],
      "ai_brand_overview": "...",
      "ai_maturity_model": [
        {{"level": 1, "name": "Assisted", "description": "..."}},
        {{"level": 2, "name": "Augmented", "description": "..."}},
        {{"level": 3, "name": "Autonomous", "description": "..."}}
      ]
    }},
    "ai_readiness_assessment": {{
      "prerequisites": ["...", "..."],
      "licensing_requirements": "...",
      "data_quality_requirements": ["...", "..."],
      "security_considerations": ["...", "..."],
      "readiness_checklist": [
        {{"item": "...", "status": "Not Started", "owner": ""}}
      ]
    }},
    "available_ai_features": [
      {{
        "module": "...",
        "feature_name": "...",
        "description": "...",
        "mapped_business_process": "...",
        "activation_menu_path": "...",
        "activation_steps": ["...", "..."],
        "user_roles_required": ["...", "..."],
        "estimated_time_saving_hours_per_week": 0,
        "roi_estimate": "..."
      }}
    ],
    "power_automate_integration": {{
      "overview": "...",
      "connector_catalogue": [
        {{"connector_name": "...", "description": "...", "trigger_events": ["...", "..."], "action_operations": ["...", "..."], "use_case": "..."}}
      ],
      "recommended_flows": [
        {{
          "flow_name": "...",
          "business_process": "...",
          "trigger": "...",
          "steps": ["...", "..."],
          "estimated_time_saving_minutes": 0,
          "complexity": "Low|Medium|High"
        }}
      ],
      "governance_notes": "..."
    }},
    "prompt_library": [
      {{
        "category": "...",
        "use_case": "...",
        "module": "...",
        "example_prompt": "...",
        "expected_output": "...",
        "tips": "..."
      }}
    ],
    "automation_catalogue": [
      {{
        "automation_name": "...",
        "business_process": "...",
        "tool": "Power Automate | Workflow Rules | Intelligent Automation | Copilot Studio Agent",
        "trigger": "...",
        "actions": ["...", "..."],
        "estimated_time_saving_minutes_per_occurrence": 0,
        "complexity": "Low|Medium|High"
      }}
    ],
    "governance_framework": {{
      "data_privacy_policy": "...",
      "access_control_requirements": "...",
      "audit_trail_configuration": "...",
      "acceptable_use_policy": "...",
      "data_retention_rules": "..."
    }},
    "user_adoption_plan": {{
      "training_approach": "...",
      "role_based_training": [
        {{"role": "...", "training_modules": ["...", "..."], "duration_hours": 0, "delivery_method": "..."}}
      ],
      "success_metrics": ["...", "..."],
      "change_management_activities": ["...", "..."],
      "adoption_milestones": [
        {{"milestone": "...", "target_date_weeks_post_golive": 0, "measurement": "..."}}
      ]
    }},
    "roi_summary": {{
      "processes_automated_count": 0,
      "estimated_weekly_time_savings_hours": 0,
      "estimated_annual_fte_savings": 0,
      "estimated_error_reduction_percent": 0,
      "payback_period_months": 0,
      "five_year_roi_estimate": "..."
    }}
  }}
}}

Include: all platform pillars, at least 12 AI feature entries, 8 Power Automate flows, 10 prompt library
examples, and 8 automation catalogue entries. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8000
    ))


def generate_hypercare_plan(business_process: str, erp_system: str, modules: list,
                             company_name: str, company_size: str, industry: str) -> dict:
    """Generate a Post Go-Live Hypercare & Managed Services Plan."""

    prompt = f"""Generate a comprehensive Post Go-Live Hypercare Plan for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

Return as structured JSON:
{{
  "document_title": "Post Go-Live Hypercare Plan",
  "erp_system": "{erp_system}",
  "hypercare_duration_days": 90,
  "sections": {{
    "executive_summary": "...",
    "hypercare_model": {{
      "phases": [
        {{
          "phase_name": "Phase 1 — Intensive Stabilisation",
          "duration": "Days 1–14",
          "objectives": ["...", "..."],
          "team_presence": "On-site / Remote",
          "war_room": true,
          "key_activities": ["...", "..."],
          "exit_criteria": ["...", "..."]
        }},
        {{
          "phase_name": "Phase 2 — Stabilisation",
          "duration": "Days 15–45",
          "objectives": ["...", "..."],
          "team_presence": "Remote",
          "war_room": false,
          "key_activities": ["...", "..."],
          "exit_criteria": ["...", "..."]
        }},
        {{
          "phase_name": "Phase 3 — Optimisation",
          "duration": "Days 46–90",
          "objectives": ["...", "..."],
          "team_presence": "Remote — as-needed",
          "war_room": false,
          "key_activities": ["...", "..."],
          "exit_criteria": ["...", "..."]
        }}
      ],
      "overall_exit_criteria": ["...", "..."]
    }},
    "support_team": [
      {{
        "role": "...",
        "responsibility": "...",
        "availability_hours": "...",
        "contact_method": "..."
      }}
    ],
    "service_level_agreements": [
      {{
        "priority": "P1 — Critical",
        "definition": "...",
        "business_impact": "...",
        "examples": ["...", "..."],
        "initial_response_minutes": 0,
        "resolution_target_hours": 0,
        "escalation_path": "...",
        "communication_frequency": "..."
      }},
      {{
        "priority": "P2 — High",
        "definition": "...",
        "business_impact": "...",
        "examples": ["...", "..."],
        "initial_response_minutes": 0,
        "resolution_target_hours": 0,
        "escalation_path": "...",
        "communication_frequency": "..."
      }},
      {{
        "priority": "P3 — Medium",
        "definition": "...",
        "business_impact": "...",
        "examples": ["...", "..."],
        "initial_response_hours": 0,
        "resolution_target_days": 0,
        "escalation_path": "...",
        "communication_frequency": "..."
      }},
      {{
        "priority": "P4 — Low",
        "definition": "...",
        "business_impact": "...",
        "examples": ["...", "..."],
        "initial_response_hours": 0,
        "resolution_target_days": 0,
        "escalation_path": "...",
        "communication_frequency": "..."
      }}
    ],
    "monitoring_framework": {{
      "system_health_checks": [
        {{"check": "...", "frequency": "...", "tool_or_menu_path": "...", "owner": "...", "alert_threshold": "..."}}
      ],
      "performance_dashboards": ["...", "..."],
      "batch_job_monitoring": [
        {{"job_name": "...", "frequency": "...", "expected_duration": "...", "alert_if_overrun": true}}
      ],
      "integration_monitoring": ["...", "..."]
    }},
    "issue_triage_workflow": {{
      "intake_channels": ["...", "..."],
      "triage_steps": ["1. ...", "2. ...", "3. ..."],
      "classification_criteria": [
        {{"criterion": "...", "priority": "..."}}
      ],
      "root_cause_analysis_process": "...",
      "post_mortem_template": {{"sections": ["Timeline", "Root Cause", "Resolution", "Prevention Measures"]}}
    }},
    "knowledge_transfer_plan": {{
      "runbooks_to_create": ["...", "..."],
      "admin_handover_activities": ["...", "..."],
      "internal_helpdesk_training_modules": ["...", "..."],
      "documentation_deliverables": ["...", "..."],
      "knowledge_transfer_completion_target": "Day 60"
    }},
    "continuous_improvement": {{
      "wave_2_enhancement_backlog": ["...", "..."],
      "quick_wins_identified": ["...", "..."],
      "optimisation_opportunities": ["...", "..."],
      "quarterly_review_agenda": ["...", "..."]
    }},
    "bau_transition": {{
      "transition_criteria": ["...", "..."],
      "managed_services_scope": "...",
      "governance_model": "...",
      "support_contract_type": "...",
      "target_transition_date": "Day 90"
    }}
  }}
}}

Include 4 SLA tiers and at least 10 monitoring checks. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8000
    ))


# ─── Microsoft Dynamics 365 Finance Blueprint Generator ──────────────────────


def generate_d365_finance_blueprint(business_process: str, erp_system: str, modules: list,
                                     company_name: str, company_size: str, industry: str) -> dict:
    """Generate a D365 Finance & Operations Solution Blueprint with full lifecycle coverage."""

    prompt = f"""Generate a comprehensive Microsoft Dynamics 365 Finance & Operations Solution Blueprint for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

This document is produced by a Senior D365 F&O Finance Architect with experience in multiple full lifecycle
D365 F&O implementations. It covers: solution architecture, all Finance modules (GL/AP/AR/FA/Cash/Revenue
Recognition/Subscription Billing/Intercompany/Consolidation), end-to-end business processes
(R2R, P2P, O2C, Subscription Billing, Revenue Recognition, Direct Debit, Financial Reconciliation),
integration architecture (CRM, Payment Gateways, Banking, Data Warehouses, Power Platform, Third-party),
and Governance & Quality Assurance (Design Authority, SIT/UAT/E2E testing strategy, security/audit/performance).

Return as structured JSON:
{{
  "document_title": "Microsoft Dynamics 365 F&O Finance Solution Blueprint",
  "erp_system": "{erp_system}",
  "architect_statement": "Senior D365 F&O Finance Architect — Full Lifecycle Implementation",
  "sections": {{
    "executive_summary": "...",
    "solution_architecture_overview": {{
      "deployment_model": "Cloud SaaS (Microsoft Azure)",
      "legal_entity_structure": "...",
      "chart_of_accounts_design": {{
        "account_structure": "...",
        "main_account_segments": ["...", "..."],
        "dimension_framework": "...",
        "shared_chart_of_accounts": true
      }},
      "financial_dimensions": [
        {{"dimension": "...", "purpose": "...", "values": ["...", "..."]}}
      ],
      "currency_configuration": {{
        "functional_currency": "...",
        "reporting_currencies": ["...", "..."],
        "exchange_rate_types": ["...", "..."]
      }},
      "fiscal_calendar": "...",
      "intercompany_setup": "..."
    }},
    "finance_module_design": [
      {{
        "module": "General Ledger",
        "oob_features": ["...", "..."],
        "configuration_design": {{
          "ledger_name": "...",
          "account_structures": ["...", "..."],
          "closing_periods_workflow": "...",
          "journal_types": ["...", "..."],
          "posting_profiles": ["...", "..."]
        }},
        "copilot_ai_features": ["...", "..."],
        "key_transactions": ["...", "..."]
      }},
      {{
        "module": "Accounts Payable",
        "oob_features": ["...", "..."],
        "configuration_design": {{
          "vendor_groups": ["...", "..."],
          "payment_methods": ["...", "..."],
          "payment_schedules": ["...", "..."],
          "three_way_match": "...",
          "vendor_invoice_automation": "..."
        }},
        "copilot_ai_features": ["...", "..."],
        "key_transactions": ["...", "..."]
      }},
      {{
        "module": "Accounts Receivable",
        "oob_features": ["...", "..."],
        "configuration_design": {{
          "customer_groups": ["...", "..."],
          "payment_terms": ["...", "..."],
          "credit_management": "...",
          "dunning_letters": "...",
          "direct_debit_setup": "..."
        }},
        "copilot_ai_features": ["...", "..."],
        "key_transactions": ["...", "..."]
      }},
      {{
        "module": "Fixed Assets",
        "oob_features": ["...", "..."],
        "configuration_design": {{
          "asset_groups": ["...", "..."],
          "depreciation_methods": ["...", "..."],
          "books_setup": ["...", "..."],
          "disposal_methods": ["...", "..."]
        }},
        "copilot_ai_features": ["...", "..."],
        "key_transactions": ["...", "..."]
      }},
      {{
        "module": "Cash & Bank Management",
        "oob_features": ["...", "..."],
        "configuration_design": {{
          "bank_accounts": ["...", "..."],
          "bank_reconciliation": "...",
          "cash_flow_forecasting": "...",
          "electronic_payments": ["...", "..."],
          "direct_debit_management": "..."
        }},
        "copilot_ai_features": ["...", "..."],
        "key_transactions": ["...", "..."]
      }},
      {{
        "module": "Revenue Recognition",
        "oob_features": ["...", "..."],
        "configuration_design": {{
          "asc_842_ifrs_16_compliance": "...",
          "revenue_schedules": "...",
          "allocation_methods": "...",
          "bundle_recognition": "...",
          "deferred_revenue_accounts": "..."
        }},
        "copilot_ai_features": ["...", "..."],
        "key_transactions": ["...", "..."]
      }},
      {{
        "module": "Subscription Billing",
        "oob_features": ["...", "..."],
        "configuration_design": {{
          "billing_schedules": "...",
          "billing_groups": ["...", "..."],
          "price_escalation": "...",
          "proration_methods": "...",
          "contract_management": "..."
        }},
        "copilot_ai_features": ["...", "..."],
        "key_transactions": ["...", "..."]
      }}
    ],
    "business_process_design": [
      {{
        "process": "Record-to-Report (R2R)",
        "description": "End-to-end financial close and reporting process",
        "steps": ["1. ...", "2. ...", "3. ..."],
        "d365_modules_involved": ["...", "..."],
        "automation_opportunities": ["...", "..."],
        "copilot_ai_assist": "...",
        "kpis": ["...", "..."],
        "compliance_requirements": ["...", "..."]
      }},
      {{
        "process": "Procure-to-Pay (P2P)",
        "description": "End-to-end procurement and vendor payment cycle",
        "steps": ["1. ...", "2. ...", "3. ..."],
        "d365_modules_involved": ["...", "..."],
        "automation_opportunities": ["...", "..."],
        "copilot_ai_assist": "...",
        "kpis": ["...", "..."],
        "compliance_requirements": ["...", "..."]
      }},
      {{
        "process": "Order-to-Cash (O2C)",
        "description": "End-to-end sales order and customer receipt cycle",
        "steps": ["1. ...", "2. ...", "3. ..."],
        "d365_modules_involved": ["...", "..."],
        "automation_opportunities": ["...", "..."],
        "copilot_ai_assist": "...",
        "kpis": ["...", "..."],
        "compliance_requirements": ["...", "..."]
      }},
      {{
        "process": "Subscription Billing Cycle",
        "description": "Recurring billing and revenue recognition for subscriptions",
        "steps": ["1. ...", "2. ...", "3. ..."],
        "d365_modules_involved": ["...", "..."],
        "automation_opportunities": ["...", "..."],
        "kpis": ["...", "..."]
      }},
      {{
        "process": "Direct Debit Management",
        "description": "BACS / SEPA direct debit collection from customers",
        "steps": ["1. ...", "2. ...", "3. ..."],
        "d365_modules_involved": ["...", "..."],
        "banking_integration": "...",
        "compliance_requirements": ["...", "..."]
      }},
      {{
        "process": "Financial Reconciliation",
        "description": "Bank, intercompany, subledger and period-end reconciliation",
        "steps": ["1. ...", "2. ...", "3. ..."],
        "d365_modules_involved": ["...", "..."],
        "automation_opportunities": ["...", "..."],
        "copilot_ai_assist": "..."
      }}
    ],
    "integration_architecture": [
      {{
        "integration_name": "D365 F&O — CRM (Dynamics 365 Sales)",
        "direction": "Bi-directional",
        "data_objects": ["Customer records", "Sales orders", "Invoices", "Payments"],
        "technology": "Dual-write (real-time) + Virtual Tables",
        "configuration_steps": ["...", "..."],
        "data_flow": "...",
        "error_handling": "..."
      }},
      {{
        "integration_name": "D365 F&O — Payment Gateway (e.g. Worldpay)",
        "direction": "Outbound (payment initiation) + Inbound (settlement confirmation)",
        "data_objects": ["Payment files", "Settlement notifications", "Refunds"],
        "technology": "Electronic Payment Format (BACS / SEPA / ISO 20022)",
        "configuration_steps": ["...", "..."],
        "data_flow": "...",
        "error_handling": "..."
      }},
      {{
        "integration_name": "D365 F&O — Banking System",
        "direction": "Bi-directional",
        "data_objects": ["Bank statements (MT940/CAMT.053)", "Payment orders", "Direct debit mandates"],
        "technology": "Electronic Bank Statement Import + SWIFT / Open Banking API",
        "configuration_steps": ["...", "..."],
        "data_flow": "...",
        "error_handling": "..."
      }},
      {{
        "integration_name": "D365 F&O — Data Warehouse",
        "direction": "Outbound (nightly/real-time export)",
        "data_objects": ["GL transactions", "Subledger postings", "Budget actuals", "Dimension combinations"],
        "technology": "Azure Data Factory + Microsoft Fabric / Synapse Analytics",
        "configuration_steps": ["...", "..."],
        "data_flow": "...",
        "error_handling": "..."
      }},
      {{
        "integration_name": "D365 F&O — Power Platform",
        "direction": "Bi-directional",
        "data_objects": ["Finance transactions", "Approvals", "Workflow actions"],
        "technology": "Dataverse Virtual Tables + Power Automate + Finance & Operations connector",
        "configuration_steps": ["...", "..."],
        "data_flow": "...",
        "error_handling": "..."
      }},
      {{
        "integration_name": "D365 F&O — Third-Party Finance Applications",
        "direction": "Bi-directional",
        "data_objects": ["Expense reports", "Payroll journals", "Fixed asset imports", "Tax filings"],
        "technology": "ODATA API + Data Management Framework (DMF) + Custom connectors",
        "configuration_steps": ["...", "..."],
        "data_flow": "...",
        "error_handling": "..."
      }}
    ],
    "governance_quality_assurance": {{
      "design_authority": {{
        "purpose": "Approve solution designs and technical specifications for D365 F&O Finance",
        "members": [
          {{"role": "...", "responsibility": "..."}}
        ],
        "meeting_cadence": "...",
        "decision_authority_matrix": [
          {{"decision_type": "...", "authority": "...", "escalation": "..."}}
        ],
        "design_review_process": ["...", "..."],
        "change_control_process": "..."
      }},
      "solution_standards": {{
        "security_requirements": ["...", "..."],
        "audit_requirements": ["...", "..."],
        "performance_standards": {{
          "page_load_time_seconds": 0,
          "report_generation_seconds": 0,
          "batch_job_sla": "...",
          "concurrent_users": 0
        }},
        "scalability_requirements": ["...", "..."],
        "data_retention_policy": "..."
      }},
      "testing_strategy": {{
        "sit_system_integration_testing": {{
          "scope": "...",
          "approach": "...",
          "entry_criteria": ["...", "..."],
          "exit_criteria": ["...", "..."],
          "scenarios": [
            {{"scenario": "...", "modules": ["...", "..."], "expected_outcome": "..."}}
          ],
          "tools": "...",
          "duration_weeks": 0
        }},
        "uat_user_acceptance_testing": {{
          "scope": "...",
          "approach": "...",
          "business_owners_involved": ["...", "..."],
          "test_data_strategy": "...",
          "sign_off_criteria": ["...", "..."],
          "duration_weeks": 0
        }},
        "end_to_end_testing": {{
          "scope": "...",
          "scenarios": [
            {{
              "scenario_name": "...",
              "process_covered": "R2R | P2P | O2C | Subscription Billing",
              "systems_involved": ["...", "..."],
              "steps": ["...", "..."],
              "pass_criteria": "..."
            }}
          ],
          "performance_testing": "...",
          "duration_weeks": 0
        }},
        "defect_management": {{
          "tool": "...",
          "severity_classification": ["P1 — Critical", "P2 — High", "P3 — Medium", "P4 — Low"],
          "resolution_slas": ["...", "..."],
          "go_live_defect_threshold": "..."
        }}
      }}
    }},
    "financial_controls_compliance": {{
      "sox_controls": ["...", "..."],
      "audit_trail_configuration": "...",
      "segregation_of_duties_matrix": [
        {{"role": "...", "can_do": ["...", "..."], "cannot_do": ["...", "..."]}}
      ],
      "period_end_close_controls": ["...", "..."],
      "automated_reconciliation_controls": ["...", "..."]
    }},
    "delivery_timeline": [
      {{"phase": "...", "duration_weeks": 0, "key_deliverables": ["...", "..."], "milestone": "..."}}
    ]
  }}
}}

Include all 7 Finance module designs, all 6 business process designs, all 6 integration patterns, and a full testing strategy. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8000
    ))


# ─── Microsoft Dynamics 365 CRM / CCaaS / Copilot Generators ─────────────────


def generate_d365_crm_guide(business_process: str, erp_system: str, modules: list,
                             company_name: str, company_size: str, industry: str) -> dict:
    """Generate a D365 CRM (Customer Engagement) Implementation Blueprint."""

    prompt = f"""Generate a comprehensive Microsoft Dynamics 365 CRM Implementation Blueprint for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
D365 SOLUTION: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

This document covers the full D365 CRM/Customer Engagement implementation: Sales, Customer Service,
Customer Insights, Field Service, and embedded Microsoft Copilot across all modules.

Return as structured JSON:
{{
  "document_title": "Microsoft Dynamics 365 CRM Implementation Blueprint",
  "erp_system": "{erp_system}",
  "sections": {{
    "executive_summary": "...",
    "solution_overview": {{
      "platform": "Microsoft Dynamics 365 Customer Engagement",
      "deployment_model": "Cloud SaaS (Microsoft Azure)",
      "key_capabilities": ["...", "..."],
      "ai_copilot_features": ["...", "..."],
      "integration_ecosystem": ["...", "..."],
      "licensing_model": "..."
    }},
    "module_configuration": [
      {{
        "module": "Dynamics 365 Sales",
        "business_process": "...",
        "oob_features": ["...", "..."],
        "copilot_features": ["...", "..."],
        "configuration_steps": ["...", "..."],
        "custom_entities_required": ["...", "..."],
        "integrations": ["...", "..."]
      }},
      {{
        "module": "Dynamics 365 Customer Service",
        "business_process": "...",
        "oob_features": ["...", "..."],
        "copilot_features": ["...", "..."],
        "configuration_steps": ["...", "..."],
        "custom_entities_required": ["...", "..."],
        "integrations": ["...", "..."]
      }},
      {{
        "module": "Dynamics 365 Customer Insights (CDP)",
        "business_process": "...",
        "oob_features": ["...", "..."],
        "copilot_features": ["...", "..."],
        "configuration_steps": ["...", "..."],
        "data_sources": ["...", "..."],
        "unified_profiles": "..."
      }}
    ],
    "copilot_configuration": {{
      "enabled_copilot_features": [
        {{
          "module": "...",
          "feature": "...",
          "activation_path": "...",
          "licensing_required": "...",
          "business_value": "..."
        }}
      ],
      "copilot_studio_agents": [
        {{
          "agent_name": "...",
          "purpose": "...",
          "channels": ["...", "..."],
          "topics": ["...", "..."],
          "escalation_to_human": "...",
          "estimated_deflection_rate": "..."
        }}
      ],
      "governance_settings": {{
        "data_residency": "...",
        "content_filters": "...",
        "audit_logging": "...",
        "acceptable_use_policy": "..."
      }}
    }},
    "dataverse_design": {{
      "standard_tables_used": ["...", "..."],
      "custom_tables_required": [
        {{"table_name": "...", "purpose": "...", "relationships": ["...", "..."]}}
      ],
      "security_roles": [
        {{"role": "...", "tables": ["...", "..."], "privileges": "..."}}
      ],
      "business_rules": ["...", "..."]
    }},
    "power_platform_components": [
      {{
        "component_type": "Power Automate Flow | Power App | Power BI Report",
        "name": "...",
        "purpose": "...",
        "trigger": "...",
        "actions": ["...", "..."],
        "complexity": "Low|Medium|High"
      }}
    ],
    "integration_design": [
      {{
        "source_system": "...",
        "target_system": "Dynamics 365",
        "data_objects": ["...", "..."],
        "integration_method": "...",
        "frequency": "...",
        "technology": "Azure Integration Services | Dataverse API | Power Automate"
      }}
    ],
    "data_migration": [
      {{
        "object": "...",
        "source": "...",
        "volume": "...",
        "method": "...",
        "cleansing_required": true,
        "owner": "..."
      }}
    ],
    "go_live_readiness": {{
      "pre_go_live_tasks": ["...", "..."],
      "user_acceptance_criteria": ["...", "..."],
      "performance_benchmarks": ["...", "..."],
      "rollback_triggers": ["...", "..."]
    }},
    "roi_summary": {{
      "sales_productivity_gain_pct": 0,
      "service_resolution_improvement_pct": 0,
      "customer_satisfaction_improvement": "...",
      "ai_time_savings_hours_per_week": 0,
      "estimated_annual_value": "...",
      "payback_period_months": 0
    }}
  }}
}}

Include at least 3 D365 module configs and 5 Copilot Studio agent designs. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8000
    ))


def generate_d365_ccaas_guide(business_process: str, erp_system: str, modules: list,
                               company_name: str, company_size: str, industry: str) -> dict:
    """Generate a D365 Contact Centre (CCaaS) Solution Guide."""

    prompt = f"""Generate a comprehensive Microsoft Dynamics 365 Contact Centre (CCaaS) Solution Guide for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
SOLUTION: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

This document covers the full D365 Contact Center implementation: Omnichannel routing,
AI Copilot Agent Assist, autonomous agents, IVR, quality management, and supervisor analytics.

Return as structured JSON:
{{
  "document_title": "Microsoft Dynamics 365 Contact Centre (CCaaS) Solution Guide",
  "erp_system": "{erp_system}",
  "sections": {{
    "executive_summary": "...",
    "solution_architecture": {{
      "platform": "Microsoft Dynamics 365 Contact Center",
      "deployment_model": "Cloud-Native CCaaS on Azure",
      "channel_coverage": ["Voice", "Chat", "Email", "Social", "WhatsApp", "SMS"],
      "ai_components": ["...", "..."],
      "integration_points": ["...", "..."],
      "security_certifications": ["...", "..."]
    }},
    "channel_configuration": [
      {{
        "channel": "Voice",
        "technology": "Azure Communication Services",
        "routing_method": "Skills-Based + AI-Powered",
        "copilot_assist": "Real-time transcription, suggested replies, case summary",
        "ivr_design": {{
          "tree_depth": 0,
          "self_service_options": ["...", "..."],
          "autonomous_agent_handoff": "...",
          "escalation_to_human": "..."
        }},
        "configuration_steps": ["...", "..."]
      }},
      {{
        "channel": "Chat / Messaging",
        "technology": "Power Virtual Agents + Copilot Studio",
        "bot_name": "...",
        "bot_topics": ["...", "..."],
        "human_escalation_triggers": ["...", "..."],
        "copilot_assist": "...",
        "configuration_steps": ["...", "..."]
      }}
    ],
    "ai_agent_assist": {{
      "features": [
        {{"feature": "Real-Time Transcription", "activation": "...", "business_value": "..."}},
        {{"feature": "Suggested Replies", "activation": "...", "business_value": "..."}},
        {{"feature": "Case Summarisation", "activation": "...", "business_value": "..."}},
        {{"feature": "Sentiment Analysis", "activation": "...", "business_value": "..."}},
        {{"feature": "Knowledge Article Suggestions", "activation": "...", "business_value": "..."}}
      ],
      "estimated_handle_time_reduction_pct": 0,
      "estimated_fcr_improvement_pct": 0
    }},
    "autonomous_agents": [
      {{
        "agent_name": "...",
        "channel": "...",
        "purpose": "...",
        "scope": ["...", "..."],
        "escalation_logic": "...",
        "estimated_containment_rate_pct": 0,
        "copilot_studio_topics": ["...", "..."],
        "kb_sources": ["...", "..."]
      }}
    ],
    "routing_configuration": {{
      "routing_strategy": "Unified Routing (Skills-Based + AI)",
      "queues": [
        {{"queue_name": "...", "skills": ["...", "..."], "priority": "...", "overflow": "..."}}
      ],
      "routing_rules": ["...", "..."],
      "ai_routing_features": ["...", "..."]
    }},
    "quality_management": {{
      "recording_policy": "...",
      "qa_scorecard_criteria": ["...", "..."],
      "ai_quality_scoring": "...",
      "supervisor_dashboards": ["...", "..."]
    }},
    "analytics_reporting": [
      {{
        "report_name": "...",
        "kpis": ["...", "..."],
        "audience": "...",
        "refresh_frequency": "...",
        "tool": "Power BI Embedded | D365 Analytics"
      }}
    ],
    "implementation_timeline": [
      {{"week": "Week 1-2", "activities": ["...", "..."], "milestone": "..."}}
    ],
    "roi_summary": {{
      "agent_productivity_gain_pct": 0,
      "containment_rate_target_pct": 0,
      "cost_per_contact_reduction_pct": 0,
      "csat_improvement_target": "...",
      "estimated_annual_savings": "...",
      "payback_period_months": 0
    }}
  }}
}}

Include at least 4 autonomous agent designs. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8000
    ))


def generate_copilot_agents_playbook(business_process: str, erp_system: str, modules: list,
                                      company_name: str, company_size: str, industry: str) -> dict:
    """Generate a Microsoft Copilot & AI Agents Delivery Playbook (6-phase framework)."""

    prompt = f"""Generate a comprehensive Microsoft Copilot & AI Agents Delivery Playbook for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
PLATFORM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

This playbook follows the 6-phase Copilot Services delivery framework:
Phase 1: Strategy & Readiness — business case, use-case prioritisation, AI readiness, governance policy
Phase 2: Design & Solution Architecture — Copilot activation plan, Dataverse review, agent architecture
Phase 3: Implementation & Configuration — feature enablement, Copilot Studio, testing
Phase 4: Custom Copilot Development — custom agents, Power Automate flows, plugins
Phase 5: Adoption & Change Enablement — training, prompt library, super-user programme
Phase 6: Optimisation & Ongoing Support — usage analytics, tuning, wave release planning

Return as structured JSON:
{{
  "document_title": "Microsoft Copilot & AI Agents Delivery Playbook",
  "platform": "Microsoft Dynamics 365 + Microsoft 365 Copilot",
  "company": "{company_name}",
  "sections": {{
    "executive_summary": "...",
    "phase_1_strategy_readiness": {{
      "business_case": {{
        "problem_statement": "...",
        "value_drivers": ["...", "..."],
        "success_metrics": ["...", "..."],
        "estimated_roi": "..."
      }},
      "use_case_prioritisation": [
        {{
          "use_case": "...",
          "module": "...",
          "business_value": "High|Medium|Low",
          "implementation_effort": "High|Medium|Low",
          "priority_score": 0,
          "recommended_phase": "Phase 1 Quick Win | Phase 2 | Phase 3"
        }}
      ],
      "ai_readiness_assessment": {{
        "data_quality_score": "...",
        "infrastructure_readiness": "...",
        "skills_gaps": ["...", "..."],
        "change_readiness": "...",
        "licensing_status": "..."
      }},
      "governance_framework": {{
        "ai_policy_requirements": ["...", "..."],
        "acceptable_use_policy": "...",
        "content_safety_settings": "...",
        "audit_logging": "...",
        "responsible_ai_principles": ["...", "..."]
      }}
    }},
    "phase_2_design_architecture": {{
      "copilot_activation_plan": [
        {{
          "module": "...",
          "features_to_enable": ["...", "..."],
          "licensing_required": "...",
          "dependencies": ["...", "..."],
          "activation_sequence": 0
        }}
      ],
      "agent_architecture": [
        {{
          "agent_name": "...",
          "type": "Retrieval | Action | Orchestrator",
          "purpose": "...",
          "knowledge_sources": ["...", "..."],
          "tools_plugins": ["...", "..."],
          "channels": ["...", "..."],
          "human_handoff_conditions": ["...", "..."]
        }}
      ]
    }},
    "phase_3_implementation": {{
      "copilot_feature_enablement": [
        {{"feature": "...", "module": "...", "admin_steps": ["...", "..."], "test_criteria": "..."}}
      ],
      "copilot_studio_configuration": {{
        "environment_setup": ["...", "..."],
        "agent_build_steps": ["...", "..."],
        "security_configuration": ["...", "..."],
        "publish_checklist": ["...", "..."]
      }}
    }},
    "phase_4_custom_development": {{
      "custom_agents": [
        {{
          "agent_name": "...",
          "business_process": "...",
          "build_approach": "Copilot Studio | Azure AI Foundry",
          "topics_designed": ["...", "..."],
          "plugins_required": ["...", "..."],
          "estimated_build_days": 0
        }}
      ],
      "power_automate_flows": [
        {{
          "flow_name": "...",
          "trigger": "...",
          "actions": ["...", "..."],
          "copilot_integration": "..."
        }}
      ]
    }},
    "phase_5_adoption_change": {{
      "training_programme": [
        {{
          "role": "...",
          "modules": ["...", "..."],
          "delivery_method": "...",
          "duration_hours": 0
        }}
      ],
      "prompt_library": [
        {{
          "category": "...",
          "use_case": "...",
          "example_prompt": "...",
          "expected_output": "..."
        }}
      ],
      "adoption_milestones": [
        {{"milestone": "...", "week": 0, "kpi": "..."}}
      ]
    }},
    "phase_6_optimisation": {{
      "usage_analytics_framework": {{
        "dashboards": ["...", "..."],
        "kpis_to_track": ["...", "..."],
        "review_cadence": "..."
      }},
      "continuous_improvement": {{
        "agent_performance_tuning": ["...", "..."],
        "wave_release_planning": "...",
        "feedback_loop": "..."
      }}
    }},
    "delivery_timeline": [
      {{"phase": "...", "duration_weeks": 0, "key_deliverables": ["...", "..."], "milestone": "..."}}
    ],
    "investment_roi_summary": {{
      "use_cases_automated": 0,
      "estimated_weekly_hours_saved": 0,
      "estimated_annual_fte_savings": 0,
      "projected_roi_year_1": "...",
      "projected_roi_year_3": "...",
      "payback_period_months": 0
    }}
  }}
}}

Include at least 8 prioritised use cases and a prompt library with 10+ examples. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8000
    ))


def generate_d365_ai_adoption(business_process: str, erp_system: str, modules: list,
                               company_name: str, company_size: str, industry: str) -> dict:
    """Generate a D365 Agentic AI Adoption & Transformation Plan."""

    prompt = f"""Generate a comprehensive D365 Agentic AI Adoption & Transformation Plan for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
PLATFORM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

This plan covers the organisation's journey from AI-aware to AI-first using Microsoft Dynamics 365
autonomous agents, Copilot Studio, and the full Microsoft Copilot ecosystem. It addresses
agent-driven workflows, autonomous execution, governance, and the cultural transformation required.

Return as structured JSON:
{{
  "document_title": "D365 Agentic AI Adoption & Transformation Plan",
  "platform": "Microsoft Dynamics 365 + Copilot Studio",
  "company": "{company_name}",
  "sections": {{
    "executive_summary": "...",
    "ai_transformation_vision": {{
      "ai_maturity_current": "...",
      "ai_maturity_target": "AI-First Organisation",
      "transformation_themes": ["...", "..."],
      "strategic_objectives": ["...", "..."],
      "3_year_roadmap_summary": "..."
    }},
    "autonomous_agent_catalogue": [
      {{
        "agent_name": "...",
        "agent_type": "Sales Agent | Service Agent | Finance Agent | Operations Agent | Custom",
        "business_process_automated": "...",
        "trigger": "...",
        "autonomous_actions": ["...", "..."],
        "human_oversight_points": ["...", "..."],
        "modules_touched": ["...", "..."],
        "estimated_automation_rate_pct": 0,
        "deployment_phase": "Phase 1 | Phase 2 | Phase 3",
        "copilot_studio_build": true,
        "governance_controls": ["...", "..."]
      }}
    ],
    "copilot_studio_deployment_plan": {{
      "environments": [
        {{"environment": "Development", "purpose": "...", "setup_steps": ["...", "..."]}},
        {{"environment": "Test/UAT", "purpose": "...", "setup_steps": ["...", "..."]}},
        {{"environment": "Production", "purpose": "...", "setup_steps": ["...", "..."]}}
      ],
      "security_model": {{
        "authentication": "...",
        "data_loss_prevention_policies": ["...", "..."],
        "content_safety": "...",
        "audit_logging": "..."
      }}
    }},
    "agent_driven_workflows": [
      {{
        "workflow_name": "...",
        "current_process": "...",
        "ai_reimagined_process": "...",
        "agents_involved": ["...", "..."],
        "estimated_cycle_time_reduction_pct": 0,
        "estimated_error_reduction_pct": 0,
        "human_roles_changed": ["...", "..."]
      }}
    ],
    "governance_ethics": {{
      "responsible_ai_framework": {{
        "fairness_measures": "...",
        "reliability_testing": "...",
        "privacy_controls": "...",
        "transparency_requirements": "...",
        "accountability_model": "..."
      }},
      "human_in_the_loop_controls": [
        {{"scenario": "...", "approval_required": true, "approver_role": "..."}}
      ]
    }},
    "phased_roadmap": [
      {{
        "phase": 1,
        "name": "Foundation & Quick Wins",
        "duration": "Months 1-3",
        "objectives": ["...", "..."],
        "agents_deployed": ["...", "..."],
        "success_metrics": ["...", "..."],
        "investment": "..."
      }},
      {{
        "phase": 2,
        "name": "Scale & Automate",
        "duration": "Months 4-9",
        "objectives": ["...", "..."],
        "agents_deployed": ["...", "..."],
        "success_metrics": ["...", "..."],
        "investment": "..."
      }},
      {{
        "phase": 3,
        "name": "AI-First Transformation",
        "duration": "Months 10-18",
        "objectives": ["...", "..."],
        "agents_deployed": ["...", "..."],
        "success_metrics": ["...", "..."],
        "investment": "..."
      }}
    ],
    "kpis_and_value": {{
      "operational_kpis": [
        {{"kpi": "...", "baseline": "...", "target": "...", "measurement": "..."}}
      ],
      "financial_value": {{
        "cost_savings_year_1": "...",
        "revenue_impact_year_1": "...",
        "roi_year_1": "...",
        "roi_year_3": "...",
        "payback_period_months": 0
      }}
    }}
  }}
}}

Include at least 8 autonomous agent designs and a 3-phase roadmap. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=8000
    ))


# ─── Module Setup & Configuration Guide (ERP Data Caucus v4 enriched) ────────


def generate_module_setup_config(business_process: str, erp_system: str, modules: list,
                                  company_name: str, company_size: str, industry: str) -> dict:
    """Generate a comprehensive per-module Setup & Configuration document enriched with live OOB knowledge."""

    oob_context = _get_oob_context(erp_system, modules, industry)
    case_studies_text = _get_case_studies_text(erp_system, industry)

    oob_section = f"\nSTRUCTURED OOB KNOWLEDGE:\n{oob_context}\n" if oob_context else ""
    cs_section  = f"\nCASE STUDY EVIDENCE:\n{case_studies_text}\n" if case_studies_text else ""

    prompt = f"""Generate a comprehensive Module Setup & Configuration Guide for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}
{oob_section}
{cs_section}

This document covers every step required to set up and configure each in-scope module from scratch,
using the vendor's standard out-of-box (OOB) implementation methodology. Reference exact menu paths,
transaction codes, screen names, field values, and number ranges specific to {erp_system}.

Return as structured JSON:
{{
  "document_title": "Module Setup & Configuration Guide",
  "erp_system": "{erp_system}",
  "version": "1.0",
  "oob_methodology": "...",
  "modules": [
    {{
      "module_name": "...",
      "module_code": "...",
      "setup_prerequisites": ["...", "..."],
      "activation_steps": [
        {{
          "step": 1,
          "menu_path": "...",
          "screen_name": "...",
          "action": "...",
          "field_values": [
            {{"field": "...", "value": "...", "notes": "..."}}
          ]
        }}
      ],
      "organisation_structure_config": [
        {{"element": "...", "value": "...", "menu_path": "..."}}
      ],
      "master_data_config": [
        {{
          "object": "...",
          "setup_path": "...",
          "required_fields": ["...", "..."],
          "naming_convention": "...",
          "sample_values": ["...", "..."]
        }}
      ],
      "number_series": [
        {{"document_type": "...", "prefix": "...", "start_number": "...", "menu_path": "..."}}
      ],
      "posting_groups": [
        {{"group_type": "...", "code": "...", "gl_account": "...", "description": "..."}}
      ],
      "workflow_setup": [
        {{
          "workflow_name": "...",
          "trigger": "...",
          "approval_steps": ["...", "..."],
          "menu_path": "...",
          "configuration_steps": ["...", "..."]
        }}
      ],
      "integration_config": [
        {{
          "integration": "...",
          "direction": "Inbound | Outbound | Bidirectional",
          "setup_steps": ["...", "..."],
          "api_or_service_name": "..."
        }}
      ],
      "security_roles": [
        {{"role_name": "...", "oob_role_code": "...", "permissions": ["...", "..."]}}
      ],
      "golive_config_checklist": [
        {{"item": "...", "menu_path": "...", "responsible": "...", "done": false}}
      ],
      "oob_coverage_summary": {{
        "standard_config_pct": 0,
        "extension_required_pct": 0,
        "gap_pct": 0,
        "notes": "..."
      }},
      "case_study_reference": "..."
    }}
  ],
  "cross_module_dependencies": [
    {{"from_module": "...", "to_module": "...", "dependency": "...", "sequence": 0}}
  ],
  "recommended_setup_sequence": ["1. ...", "2. ...", "3. ..."],
  "post_setup_validation": [
    {{"test": "...", "menu_path": "...", "expected_result": "...", "module": "..."}}
  ]
}}

Generate a complete module entry for EVERY module listed in MODULES IN SCOPE. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt,
        max_tokens=8192,
    ))


# ─── Monetisation Playbook ────────────────────────────────────────────────────


def generate_monetisation_playbook(business_process: str, erp_system: str, modules: list,
                                    company_name: str, company_size: str, industry: str) -> dict:
    """Generate a Monetisation Playbook for ERP implementation consultancies and ISV partners."""

    prompt = f"""Generate a comprehensive Monetisation Playbook for an ERP implementation consultancy / partner delivering {erp_system}:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

The playbook covers how to price, package, upsell, and maximise revenue from ERP implementation engagements —
aligned to {erp_system}'s partner/reseller ecosystem, ISV add-ons, and managed services.

Return as structured JSON:
{{
  "document_title": "ERP Monetisation Playbook",
  "erp_system": "{erp_system}",
  "partner_tier": "Gold | Silver | Authorised",
  "sections": {{
    "executive_summary": "...",
    "revenue_streams": [
      {{
        "stream_name": "...",
        "description": "...",
        "pricing_model": "Fixed Price | T&M | Subscription | Licence Resale | Managed Service",
        "indicative_value_range": "...",
        "margin_range_pct": 0,
        "sales_cycle_weeks": 0,
        "target_client_profile": "..."
      }}
    ],
    "implementation_packaging": [
      {{
        "package_name": "...",
        "tier": "Starter | Professional | Enterprise",
        "modules_included": ["...", "..."],
        "duration_weeks": 0,
        "headcount": 0,
        "deliverables": ["...", "..."],
        "indicative_price": "...",
        "margin_pct": 0,
        "ideal_client": "..."
      }}
    ],
    "isv_addon_revenue": [
      {{
        "addon_name": "...",
        "vendor": "...",
        "category": "...",
        "licence_model": "...",
        "partner_margin_pct": 0,
        "implementation_uplift": "...",
        "upsell_trigger": "..."
      }}
    ],
    "managed_services_model": {{
      "description": "...",
      "service_tiers": [
        {{
          "tier": "...",
          "monthly_fee_range": "...",
          "included_hours": 0,
          "sla_response_hours": 0,
          "scope": ["...", "..."]
        }}
      ],
      "upsell_triggers": ["...", "..."],
      "retention_strategy": "..."
    }},
    "partner_programme_benefits": {{
      "erp_vendor": "{erp_system}",
      "partner_tier": "...",
      "benefits": ["...", "..."],
      "incentive_programmes": ["...", "..."],
      "co_sell_opportunities": "...",
      "marketing_development_funds": "..."
    }},
    "pricing_strategy": {{
      "rate_card": [
        {{"role": "...", "day_rate_gbp": 0, "day_rate_usd": 0, "notes": "..."}}
      ],
      "value_based_pricing_approach": "...",
      "competitive_positioning": "...",
      "discount_policy": "..."
    }},
    "upsell_cross_sell_playbook": [
      {{
        "trigger": "...",
        "opportunity": "...",
        "recommended_offering": "...",
        "estimated_value": "...",
        "timing": "...",
        "talk_track": "..."
      }}
    ],
    "roi_calculator_inputs": {{
      "typical_implementation_cost": "...",
      "typical_annual_licence": "...",
      "typical_client_roi_year_1": "...",
      "typical_client_roi_year_3": "...",
      "partner_revenue_year_1_estimate": "...",
      "partner_revenue_year_3_estimate": "..."
    }},
    "go_to_market_strategy": {{
      "target_industries": ["...", "..."],
      "target_company_sizes": ["...", "..."],
      "lead_generation_channels": ["...", "..."],
      "alliance_partnerships": ["...", "..."],
      "content_marketing_themes": ["...", "..."]
    }}
  }}
}}

Include at least 5 revenue streams, 3 packaging tiers, and 10 ISV add-ons. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt,
        max_tokens=8192,
    ))


# ─── Written Information Security Policy ─────────────────────────────────────


def generate_information_security_policy(business_process: str, erp_system: str, modules: list,
                                          company_name: str, company_size: str, industry: str) -> dict:
    """Generate a Written Information Security Policy (WISP) for ERP Specialist — Version 1.0."""

    prompt = f"""Generate a comprehensive Written Information Security Policy (WISP) Version 1.0 for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
WEBSITE: https://erp-specialist.mangosand-530f04fe.uksouth.azurecontainerapps.io/app
CONTEXT: {business_process}

This is a formal Information Security Policy for an ERP implementation consultancy / platform. It must comply
with ISO 27001:2022, GDPR, UK NCSC Cyber Essentials, and SOC 2 Type II. It governs the ERP Specialist platform,
its cloud infrastructure (Azure Container Apps), all data processed for clients, API key management, and
consultant access controls.

Return as structured JSON:
{{
  "document_title": "Written Information Security Policy (WISP)",
  "document_reference": "ERP-SPEC-WISP-001",
  "version": "1.0",
  "classification": "Internal — Confidential",
  "review_cycle": "Annual",
  "owner": "Chief Information Security Officer",
  "platform_url": "https://erp-specialist.mangosand-530f04fe.uksouth.azurecontainerapps.io/app",
  "erp_system_in_scope": "{erp_system}",
  "sections": {{
    "purpose_and_scope": {{
      "purpose": "...",
      "scope": "...",
      "systems_in_scope": [
        "ERP Specialist Platform — https://erp-specialist.mangosand-530f04fe.uksouth.azurecontainerapps.io/app",
        "Azure Container Apps infrastructure",
        "Client ERP data processed during engagements",
        "API key vault and AI provider credentials",
        "Consultant laptops and access endpoints"
      ],
      "exclusions": ["...", "..."]
    }},
    "information_security_objectives": ["...", "..."],
    "roles_and_responsibilities": [
      {{
        "role": "...",
        "responsibilities": ["...", "..."],
        "accountability": "..."
      }}
    ],
    "asset_classification": {{
      "classification_levels": [
        {{"level": "Public", "description": "...", "examples": ["...", "..."], "handling_rules": "..."}},
        {{"level": "Internal", "description": "...", "examples": ["...", "..."], "handling_rules": "..."}},
        {{"level": "Confidential", "description": "...", "examples": ["...", "..."], "handling_rules": "..."}},
        {{"level": "Restricted", "description": "...", "examples": ["...", "..."], "handling_rules": "..."}}
      ]
    }},
    "access_control_policy": {{
      "principles": ["Least Privilege", "Need-to-Know", "Separation of Duties", "Zero Trust"],
      "authentication_requirements": {{
        "mfa_required": true,
        "password_policy": "...",
        "session_timeout_minutes": 0,
        "api_key_rotation_days": 0
      }},
      "access_review_frequency": "...",
      "privileged_access_management": "...",
      "remote_access_policy": "..."
    }},
    "data_protection_policy": {{
      "gdpr_compliance": {{
        "lawful_basis": "...",
        "data_subject_rights": ["...", "..."],
        "retention_schedule": [
          {{"data_type": "...", "retention_period": "...", "disposal_method": "..."}}
        ],
        "data_transfers": "...",
        "dpa_contacts": "..."
      }},
      "encryption_standards": {{
        "data_at_rest": "AES-256",
        "data_in_transit": "TLS 1.3",
        "key_management": "...",
        "api_key_storage": "Environment variables only — never in code or logs"
      }},
      "client_data_handling": "..."
    }},
    "network_security_policy": {{
      "perimeter_controls": ["...", "..."],
      "azure_container_apps_security": {{
        "ingress_policy": "...",
        "egress_policy": "...",
        "vnet_integration": "...",
        "ddos_protection": "...",
        "waf_policy": "..."
      }},
      "api_security": {{
        "authentication_method": "...",
        "rate_limiting": "...",
        "input_validation": "...",
        "owasp_top10_controls": ["...", "..."]
      }}
    }},
    "incident_response_policy": {{
      "incident_classification": [
        {{"severity": "P1 — Critical", "definition": "...", "examples": ["...", "..."], "response_time_minutes": 0, "escalation": "..."}},
        {{"severity": "P2 — High", "definition": "...", "examples": ["...", "..."], "response_time_hours": 0, "escalation": "..."}},
        {{"severity": "P3 — Medium", "definition": "...", "examples": ["...", "..."], "response_time_hours": 0, "escalation": "..."}},
        {{"severity": "P4 — Low", "definition": "...", "examples": ["...", "..."], "response_time_days": 0, "escalation": "..."}}
      ],
      "incident_response_process": ["1. Detect & Report", "2. Contain", "3. Eradicate", "4. Recover", "5. Post-Incident Review"],
      "breach_notification": {{
        "ico_notification_hours": 72,
        "client_notification_hours": 0,
        "notification_template": "..."
      }},
      "incident_contacts": [
        {{"role": "...", "contact": "...", "availability": "..."}}
      ]
    }},
    "vulnerability_management": {{
      "scanning_frequency": "...",
      "patch_policy": {{
        "critical_patch_sla_hours": 0,
        "high_patch_sla_days": 0,
        "standard_patch_sla_days": 0
      }},
      "penetration_testing": {{
        "frequency": "Annual",
        "scope": "...",
        "provider": "..."
      }},
      "dependency_scanning": "...",
      "container_image_scanning": "..."
    }},
    "supplier_and_third_party_security": {{
      "ai_providers_in_scope": [
        "Anthropic Claude", "Perplexity AI", "Mistral AI", "Google Gemini",
        "Groq", "Cohere", "Azure OpenAI", "xAI Grok", "Together AI", "SambaNova"
      ],
      "supplier_assessment_process": "...",
      "data_processing_agreements": "...",
      "api_key_governance": {{
        "storage": "Azure Key Vault / .env — never in source code",
        "rotation_policy": "...",
        "access_logging": "...",
        "revocation_process": "..."
      }}
    }},
    "business_continuity_and_dr": {{
      "rto_hours": 0,
      "rpo_hours": 0,
      "backup_strategy": "...",
      "azure_region_failover": "...",
      "bcp_test_frequency": "..."
    }},
    "compliance_and_audit": {{
      "frameworks": ["ISO 27001:2022", "GDPR / UK GDPR", "UK NCSC Cyber Essentials", "SOC 2 Type II"],
      "audit_schedule": "...",
      "internal_audit_process": "...",
      "evidence_collection": "...",
      "non_conformity_process": "..."
    }},
    "security_awareness_training": {{
      "mandatory_training_frequency": "Annual",
      "new_starter_training": "...",
      "phishing_simulation": "...",
      "training_topics": ["...", "..."]
    }},
    "policy_exceptions": {{
      "exception_request_process": "...",
      "approval_authority": "...",
      "maximum_exception_duration_months": 0,
      "exception_register": "..."
    }},
    "policy_review_and_maintenance": {{
      "review_trigger": ["Annual scheduled review", "Major security incident", "Regulatory change", "Significant system change"],
      "review_process": "...",
      "version_history": [
        {{"version": "1.0", "date": "2026-12-24", "author": "...", "changes": "Initial policy release"}}
      ]
    }}
  }}
}}

Return only valid JSON. All content must be specific to {company_name} as an ERP implementation consultancy
operating the ERP Specialist platform at https://erp-specialist.mangosand-530f04fe.uksouth.azurecontainerapps.io/app."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt,
        max_tokens=8192,
    ))


# ─── Pillar 18: Compliance & Security ────────────────────────────────────────


def generate_compliance_assessment(business_process: str, erp_system: str, modules: list,
                                    company_name: str, company_size: str, industry: str) -> dict:
    """Multi-framework ERP compliance assessment: SOC 2, ISO 27001, GDPR, PCI-DSS, HIPAA, NIST CSF, Cyber Essentials, FCA."""

    prompt = f"""Generate a comprehensive Multi-Framework ERP Compliance Assessment for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

Assess compliance readiness across all applicable regulatory and security frameworks for this {erp_system} implementation.

Return as structured JSON:
{{
  "document_title": "ERP Compliance Assessment — Multi-Framework",
  "erp_system": "{erp_system}",
  "company_name": "{company_name}",
  "assessment_date": "2026-12-25",
  "overall_compliance_score_pct": 0,
  "executive_summary": "...",
  "scope_and_methodology": {{
    "assessment_scope": "...",
    "frameworks_assessed": ["SOC 2 Type II", "ISO 27001:2022", "UK GDPR / GDPR", "PCI-DSS v4.0", "HIPAA", "NIST CSF 2.0", "UK NCSC Cyber Essentials Plus", "FCA SYSC"],
    "erp_modules_in_scope": ["...", "..."],
    "data_classifications_in_scope": ["...", "..."],
    "assessment_methodology": "..."
  }},
  "framework_assessments": [
    {{
      "framework": "SOC 2 Type II",
      "applicability": "High | Medium | Low | N/A",
      "current_maturity_level": "Initial | Developing | Defined | Managed | Optimising",
      "compliance_score_pct": 0,
      "trust_service_criteria": {{
        "security_cc": {{"status": "Compliant | Partial | Non-Compliant", "gaps": ["...", "..."], "controls_in_place": ["...", "..."]}},
        "availability_a": {{"status": "...", "gaps": ["...", "..."], "controls_in_place": ["...", "..."]}},
        "confidentiality_c": {{"status": "...", "gaps": ["...", "..."], "controls_in_place": ["...", "..."]}},
        "processing_integrity_pi": {{"status": "...", "gaps": ["...", "..."], "controls_in_place": ["...", "..."]}},
        "privacy_p": {{"status": "...", "gaps": ["...", "..."], "controls_in_place": ["...", "..."]}}
      }},
      "key_gaps": ["...", "..."],
      "remediation_actions": ["...", "..."],
      "estimated_remediation_weeks": 0
    }},
    {{
      "framework": "ISO 27001:2022",
      "applicability": "High",
      "current_maturity_level": "...",
      "compliance_score_pct": 0,
      "clause_assessment": [
        {{"clause": "4 — Context", "status": "...", "gaps": ["..."]}},
        {{"clause": "5 — Leadership", "status": "...", "gaps": ["..."]}},
        {{"clause": "6 — Planning", "status": "...", "gaps": ["..."]}},
        {{"clause": "7 — Support", "status": "...", "gaps": ["..."]}},
        {{"clause": "8 — Operation", "status": "...", "gaps": ["..."]}},
        {{"clause": "9 — Performance", "status": "...", "gaps": ["..."]}},
        {{"clause": "10 — Improvement", "status": "...", "gaps": ["..."]}}
      ],
      "annex_a_coverage_pct": 0,
      "key_gaps": ["...", "..."],
      "remediation_actions": ["...", "..."],
      "estimated_remediation_weeks": 0
    }},
    {{
      "framework": "UK GDPR / GDPR",
      "applicability": "High",
      "current_maturity_level": "...",
      "compliance_score_pct": 0,
      "articles_assessed": [
        {{"article": "Art 5 — Principles", "status": "...", "gaps": ["..."]}},
        {{"article": "Art 6 — Lawful Basis", "status": "...", "gaps": ["..."]}},
        {{"article": "Art 13/14 — Transparency", "status": "...", "gaps": ["..."]}},
        {{"article": "Art 17 — Right to Erasure", "status": "...", "gaps": ["..."]}},
        {{"article": "Art 25 — Privacy by Design", "status": "...", "gaps": ["..."]}},
        {{"article": "Art 32 — Security of Processing", "status": "...", "gaps": ["..."]}},
        {{"article": "Art 35 — DPIA", "status": "...", "gaps": ["..."]}},
        {{"article": "Art 44 — International Transfers", "status": "...", "gaps": ["..."]}}
      ],
      "key_gaps": ["...", "..."],
      "remediation_actions": ["...", "..."],
      "estimated_remediation_weeks": 0
    }},
    {{
      "framework": "PCI-DSS v4.0",
      "applicability": "...",
      "current_maturity_level": "...",
      "compliance_score_pct": 0,
      "key_gaps": ["...", "..."],
      "remediation_actions": ["...", "..."],
      "estimated_remediation_weeks": 0
    }},
    {{
      "framework": "NIST CSF 2.0",
      "applicability": "High",
      "current_maturity_level": "...",
      "compliance_score_pct": 0,
      "function_scores": {{
        "govern": 0, "identify": 0, "protect": 0, "detect": 0, "respond": 0, "recover": 0
      }},
      "key_gaps": ["...", "..."],
      "remediation_actions": ["...", "..."],
      "estimated_remediation_weeks": 0
    }},
    {{
      "framework": "UK NCSC Cyber Essentials Plus",
      "applicability": "High",
      "current_maturity_level": "...",
      "compliance_score_pct": 0,
      "control_areas": [
        {{"area": "Firewalls", "status": "...", "gaps": ["..."]}},
        {{"area": "Secure Configuration", "status": "...", "gaps": ["..."]}},
        {{"area": "User Access Control", "status": "...", "gaps": ["..."]}},
        {{"area": "Malware Protection", "status": "...", "gaps": ["..."]}},
        {{"area": "Patch Management", "status": "...", "gaps": ["..."]}}
      ],
      "key_gaps": ["...", "..."],
      "remediation_actions": ["...", "..."],
      "estimated_remediation_weeks": 0
    }}
  ],
  "consolidated_gap_analysis": [
    {{
      "gap_id": "GAP-001",
      "description": "...",
      "frameworks_affected": ["...", "..."],
      "risk_rating": "Critical | High | Medium | Low",
      "current_state": "...",
      "target_state": "...",
      "remediation_action": "...",
      "owner": "...",
      "target_date": "...",
      "estimated_effort_days": 0
    }}
  ],
  "control_matrix": [
    {{
      "control_id": "...",
      "control_name": "...",
      "erp_module": "...",
      "soc2_mapping": "...",
      "iso27001_mapping": "...",
      "gdpr_mapping": "...",
      "nist_mapping": "...",
      "implementation_status": "Implemented | Partial | Not Implemented | N/A",
      "evidence_required": "..."
    }}
  ],
  "risk_register": [
    {{
      "risk_id": "R-001",
      "risk_description": "...",
      "frameworks_affected": ["..."],
      "likelihood": "1-5",
      "impact": "1-5",
      "risk_score": 0,
      "current_controls": "...",
      "residual_risk": "...",
      "treatment": "Accept | Mitigate | Transfer | Avoid"
    }}
  ],
  "compliance_roadmap": [
    {{
      "phase": 1,
      "phase_name": "...",
      "duration_weeks": 0,
      "activities": ["...", "..."],
      "frameworks_addressed": ["...", "..."],
      "deliverables": ["...", "..."],
      "estimated_cost_range": "..."
    }}
  ],
  "recommendations": {{
    "immediate_actions": ["...", "..."],
    "short_term_90_days": ["...", "..."],
    "medium_term_6_months": ["...", "..."],
    "long_term_12_months": ["...", "..."]
  }}
}}

Include at least 6 framework assessments, 10 consolidated gaps, 15 control matrix entries, and a 4-phase roadmap. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt,
        max_tokens=8192,
    ))


def generate_gdpr_dpia(business_process: str, erp_system: str, modules: list,
                        company_name: str, company_size: str, industry: str) -> dict:
    """Full GDPR Data Protection Impact Assessment for ERP deployment."""

    prompt = f"""Generate a full GDPR Data Protection Impact Assessment (DPIA) for an {erp_system} ERP deployment:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

Produce a comprehensive DPIA compliant with UK GDPR Article 35 and ICO guidance.

Return as structured JSON:
{{
  "document_title": "GDPR Data Protection Impact Assessment — {erp_system} ERP Deployment",
  "erp_system": "{erp_system}",
  "company_name": "{company_name}",
  "dpia_reference": "DPIA-ERP-001",
  "assessment_date": "2026-12-25",
  "dpo_consulted": true,
  "dpia_outcome": "Proceed | Proceed with mitigations | Do not proceed",
  "executive_summary": "...",
  "necessity_and_proportionality": {{
    "purpose_of_processing": "...",
    "legal_basis": "...",
    "legitimate_interests_assessment": "...",
    "necessity_justification": "...",
    "proportionality_justification": "...",
    "data_minimisation_measures": ["...", "..."]
  }},
  "data_inventory": [
    {{
      "data_category": "...",
      "data_subjects": "Employees | Customers | Suppliers | Prospects",
      "erp_module": "...",
      "fields_captured": ["...", "..."],
      "volume_estimate": "...",
      "sensitivity": "Special Category | Personal | Business",
      "retention_period": "...",
      "lawful_basis": "Consent | Contract | Legal Obligation | Legitimate Interests | Vital Interests | Public Task",
      "third_party_sharing": ["...", "..."]
    }}
  ],
  "data_flows": [
    {{
      "flow_id": "DF-001",
      "description": "...",
      "data_categories": ["...", "..."],
      "source_system": "...",
      "destination_system": "...",
      "transfer_mechanism": "...",
      "international_transfer": false,
      "transfer_safeguard": "SCCs | Adequacy Decision | BCRs | N/A",
      "encryption_in_transit": true,
      "encryption_at_rest": true
    }}
  ],
  "risk_assessment": [
    {{
      "risk_id": "PR-001",
      "risk_description": "...",
      "data_subjects_affected": "...",
      "likelihood_before_mitigation": "1-5",
      "severity_before_mitigation": "1-5",
      "risk_score_before": 0,
      "current_controls": ["...", "..."],
      "additional_mitigations": ["...", "..."],
      "likelihood_after_mitigation": "1-5",
      "severity_after_mitigation": "1-5",
      "residual_risk_score": 0,
      "residual_risk_level": "High | Medium | Low | Acceptable"
    }}
  ],
  "data_subject_rights": {{
    "rights_mechanism": "...",
    "access_request_process": "...",
    "erasure_process": "...",
    "portability_process": "...",
    "objection_process": "...",
    "erp_technical_capability": "...",
    "response_sla_days": 30
  }},
  "processor_agreements": [
    {{
      "processor_name": "...",
      "service_description": "...",
      "data_processed": ["...", "..."],
      "dpa_in_place": true,
      "sub_processors": ["...", "..."],
      "data_location": "...",
      "security_certifications": ["...", "..."]
    }}
  ],
  "technical_and_organisational_measures": {{
    "encryption": "...",
    "access_controls": "...",
    "audit_logging": "...",
    "pseudonymisation": "...",
    "backup_and_recovery": "...",
    "incident_response": "...",
    "staff_training": "...",
    "data_minimisation": "..."
  }},
  "dpo_consultation": {{
    "dpo_name_or_role": "...",
    "consultation_date": "...",
    "dpo_advice": "...",
    "dpo_sign_off": "Approved | Approved with conditions | Not approved"
  }},
  "breach_notification_plan": {{
    "ico_notification_threshold_hours": 72,
    "data_subject_notification_trigger": "...",
    "breach_assessment_process": "...",
    "notification_template_location": "..."
  }},
  "review_schedule": {{
    "next_review_date": "...",
    "review_triggers": ["...", "..."],
    "review_owner": "..."
  }},
  "sign_off": {{
    "data_controller": "{company_name}",
    "accountable_executive": "...",
    "dpia_author": "...",
    "approval_date": "..."
  }}
}}

Include at least 10 data inventory entries, 8 data flows, 10 risks, and 5 processor agreements. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt,
        max_tokens=8192,
    ))


def generate_soc2_readiness(business_process: str, erp_system: str, modules: list,
                              company_name: str, company_size: str, industry: str) -> dict:
    """SOC 2 Type II Readiness Report — all Trust Service Criteria, evidence, testing, CUEC catalogue."""

    prompt = f"""Generate a comprehensive SOC 2 Type II Readiness Report for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

Cover all AICPA Trust Service Criteria, evidence requirements, testing programme, CUEC catalogue, and pre-audit remediation plan.

Return as structured JSON:
{{
  "document_title": "SOC 2 Type II Readiness Report — {erp_system}",
  "company_name": "{company_name}",
  "erp_system": "{erp_system}",
  "assessment_date": "2026-12-25",
  "audit_period_target": "...",
  "auditor_target": "...",
  "overall_readiness_pct": 0,
  "executive_summary": "...",
  "trust_service_criteria_in_scope": ["Security (CC)", "Availability (A)", "Confidentiality (C)", "Processing Integrity (PI)", "Privacy (P)"],
  "common_criteria_assessment": [
    {{
      "cc_ref": "CC1.1",
      "criterion": "COSO Principle 1 — Demonstrates Commitment to Integrity and Ethical Values",
      "status": "Met | Partially Met | Not Met",
      "evidence_available": ["...", "..."],
      "evidence_gaps": ["...", "..."],
      "remediation_required": "...",
      "owner": "...",
      "target_date": "..."
    }}
  ],
  "availability_criteria": [
    {{
      "ref": "A1.1",
      "criterion": "...",
      "status": "...",
      "evidence_available": ["..."],
      "evidence_gaps": ["..."],
      "remediation_required": "..."
    }}
  ],
  "confidentiality_criteria": [
    {{
      "ref": "C1.1",
      "criterion": "...",
      "status": "...",
      "evidence_available": ["..."],
      "evidence_gaps": ["..."],
      "remediation_required": "..."
    }}
  ],
  "cuec_catalogue": [
    {{
      "cuec_id": "CUEC-001",
      "description": "...",
      "user_entity_responsibility": "...",
      "erp_module": "...",
      "current_implementation": "Implemented | Partial | Not Implemented",
      "evidence": "...",
      "gap": "..."
    }}
  ],
  "evidence_requirements": [
    {{
      "evidence_type": "...",
      "description": "...",
      "trust_service_criteria": ["...", "..."],
      "collection_method": "...",
      "responsible_team": "...",
      "retention_period": "...",
      "current_availability": "Available | Partial | Missing"
    }}
  ],
  "testing_programme": [
    {{
      "test_id": "T-001",
      "control_name": "...",
      "trust_service_criteria": "...",
      "test_type": "Inquiry | Observation | Inspection | Re-performance",
      "test_procedure": "...",
      "sample_size": "...",
      "frequency": "...",
      "responsible": "..."
    }}
  ],
  "readiness_gaps_by_priority": {{
    "critical": [
      {{"gap": "...", "impact": "...", "remediation": "...", "effort_days": 0, "target_date": "..."}}
    ],
    "high": [
      {{"gap": "...", "impact": "...", "remediation": "...", "effort_days": 0, "target_date": "..."}}
    ],
    "medium": [
      {{"gap": "...", "impact": "...", "remediation": "...", "effort_days": 0, "target_date": "..."}}
    ]
  }},
  "pre_audit_remediation_plan": [
    {{
      "phase": 1,
      "name": "...",
      "duration_weeks": 0,
      "activities": ["...", "..."],
      "deliverables": ["...", "..."]
    }}
  ],
  "audit_readiness_timeline": {{
    "gap_remediation_complete": "...",
    "evidence_collection_complete": "...",
    "internal_readiness_review": "...",
    "auditor_engagement_start": "...",
    "audit_period_start": "...",
    "report_expected": "..."
  }},
  "erp_specific_controls": [
    {{
      "erp_module": "...",
      "control_name": "...",
      "trust_service_criteria": "...",
      "configuration_setting": "...",
      "current_status": "...",
      "evidence_location": "..."
    }}
  ]
}}

Include at least 15 common criteria entries, 10 CUEC items, 15 evidence requirements, and 12 test procedures. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt,
        max_tokens=8192,
    ))


def generate_iso27001_mapping(business_process: str, erp_system: str, modules: list,
                               company_name: str, company_size: str, industry: str) -> dict:
    """ISO 27001:2022 Annex A controls mapping to ERP modules, Statement of Applicability, risk treatment, certification roadmap."""

    prompt = f"""Generate an ISO 27001:2022 Controls Mapping document for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

Map all applicable ISO 27001:2022 Annex A controls to {erp_system} modules, produce a Statement of Applicability, risk treatment plan, and certification roadmap.

Return as structured JSON:
{{
  "document_title": "ISO 27001:2022 Controls Mapping — {erp_system}",
  "company_name": "{company_name}",
  "erp_system": "{erp_system}",
  "assessment_date": "2026-12-25",
  "isms_scope": "...",
  "certification_target_date": "...",
  "overall_implementation_pct": 0,
  "executive_summary": "...",
  "statement_of_applicability": [
    {{
      "control_ref": "5.1",
      "control_name": "Policies for information security",
      "control_theme": "Organisational",
      "applicable": true,
      "justification": "...",
      "implementation_status": "Implemented | Partially Implemented | Planned | Not Implemented",
      "erp_module_mapping": "...",
      "implementation_evidence": "...",
      "responsible_owner": "...",
      "gap": "..."
    }}
  ],
  "controls_by_theme": {{
    "organisational_controls_5": {{
      "total": 0,
      "implemented": 0,
      "partial": 0,
      "not_implemented": 0,
      "not_applicable": 0
    }},
    "people_controls_6": {{
      "total": 0,
      "implemented": 0,
      "partial": 0,
      "not_implemented": 0,
      "not_applicable": 0
    }},
    "physical_controls_7": {{
      "total": 0,
      "implemented": 0,
      "partial": 0,
      "not_implemented": 0,
      "not_applicable": 0
    }},
    "technological_controls_8": {{
      "total": 0,
      "implemented": 0,
      "partial": 0,
      "not_implemented": 0,
      "not_applicable": 0
    }}
  }},
  "erp_module_control_mapping": [
    {{
      "erp_module": "...",
      "controls_mapped": ["5.1", "5.2", "8.1"],
      "key_configurations": ["...", "..."],
      "audit_evidence": ["...", "..."],
      "gaps": ["...", "..."]
    }}
  ],
  "risk_treatment_plan": [
    {{
      "risk_id": "R-001",
      "risk_description": "...",
      "controls_selected": ["...", "..."],
      "treatment_option": "Modify | Retain | Avoid | Share",
      "residual_risk_level": "High | Medium | Low",
      "implementation_status": "...",
      "responsible": "...",
      "target_date": "..."
    }}
  ],
  "certification_roadmap": [
    {{
      "phase": 1,
      "name": "Foundation",
      "duration_weeks": 0,
      "activities": ["...", "..."],
      "deliverables": ["...", "..."],
      "milestone": "..."
    }},
    {{
      "phase": 2,
      "name": "Implementation",
      "duration_weeks": 0,
      "activities": ["...", "..."],
      "deliverables": ["...", "..."],
      "milestone": "..."
    }},
    {{
      "phase": 3,
      "name": "Internal Audit",
      "duration_weeks": 0,
      "activities": ["...", "..."],
      "deliverables": ["...", "..."],
      "milestone": "..."
    }},
    {{
      "phase": 4,
      "name": "Certification Audit",
      "duration_weeks": 0,
      "activities": ["...", "..."],
      "deliverables": ["...", "..."],
      "milestone": "..."
    }}
  ],
  "mandatory_documentation": [
    {{
      "document": "...",
      "clause_reference": "...",
      "status": "Exists | Draft | Missing",
      "owner": "...",
      "last_reviewed": "..."
    }}
  ],
  "top_gaps_to_address": [
    {{
      "priority": 1,
      "gap": "...",
      "controls_affected": ["...", "..."],
      "remediation": "...",
      "effort_days": 0
    }}
  ]
}}

Include a comprehensive Statement of Applicability covering key controls across all 4 Annex A themes (organisational, people, physical, technological), 8 ERP module mappings, 10 risk treatment entries, and a 4-phase roadmap. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt,
        max_tokens=8192,
    ))


def generate_pci_dss_review(business_process: str, erp_system: str, modules: list,
                              company_name: str, company_size: str, industry: str) -> dict:
    """PCI-DSS v4.0 cardholder data environment scoping, requirements assessment, tokenisation strategy, descoping opportunities."""

    prompt = f"""Generate a PCI-DSS v4.0 Scope & Compliance Review for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

Assess the cardholder data environment (CDE), all 12 PCI-DSS v4.0 requirements, tokenisation strategy, and descoping opportunities for {erp_system} payment processing.

Return as structured JSON:
{{
  "document_title": "PCI-DSS v4.0 Scope & Compliance Review — {erp_system}",
  "company_name": "{company_name}",
  "erp_system": "{erp_system}",
  "assessment_date": "2026-12-25",
  "merchant_level": "Level 1 | Level 2 | Level 3 | Level 4",
  "assessment_type": "SAQ | ROC | Internal",
  "overall_compliance_pct": 0,
  "executive_summary": "...",
  "cde_scoping": {{
    "in_scope_systems": ["...", "..."],
    "in_scope_erp_modules": ["...", "..."],
    "out_of_scope_justification": "...",
    "cardholder_data_flows": [
      {{
        "flow_id": "CDF-001",
        "description": "...",
        "pan_present": true,
        "sad_present": false,
        "systems_involved": ["...", "..."],
        "encryption_method": "...",
        "tokenisation_applied": false
      }}
    ],
    "network_segmentation": {{
      "segmentation_implemented": true,
      "method": "...",
      "penetration_test_required": true,
      "last_segmentation_test_date": "..."
    }}
  }},
  "requirements_assessment": [
    {{
      "requirement": "1",
      "title": "Install and Maintain Network Security Controls",
      "compliance_status": "Compliant | Partial | Non-Compliant | N/A",
      "compliance_pct": 0,
      "key_controls": ["...", "..."],
      "gaps": ["...", "..."],
      "remediation": ["...", "..."],
      "erp_relevance": "...",
      "customised_approach_used": false
    }},
    {{
      "requirement": "2",
      "title": "Apply Secure Configurations to All System Components",
      "compliance_status": "...",
      "compliance_pct": 0,
      "key_controls": ["...", "..."],
      "gaps": ["...", "..."],
      "remediation": ["...", "..."],
      "erp_relevance": "...",
      "customised_approach_used": false
    }},
    {{
      "requirement": "3",
      "title": "Protect Stored Account Data",
      "compliance_status": "...",
      "compliance_pct": 0,
      "key_controls": ["...", "..."],
      "gaps": ["...", "..."],
      "remediation": ["...", "..."],
      "erp_relevance": "...",
      "customised_approach_used": false
    }},
    {{
      "requirement": "4",
      "title": "Protect Cardholder Data with Strong Cryptography During Transmission",
      "compliance_status": "...",
      "compliance_pct": 0,
      "key_controls": ["...", "..."],
      "gaps": ["...", "..."],
      "remediation": ["...", "..."],
      "erp_relevance": "...",
      "customised_approach_used": false
    }},
    {{
      "requirement": "12",
      "title": "Support Information Security with Organisational Policies and Programmes",
      "compliance_status": "...",
      "compliance_pct": 0,
      "key_controls": ["...", "..."],
      "gaps": ["...", "..."],
      "remediation": ["...", "..."],
      "erp_relevance": "...",
      "customised_approach_used": false
    }}
  ],
  "tokenisation_strategy": {{
    "current_state": "...",
    "recommended_approach": "...",
    "tokenisation_provider": "...",
    "erp_integration_method": "...",
    "pan_reduction_impact_pct": 0,
    "scope_reduction_impact": "...",
    "implementation_effort_weeks": 0,
    "cost_estimate_range": "..."
  }},
  "descoping_opportunities": [
    {{
      "opportunity": "...",
      "description": "...",
      "scope_reduction_impact": "High | Medium | Low",
      "implementation_complexity": "High | Medium | Low",
      "requirements_removed": ["...", "..."],
      "estimated_effort": "..."
    }}
  ],
  "third_party_service_providers": [
    {{
      "tpsp_name": "...",
      "services_provided": "...",
      "pci_dss_compliant": true,
      "aoc_received": true,
      "shared_responsibilities_documented": true
    }}
  ],
  "remediation_roadmap": [
    {{
      "phase": 1,
      "name": "...",
      "duration_weeks": 0,
      "requirements_addressed": ["...", "..."],
      "activities": ["...", "..."]
    }}
  ]
}}

Include all 12 PCI-DSS v4.0 requirements in the assessment, at least 3 descoping opportunities, and a detailed tokenisation strategy. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt,
        max_tokens=8192,
    ))


def generate_security_risk_register(business_process: str, erp_system: str, modules: list,
                                     company_name: str, company_size: str, industry: str) -> dict:
    """Comprehensive ERP security risk register: threat catalogue, vulnerability assessment, likelihood/impact, controls, KRI dashboard."""

    prompt = f"""Generate a comprehensive ERP Security Risk Register for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

Produce a full security risk register with threat catalogue, vulnerability assessment, likelihood/impact scoring, controls mapping, treatment plans, and KRI dashboard.

Return as structured JSON:
{{
  "document_title": "ERP Security Risk Register — {erp_system}",
  "company_name": "{company_name}",
  "erp_system": "{erp_system}",
  "register_date": "2026-12-25",
  "next_review_date": "...",
  "risk_appetite_statement": "...",
  "risk_scoring_methodology": {{
    "likelihood_scale": {{"1": "Rare", "2": "Unlikely", "3": "Possible", "4": "Likely", "5": "Almost Certain"}},
    "impact_scale": {{"1": "Negligible", "2": "Minor", "3": "Moderate", "4": "Major", "5": "Catastrophic"}},
    "risk_matrix": "Likelihood x Impact",
    "tolerance_thresholds": {{"critical": "15-25", "high": "8-14", "medium": "4-7", "low": "1-3"}}
  }},
  "executive_summary": {{
    "total_risks": 0,
    "critical_risks": 0,
    "high_risks": 0,
    "medium_risks": 0,
    "low_risks": 0,
    "risks_requiring_immediate_action": ["...", "..."],
    "top_threat_categories": ["...", "...", "..."]
  }},
  "threat_catalogue": [
    {{
      "threat_category": "...",
      "threat_description": "...",
      "threat_actor": "External Attacker | Insider | Third Party | Natural/Environmental",
      "erp_attack_vectors": ["...", "..."],
      "industry_prevalence": "High | Medium | Low"
    }}
  ],
  "risk_register": [
    {{
      "risk_id": "SR-001",
      "risk_title": "...",
      "risk_description": "...",
      "threat_category": "...",
      "erp_module_affected": "...",
      "vulnerability": "...",
      "potential_impact": "...",
      "data_at_risk": "...",
      "regulatory_implications": ["...", "..."],
      "inherent_likelihood": 0,
      "inherent_impact": 0,
      "inherent_risk_score": 0,
      "inherent_risk_rating": "Critical | High | Medium | Low",
      "current_controls": [
        {{"control": "...", "effectiveness": "Effective | Partially Effective | Ineffective"}}
      ],
      "additional_controls_recommended": ["...", "..."],
      "residual_likelihood": 0,
      "residual_impact": 0,
      "residual_risk_score": 0,
      "residual_risk_rating": "Critical | High | Medium | Low",
      "treatment_option": "Mitigate | Accept | Transfer | Avoid",
      "treatment_plan": "...",
      "risk_owner": "...",
      "review_date": "...",
      "status": "Open | In Progress | Closed"
    }}
  ],
  "vulnerability_assessment": [
    {{
      "vulnerability_id": "VA-001",
      "vulnerability": "...",
      "erp_component": "...",
      "cvss_score": 0.0,
      "cvss_vector": "...",
      "exploitability": "High | Medium | Low",
      "patch_available": true,
      "remediation_priority": "Immediate | 30 Days | 90 Days | Scheduled",
      "remediation_action": "..."
    }}
  ],
  "controls_library": [
    {{
      "control_id": "CTL-001",
      "control_name": "...",
      "control_type": "Preventive | Detective | Corrective | Compensating",
      "control_category": "Technical | Administrative | Physical",
      "erp_module": "...",
      "implementation_status": "Implemented | Planned | Not Implemented",
      "effectiveness_rating": "Strong | Moderate | Weak",
      "iso27001_ref": "...",
      "nist_csf_ref": "...",
      "testing_frequency": "..."
    }}
  ],
  "kri_dashboard": [
    {{
      "kri_id": "KRI-001",
      "indicator_name": "...",
      "description": "...",
      "metric": "...",
      "current_value": "...",
      "threshold_green": "...",
      "threshold_amber": "...",
      "threshold_red": "...",
      "current_status": "Green | Amber | Red",
      "data_source": "...",
      "reporting_frequency": "Daily | Weekly | Monthly",
      "owner": "..."
    }}
  ],
  "treatment_action_plan": [
    {{
      "action_id": "ACT-001",
      "action_description": "...",
      "risks_addressed": ["SR-001", "SR-002"],
      "priority": "Critical | High | Medium | Low",
      "owner": "...",
      "start_date": "...",
      "target_completion": "...",
      "estimated_cost": "...",
      "status": "Not Started | In Progress | Complete"
    }}
  ]
}}

Include at least 20 risks in the register, 10 threat categories, 15 vulnerabilities, 20 controls, and 15 KRIs. Ensure risks cover: data breach, insider threat, ransomware, supply chain, privilege escalation, API abuse, misconfigurations, and ERP-specific threats. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt,
        max_tokens=8192,
    ))
