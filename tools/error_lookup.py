"""
ERP Error Lookup Tool
Searches error codes, messages, and solutions across all 22 ERP/CRM/CCaaS systems.
Can also use Claude AI for errors not in the local knowledge base.
"""

import os
import re
import json
import anthropic
from pathlib import Path

KB_ERRORS_DIR = Path(__file__).parent.parent / "knowledge_base" / "errors"

ERP_ERROR_FILES = {
    # Microsoft Dynamics 365 family
    "Microsoft Dynamics 365 F&O":              "d365_errors.md",
    "Microsoft Dynamics 365 Business Central": "d365_errors.md",
    "Microsoft Dynamics 365 CRM":              "d365_errors.md",
    "Microsoft Dynamics 365 CCaaS":            "d365_errors.md",
    # SAP family
    "SAP S/4HANA":                             "sap_errors.md",
    "SAP Business One":                        "other_erp_errors.md",
    # Oracle family
    "Oracle Fusion Cloud ERP":                 "oracle_errors.md",
    "Oracle NetSuite":                         "oracle_errors.md",
    "Oracle JD Edwards":                       "oracle_errors.md",
    "Oracle PeopleSoft":                       "oracle_errors.md",
    # Other tier-1 / tier-2 ERP
    "Workday":                                 "workday_errors.md",
    "Epicor ERP":                              "epicor_infor_sage_ifs_errors.md",
    "Infor CloudSuite":                        "epicor_infor_sage_ifs_errors.md",
    "Sage Intacct":                            "epicor_infor_sage_ifs_errors.md",
    "IFS Cloud":                               "epicor_infor_sage_ifs_errors.md",
    # Additional ERPs
    "Unit4":                                   "other_erp_errors.md",
    "Acumatica":                               "other_erp_errors.md",
    "SYSPRO":                                  "other_erp_errors.md",
    "Odoo":                                    "other_erp_errors.md",
    "Microsoft Dynamics GP":                   "other_erp_errors.md",
    "Zoho ERP":                                "other_erp_errors.md",
}

_error_cache: dict[str, list] = {}


def _load_errors_from_md(filepath: Path) -> list:
    """Parse error table rows from a markdown file."""
    if not filepath.exists():
        return []

    errors = []
    content = filepath.read_text(encoding="utf-8")
    current_section = ""
    current_module  = ""

    for line in content.splitlines():
        # Track section headings
        if line.startswith("## "):
            current_section = line.lstrip("# ").strip()
        elif line.startswith("### "):
            current_module = line.lstrip("# ").strip()

        # Parse table rows (skip header / divider rows)
        if line.startswith("|") and "|" in line[1:]:
            cells = [c.strip() for c in line.strip("|").split("|")]
            # Skip header rows (contain "Error Code" or "Error / Validation") and divider rows
            if len(cells) >= 3 and not any(h in cells[0] for h in ["Error Code", "Error /", "---", "Message"]):
                # Some tables have 3 cols (Workday style), some 4 cols (standard)
                if len(cells) == 3:
                    code, plain, solution = cells[0], cells[1], cells[2]
                    message = plain
                elif len(cells) >= 4:
                    code, message, plain, solution = cells[0], cells[1], cells[2], cells[3]
                else:
                    continue

                if code and plain and solution and not code.startswith("-"):
                    errors.append({
                        "code":          code,
                        "message":       message,
                        "plain_english": plain,
                        "solution":      solution,
                        "section":       current_section,
                        "module":        current_module,
                    })
    return errors


def _get_errors_for_erp(erp_system: str) -> list:
    """Load and cache error entries for a given ERP."""
    if erp_system in _error_cache:
        return _error_cache[erp_system]

    filename = ERP_ERROR_FILES.get(erp_system, "")
    if not filename:
        return []

    filepath = KB_ERRORS_DIR / filename
    errors   = _load_errors_from_md(filepath)
    _error_cache[erp_system] = errors
    return errors


def _get_all_errors() -> list:
    """Load errors for all ERPs with erp_system label attached."""
    all_errors = []
    seen_files: set = set()
    for erp, filename in ERP_ERROR_FILES.items():
        if filename in seen_files:
            continue
        seen_files.add(filename)
        filepath = KB_ERRORS_DIR / filename
        errors   = _load_errors_from_md(filepath)
        # Tag with ERP names that share this file
        erps_for_file = [e for e, f in ERP_ERROR_FILES.items() if f == filename]
        for err in errors:
            err["erp_systems"] = erps_for_file
        all_errors.extend(errors)
    return all_errors


def search_errors(query: str, erp_system: str = "", limit: int = 20) -> dict:
    """
    Search error knowledge base for matching errors.

    Args:
        query:      Error code, message text, or keyword
        erp_system: Limit search to one ERP (optional)
        limit:      Max results to return

    Returns:
        dict with 'results' list and 'total' count
    """
    query_lower = query.lower().strip()

    if erp_system:
        candidates = _get_errors_for_erp(erp_system)
        for c in candidates:
            c.setdefault("erp_systems", [erp_system])
    else:
        candidates = _get_all_errors()

    matches = []
    for err in candidates:
        # Score by relevance
        score = 0
        code_lower    = err.get("code", "").lower()
        msg_lower     = err.get("message", "").lower()
        plain_lower   = err.get("plain_english", "").lower()
        sol_lower     = err.get("solution", "").lower()
        module_lower  = err.get("module", "").lower()

        if query_lower in code_lower:
            score += 10  # Exact code match
        if query_lower == code_lower:
            score += 20  # Perfect code match
        if query_lower in msg_lower:
            score += 5
        if query_lower in plain_lower:
            score += 3
        if query_lower in sol_lower:
            score += 2
        if query_lower in module_lower:
            score += 1

        # Word-level matching for multi-word queries
        query_words = query_lower.split()
        if len(query_words) > 1:
            all_text = f"{code_lower} {msg_lower} {plain_lower} {sol_lower}"
            word_hits = sum(1 for w in query_words if w in all_text)
            score += word_hits

        if score > 0:
            matches.append({**err, "_score": score})

    matches.sort(key=lambda x: x["_score"], reverse=True)
    results = [{k: v for k, v in m.items() if k != "_score"} for m in matches[:limit]]

    return {"results": results, "total": len(matches), "query": query}


def get_errors_by_module(erp_system: str, module: str = "") -> dict:
    """Return all errors for a given ERP, optionally filtered by module."""
    errors = _get_errors_for_erp(erp_system)
    if module:
        module_lower = module.lower()
        errors = [e for e in errors if module_lower in e.get("module", "").lower()
                                    or module_lower in e.get("section", "").lower()]
    # Group by module
    grouped: dict = {}
    for err in errors:
        mod = err.get("module") or err.get("section") or "General"
        grouped.setdefault(mod, []).append(err)

    return {
        "erp_system": erp_system,
        "module_filter": module,
        "total_errors": len(errors),
        "modules": grouped,
    }


def get_all_modules(erp_system: str) -> list:
    """List all modules/sections that have error entries for this ERP."""
    errors = _get_errors_for_erp(erp_system)
    seen = set()
    modules = []
    for err in errors:
        key = err.get("module") or err.get("section") or "General"
        if key not in seen:
            seen.add(key)
            modules.append(key)
    return modules


def ai_lookup_error(error_code: str, erp_system: str, context: str = "") -> dict:
    """
    Explain an error code not found in the local KB.
    Uses Groq (ultra-fast) when available, falls back to Claude.
    """
    prompt = f"""You are an expert {erp_system} consultant. A user has encountered this error:

ERROR CODE / MESSAGE: {error_code}
ERP SYSTEM: {erp_system}
ADDITIONAL CONTEXT: {context or 'None provided'}

Explain this error in plain English (what caused it) and provide a step-by-step solution.
Return ONLY valid JSON:

{{
  "code":          "{error_code}",
  "erp_system":   "{erp_system}",
  "module":        "...",
  "plain_english": "One sentence explaining what caused the error in plain language",
  "root_causes":   ["...", "..."],
  "solution":      "Step-by-step solution",
  "solution_steps": ["Step 1: ...", "Step 2: ...", "Step 3: ..."],
  "prevention":    "How to prevent this in future",
  "documentation_reference": "..."
}}"""

    # Try Groq first (ultra-fast), fall back to Claude
    try:
        from tools.providers import call_for_task, is_available as _prov_avail
        _use_provider = True
    except ImportError:
        try:
            from providers import call_for_task, is_available as _prov_avail
            _use_provider = True
        except ImportError:
            _use_provider = False

    if _use_provider:
        try:
            text, used = call_for_task("error_lookup", prompt, max_tokens=1024)
            start = text.find('{'); end = text.rfind('}') + 1
            result = json.loads(text[start:end])
            result["source"] = f"ai_generated_{used}"
            return result
        except Exception:
            pass  # fall through to Claude

    # Claude fallback
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key or api_key == "your_api_key_here":
        return {
            "code":          error_code,
            "erp_system":    erp_system,
            "plain_english": "AI lookup requires ANTHROPIC_API_KEY or a provider key to be configured.",
            "solution":      "Add your Anthropic API key (or Groq/OpenRouter key) to the .env file.",
            "source":        "local_fallback",
        }

    client = anthropic.Anthropic(api_key=api_key)

    try:
        message = client.messages.create(
            model=os.environ.get("CLAUDE_MODEL", "claude-opus-4-8"),
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )
        text = message.content[0].text
        start  = text.find('{')
        end    = text.rfind('}') + 1
        result = json.loads(text[start:end])
        result["source"] = "ai_generated"
        return result
    except Exception as exc:
        return {
            "code":          error_code,
            "erp_system":    erp_system,
            "plain_english": f"Could not resolve via AI: {exc}",
            "solution":      "Check the ERP vendor documentation or support portal.",
            "source":        "error",
        }
