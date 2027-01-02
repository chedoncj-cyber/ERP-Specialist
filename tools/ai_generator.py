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

# ── ERP RAG — lazy import, gracefully disabled if Qdrant not installed ───────
def _get_rag_context(erp_system: str, modules: list, doc_type: str, topic: str = "") -> str:
    try:
        from tools.erp_rag import rag_context_for_generation
        return rag_context_for_generation(erp_system, modules, doc_type, topic=topic)
    except Exception:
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
                        company_name: str = "Client",
                        doc_type: str = "",
                        topic: str = "") -> str:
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

    # ── ERP RAG — vector-retrieved corpus knowledge ──────────────────────────
    rag_context = _get_rag_context(erp_system, modules, doc_type or "frd", topic=topic)
    rag_block = ""
    if rag_context:
        rag_block = f"\n{rag_context}\n"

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

    # ── Data Caucus brain (SQLite + FTS5) — accumulated live intelligence (RAG) ─
    caucus_live_block = ""
    try:
        import tools.caucus_db as caucus_db
        _cq = f"{erp_system} {industry} {' '.join(modules[:3])}".strip()
        _cctx = caucus_db.context_for(_cq, region=erp_system, limit=6)
        if _cctx:
            caucus_live_block = f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
DATA CAUCUS — ACCUMULATED INTELLIGENCE (recent signals; cite sources)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{_cctx}
"""
    except Exception:
        caucus_live_block = ""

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
{rag_block}
{caucus_live_block}
"""


import re as _re

# Refusal / stale-knowledge-cutoff boilerplate — unusable in an ERP design doc.
_LOW_QUALITY_RE = _re.compile(
    r"as an ai\b|as a language model\b|i cannot provide|i can'?t provide|"
    r"i am unable to|i'?m unable to|i do not have access|i don'?t have access|"
    r"knowledge (?:was|is)(?: last)? updated|knowledge cut-?off|my training data",
    _re.IGNORECASE,
)


def _low_quality_reason(content: str) -> str:
    """Return a short reason if content is an unusable LLM answer (refusal,
    stale-cutoff admission, or effectively empty), else ''."""
    c = (content or "").strip()
    if len(c) < 40:
        return "empty_or_too_short"
    m = _LOW_QUALITY_RE.search(c)
    return f"refusal_or_stale:{m.group(0)[:40]}" if m else ""


def _call_claude(system_text: str, user_prompt: str, max_tokens: int) -> str:
    """Call Claude with streaming, prompt caching, and adaptive thinking."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        raise ValueError(
            "authentication_error: ANTHROPIC_API_KEY not configured — "
            "set a valid key to enable AI document generation"
        )
    client = anthropic.Anthropic(api_key=api_key)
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

    text = ""
    for block in message.content:
        if getattr(block, "type", None) == "text":
            text = block.text
            break

    # Quality gate: an LLM refusal / stale-knowledge-cutoff / empty answer reads as
    # fact in an ERP design doc but isn't usable. Reject it so the caller's existing
    # template-fallback path engages rather than embedding junk (consistent with the
    # ValueError contract used above for auth errors).
    reason = _low_quality_reason(text)
    if reason:
        raise ValueError(f"low_quality_response: {reason}")
    return text


def _repair_truncated_json(text: str) -> dict | None:
    """Salvage a truncated or fenced JSON object.

    Large documents can hit the output-token limit mid-JSON, leaving an
    unbalanced, unparseable object. This trims the text back to the last
    structurally complete element and closes any still-open brackets, so the
    sections that DID generate are recovered instead of dumped as raw text.
    """
    # Strip a leading code fence even when the closing fence was truncated away.
    text = re.sub(r'^\s*```(?:json)?\s*', '', text.strip())
    start = text.find('{')
    if start < 0:
        return None
    s = text[start:]

    in_str = False
    esc = False
    last_safe = None  # index of a safe cut point (after a closed bracket / before a comma)
    for i, ch in enumerate(s):
        if in_str:
            if esc:
                esc = False
            elif ch == '\\':
                esc = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch in '}]':
            last_safe = i + 1
        elif ch == ',':
            last_safe = i

    if not last_safe:
        return None

    prefix = s[:last_safe].rstrip().rstrip(',')
    # Recompute the open-bracket stack over the trimmed prefix, then close it.
    stack = []
    ins = False
    e = False
    for ch in prefix:
        if ins:
            if e:
                e = False
            elif ch == '\\':
                e = True
            elif ch == '"':
                ins = False
            continue
        if ch == '"':
            ins = True
        elif ch in '{[':
            stack.append(ch)
        elif ch in '}]':
            if stack:
                stack.pop()
    closers = ''.join('}' if c == '{' else ']' for c in reversed(stack))
    try:
        return json.loads(prefix + closers)
    except json.JSONDecodeError:
        return None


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

    # Last resort: salvage a truncated response so partial sections still render.
    repaired = _repair_truncated_json(text)
    if repaired is not None:
        repaired.setdefault("_note", "Document was truncated during generation; "
                                     "recovered the sections that completed.")
        return repaired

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
        "target_system": "... (3rd-party app OR another ERP e.g. Workday)",
        "data_exchanged": "...",
        "oob_mechanism": "OOB connector / API / OData / IDoc-BAPI / iPaaS template used",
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

EVERY section below must be fully populated — do NOT leave reporting_requirements,
integration_requirements, data_migration_requirements, non_functional_requirements,
constraints_assumptions or open_issues empty.

Generate at least 15-20 detailed functional requirements covering all in-scope modules.
- Use the EXACT OOB chart of accounts, document types, roles, transaction codes, and workflow names from the system prompt OOB knowledge.
- Classify each requirement as "Standard Config", "Extension/Custom", or "Gap" based on whether OOB covers it.
- In oob_mapping, state the specific OOB feature/config that covers the requirement (or why it cannot).

INTEGRATION REQUIREMENTS — provide at least 8 integrations and emphasise OUT-OF-THE-BOX
connectors. Cover BOTH:
  (a) 3rd-party software: CRM (e.g. Salesforce), procurement/spend (Coupa, SAP Ariba,
      Concur expense), payroll/HR, banking/payments (BACS/SEPA/SWIFT, host-to-host),
      e-commerce (Shopify), tax (Avalara), EDI, BI, and middleware (Dell Boomi,
      MuleSoft, Azure Logic Apps, SAP Integration Suite).
  (b) OTHER ERP / enterprise systems — e.g. Workday (HCM/payroll → {erp_system} GL and
      cost centres), another finance ERP during a two-tier/coexistence model, or a
      group consolidation system. State the specific OOB integration mechanism (API,
      OData, IDoc/BAPI, prebuilt connector, iPaaS template) for each.

- Reporting, data migration, NFRs, constraints/assumptions and open issues must each
  contain realistic, specific entries.
- Make all content specific to {erp_system} and {industry} industry. Return only valid JSON."""

    # Raised budget: the FRD has many fully-populated sections (15-20 requirements
    # plus reporting, integration, migration, NFR, etc.) and was truncating at 8192,
    # leaving later sections empty.
    result = _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=16000
    ))
    return _backfill_sections(
        result, "frd", business_process, erp_system, modules,
        company_name, company_size, industry,
    )


def _backfill_sections(result: dict, doc_type: str, business_process: str,
                       erp_system: str, modules: list, company_name: str,
                       company_size: str, industry: str) -> dict:
    """Guarantee every section has content: fill any empty/missing section in the
    AI result from the template fallback. AI content is always preferred; only
    genuinely empty sections are backfilled. Works for every ERP."""
    try:
        from tools.template_generator import generate_template
        tmpl = generate_template(doc_type, business_process, erp_system, modules,
                                 company_name, company_size, industry)
    except Exception:
        return result
    if not isinstance(result, dict):
        return result
    secs = result.setdefault("sections", {})
    tmpl_secs = tmpl.get("sections", {}) if isinstance(tmpl, dict) else {}
    for key, val in tmpl_secs.items():
        cur = secs.get(key)
        is_empty = cur is None or (isinstance(cur, (list, dict, str)) and len(cur) == 0)
        if is_empty:
            secs[key] = val
    # Cite-or-omit verification: attach per-section grounding confidence vs the ERP
    # Data Caucus (non-destructive — section content is never altered). Best-effort.
    try:
        from tools.doc_verification import verify_doc
        result = verify_doc(result, erp_system=erp_system, modules=modules)
    except Exception:
        pass
    # Passive correctness scoring: the doc is already built, so scoring + logging
    # it here costs no extra LLM calls and gives a continuous measured baseline.
    try:
        from tools.doc_eval import score_doc
        from tools.doc_verification import _flatten
        text = " ".join(_flatten(v) for v in (result.get("sections", {}) or {}).values())
        sc = score_doc(text, erp_system=erp_system, doc_type=doc_type)
        result["_correctness"] = {"overall": sc["overall"], "subscores": sc["subscores"]}
        from tools.correctness_monitor import record
        record({"platform": "erp", "doc_type": doc_type, "erp_system": erp_system,
                "overall": sc["overall"], "subscores": sc["subscores"],
                "verified_ratio": (result.get("_verification") or {}).get("verified_ratio")})
    except Exception:
        pass
    return result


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

    # Raised budget to match the FDD's many design sections and avoid truncation.
    result = _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name), prompt, max_tokens=16000
    ))
    return _backfill_sections(
        result, "fdd", business_process, erp_system, modules,
        company_name, company_size, industry,
    )


def generate_solution_blueprint(business_process: str, erp_system: str, modules: list,
                                company_name: str, company_size: str, industry: str,
                                frd_content: dict = None, fdd_content: dict = None) -> dict:
    """Generate a Solution Blueprint / Solution Design Document.

    This is the single authoritative solution design that synthesises the FRD
    (what the business needs) and the FDD (how it is configured) into one
    cohesive end-to-end solution — with business processes embedded, the
    ecosystem/integration architecture, and a phased delivery roadmap.

    Benchmarked on the Sibylline D365 document set (SIB-FDD/FRD/OMNI): combines
    the FRD's business context + functional requirements, the FDD's design
    decisions, and the ecosystem onboarding plan's architecture + phasing.
    Works for ANY ERP via the per-ERP OOB knowledge in build_system_prompt.
    """
    doc_structure = load_doc_structure("solution_blueprint")

    # Fold in any already-generated FRD / FDD so the blueprint stays consistent
    # with them instead of re-deriving requirements from scratch.
    prior = ""
    if frd_content and isinstance(frd_content, dict):
        reqs = frd_content.get("sections", {}).get("functional_requirements", [])
        if reqs:
            prior += "KEY FUNCTIONAL REQUIREMENTS (from FRD):\n" + "\n".join(
                f"- {r.get('requirement_id','')}: {r.get('title','')} [{r.get('type','')}]"
                for r in reqs[:15]
            ) + "\n\n"
    if fdd_content and isinstance(fdd_content, dict):
        designs = fdd_content.get("sections", {}).get("configuration_design", []) \
            or fdd_content.get("sections", {}).get("entity_design", [])
        if designs:
            prior += "KEY DESIGN DECISIONS (from FDD):\n" + "\n".join(
                f"- {d.get('title', d.get('name','')) }" for d in designs[:15] if isinstance(d, dict)
            ) + "\n\n"

    prompt = f"""Generate a comprehensive SOLUTION BLUEPRINT (Solution Design Document) for the following ERP implementation. This is the single authoritative design that ties the whole solution together — executives, architects and the delivery team all work from it.

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}

BUSINESS PROCESS / CONTEXT:
{business_process}

{prior}DOCUMENT STRUCTURE GUIDANCE:
{doc_structure[:2500] if doc_structure else ''}

Produce a solution blueprint to the standard of a tier-1 systems integrator (benchmark: an integrated Microsoft Dynamics 365 ecosystem blueprint covering CE + F&O + Project Operations with a dual-write integration hub, phased onboarding, and embedded business process flows). Business processes MUST be embedded as explicit step-by-step flows, not just described. Format as structured JSON with these exact keys:

{{
  "document_title": "Solution Blueprint",
  "project_name": "...",
  "version": "1.0",
  "sections": {{
    "document_control": {{"author": "...", "status": "Draft", "reviewers": ["..."], "source_documents": ["FRD", "FDD"]}},
    "executive_summary": {{"content": "...", "key_outcomes": ["...", "..."], "business_value": ["...", "..."]}},
    "business_context": {{
      "organisation_overview": "...",
      "business_drivers": ["...", "..."],
      "current_state_pain_points": ["...", "..."],
      "target_state_vision": "..."
    }},
    "solution_architecture": {{
      "overview": "...",
      "components": [
        {{"name": "...", "role": "...", "is_master_for": "...", "key_capabilities": ["..."]}}
      ],
      "integration_hub": {{"name": "...", "pattern": "...", "entities_synced": ["..."], "activation_point": "..."}},
      "foundation_platform": ["...", "..."]
    }},
    "solution_scope": {{"in_scope": ["...", "..."], "out_of_scope": ["...", "..."], "assumptions": ["..."]}},
    "functional_solution_design": [
      {{
        "module": "...",
        "solution_summary": "...",
        "key_configuration": ["...", "..."],
        "oob_vs_custom": "...",
        "requirements_covered": ["FR-001", "..."]
      }}
    ],
    "business_process_flows": [
      {{
        "process_name": "...",
        "trigger": "...",
        "actors": ["..."],
        "systems_touched": ["..."],
        "steps": ["1. ...", "2. ...", "3. ...", "4. ..."],
        "controls_and_approvals": ["..."],
        "outputs": ["..."]
      }}
    ],
    "data_and_entity_design": {{"master_data": ["..."], "key_entities": ["..."], "ownership_model": "..."}},
    "integration_design": [
      {{"interface_id": "INT-001", "name": "...", "source": "...", "target": "...", "direction": "...", "frequency": "...", "data": "...", "technology": "..."}}
    ],
    "security_and_compliance": {{"role_model": ["..."], "data_residency": "...", "compliance_controls": ["..."], "sod_controls": ["..."]}},
    "automation_design": [
      {{"automation": "...", "trigger": "...", "action": "...", "platform": "..."}}
    ],
    "data_migration_strategy": {{"approach": "...", "objects": ["..."], "sequencing": ["..."], "validation": "..."}},
    "reporting_and_analytics": [
      {{"report_name": "...", "audience": "...", "platform": "...", "type": "Standard | Custom"}}
    ],
    "non_functional_requirements": {{"performance": "...", "availability": "...", "scalability": "...", "security": "..."}},
    "implementation_roadmap": [
      {{"phase": "Phase 0 — Foundation", "weeks": "1-4", "objectives": ["..."], "exit_criteria": ["..."]}}
    ],
    "risks_assumptions_dependencies": {{"risks": [{{"risk": "...", "mitigation": "..."}}], "dependencies": ["..."]}},
    "acceptance_criteria": ["...", "..."]
  }}
}}

Requirements:
- Embed at least 4-6 detailed business process flows with explicit numbered steps, actors, systems touched, and controls/approvals.
- Use the EXACT OOB entities, roles, transaction codes, workflows, chart-of-accounts ranges and terminology for {erp_system} from the system prompt OOB knowledge.
- The implementation_roadmap must be phased (Foundation → core module → integration → parallel → UAT/training → go-live/hypercare) with exit criteria per phase.
- Make every section specific to {erp_system} and the {industry} industry. Return only valid JSON."""

    # Blueprint is the largest document (17 sections, embedded process flows),
    # so give it ample output budget to avoid mid-JSON truncation.
    result = _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=20000
    ))
    return _backfill_sections(
        result, "solution_blueprint", business_process, erp_system, modules,
        company_name, company_size, industry,
    )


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


# ─────────────────────────────────────────────────────────────────────────────
# Vendor-Specific ERP Blueprint Generators
# SAP, Oracle Fusion, Workday, NetSuite, Manufacturing ERPs
# ─────────────────────────────────────────────────────────────────────────────

_VENDOR_BLUEPRINT_SPECS = {
    "sap_s4hana_finance_blueprint": {
        "title": "SAP S/4HANA Finance Solution Blueprint",
        "persona": "Senior SAP S/4HANA Finance Architect with 10+ years of full-cycle SAP FI/CO/ML implementations",
        "erp_platform": "SAP S/4HANA",
        "scope": "SAP S/4HANA Finance: Universal Journal (ACDOCA), Parallel Ledgers (IFRS/GAAP/Group), Document Splitting, AP/AR Fiori workflows, Payment Programme F110, New Asset Accounting, Controlling (CC hierarchy/Internal Orders/Product Costing/CO-PA), Group Reporting, Financial Close, Embedded Analytics, SAP Fiori apps.",
        "sections": ["executive_summary", "s4hana_architecture", "universal_journal_design",
                     "fi_module_configuration", "co_module_configuration", "parallel_ledgers",
                     "fiori_app_catalogue", "integration_landscape", "migration_strategy",
                     "go_live_cutover", "governance_audit_compliance"],
    },
    "sap_rise_migration_guide": {
        "title": "SAP RISE with S/4HANA Migration Guide",
        "persona": "SAP RISE Migration Specialist with expertise in greenfield, brownfield, and selective data transition projects",
        "erp_platform": "SAP RISE with S/4HANA",
        "scope": "SAP RISE migration: strategy selection (greenfield/brownfield/bluefield), SAP Readiness Check interpretation, SUM tool phases, clean core strategy, ABAP Cloud, BTP extensibility, LTMC migration cockpit, BTP Integration Suite replacing legacy enhancements, RISE PCE vs HEC contract, 6-18 month roadmap, SAP ActiveAttention hypercare.",
        "sections": ["executive_summary", "migration_strategy_selection", "readiness_assessment",
                     "clean_core_analysis", "sum_tool_phases", "btp_extensibility",
                     "data_migration_plan", "integration_migration", "rise_contract_model",
                     "implementation_roadmap", "hypercare_plan"],
    },
    "sap_ai_companion_guide": {
        "title": "SAP Joule AI Companion & BTP Integration Guide",
        "persona": "SAP AI & BTP Solution Architect specialising in Joule deployment and AI-powered ERP automation",
        "erp_platform": "SAP S/4HANA / BTP",
        "scope": "SAP Joule activation, BTP AI Services (Document Information Extraction, Business Entity Recognition), embedded AI in Finance (cash flow forecasting, intelligent dunning, payment prediction), SAP Analytics Cloud AI (smart insights, predictive planning), Generative AI use cases (config assistance, test generation), SAP AI Core + AI Launchpad, responsible AI governance.",
        "sections": ["executive_summary", "joule_activation_guide", "btp_ai_services_catalogue",
                     "embedded_ai_finance", "embedded_ai_scm", "sac_ai_features",
                     "genai_use_cases", "governance_framework", "adoption_roadmap"],
    },
    "sap_grc_security_blueprint": {
        "title": "SAP GRC & Security Architecture Blueprint",
        "persona": "SAP GRC Lead Consultant with Big-4 audit background and expertise in SAP Access Control, SoD, and Fiori security",
        "erp_platform": "SAP S/4HANA / GRC",
        "scope": "SAP GRC Access Control: role design, SoD ruleset, risk analysis, remediation; Fiori authorisation (OData services, catalogue/group, business role model); EAM firefighter IDs; S/4HANA security migration (PFCG); SAP Security Audit Log; SOX/GDPR data privacy authorisations; Cloud Identity Services (IAS/IPS).",
        "sections": ["executive_summary", "security_architecture", "role_design_methodology",
                     "sod_ruleset_design", "fiori_authorisation", "iam_provisioning",
                     "grc_access_control_config", "audit_compliance", "testing_strategy"],
    },
    "sap_scm_supply_chain_blueprint": {
        "title": "SAP S/4HANA Supply Chain & Operations Blueprint",
        "persona": "SAP SCM Solution Architect with full-lifecycle MM/SD/PP/EWM/TM implementation expertise",
        "erp_platform": "SAP S/4HANA",
        "scope": "SAP S/4HANA SCM: MM (procurement org, purchasing info records, GR/GI, inventory), SD (sales org/division/channel, pricing, billing, credit management), PP (MRP/MRP Live, demand management, capacity planning), EWM (warehouse structure, transfer orders), TM (freight orders, carrier selection), IBP (demand sensing, S&OP), master data (material/vendor/BOM/routing).",
        "sections": ["executive_summary", "supply_chain_architecture", "mm_design",
                     "sd_design", "pp_mrp_design", "ewm_design", "tm_design",
                     "ibp_integration", "finance_integration", "master_data_strategy", "go_live_plan"],
    },
    "sap_ecc_s4hana_assessment": {
        "title": "SAP ECC to S/4HANA Readiness Assessment Report",
        "persona": "SAP ECC-to-S/4HANA Transition Specialist with deep expertise in simplification catalogue and custom code analysis",
        "erp_platform": "SAP ECC to S/4HANA",
        "scope": "SAP ECC assessment: Readiness Check 2.0 findings, simplification item categories (mandatory/optional), custom code impact (ABAP usage statistics, SE84, ATC), deprecated transactions/Fiori replacements, add-on compatibility, SAP HANA sizing, migration effort matrix (L/M/H), risk register, 3-phase roadmap (Assess/Prepare/Convert).",
        "sections": ["executive_summary", "readiness_check_findings", "custom_code_analysis",
                     "simplification_items", "data_volume_assessment", "infrastructure_sizing",
                     "effort_estimate", "risk_register", "recommended_roadmap"],
    },
    "oracle_fusion_finance_blueprint": {
        "title": "Oracle Fusion Cloud Finance Architecture Blueprint",
        "persona": "Oracle Fusion Finance Lead with Big-4 delivery experience across EMEA Oracle Cloud implementations",
        "erp_platform": "Oracle Fusion Cloud",
        "scope": "Oracle Fusion Financials: COA segment design (Company/Cost Centre/Account/Intercompany), Subledger Accounting (SLA) journal line rules/account derivation/mapping sets, GL ledger set/secondary ledgers, AP (supplier setup/approval workflows/payment methods/Netting), AR (AutoInvoice/receipt methods/aging), Fixed Assets books, Cash Management bank reconciliation, OTBI/FAW reporting, FBDI migration.",
        "sections": ["executive_summary", "coa_design", "sla_configuration",
                     "gl_ledger_design", "ap_ar_configuration", "fa_design",
                     "cash_management", "reporting_strategy", "fbdi_migration",
                     "go_live_checklist", "support_model"],
    },
    "oracle_fusion_ai_guide": {
        "title": "Oracle Fusion AI & Digital Assistant Integration Guide",
        "persona": "Oracle AI Applications Specialist with expertise in ODA, Oracle Analytics Cloud, and embedded AI features",
        "erp_platform": "Oracle Fusion Cloud",
        "scope": "Oracle Digital Assistant (ODA) Finance bots (invoice status/payment queries/GL enquiries), AI-powered AP automation (intelligent invoice matching, touchless processing), Oracle AI Apps (AI-powered collections, smart reconciliation), Oracle Analytics Cloud Augmented Analytics, Fusion Data Intelligence (FDI) pipeline, Oracle AI Agent Generative AI, OCI AI Services (Document Understanding/Language), responsible AI governance.",
        "sections": ["executive_summary", "oda_finance_bots", "ai_ap_automation",
                     "oracle_ai_apps", "oac_analytics", "fdi_pipeline",
                     "genai_use_cases", "governance", "adoption_roadmap"],
    },
    "oracle_ebs_migration_guide": {
        "title": "Oracle EBS to Fusion Cloud Migration Guide",
        "persona": "Oracle EBS-to-Cloud Migration Specialist with multi-country Oracle R12 to Fusion transition experience",
        "erp_platform": "Oracle EBS to Fusion Cloud",
        "scope": "Oracle EBS to Fusion migration: strategy selection (lift-and-shift/reimplementation/coexistence), EBS R12 assessment (customisations/integrations/data volumes), AIM methodology adaptation for Cloud, ODI/FBDI extractors (COA mapping/supplier/customer conversion), coexistence period management, SOA Suite/OSB to OIC migration, OAF/Forms customisation rationalisation, cutover plan.",
        "sections": ["executive_summary", "strategy_selection", "ebs_assessment",
                     "aim_methodology", "data_migration_plan", "integration_migration",
                     "customisation_strategy", "testing_approach", "cutover_plan", "risk_register"],
    },
    "oracle_scm_blueprint": {
        "title": "Oracle Fusion SCM & Procurement Architecture Blueprint",
        "persona": "Oracle Fusion SCM Lead Consultant with expertise in Procurement, Inventory, Order Management, and Planning",
        "erp_platform": "Oracle Fusion Cloud",
        "scope": "Oracle Fusion SCM: Procurement (supplier qualification/purchasing org/approval hierarchies/catalogs), Inventory Management (org hierarchy/sub-inventories/cycle count/min-max), Order Management (order types/ATP/shipping), Fusion Manufacturing (work orders/resources/routings), Fusion WMS (pick/pack/ship/carrier), Supply Chain Planning (demand management/supply planning/constraint-based), Finance integration (PO accruals/GR-IR).",
        "sections": ["executive_summary", "procurement_design", "inventory_design",
                     "order_management", "manufacturing", "warehouse_management",
                     "supply_chain_planning", "cost_management", "financials_integration", "go_live_plan"],
    },
    "workday_financials_blueprint": {
        "title": "Workday Financials Architecture & Configuration Blueprint",
        "persona": "Workday Financials Lead Architect with certified deployment experience across Banking, Professional Services, and Healthcare",
        "erp_platform": "Workday Financial Management",
        "scope": "Workday Financial Management: tenant foundation (domains/security groups/business process framework), worktag architecture (Companies/Cost Centres/Regions/Spend Categories), AP (supplier invoices/payment election/payment runs/3-way match/ACH/BACS), AR (customer invoices/payment application/aging), Revenue Recognition (ASC 606/IFRS 15/performance obligations), Prism Analytics reporting, Adaptive Planning integration, iLoad migration.",
        "sections": ["executive_summary", "tenant_foundation", "worktag_architecture",
                     "ap_ar_design", "expense_management", "revenue_recognition",
                     "financial_reporting", "adaptive_planning", "migration_strategy",
                     "go_live_checklist", "support_model"],
    },
    "workday_hcm_blueprint": {
        "title": "Workday HCM & Payroll Architecture Blueprint",
        "persona": "Workday HCM Principal Consultant with global HRIS and payroll transformation experience",
        "erp_platform": "Workday HCM",
        "scope": "Workday HCM: Supervisory Organisation design (management hierarchy/matrix reporting/cost centre alignment), Job Architecture (Profiles/Families/Classifications/Grade Profiles), Staffing Models (position management vs headcount), Compensation (grades/salary plans/merit/bonus/equity), Payroll UK/US (pay groups/earning/deduction codes/tax/off-cycle), Recruiting (job requisitions/pipelines/offer letters), Talent (performance reviews/goals/succession/9-box), security roles, iLoad migration.",
        "sections": ["executive_summary", "org_design", "job_architecture",
                     "compensation_design", "payroll_configuration", "recruiting_talent",
                     "learning_design", "security_model", "integrations", "migration_strategy", "go_live_plan"],
    },
    "workday_ai_skills_guide": {
        "title": "Workday AI, Skills Cloud & Extend Integration Guide",
        "persona": "Workday Innovation Specialist focused on AI features, People Analytics, and Workday Extend serverless apps",
        "erp_platform": "Workday HCM",
        "scope": "Workday AI: Skills Cloud (ontology-based inference/skills matching/gap analysis), AI-powered talent matching (ML recommendations for opportunities/mentors/learning), Workday Extend (serverless app framework/custom objects/calculated fields), People Analytics (Prism Analytics/attrition prediction/DEI dashboards), Intelligent Automation (RPA integration/mass actions), Generative AI (Workday Illuminate/AI Gateway/NLP for HR case management).",
        "sections": ["executive_summary", "skills_cloud_design", "ai_talent_matching",
                     "workday_extend_apps", "people_analytics", "intelligent_automation",
                     "genai_use_cases", "data_governance", "adoption_roadmap", "roi_framework"],
    },
    "workday_integration_design": {
        "title": "Workday Integration Architecture & Design Guide",
        "persona": "Workday Integration Architect with certified expertise in Workday Studio, EIB, Core Connector, and REST APIs",
        "erp_platform": "Workday",
        "scope": "Workday integrations: EIB inbound/outbound, Core Connectors, Document Transformation, Workday Studio; REST API v1/v2 (OAuth 2.0, OpenAPI spec); SOAP/WWS web services catalogue; middleware patterns (MuleSoft/Dell Boomi/Workato/Azure Integration Services); canonical integration catalogue (Payroll ADP/Ceridian, Benefits 834/820, HRIS); error handling (fault types/retry/dead letter); monitoring dashboard.",
        "sections": ["executive_summary", "integration_tools_catalogue", "rest_api_design",
                     "middleware_patterns", "integration_catalogue", "error_handling",
                     "security_design", "monitoring_operations", "testing_strategy", "support_model"],
    },
    "netsuite_implementation_blueprint": {
        "title": "NetSuite SuiteSuccess Implementation Blueprint",
        "persona": "NetSuite Solution Architect with multi-subsidiary SuiteSuccess delivery experience",
        "erp_platform": "Oracle NetSuite",
        "scope": "NetSuite SuiteSuccess: OneWorld multi-subsidiary/multi-currency setup, COA segments (classes/departments/locations), SuiteSuccess methodology (Fit-to-Standard workshops/4-phase Discover-Prove-Activate-Optimise), Order Management, Advanced Revenue Management (ARM/ASC 606/IFRS 15), SuiteScript 2.x (Suitelet/UserEvent/Scheduled), SuiteFlow workflow automation, SuiteAnalytics Connect (ODBC/JDBC), CSV migration templates, REST Record API integrations.",
        "sections": ["executive_summary", "subsidiary_coa_design", "suitesuccess_methodology",
                     "order_management_arm", "customisation_strategy", "analytics_reporting",
                     "migration_plan", "integration_design", "go_live_checklist", "support_model"],
    },
    "netsuite_ai_analytics_guide": {
        "title": "NetSuite Analytics Warehouse & AI-Powered Reporting Guide",
        "persona": "NetSuite Analytics Specialist with deep expertise in NSAW, SuiteAnalytics, and demand planning AI features",
        "erp_platform": "Oracle NetSuite",
        "scope": "NetSuite Analytics Warehouse (NSAW): Autonomous Data Warehouse (ADW) pipeline, 3000+ pre-built KPIs, Oracle Analytics Cloud integration, SuiteAnalytics saved searches/matrix reports/financial reports, AI-powered demand planning (Demand Sensing/statistical forecasting), Brainware intelligent document capture for AP automation, custom fields in NSAW, row-level security, role-based dashboards.",
        "sections": ["executive_summary", "nsaw_architecture", "analytics_catalogue",
                     "oac_integration", "ai_demand_planning", "ap_automation",
                     "custom_reporting", "governance", "adoption_roadmap"],
    },
    "manufacturing_erp_blueprint": {
        "title": "Manufacturing ERP Implementation Blueprint",
        "persona": "Manufacturing ERP Principal Consultant with delivery experience across Infor CloudSuite Industrial, IFS Cloud, and Epicor Kinetic",
        "erp_platform": "Manufacturing ERP (Infor/IFS/Epicor)",
        "scope": "Manufacturing ERP: selection decision matrix (Infor CSI vs IFS Cloud vs Epicor Kinetic vs Sage X3), multi-level BOM design/revision control/ECO, Routing & Work Centres (standard times/capacity/efficiency), MRP Live/demand-driven MRP/constraint-based scheduling/APS, Shop Floor (job orders/WIP tracking/barcode/OEE), Quality (inspection plans/CAPA/ISO 9001), Product Costing (standard/actual/overhead absorption/variance), inventory (bin/lot/serial/ABC), WIP accounting.",
        "sections": ["executive_summary", "erp_selection_summary", "bom_routing_design",
                     "mrp_planning", "shop_floor_management", "quality_management",
                     "product_costing", "inventory_supply_chain", "finance_integration",
                     "go_live_cutover", "support_model"],
    },
    "ifs_cloud_eam_blueprint": {
        "title": "IFS Cloud Enterprise Asset Management Blueprint",
        "persona": "IFS Cloud EAM Principal Consultant with capital-intensive industry experience in Oil & Gas, Defence, and Utilities",
        "erp_platform": "IFS Cloud",
        "scope": "IFS Cloud EAM: object hierarchy (Functional Location/Equipment/Component), asset lifecycle (commissioning/transfer/modification/decommissioning), PM programmes (time/meter/event triggers), corrective maintenance (work order types/priority matrix/scheduling), condition monitoring (measurement points/IoT integration), spare parts (storeroom/criticality/min-max), Permit to Work (isolation management/lockout-tagout), IFS Planning & Scheduling Optimisation (PSO) AI-driven scheduling, Aurena BI dashboards.",
        "sections": ["executive_summary", "asset_hierarchy_design", "pm_programme_design",
                     "work_order_management", "condition_monitoring", "spare_parts",
                     "reliability_strategy", "pso_scheduling", "finance_integration",
                     "reporting_kpis", "go_live_plan"],
    },
    # ── Security Architecture Document ───────────────────────────────────────
    "erp_security_architecture": {
        "title": "ERP Security Architecture Development Document",
        "persona": "Principal ERP Security Architect with Big-4 advisory background covering Zero Trust, IAM, SOD configuration, development/config/deployment security, SOX ITGC, PCAOB, and cloud ERP security across SAP S/4HANA, Oracle Fusion, D365 F&O, Workday, NetSuite, and Manufacturing ERPs",
        "erp_platform": "All ERP Platforms",
        "scope": """COMPREHENSIVE ERP Security Architecture covering platform-specific security setup for ALL major ERPs:

PART A — FOUNDATION: Zero Trust & Universal Controls
- Zero Trust Architecture: never trust/always verify applied to ERP, conditional access policies, continuous authentication, micro-segmentation per ERP module
- Identity & Access Management (IAM): SSO federation (Azure AD/Okta/PingIdentity) per platform, MFA enforcement, PAM (CyberArk/BeyondTrust) for ERP admin, joiner-mover-leaver automation
- Universal SOD Framework: 150+ SOD conflict rules across P2P/O2C/R2R/HR processes, compensating controls matrix, quarterly access review programme
- Network Security: cloud ERP hosting zones, WAF, TLS 1.3, VPN/ExpressRoute, API gateway (Azure APIM/MuleSoft), ingress/egress rules

PART B — SAP S/4HANA SECURITY (Platform-Specific)
- SAP Role Design: PFCG single/composite/derived role methodology, naming convention (Z_FI_AP_CLERK), transport of roles via CTS
- SAP SOD Configuration: GRC Access Control 12.0 ruleset setup (530+ rules), risk levels (Critical/High/Medium), business function mapping, SoD analysis (GRAC_BATCH_RISK_ANALYSIS)
- SAP Development Security: developer keys (SU53), debug/replace protection, SE16N display-only controls, production client change protection (SCC4 — no changes allowed in PRD), CCTS change and transport system
- SAP Configuration Security: SPRO/IMG access restriction, customising request mandatory for all Customising changes, system change option (SE06), mandant-specific vs cross-mandant settings
- SAP Deployment Security: Transport Management System (TMS) — quality gate approvals, pre-import checks, system landscape directory (SLD), transport route definition (consolidation/delivery), SE01/SE09/SE10 transport log audit
- SAP Fiori Security: OData service authorisation (SICF), business role to launchpad tile mapping, S_SERVICE auth object, HTTPS-only access, SAP Web Dispatcher hardening
- SAP Basis Hardening: RFC gateway security (gw/reg_no_conn_info), UCON unified connectivity, SAP* and DDIC password management, SM19 security audit log, SM20 audit analysis
- SAP Emergency Access: EAM firefighter IDs (GRAC_EAM), session logging, automatic session termination, firefighter log review workflow

PART C — ORACLE FUSION CLOUD SECURITY (Platform-Specific)
- Oracle Security Console: role hierarchy design (data roles vs function roles), role provisioning rules, automatic role assignment conditions
- Oracle SOD Configuration: Advanced Access Controls (AAC) — SOD rule sets for ERP, risk analysis on-demand and continuous monitoring, remediation workflow
- Oracle Development Security: sandbox environment promotion controls — Sandbox > Test > Production promotion gates, task list security for setup tasks, ADF customisation security (Oracle JDeveloper controlled deployment)
- Oracle Configuration Security: Manage Implementation Project access control, setup and maintenance task access by job role, audit trail on configuration changes (FND_AUDIT_TRAIL), profile option change logging
- Oracle Deployment Security: ESS job submission controls, patch application through Oracle Cloud Console (no direct DB access), PaaS extension security (Oracle Integration Cloud/VBCS deployment approvals)
- Oracle Data Security: data access set (DAS) restricting ledger/business unit visibility, row-level security via data roles, field-level encryption for PII (Oracle Database Vault equivalent in cloud)
- Oracle API Security: Oracle IDCS OAuth tokens for REST API access, API rate limiting, Oracle Integration Cloud (OIC) connection security, audit of API calls via Oracle Audit Vault

PART D — MICROSOFT D365 FINANCE & OPERATIONS SECURITY (Platform-Specific)
- D365 Security Architecture: Azure Active Directory integration, security roles (Duty > Privilege > Permission), data entity security, row-level security via extensible data security (XDS)
- D365 SOD Configuration: Microsoft Dynamics Security Segregation of Duties framework — SOD rule sets, conflict detection on role assignment, exception workflow with justification
- D365 Development Security: Azure DevOps pipeline controls — mandatory code review (pull request), branch protection on main/release, automated security scanning (SonarQube/Checkmarx) in CI/CD pipeline
- D365 Configuration Security: Lifecycle Services (LCS) user roles (Project Owner/Environment Manager/Business Analyst), environment-specific access (Sandbox vs Production), RSAT test automation accounts, configuration manager role for Customisations
- D365 Deployment Security: LCS Deployable Package deployment — mandatory approval gate before production apply, change request linked to deployment, post-deployment smoke test requirement, rollback procedure
- D365 Power Platform Security: Power Platform environment isolation (Production/UAT/Dev), DLP policies for connector usage, Dataverse security roles, Azure AD Conditional Access for Power Apps
- D365 Azure AD Hardening: Conditional Access policies (MFA required, compliant device, location-based), Privileged Identity Management (PIM) for D365 System Administrator role, Azure AD access reviews

PART E — WORKDAY SECURITY (Platform-Specific)
- Workday Security Architecture: security groups (role-based/user-based/intersection/organisation-based), domain security policies, business process security policies, security audit reports
- Workday SOD Configuration: Workday SOD rules — conflicting security group combinations (e.g., Create Supplier + Approve Payment), intersection security groups as compensating control, quarterly SOD review via Workday report
- Workday Development Security: Workday Extend app deployment — sandbox testing required before production activation, Extend app review/approval process, ISU (Integration System User) scoped permissions
- Workday Configuration Security: tenant setup task access controlled by security group, business process step security (who can initiate/approve/deny each step), audit of configuration changes via Workday Audit Logs
- Workday Deployment Security: tenant move process (Sandbox > Production) — Workday-controlled, no direct database access possible; production tenant activation requires Workday project sign-off; post-activation security audit
- Workday Integration Security: Integration System Users (ISU) — dedicated accounts per integration, scoped to minimum necessary domains; OAuth client registration per integration; API client security log monitoring

PART F — NETSUITE SECURITY (Platform-Specific)
- NetSuite Security Architecture: role-based access (Standard/Custom roles), two-factor authentication (2FA) enforcement, IP address restriction per role, login audit trail
- NetSuite SOD Configuration: custom roles preventing conflicting permissions (e.g., Enter Vendor Bills + Approve Vendor Bills), permission level matrix (Full/Edit/View/None) per module, quarterly access certification
- NetSuite Development Security: SuiteScript deployment controls — script deployment from development account to production via SuiteBundler, code review required, script status (Released/Not Deployed/Testing), restricted access to SuiteScript editor in production
- NetSuite Configuration Security: administrator role restricted to named users, setup/admin permissions not in operational roles, global permission audit report, country-specific permission restrictions
- NetSuite Deployment Security: SuiteBundle installation approval, version control for SuiteScript files, SDF (SuiteCloud Development Framework) change sets with approval workflow

PART G — MANUFACTURING ERP SECURITY (Infor/IFS/Epicor)
- Infor CloudSuite/LN Security: Infor OS (Operating Service) security — IFS and Ming.le role-based access, Infor ION security for integration flows, Landmark security for CSI
- IFS Cloud Security: IFS Cloud IAM — permission sets, company-based data isolation, IFS Aurena permission groups, mobile device security for field engineers
- Epicor Kinetic Security: company-level and site-level security, menu security (hide/show functionality), Group security model, BPM (Business Process Management) security for custom logic
- Manufacturing SOD: P2P SOD (Create PO / Approve PO / Receive Goods / Post Invoice), production SOD (Create Work Order / Close Work Order / Post Costs), inventory SOD (Create Transfer / Approve Transfer / Post)

PART H — COMPLIANCE FRAMEWORK (All Platforms)
- SOX ITGC Controls: CC1 (Control Environment), CC2 (Communication), CC6 (Logical Access), CC7 (System Operations), CC8 (Change Management), CC9 (Risk Mitigation) — platform-specific evidence per ERP
- PCAOB Requirements: IT General Controls evidence for ERP audit: access provisioning/deprovisioning records, privileged access logs, change management tickets, security patch logs
- GDPR Controls: data subject access request (DSAR) fulfilment per ERP, right to erasure procedures, data processing register entries, cross-border data transfer controls per platform
- ISO 27001 Annex A: A.9 (Access Control), A.12 (Operations Security), A.14 (System Development), A.16 (Incident Management) mapped to each ERP platform's native controls

PART I — SECURITY TESTING (All Platforms)
- ERP Security Testing Programme: test types (vulnerability assessment, penetration test, SOD review, configuration review, code security review), frequency per platform, testing tools
- SAP Security Testing: SAP-specific penetration tests — RFC vulnerability scan (rsec/ssf_library_path), ABAP injection test, SAP Web Dispatcher bypass test, Fiori CSRF token validation, SAP Note gap analysis, SE16N direct table access test, SM49/SM69 OS command injection check
- Oracle Fusion Security Testing: Oracle Cloud security configuration review — Security Console misconfiguration check, privilege escalation via data role stacking, OTBI report data leakage test, REST API authentication bypass, audit trail completeness verification
- D365 Security Testing: LCS deployment security test, D365 XDS (Extensible Data Security) bypass test, Power Platform DLP policy validation, Azure AD PIM activation log review, RSAT test account privilege check, AOT customisation code security review
- Workday Security Testing: domain security policy gap analysis, business process security override test, ISU (Integration System User) over-privilege scan, Workday Extend app security review, API OAuth token scope validation, audit report completeness check
- NetSuite Security Testing: role permission matrix review (Full vs Edit vs View), SuiteScript code review for injection vulnerabilities, administrator access audit, IP restriction enforcement test, 2FA bypass attempt, SuiteBundler package integrity check
- Manufacturing ERP Security Testing: Infor/IFS/Epicor — user administration audit, batch job account review, integration account privilege test, production vs development access separation test
- SOD Testing: automated SOD conflict detection run across all users, conflicting role identification report, compensating control effectiveness test, firefighter/emergency access usage audit
- Code Security Review: ABAP code scan (SAP Code Vulnerability Analyser — CVA), Oracle VBCS/ADF extension code review, D365 X++ code security review (SonarQube), NetSuite SuiteScript ESLint security rules, Workday Extend custom code review
- Configuration Security Review: hardening checklist per platform (SAP BASIS, Oracle Cloud Console, D365 LCS, Workday tenant, NetSuite setup), benchmark against CIS Controls / vendor hardening guides
- UAT Security Testing: security test scripts embedded in UAT — negative testing (access denied checks), privilege escalation scenarios, data isolation between business units/subsidiaries
- Post Go-Live Security Audit: 30/60/90 day post go-live security review — user access review, privileged account audit, SOD conflict remediation status, security log review, open vulnerability remediation tracking

PART J — VULNERABILITY MANAGEMENT & INCIDENT RESPONSE
- Patch Management Cadence: SAP Security Notes (monthly SAP Tuesday), Oracle CPU (quarterly January/April/July/October), Microsoft Patch Tuesday (monthly), Workday weekly auto-patching, NetSuite release (quarterly), Epicor/IFS/Infor release schedule
- SIEM Integration: Microsoft Sentinel connectors for SAP (Microsoft Sentinel for SAP), Oracle Fusion Audit API, D365 Activity Log to Sentinel, Workday Audit API feed; alert rules for failed logins/bulk export/privilege escalation
- Incident Response Playbooks: data breach (ERP record exfiltration), ransomware (ERP system encryption), insider threat (privileged user abuse), supply chain (ISV/partner access abuse), account compromise""",
        "sections": [
            "executive_summary",
            "zero_trust_architecture",
            "universal_iam_design",
            "universal_sod_framework",
            "sap_security_setup",
            "sap_sod_configuration",
            "sap_dev_config_deployment_security",
            "oracle_fusion_security_setup",
            "oracle_sod_configuration",
            "oracle_dev_config_deployment_security",
            "d365_security_setup",
            "d365_sod_configuration",
            "d365_dev_config_deployment_security",
            "workday_security_setup",
            "workday_sod_configuration",
            "workday_dev_config_deployment_security",
            "netsuite_security_setup",
            "netsuite_sod_configuration",
            "manufacturing_erp_security",
            "network_api_security",
            "audit_logging_siem",
            "sox_itgc_controls",
            "pcaob_gdpr_iso27001",
            "erp_security_testing_programme",
            "sod_testing",
            "code_security_review",
            "uat_security_testing",
            "post_golive_security_audit",
            "vulnerability_management_patch",
            "incident_response_playbooks",
            "security_roadmap",
        ],
    },
    # ── ERP Setup & Configuration Guides ─────────────────────────────────────
    "sap_setup_guide": {
        "title": "SAP S/4HANA System Setup & Configuration Guide",
        "persona": "SAP Basis & Functional Lead with hands-on S/4HANA installation and initial configuration experience",
        "erp_platform": "SAP S/4HANA",
        "scope": """SAP S/4HANA initial setup step-by-step:
- System Landscape: DEV/QAS/PRD/SBX sizing, SAP Basis architecture, HANA DB sizing, kernel versions
- Client Strategy: client 000/001/100+ purpose, client copy (SCCL/SCC8/SCC9), client-specific settings
- Transport Management System (TMS): domain controller, transport routes (consolidation/delivery), import queues, change requests (Workbench/Customising)
- SAP Fiori Launchpad: SICF activation, OData service configuration, business role assignment, tile group setup
- Number Ranges: define ranges for all FI posting (FB50/F-02), CO objects, MM documents, SD/PP orders
- Fiscal Year Variant: define fiscal year (K4 calendar/V3 shortened), posting period variants (MMRV), period opening/closing
- Chart of Accounts: operational COA (CAUS/INT/CAAP), country-specific COA, group COA assignment to company codes
- Company Code Configuration: OBY6 global settings, currency settings, fiscal year assignment, posting period variant
- Posting Periods: OB52 period opening workflow, automatic posting (GR/IR/depreciation), closing cockpit (CLOCOC)
- Authorisation: SU24 check indicators, profile generator (PFCG), role transport, SU10 mass user maintenance
- Background Jobs: SM36 job scheduling (MR11/F.13/FAGLGVTR), job monitoring, SM37 log management
- System Monitoring: SM50/SM66 work processes, SM21 system log, DB02 database analysis, early watch""",
        "sections": ["executive_summary", "system_landscape_design", "client_strategy",
                     "tms_configuration", "fiori_setup", "number_ranges", "fiscal_year_config",
                     "chart_of_accounts_setup", "company_code_configuration", "posting_periods",
                     "authorisation_setup", "background_jobs", "monitoring_operations", "go_live_checklist"],
    },
    "oracle_fusion_setup_guide": {
        "title": "Oracle Fusion Cloud Initial Setup & Configuration Guide",
        "persona": "Oracle Fusion Cloud Implementation Specialist with deep expertise in enterprise structure setup and profile option configuration",
        "erp_platform": "Oracle Fusion Cloud",
        "scope": """Oracle Fusion Cloud initial setup step-by-step:
- Environment Provisioning: Oracle Cloud Console, pod creation, environment types (Test/Stage/Production), SSO configuration with Identity Cloud Service (IDCS)
- Enterprise Structure: Reference Data Sets, enterprise, legal entity hierarchy, business unit hierarchy, division, department
- Ledger Setup: primary ledger, accounting calendar, currency, chart of accounts, subledger accounting method assignment
- Profile Options: Manage Implementation Project, task list assignment, feature choices (Simplified/Responsive UI), language packs
- Security Console: roles (data/function), role hierarchy, data access set assignment, user provisioning, LDAP sync
- Reference Data: currencies, exchange rates, locations, HR locations, inventory organisations
- Workflow Notifications: BPM Worklist, approval hierarchy setup (position/supervisory), notification templates
- Enterprise Scheduler Service (ESS): job scheduling, process monitor, error log management
- Common Lookups: application lookup codes, territory codes, payment terms, UOM
- Sandbox Management: sandbox creation for configuration testing, promoting to mainline
- Production Cutover: environment clone approach, final data load sequence, go-live validation checklist""",
        "sections": ["executive_summary", "environment_provisioning", "enterprise_structure",
                     "ledger_setup", "profile_options_config", "security_console_setup",
                     "reference_data", "workflow_configuration", "ess_job_scheduling",
                     "sandbox_management", "go_live_checklist"],
    },
    "workday_setup_guide": {
        "title": "Workday Tenant Setup & Initial Configuration Guide",
        "persona": "Workday Delivery Director with extensive tenant provisioning and Foundation Data Model (FDM) configuration experience",
        "erp_platform": "Workday",
        "scope": """Workday tenant initial setup step-by-step:
- Tenant Provisioning: implementation tenant request, tenant naming convention, Workday Community access, project workspace setup
- Foundation Data Model (FDM): company hierarchy, cost centres, regions, custom organisations, worktag strategy
- Security Setup: security group types (role/user-based/intersection), domain security policies, business process security policies, tenant administration
- Business Process Framework: business process configuration, approval chain setup, action/to-do steps, notification configuration
- Integration System Users: system accounts for integrations, ISU security, OAuth clients, API connections
- Reference Data: location hierarchy, job profile library, compensation grade setup, benefit plan configuration
- Prism Analytics: data sources, calculated fields, dashboards, sharing permissions
- Testing Environment: sandbox tenant management, tenant move checklist, data refresh scheduling
- Production Cutover: mock cutover runs, data freeze checklist, production activation, Day-1 support model
- Post-Go-Live Configuration: feedback loop for business process changes, security audit, end-user access review""",
        "sections": ["executive_summary", "tenant_provisioning", "fdm_configuration",
                     "security_setup", "business_process_framework", "integration_system_users",
                     "reference_data", "prism_analytics", "sandbox_management",
                     "production_cutover", "post_golive_config"],
    },
    "netsuite_setup_guide": {
        "title": "NetSuite Account Setup & Initial Configuration Guide",
        "persona": "NetSuite Senior Consultant with multi-industry account setup experience including OneWorld and SuiteSuccess deployments",
        "erp_platform": "Oracle NetSuite",
        "scope": """NetSuite initial account setup step-by-step:
- Account Provisioning: NetSuite account types (Production/Sandbox/Release Preview), account activation, company information, regional settings
- Subsidiary Hierarchy: OneWorld subsidiary tree, base currency per subsidiary, intercompany preferences, elimination subsidiaries
- Chart of Accounts: account type taxonomy, segments (Class/Department/Location), account hierarchy, opening balance accounts
- Roles & Permissions: standard role cloning, custom roles, permission levels (Full/Edit/View/None), restricted access by subsidiary
- SuiteSuccess Activation: SuiteSuccess industry edition activation, pre-built processes, role templates, dashboard setup
- Country Localisation: tax codes per country, country-specific forms, currency exchange rate setup, local bank formats
- Payment Methods: payment methods per subsidiary, bank accounts, ACH/BACS setup, payment processing integration
- Email Templates: transactional email templates (invoices/POs/statements), PDF layouts, BCC routing
- Saved Search Library: baseline saved searches for finance (AR aging/AP aging/balance sheet/P&L), scheduling and distribution
- Sandbox Management: account refresh, development vs UAT sandbox, pre-go-live freeze
- Go-Live Checklist: opening balances, historical data import, final access review, production sign-off""",
        "sections": ["executive_summary", "account_provisioning", "subsidiary_hierarchy",
                     "chart_of_accounts", "roles_permissions", "suiteSuccess_activation",
                     "localisation", "payment_methods", "email_pdf_templates",
                     "saved_searches", "sandbox_management", "go_live_checklist"],
    },
    "d365_setup_guide": {
        "title": "D365 Finance & Operations Initial Setup & Configuration Guide",
        "persona": "D365 F&O Solution Architect with full-lifecycle LCS deployment and initial configuration experience",
        "erp_platform": "Microsoft Dynamics 365 Finance & Operations",
        "scope": """D365 F&O initial setup step-by-step:
- LCS Project Setup: Lifecycle Services project creation, methodology selection (Agile/Waterfall), environment topology (sandbox/production)
- Environment Provisioning: Azure subscription, cloud-hosted vs Microsoft-managed, DEV/UAT/PROD topology, B2 vs D13 sizing
- Azure AD Configuration: D365 F&O app registration, user import, security roles mapping, MFA enforcement
- Number Sequences: define all number sequences (ledger journal/vendor invoice/customer invoice/PO/SO), sharing across legal entities
- Legal Entity Creation: company code, address book, VAT registration, fiscal calendar, default GL configuration
- Fiscal Calendar & Periods: fiscal year definition, period names, on-hold status, year-end close configuration
- Chart of Accounts: account structures, main account categories, financial dimensions, dimension sets, dimension focus
- Shared Data: shared number sequences, payment terms, delivery terms, units of measure — legal entity sharing
- Power Platform: Power Platform environment linking, Dataverse integration, D365 Customer Engagement coexistence
- Customisation Transport: solution packages, ISV solutions, AOT customisation migration, automated deployment pipeline
- Regression Testing: RSAT setup (Task Recorder), test libraries, automated test execution on deployments""",
        "sections": ["executive_summary", "lcs_project_setup", "environment_provisioning",
                     "azure_ad_config", "number_sequences", "legal_entity_setup",
                     "fiscal_calendar", "chart_of_accounts", "shared_data_config",
                     "power_platform_linking", "customisation_transport", "regression_testing", "go_live_checklist"],
    },
    "manufacturing_erp_setup_guide": {
        "title": "Manufacturing ERP Setup & Initial Configuration Guide",
        "persona": "Manufacturing ERP Implementation Lead covering Infor CloudSuite Industrial, IFS Cloud, and Epicor Kinetic initial setup",
        "erp_platform": "Manufacturing ERP (Infor/IFS/Epicor)",
        "scope": """Manufacturing ERP initial setup step-by-step:
- Installation & Architecture: on-premise vs cloud hosting, database sizing (SQL Server/Oracle), application server tier, client deployment
- Company/Site Structure: multi-company setup, site/warehouse structure, profit centre hierarchy, intercompany configuration
- Item Master Configuration: item types (manufactured/purchased/phantom), item categories, unit of measure groups, costing method selection
- BOM Setup: multi-level BOM creation, BOM header vs component fields, revision control, ECO workflow configuration
- Routing & Work Centres: work centre types (machine/labour), standard operation times, efficiency factors, production calendar
- MRP Parameters: planning horizon, safety stock strategy, re-order point vs MRP signal, lot size rules, pegging options
- Shop Calendar: production calendar definition, shift patterns, holidays, overtime rules, capacity availability
- Inventory Parameters: location types, costing method (standard/FIFO/LIFO/average), lot/serial tracking setup, cycle count groups
- Costing Setup: cost categories, overhead rates, burden application rules, standard cost roll-up procedure
- Quality Management: inspection types, AQL sampling plans, non-conformance workflow, disposition codes
- Financial Integration: cost accounts mapping (WIP/variance/overhead), period close sequence, cost reconciliation reports""",
        "sections": ["executive_summary", "installation_architecture", "company_site_structure",
                     "item_master_setup", "bom_setup", "routing_work_centres",
                     "mrp_parameters", "shop_calendar", "inventory_parameters",
                     "costing_setup", "quality_management", "financial_integration", "go_live_checklist"],
    },
}


def generate_vendor_erp_blueprint(doc_type: str, business_process: str, erp_system: str,
                                   modules: list, company_name: str, company_size: str,
                                   industry: str) -> dict:
    """Generic vendor-specific ERP blueprint generator dispatching on doc_type."""
    spec = _VENDOR_BLUEPRINT_SPECS.get(doc_type)
    if not spec:
        return {"error": f"Unknown vendor blueprint type: {doc_type}"}

    sections_list = ", ".join(spec["sections"])
    prompt = f"""Generate a comprehensive {spec['title']} for:

COMPANY: {company_name}
INDUSTRY: {industry}
COMPANY SIZE: {company_size}
ERP SYSTEM: {erp_system}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

This document is produced by a {spec['persona']}. It covers:
{spec['scope']}

Return as a detailed structured JSON document covering these sections: {sections_list}

Each section must contain:
- Rich implementation-ready content (not generic descriptions)
- Specific configuration steps, naming conventions, and best practices
- Key design decisions and rationale
- Risk and mitigation notes where relevant
- Integration touchpoints with other modules/systems

Format:
{{
  "document_title": "{spec['title']}",
  "erp_platform": "{spec['erp_platform']}",
  "company_name": "{company_name}",
  "industry": "{industry}",
  "authored_by": "{spec['persona']}",
  "sections": {{
    "section_key": "rich content for each section..."
  }},
  "implementation_summary": "...",
  "key_risks": ["...", "..."],
  "next_steps": ["...", "..."]
}}

Include specific vendor terminology, transaction codes (where applicable), configuration object names,
and industry-standard best practices. Return only valid JSON."""

    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry,
                            company_name=company_name, doc_type=doc_type),
        prompt,
        max_tokens=8192,
    ))
