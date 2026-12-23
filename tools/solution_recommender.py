"""
Solution Recommender Engine — ERP Implementation Specialist App
Implements the FIX SOR APP logic: scores business requirements against
ERP OOB capabilities and recommends the optimal functional + technical
solution approach for each ERP system.
"""

import os
import json
import anthropic
from pathlib import Path
try:
    from tools.ai_generator import load_knowledge, build_system_prompt, ERP_FILE_MAP
except ImportError:
    from ai_generator import load_knowledge, build_system_prompt, ERP_FILE_MAP

# ─────────────────────────────────────────────────────────────────────────────
# Scoring weights (0-100 per dimension)
# ─────────────────────────────────────────────────────────────────────────────
WEIGHT_OOB_FIT        = 0.35  # How much OOB covers without customisation
WEIGHT_IMPL_SPEED     = 0.15  # Vendor accelerator / deployment timeline
WEIGHT_TCO            = 0.20  # Total cost of ownership relative to company size
WEIGHT_INDUSTRY_FIT   = 0.15  # Industry-specific depth
WEIGHT_SCALABILITY    = 0.10  # Growth / multi-entity capacity
WEIGHT_INTEGRATION    = 0.05  # Native integration ecosystem

COMPANY_SIZE_SCORES = {
    # (oob_fit, impl_speed, tco, scalability) — relative starting weights per ERP
    "Startup (< 50 employees)": {
        "Oracle NetSuite":                         (80, 75, 85, 70),
        "Sage Intacct / Sage X3":                  (78, 80, 88, 65),
        "Microsoft Dynamics 365 Business Central": (75, 78, 80, 72),
        "Epicor ERP":                              (60, 65, 65, 60),
        "Workday":                                 (55, 60, 50, 75),
        "Infor CloudSuite":                        (55, 55, 55, 65),
        "Microsoft Dynamics 365 F&O":              (60, 60, 55, 70),
        "Oracle Fusion Cloud ERP":                 (55, 55, 50, 75),
        "SAP S/4HANA":                             (50, 50, 45, 80),
        "IFS Cloud":                               (55, 55, 58, 65),
    },
    "SMB (50 - 500 employees)": {
        "Microsoft Dynamics 365 Business Central": (82, 82, 80, 78),
        "Oracle NetSuite":                         (80, 78, 78, 75),
        "Sage Intacct / Sage X3":                  (78, 78, 80, 70),
        "Epicor ERP":                              (72, 70, 72, 68),
        "Infor CloudSuite":                        (70, 68, 70, 72),
        "IFS Cloud":                               (68, 65, 68, 70),
        "Microsoft Dynamics 365 F&O":              (72, 70, 68, 78),
        "Workday":                                 (65, 65, 62, 80),
        "Oracle Fusion Cloud ERP":                 (65, 62, 60, 78),
        "SAP S/4HANA":                             (62, 60, 58, 82),
    },
    "Mid-Market (500 - 5000 employees)": {
        "Microsoft Dynamics 365 F&O":              (82, 78, 75, 82),
        "SAP S/4HANA":                             (80, 75, 70, 88),
        "Oracle Fusion Cloud ERP":                 (80, 76, 72, 85),
        "Workday":                                 (78, 75, 72, 82),
        "Oracle NetSuite":                         (74, 76, 78, 76),
        "IFS Cloud":                               (76, 72, 74, 78),
        "Infor CloudSuite":                        (74, 70, 72, 75),
        "Microsoft Dynamics 365 Business Central": (72, 75, 76, 72),
        "Epicor ERP":                              (70, 68, 70, 68),
        "Sage Intacct / Sage X3":                  (68, 70, 72, 65),
    },
    "Enterprise (5000+ employees)": {
        "SAP S/4HANA":                             (85, 68, 65, 95),
        "Oracle Fusion Cloud ERP":                 (83, 70, 67, 92),
        "Workday":                                 (80, 72, 68, 90),
        "Microsoft Dynamics 365 F&O":              (80, 72, 70, 88),
        "IFS Cloud":                               (78, 68, 70, 82),
        "Infor CloudSuite":                        (75, 65, 68, 78),
        "Oracle NetSuite":                         (70, 72, 74, 72),
        "Microsoft Dynamics 365 Business Central": (65, 70, 72, 65),
        "Epicor ERP":                              (65, 62, 65, 62),
        "Sage Intacct / Sage X3":                  (60, 65, 68, 60),
    },
}

INDUSTRY_FIT = {
    "Manufacturing": {
        "SAP S/4HANA": 95, "Epicor ERP": 92, "Infor CloudSuite": 90,
        "IFS Cloud": 88, "Microsoft Dynamics 365 F&O": 82,
        "Oracle Fusion Cloud ERP": 78, "Microsoft Dynamics 365 Business Central": 75,
        "Oracle NetSuite": 72, "Workday": 65, "Sage Intacct / Sage X3": 68,
    },
    "Distribution / Wholesale": {
        "Oracle NetSuite": 90, "Microsoft Dynamics 365 F&O": 88,
        "Epicor ERP": 85, "SAP S/4HANA": 82,
        "Microsoft Dynamics 365 Business Central": 82, "Infor CloudSuite": 80,
        "IFS Cloud": 72, "Oracle Fusion Cloud ERP": 75,
        "Sage Intacct / Sage X3": 70, "Workday": 60,
    },
    "Retail / eCommerce": {
        "Oracle NetSuite": 88, "Microsoft Dynamics 365 F&O": 85,
        "SAP S/4HANA": 82, "Microsoft Dynamics 365 Business Central": 80,
        "Epicor ERP": 72, "Oracle Fusion Cloud ERP": 75,
        "Infor CloudSuite": 70, "Workday": 65,
        "IFS Cloud": 60, "Sage Intacct / Sage X3": 70,
    },
    "Professional Services": {
        "Workday": 92, "Oracle Fusion Cloud ERP": 88,
        "Microsoft Dynamics 365 F&O": 85, "SAP S/4HANA": 82,
        "Oracle NetSuite": 82, "Sage Intacct / Sage X3": 80,
        "Microsoft Dynamics 365 Business Central": 78, "IFS Cloud": 75,
        "Infor CloudSuite": 68, "Epicor ERP": 60,
    },
    "Healthcare / Life Sciences": {
        "Workday": 90, "Oracle Fusion Cloud ERP": 88, "SAP S/4HANA": 85,
        "Infor CloudSuite": 82, "Microsoft Dynamics 365 F&O": 78,
        "IFS Cloud": 75, "Oracle NetSuite": 72,
        "Microsoft Dynamics 365 Business Central": 65,
        "Epicor ERP": 62, "Sage Intacct / Sage X3": 65,
    },
    "Nonprofit / Education": {
        "Sage Intacct / Sage X3": 92, "Oracle NetSuite": 85,
        "Microsoft Dynamics 365 Business Central": 80, "Workday": 82,
        "Microsoft Dynamics 365 F&O": 72, "Oracle Fusion Cloud ERP": 70,
        "SAP S/4HANA": 65, "Infor CloudSuite": 62,
        "IFS Cloud": 58, "Epicor ERP": 55,
    },
    "Construction / Engineering": {
        "IFS Cloud": 92, "SAP S/4HANA": 85, "Oracle Fusion Cloud ERP": 82,
        "Microsoft Dynamics 365 F&O": 80, "Infor CloudSuite": 78,
        "Epicor ERP": 72, "Microsoft Dynamics 365 Business Central": 70,
        "Oracle NetSuite": 68, "Workday": 65, "Sage Intacct / Sage X3": 62,
    },
    "Aerospace & Defense": {
        "IFS Cloud": 95, "SAP S/4HANA": 90, "Oracle Fusion Cloud ERP": 82,
        "Infor CloudSuite": 82, "Microsoft Dynamics 365 F&O": 75,
        "Epicor ERP": 72, "Workday": 65,
        "Oracle NetSuite": 60, "Microsoft Dynamics 365 Business Central": 58,
        "Sage Intacct / Sage X3": 55,
    },
    "Energy / Utilities": {
        "IFS Cloud": 92, "SAP S/4HANA": 90, "Oracle Fusion Cloud ERP": 82,
        "Infor CloudSuite": 80, "Microsoft Dynamics 365 F&O": 72,
        "Workday": 68, "Epicor ERP": 65,
        "Oracle NetSuite": 62, "Microsoft Dynamics 365 Business Central": 58,
        "Sage Intacct / Sage X3": 60,
    },
    "Financial Services": {
        "SAP S/4HANA": 88, "Oracle Fusion Cloud ERP": 90, "Workday": 85,
        "Microsoft Dynamics 365 F&O": 80, "Oracle NetSuite": 72,
        "Sage Intacct / Sage X3": 75, "Microsoft Dynamics 365 Business Central": 68,
        "IFS Cloud": 65, "Infor CloudSuite": 65, "Epicor ERP": 55,
    },
}

INTEGRATION_ECOSYSTEM = {
    "SAP S/4HANA": 90,
    "Oracle Fusion Cloud ERP": 88,
    "Microsoft Dynamics 365 F&O": 88,
    "Workday": 85,
    "Oracle NetSuite": 82,
    "Microsoft Dynamics 365 Business Central": 82,
    "Infor CloudSuite": 75,
    "IFS Cloud": 72,
    "Epicor ERP": 68,
    "Sage Intacct / Sage X3": 70,
}

ALL_ERPS = list(ERP_FILE_MAP.keys())


def _score_erp(erp: str, company_size: str, industry: str) -> dict:
    """Compute a weighted total score for one ERP given size + industry."""
    size_data = COMPANY_SIZE_SCORES.get(company_size, COMPANY_SIZE_SCORES["SMB (50 - 500 employees)"])
    oob, speed, tco, scale = size_data.get(erp, (60, 60, 60, 65))
    industry_score = INDUSTRY_FIT.get(industry, {}).get(erp, 65)
    integration = INTEGRATION_ECOSYSTEM.get(erp, 70)

    total = (
        oob         * WEIGHT_OOB_FIT
        + speed     * WEIGHT_IMPL_SPEED
        + tco       * WEIGHT_TCO
        + industry_score * WEIGHT_INDUSTRY_FIT
        + scale     * WEIGHT_SCALABILITY
        + integration * WEIGHT_INTEGRATION
    )
    return {
        "erp": erp,
        "total_score": round(total, 1),
        "breakdown": {
            "oob_fit":       oob,
            "impl_speed":    speed,
            "tco":           tco,
            "industry_fit":  industry_score,
            "scalability":   scale,
            "integration":   integration,
        },
    }


def rank_erp_systems(company_size: str, industry: str,
                     selected_modules: list = None) -> list:
    """
    Rank all 10 ERP systems for a given company size and industry.
    Returns list sorted by total_score descending.
    """
    scores = [_score_erp(erp, company_size, industry) for erp in ALL_ERPS]
    scores.sort(key=lambda x: x["total_score"], reverse=True)

    # Add rank
    for i, item in enumerate(scores, 1):
        item["rank"] = i
        item["recommendation_tier"] = (
            "Highly Recommended" if i <= 2
            else "Recommended" if i <= 4
            else "Consider" if i <= 7
            else "Not Recommended for Profile"
        )
    return scores


def generate_solution_recommendation(
    business_process: str,
    erp_system: str,
    modules: list,
    company_name: str,
    company_size: str,
    industry: str,
    all_erps_ranking: list = None,
) -> dict:
    """
    Use Claude to produce a deep functional + technical solution recommendation
    for the selected ERP, grounded in OOB knowledge and the scoring data.
    """
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    # Get scores for the selected ERP
    score_data = _score_erp(erp_system, company_size, industry)
    ranking = all_erps_ranking or rank_erp_systems(company_size, industry, modules)
    erp_rank = next((r["rank"] for r in ranking if r["erp"] == erp_system), "N/A")

    prompt = f"""You are an expert ERP Solution Architect. Analyse the business requirements below
and produce a detailed FUNCTIONAL and TECHNICAL solution recommendation for {erp_system}.

━━ INPUT ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Company:       {company_name}
Industry:      {industry}
Company Size:  {company_size}
ERP Selected:  {erp_system}  (Ranked #{erp_rank} of 10 for this profile)
Modules:       {', '.join(modules)}
OOB Fit Score: {score_data['breakdown']['oob_fit']}/100
Industry Fit:  {score_data['breakdown']['industry_fit']}/100
TCO Score:     {score_data['breakdown']['tco']}/100

BUSINESS PROCESS / REQUIREMENTS:
{business_process}
━━ END INPUT ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Return ONLY valid JSON with the following structure:

{{
  "erp_system": "{erp_system}",
  "overall_recommendation": {{
    "approach": "Standard OOB | OOB + Config | OOB + Extensions | Heavily Customised",
    "fit_summary": "...",
    "oob_coverage_percentage": 0,
    "confidence": "High | Medium | Low",
    "key_strengths": ["...", "..."],
    "key_risks": ["...", "..."]
  }},
  "functional_solution": {{
    "approach_description": "...",
    "oob_processes_covered": [
      {{
        "process": "...",
        "oob_feature": "...",
        "configuration_required": "...",
        "effort": "Low | Medium | High"
      }}
    ],
    "gaps_requiring_extension": [
      {{
        "gap": "...",
        "recommended_solution": "...",
        "development_type": "Configuration | RICEFW | ISV | Workaround",
        "estimated_effort_days": 0,
        "priority": "Must Have | Should Have | Could Have"
      }}
    ],
    "recommended_modules_config": [
      {{
        "module": "...",
        "oob_activation": "...",
        "key_config_steps": ["...", "..."],
        "standard_roles_to_assign": ["...", "..."]
      }}
    ]
  }},
  "technical_solution": {{
    "architecture_recommendation": "...",
    "deployment_model": "Cloud | Hybrid | On-Premise",
    "integration_approach": "...",
    "custom_development_stack": "...",
    "data_migration_approach": {{
      "methodology": "...",
      "tools": ["...", "..."],
      "sequence": ["1. ...", "2. ...", "3. ..."],
      "estimated_duration_weeks": 0
    }},
    "extensions_required": [
      {{
        "id": "EXT-001",
        "name": "...",
        "type": "Report | Interface | Enhancement | Form | Workflow",
        "technology": "...",
        "oob_gap_addressed": "...",
        "estimated_effort_days": 0
      }}
    ],
    "security_architecture": {{
      "roles_to_configure": ["...", "..."],
      "sod_controls": ["...", "..."],
      "authentication_method": "..."
    }}
  }},
  "implementation_roadmap": {{
    "methodology": "...",
    "total_duration_weeks": 0,
    "phases": [
      {{
        "phase": "...",
        "duration_weeks": 0,
        "key_activities": ["...", "..."],
        "deliverables": ["...", "..."],
        "milestones": ["...", "..."]
      }}
    ],
    "critical_success_factors": ["...", "..."],
    "resource_requirements": [
      {{"role": "...", "count": 0, "phase": "...", "notes": "..."}}
    ]
  }},
  "cost_benefit_analysis": {{
    "estimated_implementation_cost_range": "...",
    "estimated_annual_license_range": "...",
    "roi_timeline_months": 0,
    "key_benefits": ["...", "..."],
    "cost_drivers": ["...", "..."]
  }},
  "alternative_erp_comparison": [
    {{
      "erp": "...",
      "rank": 0,
      "total_score": 0,
      "why_ranked_here": "...",
      "best_for": "..."
    }}
  ]
}}

Use EXACT OOB terminology, transaction codes, menu paths, and account numbers from your knowledge base.
The alternative_erp_comparison should include the top 5 ranked ERPs from this scoring context:
{json.dumps([{"erp": r["erp"], "rank": r["rank"], "total_score": r["total_score"],
               "tier": r["recommendation_tier"]} for r in (ranking or [])[:5]], indent=2)}

Return only valid JSON."""

    # Use OpenRouter (multi-model routing) if available, else Claude
    _used_provider = "claude"
    try:
        from tools.providers import call, is_available as _prov_avail
        _prov_ok = True
    except ImportError:
        try:
            from providers import call, is_available as _prov_avail
            _prov_ok = True
        except ImportError:
            _prov_ok = False

    response_text = ""
    if _prov_ok and _prov_avail("openrouter"):
        try:
            response_text = call(
                "openrouter", prompt,
                system=build_system_prompt(erp_system, modules, company_size),
                max_tokens=8192,
            )
            _used_provider = "openrouter"
        except Exception:
            response_text = ""

    if not response_text:
        message = client.messages.create(
            model=os.environ.get("CLAUDE_MODEL", "claude-opus-4-8"),
            max_tokens=8192,
            system=build_system_prompt(erp_system, modules, company_size),
            messages=[{"role": "user", "content": prompt}]
        )
        response_text = message.content[0].text

    try:
        start = response_text.find('{')
        end = response_text.rfind('}') + 1
        result = json.loads(response_text[start:end])
    except (json.JSONDecodeError, ValueError):
        result = {"raw_content": response_text, "error": "JSON parsing failed"}

    result["scoring"] = score_data
    result["full_erp_ranking"] = ranking
    result["generated_by"] = _used_provider
    return result


def generate_erp_comparison_matrix(
    company_size: str, industry: str, modules: list,
    company_name: str, business_process: str
) -> dict:
    """
    Generate a full ERP comparison matrix for all 10 systems.
    Returns structured data for rendering in Word or Excel.
    """
    ranking = rank_erp_systems(company_size, industry, modules)
    top3 = [r["erp"] for r in ranking[:3]]

    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    prompt = f"""You are an ERP Selection Consultant preparing a vendor comparison matrix.

Company: {company_name}
Industry: {industry}
Size: {company_size}
Modules Required: {', '.join(modules)}

Business Context:
{business_process}

ERP Rankings (algorithmic):
{json.dumps([{"rank": r["rank"], "erp": r["erp"], "score": r["total_score"], "tier": r["recommendation_tier"]} for r in ranking], indent=2)}

Top 3 recommended: {', '.join(top3)}

Generate a comprehensive ERP comparison matrix as JSON:

{{
  "matrix_title": "ERP System Comparison Matrix",
  "company": "{company_name}",
  "recommended_erp": "{top3[0] if top3 else 'TBD'}",
  "evaluation_criteria": [
    {{
      "criterion": "...",
      "weight": "...",
      "erp_scores": {{
        "SAP S/4HANA": {{"score": 0, "notes": "..."}},
        "Microsoft Dynamics 365 F&O": {{"score": 0, "notes": "..."}},
        "Microsoft Dynamics 365 Business Central": {{"score": 0, "notes": "..."}},
        "Oracle Fusion Cloud ERP": {{"score": 0, "notes": "..."}},
        "Workday": {{"score": 0, "notes": "..."}},
        "Oracle NetSuite": {{"score": 0, "notes": "..."}},
        "Infor CloudSuite": {{"score": 0, "notes": "..."}},
        "Epicor ERP": {{"score": 0, "notes": "..."}},
        "Sage Intacct / Sage X3": {{"score": 0, "notes": "..."}},
        "IFS Cloud": {{"score": 0, "notes": "..."}}
      }}
    }}
  ],
  "summary_by_erp": [
    {{
      "erp": "...",
      "rank": 0,
      "total_weighted_score": 0,
      "recommendation": "...",
      "best_fit_profile": "...",
      "implementation_timeline": "...",
      "license_model": "...",
      "strengths": ["...", "..."],
      "weaknesses": ["...", "..."],
      "ideal_for": "..."
    }}
  ],
  "final_recommendation": {{
    "selected_erp": "...",
    "rationale": "...",
    "next_steps": ["...", "..."]
  }}
}}

Include at least 10 weighted evaluation criteria. Return only valid JSON."""

    _system_matrix = """You are a Senior ERP Selection Consultant with 20+ years experience.
You have evaluated hundreds of ERP implementations across all major vendors.
Use specific, factual information about each ERP system's capabilities."""

    # Use Mistral (EU-hosted, GDPR-compliant) for ERP comparison if available
    _used_provider = "claude"
    try:
        from tools.providers import call, is_available as _prov_avail
        _prov_ok = True
    except ImportError:
        try:
            from providers import call, is_available as _prov_avail
            _prov_ok = True
        except ImportError:
            _prov_ok = False

    response_text = ""
    if _prov_ok and _prov_avail("mistral"):
        try:
            response_text = call(
                "mistral", prompt,
                system=_system_matrix,
                max_tokens=8192,
            )
            _used_provider = "mistral"
        except Exception:
            response_text = ""

    if not response_text:
        message = client.messages.create(
            model=os.environ.get("CLAUDE_MODEL", "claude-opus-4-8"),
            max_tokens=8192,
            system=_system_matrix,
            messages=[{"role": "user", "content": prompt}]
        )
        response_text = message.content[0].text

    try:
        start = response_text.find('{')
        end = response_text.rfind('}') + 1
        result = json.loads(response_text[start:end])
    except (json.JSONDecodeError, ValueError):
        result = {"raw_content": response_text, "error": "JSON parsing failed"}

    result["algorithmic_ranking"] = ranking
    result["generated_by"] = _used_provider
    return result
