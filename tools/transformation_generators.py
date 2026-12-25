"""
Transformation Document Generators — ERP Specialist
45 generators covering all phases of an ERP transformation project lifecycle:
Discovery → Governance → Design → Build/Test → Data → Change → Go-Live → Post Go-Live → Commercial → Security
"""

from tools.ai_generator import (
    _call_claude, _extract_json, build_system_prompt, _get_oob_context,
)


# ── Discovery & Strategy ──────────────────────────────────────────────────────

def generate_business_case(business_process: str, erp_system: str, modules: list,
                           company_name: str, company_size: str, industry: str) -> dict:
    """Business Case — ROI, TCO, NPV, payback, strategic fit."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a comprehensive Business Case document for a {erp_system} ERP transformation.

COMPANY: {company_name} | INDUSTRY: {industry} | SIZE: {company_size}
ERP: {erp_system} | MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1500] if oob else ''}

Include quantified ROI analysis, 5-year TCO breakdown, NPV, payback period, strategic alignment assessment,
current-state pain points with cost impact, risk summary, and go/no-go recommendation.
Reference {erp_system}-specific licensing and implementation cost benchmarks.

Return structured JSON:
{{
  "document_title": "Business Case: {erp_system} Transformation",
  "sections": {{
    "executive_summary": "string — 3-paragraph board-ready summary",
    "strategic_drivers": ["list of 6-8 strategic reasons for transformation"],
    "current_state_analysis": {{
      "pain_points": [{{"area": "", "issue": "", "annual_cost_impact": ""}}],
      "total_annual_pain_cost": ""
    }},
    "proposed_solution": {{
      "erp_system": "",
      "deployment_model": "",
      "modules_in_scope": [],
      "implementation_partner_profile": ""
    }},
    "financial_analysis": {{
      "implementation_cost": {{"software_licences": "", "implementation_services": "", "infrastructure": "", "training": "", "total": ""}},
      "annual_running_cost": "",
      "five_year_tco": "",
      "annual_benefits": [{{"benefit": "", "value": "", "realisation_year": ""}}],
      "total_benefits_5yr": "",
      "npv": "",
      "irr": "",
      "payback_period_months": 0
    }},
    "risk_summary": [{{"risk": "", "probability": "", "impact": "", "mitigation": ""}}],
    "strategic_alignment": [{{"strategic_objective": "", "how_erp_supports": ""}}],
    "recommendation": "string — go/no-go with rationale",
    "approval_requested": "string — amount and decision needed"
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_vendor_evaluation(business_process: str, erp_system: str, modules: list,
                               company_name: str, company_size: str, industry: str) -> dict:
    """Vendor Evaluation Report — scoring matrix, demo findings, recommendation."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a Vendor Evaluation and Selection Report for {company_name}'s ERP selection process.

INDUSTRY: {industry} | SIZE: {company_size} | RECOMMENDED: {erp_system}
MODULES EVALUATED: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1200] if oob else ''}

Include evaluation methodology, 5-vendor shortlist with weighted scoring (functional fit 30%, technical 25%,
commercial 20%, vendor viability 15%, support 10%), demo findings, reference check results, total cost comparison,
and final recommendation with rationale. Reference specific {erp_system} differentiators.

Return structured JSON:
{{
  "document_title": "ERP Vendor Evaluation and Selection Report",
  "sections": {{
    "methodology": "string — evaluation approach, timeline, participants",
    "evaluation_criteria": [{{"criterion": "", "weight_pct": 0, "rationale": ""}}],
    "vendor_longlist": ["list of 8-10 vendors initially considered"],
    "shortlisted_vendors": ["list of 4-5 shortlisted"],
    "scoring_matrix": [{{"vendor": "", "functional_fit": 0, "technical": 0, "commercial": 0, "viability": 0, "support": 0, "weighted_total": 0}}],
    "demo_findings": [{{"vendor": "", "strengths": [], "weaknesses": [], "standout_features": []}}],
    "total_cost_comparison": [{{"vendor": "", "year1_cost": "", "5yr_tco": "", "per_user_per_month": ""}}],
    "reference_checks": [{{"vendor": "", "reference_customer": "", "industry": "", "feedback_summary": "", "rating": ""}}],
    "functional_gap_summary": [{{"vendor": "", "module": "", "gap": "", "workaround": ""}}],
    "recommendation": {{
      "selected_vendor": "",
      "rationale": "string — 3-5 sentences",
      "key_differentiators": [],
      "negotiation_points": []
    }}
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_as_is_assessment(business_process: str, erp_system: str, modules: list,
                              company_name: str, company_size: str, industry: str) -> dict:
    """As-Is Assessment — current state processes, pain points, system landscape."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a Current State (As-Is) Assessment Report for {company_name} prior to {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES IN SCOPE: {', '.join(modules)}
CONTEXT: {business_process}

Document the current process landscape, system inventory, data quality assessment, integration complexity,
key pain points with business impact, process efficiency metrics, and quick wins.
Provide a transformation readiness score (1-10) with rationale per dimension.

Return structured JSON:
{{
  "document_title": "As-Is Current State Assessment",
  "sections": {{
    "scope_and_methodology": "string",
    "system_landscape": [{{"system_name": "", "function": "", "age_years": 0, "integration_count": 0, "retire_replace": ""}}],
    "process_assessment": [{{"module": "", "process": "", "current_system": "", "pain_points": [], "manual_steps": 0, "efficiency_score": 0, "annual_hours_wasted": 0}}],
    "data_quality_assessment": [{{"data_domain": "", "completeness_pct": 0, "accuracy_pct": 0, "issues_found": [], "cleansing_effort_days": 0}}],
    "integration_landscape": [{{"source": "", "target": "", "method": "", "frequency": "", "complexity": "", "risk": ""}}],
    "key_pain_points": [{{"area": "", "pain_point": "", "root_cause": "", "business_impact": "", "annual_cost_estimate": ""}}],
    "process_metrics": [{{"process": "", "current_cycle_time": "", "error_rate_pct": 0, "automation_pct": 0, "benchmark_cycle_time": ""}}],
    "quick_wins": [{{"opportunity": "", "effort": "", "benefit": "", "timeline_weeks": 0}}],
    "transformation_readiness": {{
      "overall_score": 0,
      "dimensions": [{{"dimension": "", "score": 0, "rationale": ""}}],
      "readiness_summary": "string"
    }}
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_to_be_process_design(business_process: str, erp_system: str, modules: list,
                                  company_name: str, company_size: str, industry: str) -> dict:
    """To-Be Process Design — future state processes, improvements, KPI targets."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a To-Be Future State Process Design document for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1500] if oob else ''}

Design future state processes leveraging {erp_system} OOB capabilities. For each process document:
steps eliminated, automation introduced, {erp_system}-specific features used, KPI improvements,
and transition approach. Reference specific {erp_system} transaction codes / menu paths.

Return structured JSON:
{{
  "document_title": "To-Be Future State Process Design",
  "sections": {{
    "design_principles": ["list of 6-8 guiding principles"],
    "process_designs": [{{
      "module": "",
      "process_name": "",
      "process_id": "",
      "current_steps": 0,
      "future_steps": 0,
      "steps_eliminated": [],
      "automation_points": [],
      "erp_features_used": [],
      "config_required": [],
      "customisation_required": [],
      "kpi_improvements": [{{"kpi": "", "current": "", "target": ""}}],
      "narrative": "string — paragraph describing the redesigned process"
    }}],
    "capability_gaps_addressed": [{{"gap": "", "erp_solution": "", "classification": "Standard Config|Extension|Custom"}}],
    "transformation_roadmap": [{{"phase": "", "modules": [], "timeline": "", "key_milestones": []}}],
    "kpi_summary_dashboard": [{{"kpi": "", "module": "", "current": "", "target_12m": "", "target_24m": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_stakeholder_register(business_process: str, erp_system: str, modules: list,
                                  company_name: str, company_size: str, industry: str) -> dict:
    """Stakeholder Register — influence/interest matrix, engagement strategy."""
    prompt = f"""Generate a comprehensive Stakeholder Register and Engagement Plan for {company_name}'s {erp_system} ERP transformation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Include C-suite, business owners, end users, IT, finance, and third-party stakeholders.
Classify each by influence (H/M/L) and interest (H/M/L). Provide tailored engagement strategy,
communication preferences, change readiness level, and risk of resistance.

Return structured JSON:
{{
  "document_title": "Stakeholder Register and Engagement Plan",
  "sections": {{
    "stakeholder_register": [{{
      "id": "",
      "name": "",
      "title": "",
      "department": "",
      "influence": "High|Medium|Low",
      "interest": "High|Medium|Low",
      "impact_level": "Champion|Supporter|Neutral|Resistor",
      "change_readiness": "High|Medium|Low",
      "key_concerns": [],
      "motivators": [],
      "communication_preference": "",
      "engagement_actions": [],
      "owner": "",
      "review_frequency": ""
    }}],
    "influence_interest_grid": {{
      "manage_closely": ["list of stakeholder names"],
      "keep_satisfied": [],
      "keep_informed": [],
      "monitor": []
    }},
    "resistance_risks": [{{"stakeholder": "", "risk": "", "mitigation": "", "escalation_path": ""}}],
    "executive_sponsor_strategy": "string — how to leverage exec sponsorship",
    "champion_network_plan": "string — super user / change champion recruitment approach"
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


# ── Project Governance ────────────────────────────────────────────────────────

def generate_project_management_plan(business_process: str, erp_system: str, modules: list,
                                     company_name: str, company_size: str, industry: str) -> dict:
    """Project Management Plan — methodology, governance, escalation, change control."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a full Project Management Plan for {company_name}'s {erp_system} transformation project.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1000] if oob else ''}

Cover: PM methodology (align with {erp_system} vendor methodology), governance structure, decision-making framework,
escalation paths, communication protocols, quality management, scope management, change control process, and risk management approach.

Return structured JSON:
{{
  "document_title": "Project Management Plan",
  "sections": {{
    "project_overview": {{"objective": "", "scope_summary": "", "timeline": "", "budget_range": ""}},
    "methodology": {{"approach": "", "phases": [], "vendor_methodology": "", "agile_elements": ""}},
    "governance_structure": {{
      "steering_committee": [{{"role": "", "name_placeholder": "", "responsibility": ""}}],
      "project_board": [],
      "workstream_leads": []
    }},
    "decision_framework": [{{"decision_type": "", "decision_maker": "", "escalation_to": "", "timeline_days": 0}}],
    "escalation_path": [{{"level": 0, "owner": "", "trigger": "", "response_time": ""}}],
    "communication_plan": [{{"audience": "", "content": "", "frequency": "", "channel": "", "owner": ""}}],
    "scope_management": {{"change_request_process": "string", "scope_freeze_date": "", "cr_approval_authority": ""}},
    "quality_management": {{"quality_gates": [], "review_processes": [], "acceptance_criteria_approach": ""}},
    "risk_management_approach": "string — framework overview",
    "project_controls": {{"reporting_cycle": "", "earned_value_tracking": "", "milestone_review_cadence": ""}}
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_raid_log_plan(business_process: str, erp_system: str, modules: list,
                           company_name: str, company_size: str, industry: str) -> dict:
    """RAID Log Framework — risks, assumptions, issues, dependencies, ownership model."""
    prompt = f"""Generate a RAID Log Framework and Management Plan for {company_name}'s {erp_system} ERP project.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Provide: initial populated RAID log with realistic items for a {erp_system} implementation in {industry},
ownership model, escalation thresholds, review cadence, reporting format, and resolution tracking approach.

Return structured JSON:
{{
  "document_title": "RAID Log Framework and Management Plan",
  "sections": {{
    "raid_governance": {{
      "review_cadence": "",
      "owner": "",
      "escalation_threshold": "",
      "reporting_format": ""
    }},
    "risks": [{{
      "id": "",
      "category": "Technical|Data|Change|Vendor|Resource|Scope|Commercial",
      "description": "",
      "probability": "High|Medium|Low",
      "impact": "High|Medium|Low",
      "risk_score": 0,
      "owner": "",
      "mitigation": "",
      "contingency": "",
      "status": "Open|Mitigated|Closed",
      "review_date": ""
    }}],
    "assumptions": [{{"id": "", "assumption": "", "owner": "", "validation_method": "", "if_wrong_impact": "", "status": ""}}],
    "issues": [{{"id": "", "raised_date": "", "description": "", "impact": "", "owner": "", "resolution_plan": "", "target_date": "", "status": ""}}],
    "dependencies": [{{"id": "", "dependency": "", "dependent_workstream": "", "owner": "", "due_date": "", "status": "", "risk_if_missed": ""}}],
    "escalation_matrix": [{{"trigger": "", "escalate_to": "", "timeline": "", "communication_method": ""}}]
  }}
}}

Populate with at least 8 risks, 6 assumptions, 4 issues, and 6 dependencies realistic for a {erp_system} {industry} project.
Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_risk_register_plan(business_process: str, erp_system: str, modules: list,
                                company_name: str, company_size: str, industry: str) -> dict:
    """Risk Register — categories, scoring, risk appetite, treatment strategies."""
    prompt = f"""Generate a full Risk Register with Risk Management Framework for {company_name}'s {erp_system} project.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Include: risk management framework, risk appetite statement, risk scoring methodology (5x5 matrix),
comprehensive risk register across all categories, treatment strategies, residual risk analysis,
and risk owner responsibilities. Minimum 20 risks across all categories.

Return structured JSON:
{{
  "document_title": "Risk Register and Risk Management Framework",
  "sections": {{
    "risk_framework": {{
      "approach": "string",
      "risk_appetite": "string",
      "review_frequency": "",
      "risk_committee": ""
    }},
    "scoring_matrix": {{
      "probability_scale": [{{"score": 0, "label": "", "description": ""}}],
      "impact_scale": [{{"score": 0, "label": "", "description": ""}}],
      "risk_rating": [{{"score_range": "", "rating": "", "action_required": ""}}]
    }},
    "risk_register": [{{
      "id": "",
      "category": "",
      "sub_category": "",
      "risk_title": "",
      "risk_description": "",
      "cause": "",
      "effect": "",
      "probability_score": 0,
      "impact_score": 0,
      "inherent_risk_score": 0,
      "inherent_risk_rating": "",
      "current_controls": "",
      "treatment_strategy": "Accept|Avoid|Transfer|Reduce",
      "treatment_actions": [],
      "residual_probability": 0,
      "residual_impact": 0,
      "residual_risk_score": 0,
      "residual_risk_rating": "",
      "owner": "",
      "target_date": "",
      "status": ""
    }}],
    "top_10_risks_summary": [{{"rank": 0, "risk": "", "rating": "", "key_control": ""}}],
    "risk_trends": "string — risk profile narrative"
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_steering_committee_pack(business_process: str, erp_system: str, modules: list,
                                     company_name: str, company_size: str, industry: str) -> dict:
    """Steering Committee Pack — ToR, agenda, KPI dashboard, decision log."""
    prompt = f"""Generate a Steering Committee Pack for {company_name}'s {erp_system} ERP programme.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Include: Terms of Reference, meeting agenda template, executive status summary format,
programme KPI dashboard (schedule, budget, scope, quality RAG), decision log, issues for escalation,
risk summary, next period outlook, and investment burn tracker.

Return structured JSON:
{{
  "document_title": "Steering Committee Pack — Programme Governance",
  "sections": {{
    "terms_of_reference": {{
      "purpose": "",
      "authority": "",
      "membership": [{{"role": "", "organisation": "", "voting": true}}],
      "quorum": "",
      "meeting_frequency": "",
      "decision_making_process": ""
    }},
    "agenda_template": [{{"item_no": 0, "agenda_item": "", "owner": "", "time_mins": 0, "type": "Information|Decision|Discussion"}}],
    "programme_kpi_dashboard": [{{"kpi": "", "measure": "", "target": "", "current": "", "trend": "Up|Stable|Down", "rag_status": "Green|Amber|Red", "commentary": ""}}],
    "workstream_status": [{{"workstream": "", "rag": "", "this_period": "", "next_period": "", "risks_issues": ""}}],
    "decisions_log": [{{"date": "", "decision": "", "owner": "", "rationale": "", "status": ""}}],
    "issues_for_escalation": [{{"issue": "", "impact": "", "recommendation": "", "decision_needed": ""}}],
    "investment_tracker": {{"approved_budget": "", "committed": "", "forecast": "", "variance": "", "pct_spent": 0}},
    "next_period_outlook": "string — 3-5 bullet points of what happens next",
    "programme_risks_summary": [{{"risk": "", "rating": "", "trend": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_status_report_template(business_process: str, erp_system: str, modules: list,
                                    company_name: str, company_size: str, industry: str) -> dict:
    """Project Status Report — weekly RAG, accomplishments, upcoming, decisions needed."""
    prompt = f"""Generate a Project Status Report template for {company_name}'s {erp_system} ERP project.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Provide a fully populated example weekly status report covering: overall RAG, workstream RAG breakdown,
this-week accomplishments, next-week plan, milestone tracker, risks and issues log,
decisions needed, resource utilization, budget burn rate, and stakeholder communications sent.

Return structured JSON:
{{
  "document_title": "Project Status Report",
  "sections": {{
    "report_header": {{"report_date": "", "project_name": "", "phase": "", "pm_name": "", "reporting_period": ""}},
    "overall_status": {{"rag": "Green|Amber|Red", "schedule_rag": "", "budget_rag": "", "scope_rag": "", "quality_rag": "", "summary": ""}},
    "workstream_status": [{{"workstream": "", "rag": "", "lead": "", "accomplishments_this_week": [], "plan_next_week": [], "blockers": []}}],
    "milestone_tracker": [{{"milestone": "", "planned_date": "", "forecast_date": "", "status": "", "variance_days": 0, "commentary": ""}}],
    "risks_issues": [{{"type": "Risk|Issue", "id": "", "description": "", "impact": "", "owner": "", "action": "", "due": ""}}],
    "decisions_needed": [{{"decision": "", "decision_maker": "", "date_needed": "", "options": [], "recommendation": ""}}],
    "resource_utilization": [{{"resource": "", "planned_days": 0, "actual_days": 0, "variance": 0, "commentary": ""}}],
    "budget_tracker": {{"approved": "", "spent_to_date": "", "forecast_to_complete": "", "variance": "", "burn_rate_weekly": ""}},
    "communications_this_week": [{{"audience": "", "communication": "", "channel": "", "date": ""}}],
    "next_steering_committee": ""
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


# ── Design Documents ──────────────────────────────────────────────────────────

def generate_solution_architecture(business_process: str, erp_system: str, modules: list,
                                   company_name: str, company_size: str, industry: str) -> dict:
    """Solution Architecture Document — tech topology, security zones, DR, NFRs."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a Solution Architecture Document for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1500] if oob else ''}

Cover: architecture overview, cloud/hosting topology, infrastructure specifications, network architecture,
integration landscape, security zones, identity & access management, disaster recovery architecture,
non-functional requirements, and architecture decision records (ADRs) for key choices.

Return structured JSON:
{{
  "document_title": "Solution Architecture Document",
  "sections": {{
    "architecture_overview": "string — narrative summary",
    "deployment_model": {{"hosting": "", "cloud_provider": "", "region": "", "tenancy": "", "environments": []}},
    "infrastructure_spec": [{{"environment": "", "compute": "", "storage": "", "database": "", "network": "", "estimated_cost_monthly": ""}}],
    "integration_landscape": [{{"system": "", "direction": "", "protocol": "", "frequency": "", "volume": "", "tool": ""}}],
    "security_architecture": {{
      "identity_provider": "",
      "mfa": "",
      "rbac_model": "",
      "network_zones": [],
      "encryption_at_rest": "",
      "encryption_in_transit": "",
      "api_security": ""
    }},
    "non_functional_requirements": [{{"nfr": "", "requirement": "", "how_achieved": "", "metric": ""}}],
    "disaster_recovery": {{"rto": "", "rpo": "", "strategy": "", "failover_approach": "", "backup_frequency": ""}},
    "architecture_decision_records": [{{"decision": "", "options_considered": [], "chosen": "", "rationale": "", "trade_offs": ""}}],
    "open_architecture_risks": [{{"risk": "", "owner": "", "mitigation": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_integration_design(business_process: str, erp_system: str, modules: list,
                                company_name: str, company_size: str, industry: str) -> dict:
    """Integration Design Document — interface register, per-integration specs."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate an Integration Design Document (IDD) for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1200] if oob else ''}

Document all system integrations. For each interface provide: source/target, trigger, frequency,
data volume, transformation rules, error handling, monitoring approach, tech stack choice (REST API, message queue, ETL, file transfer).
Include integration architecture principles and testing approach.

Return structured JSON:
{{
  "document_title": "Integration Design Document",
  "sections": {{
    "integration_principles": ["list of 6-8 principles guiding all integrations"],
    "integration_architecture": {{"middleware": "", "api_gateway": "", "message_broker": "", "etl_tool": "", "monitoring_tool": ""}},
    "interface_register": [{{
      "interface_id": "",
      "interface_name": "",
      "source_system": "",
      "target_system": "",
      "direction": "Inbound|Outbound|Bidirectional",
      "trigger": "Real-time|Scheduled|Event-driven",
      "frequency": "",
      "estimated_volume": "",
      "data_format": "",
      "protocol": "REST|SOAP|SFTP|Message Queue|Batch File|EDI",
      "authentication": "",
      "transformation_rules": ["list"],
      "error_handling": "",
      "retry_logic": "",
      "monitoring_alerts": "",
      "tech_stack": "",
      "priority": "P1|P2|P3",
      "complexity": "High|Medium|Low",
      "effort_days": 0
    }}],
    "data_mapping_summary": [{{"interface_id": "", "source_field": "", "target_field": "", "transformation": "", "mandatory": true}}],
    "error_management_framework": "string — overall approach",
    "integration_testing_approach": "string",
    "interface_registry_total": {{"total_interfaces": 0, "by_priority": {{"p1": 0, "p2": 0, "p3": 0}}, "total_effort_days": 0}}
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_data_architecture(business_process: str, erp_system: str, modules: list,
                               company_name: str, company_size: str, industry: str) -> dict:
    """Data Architecture — master data entities, MDM strategy, golden record rules."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a Data Architecture and Master Data Management Strategy for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1200] if oob else ''}

Cover: master data entity model, data ownership, MDM approach, golden record rules,
data standards and hierarchies, data stewardship roles, reference data management,
and {erp_system}-specific data structures (chart of accounts, org hierarchy, etc.).

Return structured JSON:
{{
  "document_title": "Data Architecture and MDM Strategy",
  "sections": {{
    "data_principles": ["list of 6-8 data governance principles"],
    "master_data_entities": [{{
      "entity": "",
      "erp_object": "",
      "volume_estimate": "",
      "source_system": "",
      "golden_source": "",
      "steward_role": "",
      "key_attributes": [],
      "uniqueness_rule": "",
      "hierarchy": ""
    }}],
    "mdm_strategy": {{"approach": "", "mdm_tool": "", "synchronisation_frequency": "", "conflict_resolution": ""}},
    "golden_record_rules": [{{"entity": "", "rule": "", "priority": "", "exception_handling": ""}}],
    "data_standards": [{{"standard": "", "applies_to": "", "example": "", "validation_rule": ""}}],
    "reference_data": [{{"type": "", "values_count": 0, "owner": "", "review_frequency": "", "erp_table": ""}}],
    "org_hierarchy_design": {{"company_structure": "", "cost_centres": "", "profit_centres": "", "dimensions": []}},
    "chart_of_accounts_design": {{"structure": "", "segment_count": 0, "numbering_convention": "", "example": ""}},
    "data_stewardship_model": [{{"role": "", "entity_ownership": [], "responsibilities": [], "tools": []}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_reporting_analytics_design(business_process: str, erp_system: str, modules: list,
                                        company_name: str, company_size: str, industry: str) -> dict:
    """Reporting & Analytics Design — report catalogue, BI design, KPIs."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a Reporting and Analytics Design Document for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1200] if oob else ''}

Design the full reporting landscape: operational reports, management dashboards, executive KPIs,
regulatory reports, embedded {erp_system} reports vs BI tool reports, data refresh strategy,
and self-service analytics approach.

Return structured JSON:
{{
  "document_title": "Reporting and Analytics Design Document",
  "sections": {{
    "reporting_strategy": "string — overall approach",
    "tool_landscape": {{"embedded_reports": "", "bi_tool": "", "self_service_tool": "", "data_warehouse": "", "refresh_method": ""}},
    "report_catalogue": [{{
      "report_id": "",
      "report_name": "",
      "category": "Operational|Management|Executive|Regulatory|Audit",
      "module": "",
      "description": "",
      "audience": "",
      "frequency": "",
      "data_source": "",
      "kpis_included": [],
      "delivery_method": "",
      "tool": "ERP Standard|BI Tool|Custom",
      "priority": "P1|P2|P3"
    }}],
    "kpi_framework": [{{"module": "", "kpi": "", "definition": "", "formula": "", "source_table": "", "target": "", "owner": ""}}],
    "data_model_design": {{"approach": "", "fact_tables": [], "dimension_tables": [], "aggregation_levels": []}},
    "self_service_analytics": {{"tool": "", "user_training": "", "governance": "", "certified_datasets": []}},
    "regulatory_reporting_requirements": [{{"regulation": "", "report": "", "frequency": "", "submission_method": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_security_architecture_design(business_process: str, erp_system: str, modules: list,
                                          company_name: str, company_size: str, industry: str) -> dict:
    """Security Architecture Design — IAM, role hierarchy, encryption, PAM."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a Security Architecture Design for {company_name}'s {erp_system} ERP implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1200] if oob else ''}

Cover: identity and access management design, role hierarchy and privilege matrix, MFA design,
audit trail configuration, data encryption (at-rest and in-transit), privileged access management,
API security, compliance controls (SOX, GDPR, ISO 27001), and security monitoring.

Return structured JSON:
{{
  "document_title": "Security Architecture Design Document",
  "sections": {{
    "security_principles": ["list of 8 security design principles"],
    "identity_access_management": {{
      "identity_provider": "",
      "sso_solution": "",
      "mfa_method": "",
      "provisioning_method": "",
      "deprovisioning_process": "",
      "password_policy": ""
    }},
    "role_hierarchy": [{{
      "role_name": "",
      "description": "",
      "modules_access": [],
      "sensitive_functions": [],
      "segregation_of_duties_conflicts": [],
      "user_count_estimate": 0
    }}],
    "privilege_matrix": [{{"module": "", "function": "", "roles_permitted": [], "segregation_rule": ""}}],
    "audit_trail_config": [{{"module": "", "events_audited": [], "retention_period": "", "review_frequency": ""}}],
    "encryption_design": {{"at_rest": "", "in_transit": "", "key_management": "", "pii_fields_encrypted": []}},
    "pam_design": {{"tool": "", "privileged_accounts": [], "just_in_time_access": "", "session_recording": ""}},
    "api_security": {{"auth_method": "", "rate_limiting": "", "ip_allowlisting": "", "api_gateway": ""}},
    "compliance_controls": [{{"regulation": "", "control": "", "implementation": "", "evidence_artefact": ""}}],
    "security_monitoring": {{"siem_tool": "", "alerts_configured": [], "incident_response_procedure": ""}}
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_workflow_approval_design(business_process: str, erp_system: str, modules: list,
                                      company_name: str, company_size: str, industry: str) -> dict:
    """Workflow & Approval Design — all approval workflows per module."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a Workflow and Approval Design Document for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1500] if oob else ''}

Design all approval workflows across in-scope modules. For each workflow specify: trigger conditions,
approval tiers with thresholds, approver roles, delegation rules, escalation SLAs, rejection handling,
{erp_system}-specific configuration approach, and notification design.

Return structured JSON:
{{
  "document_title": "Workflow and Approval Design Document",
  "sections": {{
    "workflow_design_principles": ["list of 6 principles"],
    "approval_workflows": [{{
      "workflow_id": "",
      "workflow_name": "",
      "module": "",
      "trigger": "",
      "threshold_rules": [{{"condition": "", "approval_tier": "", "approver_role": ""}}],
      "approval_tiers": [{{
        "tier": 1,
        "approver_role": "",
        "condition": "",
        "sla_hours": 0,
        "escalation_after_hours": 0,
        "escalation_to": ""
      }}],
      "delegation_rules": "",
      "rejection_handling": "",
      "notification_trigger": [],
      "erp_config_approach": "",
      "erp_menu_path": "",
      "auto_approval_conditions": ""
    }}],
    "delegation_of_authority_matrix": [{{"transaction": "", "up_to_value": "", "approver": "", "currency": ""}}],
    "notification_design": [{{"event": "", "recipients": [], "channel": "", "template_summary": ""}}],
    "workflow_testing_approach": "string"
  }}
}}

Include at least 15 workflows across all in-scope modules. Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_third_party_integration_spec(business_process: str, erp_system: str, modules: list,
                                          company_name: str, company_size: str, industry: str) -> dict:
    """Third-Party Integration Specification — per-app connection specs."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a Third-Party Application Integration Specification for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1000] if oob else ''}

Document integration specifications for the most common third-party apps used with {erp_system} in {industry}:
(e.g. Salesforce, Shopify, ADP/Ceridian, Power BI, Concur, DocuSign, Stripe, HubSpot, etc.)
For each: connection method, auth, data entities, sync frequency, field mapping, error handling, go-live checklist.

Return structured JSON:
{{
  "document_title": "Third-Party Integration Specification",
  "sections": {{
    "integration_overview": "string — approach and tool ecosystem",
    "app_integrations": [{{
      "app_name": "",
      "category": "",
      "erp_modules_connected": [],
      "business_purpose": "",
      "connection_method": "",
      "auth_type": "",
      "data_entities_synced": [],
      "sync_direction": "",
      "sync_frequency": "",
      "field_mappings": [{{"source": "", "target": "", "transformation": ""}}],
      "error_handling": "",
      "go_live_prerequisites": [],
      "testing_approach": "",
      "vendor_documentation_url_template": "",
      "estimated_setup_days": 0
    }}],
    "integration_testing_plan": [{{"app": "", "test_scenario": "", "expected_result": "", "owner": ""}}],
    "post_go_live_monitoring": [{{"app": "", "monitoring_check": "", "frequency": "", "alert_condition": ""}}]
  }}
}}

Include at least 10 third-party app integrations relevant to {erp_system} and {industry}. Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


# ── Build & Test ──────────────────────────────────────────────────────────────

def generate_ricef_specification(business_process: str, erp_system: str, modules: list,
                                 company_name: str, company_size: str, industry: str) -> dict:
    """RICEF Specification — inventory of Reports, Interfaces, Conversions, Enhancements, Forms, Workflows."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a comprehensive RICEF Specification for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1200] if oob else ''}

RICEF = Reports, Interfaces, Conversions, Enhancements, Forms, Workflows.
For each item provide: type, priority, complexity, effort estimate, FRD reference, technical approach,
acceptance criteria, and developer assignment placeholder.

Return structured JSON:
{{
  "document_title": "RICEF Specification Register",
  "sections": {{
    "ricef_summary": {{
      "total_items": 0,
      "by_type": {{"reports": 0, "interfaces": 0, "conversions": 0, "enhancements": 0, "forms": 0, "workflows": 0}},
      "by_priority": {{"p1": 0, "p2": 0, "p3": 0}},
      "total_estimated_days": 0
    }},
    "ricef_register": [{{
      "id": "",
      "type": "Report|Interface|Conversion|Enhancement|Form|Workflow",
      "name": "",
      "module": "",
      "description": "",
      "business_justification": "",
      "frd_reference": "",
      "priority": "P1|P2|P3",
      "complexity": "High|Medium|Low",
      "effort_days": 0,
      "technical_approach": "",
      "erp_technology": "",
      "acceptance_criteria": [],
      "developer": "",
      "status": "Not Started|In Design|In Build|In Test|Complete"
    }}],
    "build_schedule": [{{"sprint": "", "items": [], "total_days": 0, "team_size": 0}}],
    "technical_standards": "string — coding standards and review process",
    "acceptance_criteria_framework": "string — how items are tested and signed off"
  }}
}}

Populate with at least 25 realistic RICEF items across all in-scope modules. Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_unit_test_plan(business_process: str, erp_system: str, modules: list,
                            company_name: str, company_size: str, industry: str) -> dict:
    """Unit Test Plan — test coverage, scripts, defect classification, entry/exit criteria."""
    prompt = f"""Generate a Unit Test Plan for {company_name}'s {erp_system} ERP implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Cover: testing approach and scope, environment requirements, entry and exit criteria,
test coverage by configuration area and RICEF item, test script template, defect severity classification,
sign-off process, and test metrics reporting.

Return structured JSON:
{{
  "document_title": "Unit Test Plan",
  "sections": {{
    "test_approach": "string",
    "scope": {{"in_scope": [], "out_of_scope": []}},
    "environment": {{"environment_name": "", "data_set": "", "access_requirements": "", "tool": ""}},
    "entry_criteria": ["list of conditions that must be met before unit testing begins"],
    "exit_criteria": ["list of conditions that must be met to exit unit testing"],
    "test_coverage": [{{"module": "", "config_area": "", "test_cases_planned": 0, "ricef_items": [], "coverage_pct": 0}}],
    "test_script_template": {{
      "fields": ["Test Case ID", "Test Scenario", "Prerequisites", "Test Steps", "Expected Result", "Actual Result", "Pass/Fail", "Defect Ref", "Tester", "Date"]
    }},
    "sample_test_scripts": [{{
      "test_case_id": "",
      "module": "",
      "scenario": "",
      "steps": [],
      "expected_result": "",
      "erp_menu_path": ""
    }}],
    "defect_classification": [{{"severity": "", "definition": "", "sla_fix_hours": 0, "examples": []}}],
    "sign_off_process": "string",
    "metrics_reported": [{{"metric": "", "target": "", "frequency": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_master_test_strategy(business_process: str, erp_system: str, modules: list,
                                  company_name: str, company_size: str, industry: str) -> dict:
    """Master Test Strategy — all test phases, environments, test data management."""
    prompt = f"""Generate a Master Test Strategy for {company_name}'s {erp_system} ERP programme.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Cover the full test lifecycle: Unit Test → SIT → UAT → Performance → Regression → Go-Live Smoke Test.
For each phase: scope, entry/exit criteria, environment, test data approach, tools, roles, timeline, and defect management.

Return structured JSON:
{{
  "document_title": "Master Test Strategy",
  "sections": {{
    "testing_philosophy": "string",
    "test_phases": [{{
      "phase": "",
      "objectives": [],
      "scope": "",
      "entry_criteria": [],
      "exit_criteria": [],
      "environment": "",
      "test_data_source": "",
      "tools": [],
      "roles": [{{"role": "", "responsibility": ""}}],
      "timeline": "",
      "estimated_duration_weeks": 0,
      "defect_target": ""
    }}],
    "environment_strategy": [{{"env_name": "", "purpose": "", "data_refresh": "", "access": "", "owner": ""}}],
    "test_data_management": {{
      "approach": "",
      "data_sources": [],
      "anonymisation_required": true,
      "data_refresh_process": "",
      "sensitive_data_handling": ""
    }},
    "defect_management": {{
      "tool": "",
      "workflow": "",
      "severity_levels": [],
      "priority_levels": [],
      "sla_by_severity": [{{"severity": "", "fix_sla": "", "retest_sla": ""}}],
      "triage_process": ""
    }},
    "test_governance": {{
      "reporting_cadence": "",
      "escalation_path": "",
      "go_no_go_criteria": [],
      "sign_off_authority": ""
    }},
    "automation_strategy": "string — what to automate and when"
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_sit_plan(business_process: str, erp_system: str, modules: list,
                      company_name: str, company_size: str, industry: str) -> dict:
    """System Integration Test Plan — end-to-end scenarios, integration dependencies."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a System Integration Test (SIT) Plan for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1000] if oob else ''}

Design end-to-end test scenarios that cross module and system boundaries. Include: SIT scope,
integration touch points, test data requirements, environment dependencies, execution schedule,
defect triage process, and pass/fail criteria for each scenario.

Return structured JSON:
{{
  "document_title": "System Integration Test Plan",
  "sections": {{
    "sit_objectives": ["list of SIT objectives"],
    "sit_scope": {{"in_scope_integrations": [], "in_scope_modules": [], "out_of_scope": []}},
    "sit_scenarios": [{{
      "scenario_id": "",
      "scenario_name": "",
      "business_process": "",
      "modules_involved": [],
      "external_systems_involved": [],
      "test_steps_summary": ["list of key steps"],
      "expected_outcomes": ["list"],
      "test_data_requirements": [],
      "dependencies": [],
      "priority": "P1|P2|P3",
      "estimated_duration_hours": 0
    }}],
    "environment_requirements": {{"environments": [], "data_refresh_plan": "", "access_setup_lead_time": ""}},
    "sit_schedule": [{{"week": 0, "scenarios": [], "focus": ""}}],
    "defect_triage_process": "string",
    "exit_criteria": [{{"criterion": "", "target": ""}}],
    "roles_and_responsibilities": [{{"role": "", "organisation": "", "responsibility": ""}}]
  }}
}}

Include at least 15 SIT scenarios crossing module boundaries. Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_sit_test_scripts(business_process: str, erp_system: str, modules: list,
                              company_name: str, company_size: str, industry: str) -> dict:
    """SIT Test Scripts — detailed step-by-step test cases by module."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate detailed SIT Test Scripts for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1000] if oob else ''}

Create detailed test scripts with step-by-step instructions, expected results, and {erp_system}-specific
menu paths/transaction codes. At least 5 test cases per module in scope.

Return structured JSON:
{{
  "document_title": "SIT Test Scripts",
  "sections": {{
    "test_execution_guide": "string — how to execute these scripts",
    "test_scripts": [{{
      "test_case_id": "",
      "test_case_name": "",
      "module": "",
      "business_process": "",
      "test_type": "Positive|Negative|Boundary",
      "priority": "P1|P2|P3",
      "prerequisites": [],
      "test_data": [{{"field": "", "value": ""}}],
      "test_steps": [{{"step_no": 0, "action": "", "erp_menu_path": "", "data_input": "", "expected_result": ""}}],
      "post_conditions": [],
      "actual_result": "",
      "pass_fail": "",
      "defect_ref": "",
      "tester": "",
      "execution_date": ""
    }}],
    "test_data_set": [{{"module": "", "object": "", "test_records_needed": 0, "data_source": ""}}],
    "defect_log_summary": {{"total_defects": 0, "critical": 0, "major": 0, "minor": 0, "open": 0, "closed": 0}}
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_uat_test_plan(business_process: str, erp_system: str, modules: list,
                           company_name: str, company_size: str, industry: str) -> dict:
    """UAT Test Plan — business owner responsibilities, sign-off criteria, go/no-go."""
    prompt = f"""Generate a User Acceptance Testing (UAT) Plan for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Cover: UAT objectives, business owner responsibilities, UAT scenario selection rationale,
training required before UAT, environment setup, test data approach, defect management,
sign-off criteria by business area, and go/no-go decision framework.

Return structured JSON:
{{
  "document_title": "User Acceptance Test Plan",
  "sections": {{
    "uat_objectives": ["list of UAT objectives"],
    "uat_scope": {{"business_processes": [], "exclusions": []}},
    "uat_participants": [{{"role": "", "name_placeholder": "", "department": "", "module_responsibility": [], "time_commitment": ""}}],
    "pre_uat_prerequisites": ["list — training, environment, data, access requirements"],
    "uat_scenarios": [{{
      "scenario_id": "",
      "business_process": "",
      "module": "",
      "description": "",
      "business_owner": "",
      "risk_level": "High|Medium|Low",
      "dependencies": [],
      "estimated_hours": 0
    }}],
    "environment_and_data": {{"environment": "", "data_approach": "", "sensitive_data_handling": ""}},
    "defect_management": {{"tool": "", "severity_guide": "", "escalation_path": ""}},
    "sign_off_criteria": [{{"business_area": "", "criterion": "", "target": "", "sign_off_authority": ""}}],
    "go_no_go_framework": {{
      "go_criteria": [],
      "conditional_go_criteria": [],
      "no_go_criteria": [],
      "decision_meeting": "",
      "decision_authority": ""
    }},
    "uat_schedule": [{{"week": 0, "activities": [], "focus_area": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_performance_test_plan(business_process: str, erp_system: str, modules: list,
                                   company_name: str, company_size: str, industry: str) -> dict:
    """Performance Test Plan — load/stress/soak scenarios, tools, KPI targets."""
    prompt = f"""Generate a Performance Test Plan for {company_name}'s {erp_system} ERP implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Cover: performance test objectives, volume/load/stress/soak/spike test scenarios,
KPI targets (response time, throughput, concurrent users), test tooling, environment specs,
and escalation procedure if targets are not met.

Return structured JSON:
{{
  "document_title": "Performance Test Plan",
  "sections": {{
    "objectives": ["list of performance test objectives"],
    "nfr_targets": [{{"metric": "", "target": "", "acceptable_minimum": "", "critical_threshold": ""}}],
    "test_scenarios": [{{
      "scenario_type": "Load|Stress|Soak|Spike|Volume",
      "scenario_name": "",
      "description": "",
      "concurrent_users": 0,
      "transaction_rate": "",
      "data_volume": "",
      "duration_minutes": 0,
      "ramp_up_minutes": 0,
      "success_criteria": [],
      "failure_threshold": ""
    }}],
    "environment_spec": {{"environment": "", "configuration": "", "data_volume_requirement": "", "monitoring_tools": []}},
    "test_tooling": {{"load_generator": "", "monitoring": "", "apm": "", "results_analysis": ""}},
    "workload_model": [{{"transaction": "", "think_time_seconds": 0, "percentage_of_mix": 0, "peak_tph": 0}}],
    "bottleneck_resolution": "string — process for identifying and resolving bottlenecks",
    "escalation_procedure": [{{"trigger": "", "action": "", "owner": "", "timeline": ""}}],
    "reporting": {{"metrics_captured": [], "report_format": "", "stakeholder_audience": ""}}
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_test_completion_report(business_process: str, erp_system: str, modules: list,
                                    company_name: str, company_size: str, industry: str) -> dict:
    """Test Completion Report — defect summary, coverage, go-live risk, sign-off recommendation."""
    prompt = f"""Generate a Test Completion Report for {company_name}'s {erp_system} ERP implementation (SIT + UAT phases).

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Summarise both SIT and UAT phases: test execution summary, defect analysis (open/closed/deferred by severity),
test coverage achieved, outstanding risks, any items to watch post go-live, and clear go-live recommendation.

Return structured JSON:
{{
  "document_title": "Test Completion Report",
  "sections": {{
    "executive_summary": "string — 2-paragraph summary for steering committee",
    "test_phase_summary": [{{
      "phase": "SIT|UAT",
      "start_date": "",
      "end_date": "",
      "total_scenarios": 0,
      "passed": 0,
      "failed": 0,
      "not_executed": 0,
      "pass_rate_pct": 0,
      "total_defects_raised": 0,
      "defects_resolved": 0,
      "defects_deferred": 0,
      "defects_open": 0
    }}],
    "defect_analysis": {{
      "by_severity": [{{"severity": "", "raised": 0, "resolved": 0, "deferred": 0, "open": 0}}],
      "by_module": [{{"module": "", "defects": 0, "open": 0, "deferred": 0}}],
      "top_defects": [{{"id": "", "severity": "", "description": "", "status": "", "resolution": ""}}]
    }},
    "coverage_summary": [{{"module": "", "scenarios_planned": 0, "executed": 0, "coverage_pct": 0}}],
    "deferred_items": [{{"item": "", "severity": "", "rationale_for_deferral": "", "post_golive_action": "", "owner": ""}}],
    "go_live_risk_assessment": [{{"risk": "", "rating": "", "mitigation": ""}}],
    "sign_off_status": [{{"business_area": "", "sign_off_authority": "", "status": "Signed Off|Conditional|Not Signed Off", "conditions": ""}}],
    "recommendation": "GO|CONDITIONAL GO|NO GO",
    "recommendation_rationale": "string — paragraph with supporting evidence"
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


# ── Data Migration ────────────────────────────────────────────────────────────

def generate_data_migration_strategy(business_process: str, erp_system: str, modules: list,
                                     company_name: str, company_size: str, industry: str) -> dict:
    """Data Migration Strategy — approach, data scope, tools, cutover strategy."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a Data Migration Strategy for {company_name}'s migration to {erp_system}.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1200] if oob else ''}

Cover: migration approach (big bang vs phased), data object scope and volume estimates,
extract/cleanse/transform/load/validate (ECTLV) methodology, tooling strategy,
legacy system access approach, cutover strategy, and fallback/rollback plan.

Return structured JSON:
{{
  "document_title": "Data Migration Strategy",
  "sections": {{
    "migration_approach": {{"strategy": "Big Bang|Phased|Parallel Run", "rationale": "", "phases_if_applicable": []}},
    "data_object_scope": [{{
      "data_object": "",
      "erp_target_object": "",
      "source_system": "",
      "estimated_volume": "",
      "migration_wave": "",
      "priority": "P1|P2|P3",
      "complexity": "High|Medium|Low",
      "open_balances_required": true,
      "history_required": true,
      "history_years": 0
    }}],
    "ectlv_methodology": {{
      "extract": "",
      "cleanse": "",
      "transform": "",
      "load": "",
      "validate": ""
    }},
    "tooling": {{"etl_tool": "", "staging_environment": "", "reconciliation_tool": "", "data_profiling_tool": ""}},
    "legacy_system_access": "string — approach for extracting from legacy",
    "migration_waves": [{{"wave": 0, "data_objects": [], "timeline": "", "dependencies": [], "volume": ""}}],
    "cutover_data_strategy": {{"freeze_date": "", "delta_migration_approach": "", "open_items_handling": ""}},
    "rollback_plan": "string — conditions and steps to roll back",
    "data_migration_risks": [{{"risk": "", "mitigation": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_data_cleansing_mapping(business_process: str, erp_system: str, modules: list,
                                    company_name: str, company_size: str, industry: str) -> dict:
    """Data Cleansing & Mapping — field mapping, transformation rules, validation rules."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a Data Cleansing and Field Mapping Document for {company_name}'s migration to {erp_system}.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1200] if oob else ''}

For each data object provide: source-to-target field mappings, transformation rules,
validation rules, mandatory fields, default values, rejection handling, and cleansing rules
using {erp_system}'s specific field names and structure.

Return structured JSON:
{{
  "document_title": "Data Cleansing and Mapping Document",
  "sections": {{
    "data_quality_rules": [{{"rule": "", "applies_to": [], "action_on_failure": ""}}],
    "object_mappings": [{{
      "data_object": "",
      "source_table": "",
      "erp_target_object": "",
      "field_mappings": [{{
        "source_field": "",
        "target_field": "",
        "erp_field_name": "",
        "mandatory": true,
        "data_type": "",
        "max_length": 0,
        "transformation_rule": "",
        "default_value": "",
        "validation_rule": "",
        "rejection_handling": ""
      }}],
      "cleansing_rules": [{{"rule": "", "field": "", "action": ""}}],
      "rejection_rate_estimate_pct": 0,
      "pre_migration_checks": []
    }}],
    "deduplication_rules": [{{"object": "", "matching_keys": [], "merge_strategy": ""}}],
    "code_conversion_tables": [{{"object": "", "source_code": "", "target_code": "", "description": ""}}],
    "data_quality_metrics": [{{"object": "", "metric": "", "baseline": "", "target_before_load": ""}}]
  }}
}}

Cover at least 8 data objects. Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_data_migration_runbook(business_process: str, erp_system: str, modules: list,
                                    company_name: str, company_size: str, industry: str) -> dict:
    """Data Migration Runbook — step-by-step execution guide with SQL, sign-off checkpoints."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a Data Migration Execution Runbook for {company_name}'s migration to {erp_system}.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:800] if oob else ''}

This is an operational document for the data migration team. Include: pre-migration checklist,
step-by-step extraction instructions, transformation and load sequence, reconciliation queries,
rollback triggers, sign-off checkpoints after each object, and issue escalation procedure.

Return structured JSON:
{{
  "document_title": "Data Migration Execution Runbook",
  "sections": {{
    "runbook_overview": "string",
    "team_contacts": [{{"role": "", "name_placeholder": "", "phone": "", "email_placeholder": ""}}],
    "pre_migration_checklist": [{{"task": "", "owner": "", "complete": false}}],
    "migration_sequence": [{{
      "step": 0,
      "data_object": "",
      "action": "Extract|Cleanse|Transform|Load|Validate|Reconcile",
      "tool_command": "",
      "expected_duration_mins": 0,
      "success_criteria": "",
      "failure_action": "",
      "sign_off_required": true,
      "sign_off_by": "",
      "checkpoint_note": ""
    }}],
    "reconciliation_checks": [{{"object": "", "source_count_query": "", "target_count_query": "", "variance_tolerance_pct": 0, "owner": ""}}],
    "rollback_procedure": [{{"trigger": "", "step": 0, "action": "", "responsible": "", "estimated_duration_mins": 0}}],
    "post_migration_validation": [{{"check": "", "method": "", "owner": "", "pass_criteria": ""}}],
    "issue_log_template": [{{"issue_id": "", "time": "", "description": "", "impact": "", "action": "", "resolution": "", "owner": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_data_migration_test_results(business_process: str, erp_system: str, modules: list,
                                         company_name: str, company_size: str, industry: str) -> dict:
    """Data Migration Test Results — mock migration results, reconciliation, sign-off."""
    prompt = f"""Generate a Data Migration Test Results Report for {company_name}'s mock migration to {erp_system}.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Provide a completed test results report as if the mock migration has been executed.
Include: records extracted/loaded/rejected per object, reconciliation summary, data quality issues
found and resolved, outstanding items, timing analysis, and sign-off status.

Return structured JSON:
{{
  "document_title": "Data Migration Test Results Report",
  "sections": {{
    "executive_summary": "string — brief summary for stakeholders",
    "migration_run_details": {{"mock_run_number": 1, "start_time": "", "end_time": "", "total_duration_hours": 0, "environment": ""}},
    "object_results": [{{
      "data_object": "",
      "records_extracted": 0,
      "records_loaded": 0,
      "records_rejected": 0,
      "rejection_rate_pct": 0,
      "reconciliation_status": "Pass|Fail|Partial",
      "issues_found": [],
      "issues_resolved": [],
      "open_issues": [],
      "sign_off_status": "Signed Off|Pending|Blocked"
    }}],
    "reconciliation_summary": [{{"object": "", "source_count": 0, "target_count": 0, "variance": 0, "variance_pct": 0, "status": ""}}],
    "data_quality_findings": [{{"finding": "", "severity": "", "object": "", "records_affected": 0, "resolution": "", "status": ""}}],
    "timing_analysis": [{{"step": "", "planned_duration": "", "actual_duration": "", "variance": ""}}],
    "outstanding_items": [{{"item": "", "owner": "", "target_resolution": "", "impact_on_go_live": ""}}],
    "mock_run_lessons": ["list of lessons learned for the cutover run"],
    "overall_sign_off": {{"status": "", "sign_off_authority": "", "conditions": ""}}
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_data_governance_policy(business_process: str, erp_system: str, modules: list,
                                    company_name: str, company_size: str, industry: str) -> dict:
    """Data Governance Policy — stewardship model, retention, classification, standards."""
    prompt = f"""Generate a Data Governance Policy for {company_name} post {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Cover: data governance framework, data stewardship model per domain, data quality standards,
master data lifecycle, data retention policy aligned to {industry} regulations,
data classification tiers, incident response for data issues, and compliance reporting.

Return structured JSON:
{{
  "document_title": "Data Governance Policy",
  "sections": {{
    "policy_overview": {{"purpose": "", "scope": "", "effective_date": "", "review_date": "", "owner": ""}},
    "governance_framework": {{
      "data_governance_committee": [{{"role": "", "responsibility": ""}}],
      "reporting_frequency": "",
      "policy_enforcement": ""
    }},
    "data_domains": [{{
      "domain": "",
      "erp_modules": [],
      "data_steward_role": "",
      "data_owner_role": "",
      "critical_data_elements": [],
      "quality_standards": []
    }}],
    "data_classification": [{{"tier": "", "examples": [], "access_control": "", "encryption_required": true, "retention_period": ""}}],
    "retention_policy": [{{"data_type": "", "retention_period": "", "regulatory_basis": "", "archival_method": "", "deletion_process": ""}}],
    "data_quality_standards": [{{"standard": "", "metric": "", "target": "", "monitoring_frequency": "", "remediation_process": ""}}],
    "master_data_lifecycle": [{{"entity": "", "creation": "", "maintenance": "", "archival": "", "deletion": ""}}],
    "incident_response": {{"trigger": "", "reporting_procedure": "", "remediation_steps": "", "notification_requirements": ""}},
    "compliance_reporting": [{{"regulation": "", "reporting_requirement": "", "frequency": "", "owner": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


# ── Change Management & Training ──────────────────────────────────────────────

def generate_org_change_impact(business_process: str, erp_system: str, modules: list,
                               company_name: str, company_size: str, industry: str) -> dict:
    """Organisational Change Impact Assessment — by business unit, role, change readiness."""
    prompt = f"""Generate an Organisational Change Impact Assessment for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Assess change impact by business unit and role: people impacted, process changes, system changes,
training gap, resistance risks, change readiness score, and support required during transition.
Provide an overall change complexity rating and change management investment recommendation.

Return structured JSON:
{{
  "document_title": "Organisational Change Impact Assessment",
  "sections": {{
    "scope_and_methodology": "string",
    "impact_by_business_unit": [{{
      "business_unit": "",
      "people_impacted": 0,
      "process_changes": [],
      "system_changes": [],
      "training_required": [{{"role": "", "modules": [], "training_days": 0}}],
      "resistance_risk": "High|Medium|Low",
      "change_readiness_score": 0,
      "key_concerns": [],
      "support_required": ""
    }}],
    "impact_by_role": [{{
      "role": "",
      "headcount": 0,
      "current_system": "",
      "new_system_access": [],
      "process_change_level": "High|Medium|Low|Minimal",
      "training_modality": "",
      "readiness_assessment": "",
      "change_champion_potential": true
    }}],
    "change_impact_heatmap": [{{"business_unit": "", "people": "", "process": "", "technology": "", "overall": "High|Medium|Low"}}],
    "resistance_analysis": [{{"group": "", "resistance_type": "", "root_cause": "", "mitigation": "", "owner": ""}}],
    "overall_change_complexity": {{"rating": "High|Medium|Low", "rationale": "", "key_risk_areas": []}},
    "change_management_investment": {{"recommended_activities": [], "estimated_budget": "", "timeline": ""}},
    "success_metrics": [{{"metric": "", "baseline": "", "target": "", "measurement_method": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_communication_plan(business_process: str, erp_system: str, modules: list,
                                company_name: str, company_size: str, industry: str) -> dict:
    """Communication Plan — audience matrix, message library, channel strategy, town halls."""
    prompt = f"""Generate a Communication Plan for {company_name}'s {erp_system} ERP transformation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Create a comprehensive communication strategy covering all phases of the transformation.
Include: communication principles, audience matrix, message library per phase, channel strategy,
town hall agenda framework, executive sponsorship messages, FAQ structure, and feedback loop.

Return structured JSON:
{{
  "document_title": "Communication Plan",
  "sections": {{
    "communication_principles": ["list of 6 principles"],
    "audience_matrix": [{{
      "audience": "",
      "size": 0,
      "key_message_needs": [],
      "primary_channels": [],
      "frequency": "",
      "owner": "",
      "feedback_mechanism": ""
    }}],
    "phase_communications": [{{
      "phase": "",
      "phase_dates": "",
      "key_messages": [],
      "planned_communications": [{{
        "communication": "",
        "audience": "",
        "channel": "",
        "date": "",
        "owner": "",
        "approval_required_from": ""
      }}]
    }}],
    "message_library": [{{
      "message_id": "",
      "topic": "",
      "audience": "",
      "key_points": [],
      "tone": "",
      "call_to_action": ""
    }}],
    "channel_strategy": [{{"channel": "", "purpose": "", "owner": "", "frequency": "", "best_for": ""}}],
    "town_hall_framework": {{"frequency": "", "agenda": [], "exec_messages": [], "q_and_a_format": ""}},
    "faq_topics": [{{"question": "", "answer": "", "audience": ""}}],
    "feedback_loop": "string — how to capture and act on employee feedback"
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_training_needs_analysis(business_process: str, erp_system: str, modules: list,
                                     company_name: str, company_size: str, industry: str) -> dict:
    """Training Needs Analysis — gap by role, modality, timing, delivery plan."""
    prompt = f"""Generate a Training Needs Analysis (TNA) for {company_name}'s {erp_system} ERP implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Assess current skills vs required {erp_system} skills for each role. For each role:
training gap description, recommended modality (classroom/eLearning/on-the-job coaching/self-paced),
duration, timing relative to go-live, trainer source (vendor/internal/SI), priority, and estimated cost.

Return structured JSON:
{{
  "document_title": "Training Needs Analysis",
  "sections": {{
    "methodology": "string",
    "role_training_requirements": [{{
      "role": "",
      "headcount": 0,
      "modules_covered": [],
      "current_erp_skill_level": "None|Basic|Intermediate|Advanced",
      "required_skill_level": "Basic|Intermediate|Advanced|Expert",
      "training_gap": "string",
      "recommended_training": [{{
        "course_name": "",
        "modality": "Classroom|eLearning|On-the-job|Self-paced|Blended",
        "duration_days": 0,
        "timing": "",
        "trainer_source": "Vendor|Internal|SI Partner|External",
        "max_class_size": 0,
        "priority": "Must Have|Should Have|Nice to Have"
      }}],
      "total_training_days": 0,
      "total_training_cost_estimate": ""
    }}],
    "training_summary": {{
      "total_learners": 0,
      "total_training_days": 0,
      "total_sessions": 0,
      "total_cost_estimate": "",
      "longest_lead_time_item": ""
    }},
    "trainer_identification": [{{"course": "", "trainer_name_placeholder": "", "source": "", "lead_time_weeks": 0}}],
    "training_infrastructure": {{"venue": "", "lms": "", "materials_format": "", "recording_approach": ""}},
    "training_schedule_overview": [{{"month": "", "courses": [], "audience": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_quick_reference_cards(business_process: str, erp_system: str, modules: list,
                                   company_name: str, company_size: str, industry: str) -> dict:
    """Quick Reference Cards — role-specific job aids for daily tasks."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate Quick Reference Cards (Job Aids) for key roles in {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:1200] if oob else ''}

Create 1-2 page role-specific job aids for the most common daily tasks per module.
Each card: task name, {erp_system} navigation path/transaction code, steps (max 10), tips, and common errors.

Return structured JSON:
{{
  "document_title": "Quick Reference Cards — {erp_system}",
  "sections": {{
    "overview": "string — how to use these cards",
    "quick_reference_cards": [{{
      "card_id": "",
      "role": "",
      "module": "",
      "task_name": "",
      "task_frequency": "Daily|Weekly|Monthly|Ad-hoc",
      "erp_menu_path": "",
      "erp_transaction_code": "",
      "prerequisites": [],
      "steps": [{{
        "step_no": 0,
        "action": "",
        "field_name": "",
        "value_or_guidance": "",
        "screenshot_note": ""
      }}],
      "tips": [],
      "common_errors": [{{"error": "", "cause": "", "fix": ""}}],
      "where_to_get_help": ""
    }}]
  }}
}}

Create at least 20 cards across all in-scope modules and key roles. Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_super_user_guide(business_process: str, erp_system: str, modules: list,
                              company_name: str, company_size: str, industry: str) -> dict:
    """Super User Guide — role definition, TTT approach, champion network."""
    prompt = f"""Generate a Super User Programme Guide for {company_name}'s {erp_system} ERP implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Cover: super user definition and selection criteria, train-the-trainer programme design,
super user responsibilities before/during/after go-live, escalation responsibilities,
knowledge base maintenance, champion network structure, and recognition programme.

Return structured JSON:
{{
  "document_title": "Super User Programme Guide",
  "sections": {{
    "programme_overview": "string",
    "selection_criteria": [{{"criterion": "", "weight": "", "assessment_method": ""}}],
    "super_user_by_module": [{{"module": "", "super_user_count": 0, "coverage_area": "", "time_commitment_pct": 0}}],
    "train_the_trainer_programme": {{
      "phase_1": {{"name": "", "content": [], "duration_days": 0, "delivery": ""}},
      "phase_2": {{"name": "", "content": [], "duration_days": 0, "delivery": ""}},
      "phase_3": {{"name": "", "content": [], "duration_days": 0, "delivery": ""}}
    }},
    "pre_golive_responsibilities": ["list of tasks before go-live"],
    "golive_week_responsibilities": ["list of tasks during go-live week"],
    "post_golive_responsibilities": ["list of BAU ongoing tasks"],
    "escalation_path": [{{"issue_type": "", "first_contact": "", "if_unresolved": "", "sla": ""}}],
    "knowledge_base_maintenance": {{"tool": "", "update_frequency": "", "review_process": ""}},
    "champion_network": {{"governance": "", "meeting_cadence": "", "communication_channel": "", "recognition_programme": ""}},
    "super_user_metrics": [{{"metric": "", "target": "", "reporting": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_training_schedule(business_process: str, erp_system: str, modules: list,
                               company_name: str, company_size: str, industry: str) -> dict:
    """Training Delivery Schedule — sessions, audiences, materials, logistics."""
    prompt = f"""Generate a Training Delivery Schedule for {company_name}'s {erp_system} ERP go-live programme.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Create a comprehensive training schedule covering 8-12 weeks prior to go-live through 4 weeks post go-live.
Include: super user training, end user training, administrator training, refresher sessions.
Per session: course name, audience/cohort, format, trainer, date/week, venue/link, prerequisites, duration, materials.

Return structured JSON:
{{
  "document_title": "Training Delivery Schedule",
  "sections": {{
    "schedule_overview": "string",
    "training_calendar": [{{
      "week_ref": "",
      "phase": "Super User Training|End User Training|Admin Training|Go-Live Support|Refresher",
      "sessions": [{{
        "session_id": "",
        "course_name": "",
        "module": "",
        "audience": "",
        "cohort_size": 0,
        "format": "Classroom|Virtual|eLearning|On-the-job",
        "duration_hours": 0,
        "trainer": "",
        "date_placeholder": "",
        "venue_or_link": "",
        "prerequisites": [],
        "materials_needed": [],
        "completion_tracking": ""
      }}]
    }}],
    "total_sessions": 0,
    "total_learner_days": 0,
    "materials_production_schedule": [{{"material": "", "owner": "", "due_date": "", "status": ""}}],
    "training_room_requirements": [{{"date_range": "", "rooms_needed": 0, "tech_requirements": []}}],
    "completion_tracking": {{"tool": "", "reporting_cadence": "", "escalation_for_non_completion": ""}}
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


# ── Go-Live & Post Go-Live ────────────────────────────────────────────────────

def generate_cutover_plan(business_process: str, erp_system: str, modules: list,
                          company_name: str, company_size: str, industry: str) -> dict:
    """Cutover Plan — hour-by-hour cutover weekend, go/no-go criteria, rollback trigger."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a detailed Cutover Plan for {company_name}'s {erp_system} go-live.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:800] if oob else ''}

Include: cutover strategy, freeze dates, hour-by-hour cutover weekend task list,
task owner matrix, go/no-go decision criteria with decision meeting schedule,
rollback trigger and rollback procedure, communication plan during cutover, and hypercare activation.

Return structured JSON:
{{
  "document_title": "Go-Live Cutover Plan",
  "sections": {{
    "cutover_strategy": "string",
    "freeze_schedule": [{{"activity": "", "freeze_date": "", "impacted_teams": [], "communication_required": ""}}],
    "go_no_go_criteria": {{
      "go_criteria": [{{"criterion": "", "owner": "", "evidence_required": ""}}],
      "conditional_go": [{{"condition": "", "workaround": "", "decision_authority": ""}}],
      "no_go_criteria": [{{"criterion": "", "trigger": "", "consequence": ""}}],
      "decision_meetings": [{{"meeting": "", "date_placeholder": "", "attendees": [], "decision_by": ""}}]
    }},
    "cutover_task_list": [{{
      "task_id": "",
      "day_time": "",
      "task": "",
      "owner": "",
      "duration_mins": 0,
      "dependencies": [],
      "success_criteria": "",
      "escalation_contact": "",
      "rollback_impact": "Critical|Major|Minor"
    }}],
    "rollback_plan": {{
      "rollback_decision_window": "",
      "rollback_trigger": [{{"trigger": "", "decision_maker": "", "action": ""}}],
      "rollback_steps": [{{"step": 0, "action": "", "owner": "", "duration_mins": 0}}],
      "communication_on_rollback": ""
    }},
    "hypercare_activation": {{"start_time": "", "team_structure": [], "war_room_location": "", "escalation_path": "", "duration": ""}},
    "cutover_communication": [{{"time": "", "audience": "", "message": "", "channel": "", "owner": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_post_golive_support_model(business_process: str, erp_system: str, modules: list,
                                       company_name: str, company_size: str, industry: str) -> dict:
    """Post Go-Live Support Model — L1/L2/L3, SLAs, ticket management, BAU transition."""
    prompt = f"""Generate a Post Go-Live Support Model for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Design the full support model: L1/L2/L3 tier definitions, priority levels (P1-P4) with SLAs,
support team structure during hypercare vs BAU, ticket management tool and workflow,
known issues log format, escalation to vendor support, BAU IT transition timeline, and success metrics.

Return structured JSON:
{{
  "document_title": "Post Go-Live Support Model",
  "sections": {{
    "support_model_overview": "string",
    "support_tiers": [{{
      "tier": "L1|L2|L3",
      "name": "",
      "owner": "",
      "scope": [],
      "team_composition": "",
      "tools_access": [],
      "escalation_to": ""
    }}],
    "priority_slas": [{{
      "priority": "P1|P2|P3|P4",
      "definition": "",
      "examples": [],
      "initial_response": "",
      "resolution_target": "",
      "escalation_at": "",
      "communication_frequency": ""
    }}],
    "ticket_management": {{
      "tool": "",
      "ticket_categories": [],
      "auto_routing_rules": [],
      "escalation_workflow": "",
      "reporting_dashboard": ""
    }},
    "hypercare_model": {{
      "duration_weeks": 0,
      "war_room_hours": "",
      "daily_standup": "",
      "known_issues_log": "",
      "si_resource_plan": ""
    }},
    "bau_transition": {{
      "transition_criteria": [],
      "transition_schedule": [{{"week": 0, "activity": "", "milestone": ""}}],
      "knowledge_transfer_plan": ""
    }},
    "vendor_support_model": {{"vendor": "", "support_tier": "", "account_manager": "", "escalation_path": "", "portal": ""}},
    "success_metrics": [{{"metric": "", "target": "", "reporting_frequency": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_operations_runbook(business_process: str, erp_system: str, modules: list,
                                company_name: str, company_size: str, industry: str) -> dict:
    """Operations Runbook — daily/weekly/monthly admin tasks, batch schedule, monitoring."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate an IT Operations Runbook for {company_name}'s {erp_system} environment.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:800] if oob else ''}

Document all system operations procedures: daily/weekly/monthly admin tasks, batch job schedule,
system monitoring checklist, backup and recovery procedures, user management procedures,
performance monitoring, patch management calendar, and incident response procedures.

Return structured JSON:
{{
  "document_title": "IT Operations Runbook — {erp_system}",
  "sections": {{
    "system_overview": {{"environment": "", "hosting": "", "support_model": "", "emergency_contacts": []}},
    "daily_tasks": [{{"time": "", "task": "", "owner": "", "erp_menu_path": "", "success_criteria": "", "failure_action": ""}}],
    "weekly_tasks": [{{"day": "", "task": "", "owner": "", "procedure": "", "output": ""}}],
    "monthly_tasks": [{{"week": "", "task": "", "owner": "", "procedure": "", "regulatory_requirement": ""}}],
    "batch_job_schedule": [{{"job_name": "", "description": "", "schedule": "", "dependency": "", "owner": "", "failure_procedure": "", "sla": ""}}],
    "monitoring_checklist": [{{"check": "", "frequency": "", "tool": "", "threshold": "", "alert_action": ""}}],
    "backup_recovery": {{"backup_schedule": "", "retention": "", "restore_procedure": "string", "test_frequency": ""}},
    "user_management": [{{"procedure": "", "trigger": "", "steps": [], "approval_required": "", "tool": ""}}],
    "patch_management": {{"schedule": "", "approval_process": "", "test_environment": "", "rollback_plan": ""}},
    "incident_procedures": [{{"incident_type": "", "steps": [], "owner": "", "escalation": "", "documentation": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_post_implementation_review(business_process: str, erp_system: str, modules: list,
                                        company_name: str, company_size: str, industry: str) -> dict:
    """Post-Implementation Review — objectives vs achieved, lessons learned, recommendations."""
    prompt = f"""Generate a Post-Implementation Review (PIR) for {company_name}'s {erp_system} implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Compare original objectives vs what was achieved. Include: project delivery performance,
benefits delivery status, technical performance assessment, vendor performance, team performance,
comprehensive lessons learned (what went well, what to improve), and recommendations for the next programme.

Return structured JSON:
{{
  "document_title": "Post-Implementation Review",
  "sections": {{
    "executive_summary": "string",
    "original_objectives": [{{"objective": "", "measure": "", "target": "", "achieved": "", "variance": "", "rating": "Green|Amber|Red"}}],
    "project_delivery_performance": {{
      "planned_duration": "",
      "actual_duration": "",
      "schedule_variance": "",
      "planned_budget": "",
      "actual_cost": "",
      "budget_variance": "",
      "scope_changes_count": 0
    }},
    "technical_performance": [{{"area": "", "planned": "", "actual": "", "assessment": "Exceeds|Meets|Below"}}],
    "benefits_realised": [{{"benefit": "", "baseline": "", "target": "", "actual_at_6m": "", "tracking_status": ""}}],
    "vendor_performance": [{{"vendor": "", "area": "", "rating": "", "strengths": [], "improvements_needed": []}}],
    "lessons_learned": {{
      "what_went_well": [{{"area": "", "observation": "", "recommendation_for_future": ""}}],
      "what_to_improve": [{{"area": "", "observation": "", "root_cause": "", "recommendation_for_future": ""}}],
      "key_risk_realisations": [{{"risk": "", "outcome": "", "prevention_next_time": ""}}]
    }},
    "recommendations": [{{"recommendation": "", "priority": "", "owner": "", "timeline": ""}}],
    "celebration_highlights": ["list of achievements worth recognising"],
    "pir_sign_off": [{{"role": "", "name_placeholder": "", "date": ""}}]
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_benefits_realisation(business_process: str, erp_system: str, modules: list,
                                  company_name: str, company_size: str, industry: str) -> dict:
    """Benefits Realisation Plan — tracking framework, quarterly targets, ownership."""
    prompt = f"""Generate a Benefits Realisation Plan for {company_name}'s {erp_system} ERP transformation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Design the full benefits tracking framework with 2-year post go-live tracking.
For each benefit: ID, description, metric, baseline, quarterly targets, measurement method,
data source, benefit owner, and review schedule. Include a benefits governance model.

Return structured JSON:
{{
  "document_title": "Benefits Realisation Plan",
  "sections": {{
    "overview": "string — benefits management approach",
    "benefits_register": [{{
      "benefit_id": "",
      "benefit_name": "",
      "category": "Financial|Operational|Strategic|Risk Reduction",
      "description": "",
      "metric": "",
      "unit_of_measure": "",
      "baseline_value": "",
      "baseline_date": "",
      "targets": [{{"period": "", "target_value": "", "target_date": ""}}],
      "measurement_method": "",
      "data_source": "",
      "benefit_owner": "",
      "dependencies": [],
      "risk_to_realisation": "",
      "erp_modules_enabling": []
    }}],
    "financial_summary": {{
      "total_annual_benefits_target": "",
      "cumulative_5yr_benefits": "",
      "break_even_date": "",
      "roi_at_5yr": ""
    }},
    "governance_model": {{
      "benefits_committee": "",
      "reporting_frequency": "",
      "review_process": "",
      "escalation_for_missed_targets": ""
    }},
    "tracking_dashboard": [{{"benefit": "", "q1": "", "q2": "", "q3": "", "q4": "", "year1_total": "", "year2_total": "", "rag": ""}}],
    "measurement_calendar": [{{"period": "", "benefits_to_measure": [], "data_collection_method": "", "report_to": ""}}]
  }}
}}

Include at least 15 benefits. Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


# ── Commercial Documents ──────────────────────────────────────────────────────

def generate_statement_of_work(business_process: str, erp_system: str, modules: list,
                               company_name: str, company_size: str, industry: str) -> dict:
    """Statement of Work — scope, deliverables, timeline, pricing, change control."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a professionally structured Statement of Work (SoW) for {company_name}'s {erp_system} ERP implementation engagement.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:800] if oob else ''}

This is a commercially binding document. Include: engagement scope and objectives,
in-scope/out-of-scope items, deliverables list with acceptance criteria, implementation timeline and milestones,
team structure and RACI, payment schedule (milestone-based), assumptions and dependencies,
change control clause, liability and warranty clauses, and sign-off.

Return structured JSON:
{{
  "document_title": "Statement of Work",
  "sections": {{
    "engagement_overview": {{"client": "", "erp_system": "", "engagement_type": "", "effective_date": "", "duration": ""}},
    "scope": {{
      "in_scope": [{{"module": "", "activities": []}}],
      "out_of_scope": ["list of explicitly excluded items"],
      "geographic_scope": ""
    }},
    "deliverables": [{{
      "deliverable_id": "",
      "deliverable_name": "",
      "description": "",
      "phase": "",
      "acceptance_criteria": [],
      "review_period_days": 0,
      "approver": ""
    }}],
    "implementation_timeline": [{{"phase": "", "start_week": 0, "end_week": 0, "milestones": [], "payment_milestone": false}}],
    "team_structure": [{{"role": "", "organisation": "Client|SI|Vendor", "allocation_pct": 0, "responsibilities": []}}],
    "commercial_terms": {{
      "total_contract_value": "",
      "payment_schedule": [{{"milestone": "", "amount": "", "payment_trigger": ""}}],
      "currency": "",
      "expenses_policy": "",
      "rate_card": [{{"role": "", "day_rate": ""}}]
    }},
    "assumptions": ["list of key assumptions underpinning this SoW"],
    "dependencies": ["list of client dependencies"],
    "change_control": "string — change control clause",
    "governance": "string — engagement governance model",
    "warranty_period": "",
    "liability_cap": ""
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_project_proposal(business_process: str, erp_system: str, modules: list,
                              company_name: str, company_size: str, industry: str) -> dict:
    """Project Proposal — executive summary, solution overview, pricing, case studies."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a compelling Project Proposal for {company_name}'s {erp_system} ERP implementation.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:800] if oob else ''}

This is a sales/consulting proposal document. Include: executive summary, understanding of client needs,
proposed solution overview, implementation approach and methodology, project timeline, team credentials,
pricing/commercials, relevant case studies, why choose us (differentiators), and clear next steps.

Return structured JSON:
{{
  "document_title": "ERP Implementation Proposal",
  "sections": {{
    "executive_summary": "string — 3 paragraphs: challenge, solution, value",
    "understanding_of_requirements": {{
      "client_challenges": [],
      "business_objectives": [],
      "critical_success_factors": []
    }},
    "proposed_solution": {{
      "erp_system": "",
      "deployment_model": "",
      "modules_proposed": [],
      "implementation_approach": "",
      "vendor_methodology": "",
      "key_design_decisions": []
    }},
    "implementation_plan": [{{"phase": "", "duration_weeks": 0, "activities": [], "deliverables": [], "team_days": 0}}],
    "timeline_summary": {{"total_duration_weeks": 0, "go_live_date_estimate": "", "key_milestones": [{{"milestone": "", "week": 0}}]}},
    "team_credentials": [{{"role": "", "name_placeholder": "", "experience_years": 0, "relevant_projects": [], "certifications": []}}],
    "commercials": {{
      "implementation_fee": "",
      "licence_estimate": "",
      "infrastructure_estimate": "",
      "total_investment": "",
      "payment_terms": "",
      "optional_additions": []
    }},
    "case_studies": [{{"client_industry": "", "erp_system": "", "scope": "", "outcome": "", "timeline": ""}}],
    "why_choose_us": ["list of 6-8 differentiators"],
    "next_steps": [{{"step": 0, "action": "", "owner": "", "timeline": ""}}],
    "validity_period": ""
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


# ── Security & Continuity ─────────────────────────────────────────────────────

def generate_business_continuity_plan(business_process: str, erp_system: str, modules: list,
                                      company_name: str, company_size: str, industry: str) -> dict:
    """Business Continuity Plan — BIA, recovery strategies, BCP team, testing."""
    prompt = f"""Generate a Business Continuity Plan (BCP) for {company_name} covering their {erp_system} ERP environment.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}

Cover: BCP scope and objectives, Business Impact Analysis (BIA) for critical processes,
maximum tolerable downtime (MTD) and RTO/RPO per process, disruption scenarios,
recovery strategies, BCP team roles, communication plan during incident, BCP testing schedule.

Return structured JSON:
{{
  "document_title": "Business Continuity Plan",
  "sections": {{
    "bcp_overview": {{"scope": "", "objectives": [], "version": "1.0", "owner": "", "review_date": ""}},
    "business_impact_analysis": [{{
      "business_process": "",
      "erp_modules_supporting": [],
      "criticality": "Critical|High|Medium|Low",
      "maximum_tolerable_downtime_hours": 0,
      "rto_hours": 0,
      "rpo_hours": 0,
      "financial_impact_per_hour": "",
      "reputational_impact": "",
      "regulatory_impact": "",
      "manual_workaround_possible": true,
      "manual_workaround_description": ""
    }}],
    "disruption_scenarios": [{{
      "scenario": "",
      "likelihood": "High|Medium|Low",
      "trigger": "",
      "affected_systems": [],
      "recovery_strategy": "",
      "recovery_steps": [],
      "estimated_recovery_time": ""
    }}],
    "bcp_team": [{{"role": "", "name_placeholder": "", "phone": "", "responsibilities": [], "alternate": ""}}],
    "communication_plan": [{{"trigger": "", "audience": "", "message": "", "channel": "", "owner": "", "timeline": ""}}],
    "recovery_procedures": [{{"process": "", "step": 0, "action": "", "owner": "", "system_requirement": ""}}],
    "testing_schedule": [{{"test_type": "", "frequency": "", "scope": "", "owner": "", "last_tested": "", "lessons_actions": ""}}],
    "bcp_maintenance": "string — how the plan is kept current"
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


def generate_disaster_recovery_plan(business_process: str, erp_system: str, modules: list,
                                    company_name: str, company_size: str, industry: str) -> dict:
    """Disaster Recovery Plan — DR architecture, failover procedures, DR test plan."""
    oob = _get_oob_context(erp_system, modules, industry)
    prompt = f"""Generate a Disaster Recovery Plan (DRP) for {company_name}'s {erp_system} ERP platform.

INDUSTRY: {industry} | SIZE: {company_size}
MODULES: {', '.join(modules)}
CONTEXT: {business_process}
OOB KNOWLEDGE: {oob[:800] if oob else ''}

Cover: DR scope, recovery objectives (RTO/RPO per service), DR architecture description,
technical failover procedures (step-by-step), DR team and roles, vendor DR contacts,
DR test plan, and annual DR test report template. Reference {erp_system} cloud-native DR capabilities.

Return structured JSON:
{{
  "document_title": "Disaster Recovery Plan",
  "sections": {{
    "dr_overview": {{"scope": "", "version": "1.0", "owner": "", "review_date": "", "classification": "Confidential"}},
    "recovery_objectives": [{{
      "service": "",
      "erp_modules": [],
      "rto_hours": 0,
      "rpo_hours": 0,
      "current_dr_capability_rto": 0,
      "gap": "",
      "priority": "P1|P2|P3"
    }}],
    "dr_architecture": {{
      "primary_site": "",
      "dr_site": "",
      "replication_method": "",
      "failover_model": "Active-Passive|Active-Active|Cold Standby",
      "erp_dr_capability": "",
      "infrastructure_description": ""
    }},
    "failover_procedures": [{{
      "trigger": "",
      "decision_maker": "",
      "step": 0,
      "action": "",
      "owner": "",
      "command_or_procedure": "",
      "estimated_duration_mins": 0,
      "success_criteria": ""
    }}],
    "failback_procedures": [{{"step": 0, "action": "", "owner": "", "estimated_duration_mins": 0}}],
    "dr_team": [{{"role": "", "name_placeholder": "", "phone": "", "responsibilities": []}}],
    "vendor_dr_contacts": [{{"vendor": "", "support_number": "", "account_id": "", "dr_sla": ""}}],
    "dr_test_plan": [{{"test_type": "Full DR Failover|Component Test|Tabletop Exercise", "frequency": "", "scope": "", "success_criteria": [], "owner": ""}}],
    "dr_test_report_template": {{"sections": ["Test Date", "Test Type", "Scope", "RTO Achieved", "RPO Achieved", "Issues Found", "Corrective Actions", "Sign-Off"]}},
    "continuous_improvement": "string — how DR capability is reviewed and improved"
  }}
}}

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))


# ---------------------------------------------------------------------------
# ERP Test Automation Scripts
# ---------------------------------------------------------------------------

_ERP_TEST_TOOLS = {
    "SAP S/4HANA": "SAP TAO (Test Automation Optimizer), eCATT (Extended Computer Aided Test Tool), ABAP Unit Test Framework, SAP Solution Manager CBTA, Tricentis Tosca SAP accelerator",
    "Microsoft Dynamics 365 F&O": "RSAT (Regression Suite Automation Tool) + Azure DevOps, Selenium WebDriver, Power Automate Desktop, Task Recorder + BPM library",
    "Microsoft Dynamics 365 Business Central": "RSAT for Business Central, AL Test Framework, PowerShell API scripts, Business Central Sandbox testing",
    "Microsoft Dynamics 365 CRM (Customer Engagement)": "Playwright + Power Apps Test Studio, D365 UI Test Toolkit, Microsoft Test Manager, EasyRepro (open source)",
    "Microsoft Dynamics 365 Contact Centre (CCaaS)": "Power Apps Test Studio, Playwright for Omnichannel, Postman for Omnichannel REST APIs, Azure Load Testing",
    "Oracle Fusion Cloud ERP": "Oracle Application Testing Suite (OATS), Selenium WebDriver, Oracle Load Testing (OLT), REST API testing with Postman/Newman",
    "Workday": "Workday Testing Cloud (native), Selenium + Workday UI selectors, Tricentis Tosca Workday Accelerator, Workday Web Services REST API testing",
    "Oracle NetSuite": "SuiteScript 2.x Unit Testing (Jest), SuiteTalk SOAP/REST API testing (Postman), Selenium for SuiteCommerce",
    "Infor CloudSuite": "Infor ION API testing (Postman/Newman), Selenium WebDriver for Infor OS, ION Desk workflow testing",
    "Epicor ERP": "Epicor REST API testing (Postman), Selenium for Epicor Kinetic UI, Epicor Service Connect testing, DMT validation scripts",
    "Sage Intacct / Sage X3": "Sage Intacct REST API testing (Postman/Newman), Sage X3 Web Services testing, Selenium for Sage web UI",
    "IFS Cloud": "IFS Connect REST API testing (Postman), Selenium for IFS Aurena UI, IFS integration testing via ION",
}


def generate_test_automation_scripts(business_process: str, erp_system: str, modules: list,
                                     company_name: str, company_size: str, industry: str) -> dict:
    """ERP-native + open-source test automation scripts for all selected modules."""
    tools = _ERP_TEST_TOOLS.get(
        erp_system,
        "Selenium WebDriver, REST API testing (Postman/Newman), UI automation scripts",
    )
    prompt = f"""You are a Senior QA Automation Engineer specialising in ERP test automation for {erp_system}.

Generate a comprehensive Test Automation Scripts document for {company_name} ({company_size}, {industry}).
Modules in scope: {', '.join(modules)}.

{erp_system} test automation toolchain: {tools}

Business context: {business_process[:500] if business_process else 'Standard ERP implementation'}

Return a comprehensive JSON document:
{{
  "document_title": "Test Automation Scripts — {erp_system} Implementation",
  "executive_summary": "...",
  "automation_strategy": {{
    "approach": "...",
    "toolchain": "{tools}",
    "automation_pyramid": {{
      "unit_tests_pct": 0,
      "integration_tests_pct": 0,
      "ui_e2e_tests_pct": 0
    }},
    "ci_cd_integration": "...",
    "test_data_strategy": "...",
    "environment_strategy": "..."
  }},
  "erp_native_tools": [
    {{
      "tool_name": "...",
      "tool_type": "ERP-native | Open-source | Commercial",
      "applies_to_modules": ["..."],
      "setup_steps": ["step 1", "step 2"],
      "licensing": "...",
      "official_docs_url": "..."
    }}
  ],
  "module_automation_suites": [
    {{
      "module": "one per module from: {', '.join(modules)}",
      "automation_tool": "primary tool for this module in {erp_system}",
      "test_scenarios": [
        {{
          "scenario_id": "TS-001",
          "scenario_name": "...",
          "test_type": "Unit | Integration | E2E | Regression | Performance",
          "priority": "P1 | P2 | P3",
          "preconditions": ["..."],
          "test_steps": ["step 1", "step 2", "step 3"],
          "expected_result": "...",
          "automation_feasibility": "High | Medium | Low — reason",
          "script_template": "// {erp_system}-specific script snippet\\n// Real syntax: ABAP for SAP, X++ for D365 F&O, AL for BC, JS/REST for others\\n// Demonstrate actual automation approach"
        }}
      ],
      "api_test_examples": [
        {{
          "endpoint": "...",
          "method": "GET | POST | PATCH | DELETE",
          "request_body": "{{...}}",
          "expected_response_fields": ["field1", "field2"],
          "postman_collection_note": "..."
        }}
      ],
      "coverage_target_pct": 0,
      "estimated_automation_days": 0
    }}
  ],
  "regression_suite": {{
    "regression_frequency": "Sprint | Release | Weekly",
    "smoke_test_duration_mins": 0,
    "full_regression_duration_hours": 0,
    "critical_paths": ["..."],
    "flaky_test_mitigation": "..."
  }},
  "performance_load_tests": [
    {{
      "module": "...",
      "tool": "...",
      "scenario": "...",
      "concurrent_users": 0,
      "duration_mins": 0,
      "pass_criteria": "..."
    }}
  ],
  "defect_triage_automation": {{
    "auto_defect_creation": "...",
    "severity_classification_rules": [{{"condition": "...", "severity": "P1 | P2 | P3 | P4"}}],
    "retest_automation": "..."
  }},
  "implementation_roadmap": [
    {{"phase": "Phase 1 — Foundation", "weeks": "1-2", "activities": ["..."], "deliverables": ["..."]}}
  ],
  "roi_estimate": {{
    "manual_test_hours_per_sprint": 0,
    "automated_test_hours_per_sprint": 0,
    "automation_savings_pct": 0,
    "break_even_sprints": 0
  }}
}}

Write actual {erp_system}-specific script templates in the script_template fields — use real syntax (ABAP for SAP, X++ for D365 F&O, AL for Business Central, JavaScript/REST for cloud ERPs).

Return only valid JSON."""
    return _extract_json(_call_claude(
        build_system_prompt(erp_system, modules, company_size, industry=industry, company_name=company_name),
        prompt, max_tokens=8192,
    ))
