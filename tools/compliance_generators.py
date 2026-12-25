"""
Compliance & Security Assessment generators for ERP implementations.
Covers SOC 2, ISO 27001, GDPR, PCI-DSS, HIPAA, Cyber Essentials, NIST CSF, FCA.
"""
from __future__ import annotations
import json
from .ai_client import get_ai_response


COMPLIANCE_FRAMEWORKS: dict[str, dict] = {
    "SOC 2": {
        "full_name": "Service Organization Control 2",
        "body": "AICPA",
        "trust_principles": ["Security", "Availability", "Processing Integrity", "Confidentiality", "Privacy"],
        "types": ["Type I (design)", "Type II (operating effectiveness)"],
        "relevance": "ERP systems hosting customer data, SaaS ERP, cloud deployments",
        "erp_focus": ["access controls", "change management", "incident response", "data encryption", "audit logging"],
    },
    "ISO 27001": {
        "full_name": "ISO/IEC 27001 — Information Security Management",
        "body": "ISO/IEC",
        "controls": "114 controls across 14 domains (Annex A)",
        "relevance": "Global ISMS certification, mandatory in many enterprise contracts",
        "erp_focus": ["asset management", "access control", "cryptography", "supplier relationships", "business continuity"],
    },
    "GDPR": {
        "full_name": "General Data Protection Regulation",
        "body": "EU / UK ICO",
        "principles": ["Lawfulness", "Purpose limitation", "Data minimisation", "Accuracy", "Storage limitation", "Integrity & confidentiality", "Accountability"],
        "relevance": "Any ERP processing EU/UK personal data (HR, CRM, Payroll)",
        "erp_focus": ["data subject rights", "consent management", "data retention", "DPIA", "processor agreements", "breach notification"],
    },
    "PCI-DSS": {
        "full_name": "Payment Card Industry Data Security Standard",
        "body": "PCI Security Standards Council",
        "version": "v4.0",
        "relevance": "ERP handling card payments, order-to-cash, accounts receivable",
        "erp_focus": ["cardholder data environment", "network segmentation", "encryption in transit", "access control", "vulnerability management"],
    },
    "HIPAA": {
        "full_name": "Health Insurance Portability and Accountability Act",
        "body": "US HHS / OCR",
        "rules": ["Privacy Rule", "Security Rule", "Breach Notification Rule"],
        "relevance": "ERP in healthcare — patient billing, HR, supply chain for medical",
        "erp_focus": ["PHI access controls", "audit trails", "encryption", "BAA with vendors", "minimum necessary principle"],
    },
    "NIST CSF": {
        "full_name": "NIST Cybersecurity Framework",
        "body": "NIST (US)",
        "functions": ["Identify", "Protect", "Detect", "Respond", "Recover"],
        "relevance": "Risk-based security baseline, US federal contractors, critical infrastructure",
        "erp_focus": ["asset inventory", "identity management", "anomaly detection", "incident response plan", "recovery testing"],
    },
    "Cyber Essentials": {
        "full_name": "Cyber Essentials / Cyber Essentials Plus",
        "body": "NCSC (UK)",
        "controls": ["Firewalls", "Secure configuration", "User access control", "Malware protection", "Patch management"],
        "relevance": "UK government contracts, baseline security certification",
        "erp_focus": ["patch currency", "admin account controls", "cloud service configuration", "MFA enforcement"],
    },
    "FCA": {
        "full_name": "FCA Operational Resilience & SYSC Requirements",
        "body": "Financial Conduct Authority (UK)",
        "rules": ["SYSC 8", "PS21/3 Operational Resilience", "DORA (EU)"],
        "relevance": "UK financial services firms — banks, insurers, investment firms using ERP",
        "erp_focus": ["important business services", "impact tolerances", "third-party outsourcing", "incident notification", "recovery time objectives"],
    },
}


_FRAMEWORK_QUESTIONS: dict[str, list[str]] = {
    "SOC 2": [
        "Is the ERP hosted on-premise, in a private cloud, or via a SaaS vendor?",
        "Are audit logs enabled and retained for all user activity in the ERP?",
        "Is multi-factor authentication (MFA) enforced for all ERP users?",
        "Is there a formal change management process for ERP configuration changes?",
        "Are encryption at rest and in transit enabled for all ERP data stores?",
        "Is there a documented incident response plan covering ERP outages?",
        "What is the target availability SLA for the ERP system?",
    ],
    "ISO 27001": [
        "Has an information asset register been created covering ERP data assets?",
        "Is there a formal risk assessment process (ISO 31000 or equivalent)?",
        "Are supplier/vendor contracts (ERP vendor, hosting) reviewed for security clauses?",
        "Is role-based access control (RBAC) enforced across all ERP modules?",
        "Is there a documented business continuity and disaster recovery plan for ERP?",
        "Are security awareness training records maintained for ERP users?",
        "Is there a formal patch management schedule for the ERP application and OS?",
    ],
    "GDPR": [
        "What categories of personal data does the ERP process (HR, payroll, CRM, customer)?",
        "Is the ERP vendor a data processor? Is a Data Processing Agreement (DPA) in place?",
        "Is there a lawful basis documented for each personal data processing activity in the ERP?",
        "Are data retention periods configured and enforced in the ERP?",
        "Can the system fulfil Data Subject Access Requests (DSAR) within 30 days?",
        "Has a Data Protection Impact Assessment (DPIA) been completed for the ERP deployment?",
        "Are personal data exports and reports restricted to authorised personnel only?",
        "Is data transferred outside the EEA/UK? If so, what transfer mechanism is in place?",
    ],
    "PCI-DSS": [
        "Does the ERP store, process, or transmit payment card data (PAN, CVV, expiry)?",
        "Is the ERP within scope of the Cardholder Data Environment (CDE)?",
        "Is the ERP network segmented from other systems (firewall/VLAN)?",
        "Are all card data fields masked or tokenised in ERP reports and screens?",
        "Is there a quarterly vulnerability scan and annual penetration test programme?",
        "Are default passwords and system accounts removed or disabled?",
        "Is file integrity monitoring (FIM) in place on ERP servers?",
    ],
    "HIPAA": [
        "Does the ERP process Protected Health Information (PHI) — patient records, billing, HR?",
        "Is a Business Associate Agreement (BAA) in place with the ERP vendor?",
        "Are ERP access logs reviewed regularly for unauthorised PHI access?",
        "Is PHI encrypted at rest and in transit using FIPS 140-2 approved algorithms?",
        "Is there a workforce training programme on PHI handling within the ERP?",
        "What is the documented breach notification timeline if PHI is exposed via the ERP?",
    ],
    "NIST CSF": [
        "Is there a current inventory of all ERP hardware, software, and data assets?",
        "Are ERP accounts governed by a formal identity and access management policy?",
        "Are security events from the ERP ingested into a SIEM or log monitoring tool?",
        "Is there a tested incident response playbook for an ERP security incident?",
        "Are ERP backup and recovery procedures tested at least annually?",
        "What is the Recovery Time Objective (RTO) and Recovery Point Objective (RPO) for the ERP?",
    ],
    "Cyber Essentials": [
        "Are all ERP application and OS patches applied within 14 days of release?",
        "Is MFA enforced for all ERP user accounts, especially admin accounts?",
        "Are ERP admin accounts restricted to named individuals with no shared credentials?",
        "Is the ERP cloud service (Azure/AWS/GCP) configured following CIS benchmarks?",
        "Is endpoint protection in place on all systems accessing the ERP?",
    ],
    "FCA": [
        "Has the firm identified ERP as supporting an 'important business service'?",
        "What are the documented impact tolerances (max downtime) for ERP-supported services?",
        "Is the ERP vendor subject to outsourcing oversight under SYSC 8?",
        "Is there a notification plan to the FCA if the ERP causes a significant service disruption?",
        "Has scenario testing been carried out to validate ERP resilience against outages?",
        "Are DORA (if EU-regulated) third-party ICT risk requirements addressed for the ERP vendor?",
    ],
}


def get_compliance_questions(frameworks: list[str]) -> dict[str, list[str]]:
    """Return assessment questions for the selected compliance frameworks."""
    return {fw: _FRAMEWORK_QUESTIONS.get(fw, []) for fw in frameworks if fw in _FRAMEWORK_QUESTIONS}


def generate_compliance_assessment(
    business_process: str,
    erp_system: str,
    modules: list,
    company_name: str,
    company_size: str,
    industry: str,
    compliance_frameworks: list[str] | None = None,
) -> dict:
    """Generate a multi-framework ERP compliance & security assessment report."""
    if not compliance_frameworks:
        compliance_frameworks = ["SOC 2", "ISO 27001", "GDPR"]

    fw_details = "\n".join(
        f"- **{fw}**: {COMPLIANCE_FRAMEWORKS[fw]['full_name']} ({COMPLIANCE_FRAMEWORKS[fw]['body']}) — "
        f"ERP focus areas: {', '.join(COMPLIANCE_FRAMEWORKS[fw].get('erp_focus', []))}"
        for fw in compliance_frameworks if fw in COMPLIANCE_FRAMEWORKS
    )

    prompt = f"""You are a senior GRC (Governance, Risk & Compliance) consultant specialising in ERP implementations.

Generate a comprehensive ERP Compliance & Security Assessment for:
- Company: {company_name} ({company_size}, {industry})
- ERP System: {erp_system}
- Modules in scope: {', '.join(modules) if modules else 'All modules'}
- Compliance frameworks in scope: {', '.join(compliance_frameworks)}

Framework details:
{fw_details}

Produce a detailed JSON assessment with these exact keys:
{{
  "executive_summary": "3-4 paragraph executive summary covering compliance posture and key risks",
  "scope_statement": "Precise scope: ERP system, modules, data types, deployment model",
  "framework_assessments": [
    {{
      "framework": "framework name",
      "version": "current version/year",
      "applicability_rationale": "why this framework applies to this ERP deployment",
      "compliance_status": "Not Started | In Progress | Partially Compliant | Compliant",
      "key_requirements": ["list of top 8-10 specific requirements for this ERP+framework combination"],
      "gap_analysis": [
        {{
          "control_area": "control area name",
          "requirement": "what is required",
          "current_state": "typical gap for this ERP at this stage",
          "risk_rating": "Critical | High | Medium | Low",
          "effort": "Quick Win (days) | Short Term (weeks) | Long Term (months)"
        }}
      ],
      "erp_native_controls": ["ERP built-in features that address this framework"],
      "third_party_tools": ["recommended tools/integrations to fill gaps"]
    }}
  ],
  "consolidated_risk_register": [
    {{
      "risk_id": "R001",
      "risk": "risk description",
      "frameworks_affected": ["SOC 2", "ISO 27001"],
      "likelihood": "High | Medium | Low",
      "impact": "Critical | High | Medium | Low",
      "inherent_risk": "Critical | High | Medium | Low",
      "mitigation": "specific mitigation action",
      "residual_risk": "High | Medium | Low",
      "owner": "role responsible"
    }}
  ],
  "implementation_roadmap": [
    {{
      "phase": "Phase 1 — Foundation (Weeks 1-4)",
      "objectives": ["objective 1", "objective 2"],
      "deliverables": ["deliverable 1", "deliverable 2"],
      "frameworks_addressed": ["SOC 2", "ISO 27001"]
    }}
  ],
  "control_matrix": [
    {{
      "control_id": "CTRL-001",
      "control_name": "control name",
      "control_type": "Preventive | Detective | Corrective",
      "erp_module": "module name",
      "erp_config_path": "where to configure this in {erp_system}",
      "frameworks": ["SOC 2 CC6.1", "ISO 27001 A.9.4"],
      "testing_procedure": "how to test this control is operating",
      "evidence_artefact": "what evidence to collect for auditors"
    }}
  ],
  "data_classification": {{
    "personal_data_categories": ["HR data", "payroll", "customer records", "etc."],
    "sensitive_categories": ["financial data", "health data if applicable"],
    "data_flows": ["description of key data flows through ERP modules"],
    "retention_schedules": {{"data_type": "retention_period"}}
  }},
  "incident_response_requirements": {{
    "notification_timelines": {{"GDPR": "72 hours to ICO", "FCA": "within hours if operational impact"}},
    "erp_specific_runbooks": ["runbook scenario 1", "runbook scenario 2"],
    "contact_escalation": ["ERP vendor support", "DPO", "CISO", "regulator if required"]
  }},
  "audit_readiness_checklist": [
    {{"item": "checklist item", "framework": "SOC 2", "status": "action required", "owner": "IT Security"}}
  ],
  "recommended_policies": [
    {{"policy_name": "ERP Access Control Policy", "frameworks": ["ISO 27001", "SOC 2"], "priority": "High"}}
  ],
  "cost_estimate": {{
    "compliance_tooling": "£X - £Y range",
    "consulting_days": "X-Y days",
    "internal_effort": "X person-days",
    "certification_fees": "per framework if applicable",
    "total_estimate": "£X - £Y"
  }}
}}

Make all gap analysis, control IDs, and configuration paths specific to {erp_system}. Use realistic UK/EU compliance terminology where applicable."""

    raw = get_ai_response(prompt, max_tokens=6000)
    return _extract_json(raw)


def generate_gdpr_dpia(
    business_process: str,
    erp_system: str,
    modules: list,
    company_name: str,
    company_size: str,
    industry: str,
) -> dict:
    """Generate a GDPR Data Protection Impact Assessment for an ERP deployment."""
    prompt = f"""You are a certified Data Protection Officer (DPO) with deep {erp_system} expertise.

Generate a full GDPR Data Protection Impact Assessment (DPIA) for:
- Organisation: {company_name} ({company_size}, {industry})
- ERP system: {erp_system}
- Modules: {', '.join(modules) if modules else 'All modules'}

Produce JSON with these keys:
{{
  "dpia_reference": "DPIA-ERP-001",
  "dpia_date": "2026",
  "necessity_proportionality": {{
    "purpose_of_processing": "why the ERP processes personal data",
    "lawful_basis": [{{"module": "HR", "basis": "Contract/Legal Obligation", "article": "Art 6(1)(b)"}}],
    "necessity_assessment": "assessment that processing is necessary",
    "proportionality_assessment": "assessment that scope is proportionate"
  }},
  "data_inventory": [
    {{
      "module": "HR",
      "data_subjects": "employees",
      "personal_data_categories": ["name", "address", "bank details"],
      "special_categories": ["health data if occupational health module"],
      "volume_estimate": "approximate number of records",
      "retention_period": "7 years (employment law)",
      "legal_basis": "Article 6(1)(b) + Article 9(2)(b)"
    }}
  ],
  "risk_assessment": [
    {{
      "risk_scenario": "Unauthorised access to payroll data via ERP",
      "data_subjects_affected": "all employees",
      "likelihood_before_controls": "Medium",
      "severity": "High",
      "inherent_risk": "High",
      "controls": ["role-based access control", "MFA", "audit logging"],
      "residual_likelihood": "Low",
      "residual_risk": "Low"
    }}
  ],
  "data_flows": [
    {{
      "flow_id": "DF-001",
      "from": "HR module",
      "to": "Payroll bureau / third party",
      "mechanism": "SFTP / API",
      "data_categories": ["payroll data"],
      "transfer_basis": "DPA in place (Art 28)",
      "third_country_transfer": false
    }}
  ],
  "data_subject_rights": [
    {{
      "right": "Right of Access (DSAR)",
      "erp_capability": "how {erp_system} supports this",
      "process": "step-by-step process to fulfil within 30 days",
      "limitation": "any limitations or complexity"
    }}
  ],
  "third_party_processors": [
    {{
      "processor": "ERP vendor / hosting provider",
      "role": "Data Processor",
      "dpa_in_place": true,
      "transfer_mechanism": "SCCs / Adequacy Decision",
      "sub_processors": ["cloud hosting", "support services"]
    }}
  ],
  "privacy_by_design_measures": [
    "data minimisation configuration steps in {erp_system}",
    "field-level encryption for sensitive data",
    "purpose limitation through module access controls"
  ],
  "dpo_consultation": {{
    "consultation_required": true,
    "rationale": "large scale processing of employee data",
    "dpo_recommendation": "DPIA approved subject to implementing identified controls"
  }},
  "supervisory_authority_consultation": {{
    "required": false,
    "rationale": "residual risks are low after controls implementation"
  }},
  "review_schedule": "Annual review or on significant ERP change",
  "approval": {{
    "prepared_by": "DPO / Privacy Team",
    "reviewed_by": "CISO",
    "approved_by": "Data Controller (CEO/Board)",
    "next_review": "2027"
  }}
}}

Tailor all capability descriptions and configuration steps specifically to {erp_system}."""

    raw = get_ai_response(prompt, max_tokens=5000)
    return _extract_json(raw)


def generate_soc2_readiness(
    business_process: str,
    erp_system: str,
    modules: list,
    company_name: str,
    company_size: str,
    industry: str,
) -> dict:
    """Generate a SOC 2 Type II readiness assessment for an ERP implementation."""
    prompt = f"""You are a Big 4 IT audit partner specialising in SOC 2 examinations for ERP environments.

Generate a SOC 2 Type II readiness assessment for:
- Organisation: {company_name} ({company_size}, {industry})
- ERP: {erp_system}
- Modules: {', '.join(modules) if modules else 'All modules'}

Produce JSON:
{{
  "soc2_scope": {{
    "trust_service_principles": ["Security (mandatory)", "Availability", "Confidentiality"],
    "in_scope_systems": ["{erp_system} application", "hosting infrastructure", "supporting tools"],
    "out_of_scope": ["end-user devices", "physical facilities if not relevant"],
    "observation_period": "12 months (Type II standard)"
  }},
  "common_criteria": [
    {{
      "cc_ref": "CC6.1",
      "criterion": "Logical and physical access controls",
      "erp_controls": ["RBAC configuration", "privileged account management", "user provisioning/deprovisioning process"],
      "readiness_status": "Partially Ready",
      "gaps": ["gap description"],
      "remediation": "remediation action",
      "evidence_required": ["screenshots of RBAC config", "user access review records"]
    }}
  ],
  "complementary_user_entity_controls": [
    {{
      "cuec": "Customer must enforce MFA for all ERP user accounts",
      "owner": "IT Admin",
      "how_to_evidence": "MFA policy document + Azure AD / {erp_system} config screenshot"
    }}
  ],
  "testing_programme": [
    {{
      "control_id": "ERP-CC6.1-001",
      "control": "User access reviews",
      "test_procedure": "Inspect quarterly access review records for the {erp_system} user base",
      "sample_size": "25 users (haphazard selection)",
      "frequency": "Quarterly",
      "responsible": "IT Security"
    }}
  ],
  "readiness_scorecard": {{
    "overall_readiness": "65%",
    "by_principle": {{
      "Security": "70%",
      "Availability": "60%",
      "Confidentiality": "55%"
    }},
    "critical_gaps": 3,
    "high_gaps": 5,
    "medium_gaps": 8
  }},
  "pre_audit_remediation_plan": [
    {{
      "priority": 1,
      "control_gap": "No formal quarterly user access reviews",
      "risk": "CC6.1 — potential over-privileged access undetected",
      "action": "Implement {erp_system} access review workflow",
      "owner": "IT Security Manager",
      "target_date": "Q1 2027",
      "effort": "2 weeks"
    }}
  ],
  "audit_firm_selection_guidance": {{
    "recommended_firms": ["Big 4", "Top 10 specialist IT audit firms"],
    "erp_expertise_to_seek": "{erp_system} certified auditors",
    "timeline": "Allow 6-9 months from readiness to report issuance",
    "cost_estimate": "£30,000 - £80,000 depending on scope"
  }}
}}"""

    raw = get_ai_response(prompt, max_tokens=5000)
    return _extract_json(raw)


def generate_iso27001_mapping(
    business_process: str,
    erp_system: str,
    modules: list,
    company_name: str,
    company_size: str,
    industry: str,
) -> dict:
    """Generate ISO 27001 Annex A controls mapping to ERP modules."""
    prompt = f"""You are an ISO 27001 Lead Implementer with deep expertise in {erp_system}.

Generate an ISO 27001:2022 controls mapping for the ERP implementation:
- Organisation: {company_name} ({company_size}, {industry})
- ERP: {erp_system}
- Modules: {', '.join(modules) if modules else 'All modules'}

Produce JSON with:
{{
  "isms_scope": "ERP system and supporting infrastructure at {company_name}",
  "controls_mapping": [
    {{
      "clause": "5.15",
      "control": "Access control",
      "erp_module": "Security / Administration",
      "implementation_guidance": "specific steps to implement in {erp_system}",
      "evidence_artefacts": ["RBAC role definitions", "access review records"],
      "erp_native": true,
      "gaps": ["gaps if any"],
      "status": "Implemented | Partially Implemented | Not Implemented | Not Applicable"
    }}
  ],
  "statement_of_applicability": [
    {{
      "control": "5.15 Access control",
      "applicable": true,
      "implementation_status": "Implemented",
      "justification": "why included/excluded"
    }}
  ],
  "risk_treatment_plan": [
    {{
      "risk": "Unauthorised access to financial data in ERP",
      "treatment": "Mitigate",
      "controls": ["5.15 Access control", "5.17 Authentication information"],
      "residual_risk": "Low",
      "review_date": "Annual"
    }}
  ],
  "certification_roadmap": [
    {{
      "stage": "Stage 1 — Documentation review",
      "timeline": "Month 1-2",
      "deliverables": ["ISMS scope document", "SOA", "risk register"]
    }},
    {{
      "stage": "Stage 2 — Implementation audit",
      "timeline": "Month 4-6",
      "deliverables": ["Evidence packs per control", "corrective action plan"]
    }}
  ],
  "continuous_improvement": {{
    "internal_audit_schedule": "Bi-annual ERP control review",
    "management_review": "Annual ISMS management review",
    "incident_learning": "Post-incident reviews feed into risk register",
    "surveillance_audit": "Annual (between 3-year certification cycles)"
  }}
}}

Cover all 93 ISO 27001:2022 Annex A controls relevant to an ERP environment. Mark non-applicable ones clearly."""

    raw = get_ai_response(prompt, max_tokens=5500)
    return _extract_json(raw)


def generate_pci_dss_review(
    business_process: str,
    erp_system: str,
    modules: list,
    company_name: str,
    company_size: str,
    industry: str,
) -> dict:
    """Generate a PCI-DSS v4.0 scope and compliance review for ERP."""
    prompt = f"""You are a PCI-DSS QSA (Qualified Security Assessor) with expertise in ERP payment environments.

Generate a PCI-DSS v4.0 scope and compliance review for:
- Organisation: {company_name} ({company_size}, {industry})
- ERP: {erp_system}
- Modules: {', '.join(modules) if modules else 'All modules'}

Produce JSON:
{{
  "cde_scoping": {{
    "in_scope_systems": ["ERP order management", "accounts receivable", "payment gateway integration"],
    "out_of_scope_justification": "cardholder data isolated via tokenisation/segmentation",
    "cardholder_data_flows": ["customer → ERP order → payment gateway → acquirer"],
    "pan_storage": "PANs should NOT be stored in ERP — use token reference only",
    "merchant_level": "Level 1-4 based on transaction volume"
  }},
  "requirements_assessment": [
    {{
      "requirement": "Req 1 — Network Security Controls",
      "erp_relevance": "high",
      "controls_needed": ["firewall rules isolating ERP CDE", "network diagrams"],
      "erp_config": "how to configure network controls for {erp_system}",
      "status": "Not Assessed",
      "gaps": ["gap description"]
    }}
  ],
  "customised_approach": {{
    "applicable": false,
    "rationale": "standard approach used as defined controls are achievable"
  }},
  "sam_assessment": {{
    "targeted_risk_analysis_required": true,
    "controls_using_customised_approach": []
  }},
  "tokenisation_strategy": {{
    "recommendation": "Implement payment tokenisation to remove PAN from ERP scope",
    "supported_gateways": ["Stripe", "Adyen", "Braintree", "Worldpay"],
    "erp_integration": "how to integrate token vault with {erp_system} order management"
  }},
  "quarterly_actions": ["ASV vulnerability scan", "access review", "log review"],
  "annual_actions": ["penetration test", "policy review", "SAQ/ROC submission"],
  "descoping_opportunities": [
    "Replace stored PANs with tokens",
    "Isolate payment processing to separate micro-service outside ERP",
    "Use P2PE terminal to remove ERP from cardholder data flow"
  ]
}}"""

    raw = get_ai_response(prompt, max_tokens=4500)
    return _extract_json(raw)


def generate_security_risk_register(
    business_process: str,
    erp_system: str,
    modules: list,
    company_name: str,
    company_size: str,
    industry: str,
) -> dict:
    """Generate a comprehensive security risk register for ERP implementation."""
    prompt = f"""You are a CISO with 20 years of ERP security experience across {erp_system} deployments.

Generate a comprehensive security risk register for:
- Organisation: {company_name} ({company_size}, {industry})
- ERP: {erp_system}
- Modules: {', '.join(modules) if modules else 'All modules'}

Produce JSON:
{{
  "risk_methodology": {{
    "framework": "ISO 31000 / NIST SP 800-30",
    "likelihood_scale": {{"1": "Rare", "2": "Unlikely", "3": "Possible", "4": "Likely", "5": "Almost Certain"}},
    "impact_scale": {{"1": "Negligible", "2": "Minor", "3": "Moderate", "4": "Major", "5": "Catastrophic"}},
    "risk_appetite": "Low for data breach, Medium for availability"
  }},
  "risks": [
    {{
      "risk_id": "ERP-SEC-001",
      "category": "Access Control",
      "risk_title": "Privileged account compromise",
      "threat_source": "Malicious insider / external attacker",
      "vulnerability": "Overprivileged ERP admin accounts without MFA",
      "impact_description": "Full ERP data exfiltration, financial fraud",
      "affected_modules": ["Finance", "HR", "Security Admin"],
      "affected_frameworks": ["SOC 2 CC6.1", "ISO 27001 A.9.4", "GDPR Art 32"],
      "likelihood": 3,
      "impact": 5,
      "inherent_risk_score": 15,
      "inherent_risk_rating": "Critical",
      "current_controls": ["Role-based access control", "audit logging"],
      "control_effectiveness": "Partial",
      "residual_likelihood": 2,
      "residual_impact": 4,
      "residual_risk_score": 8,
      "residual_risk_rating": "High",
      "treatment": "Mitigate",
      "treatment_actions": [
        "Enforce MFA for all {erp_system} admin accounts",
        "Implement privileged access workstations (PAW)",
        "Quarterly privileged account review"
      ],
      "owner": "CISO",
      "review_date": "Q1 2027",
      "erp_config_remediation": "Specific {erp_system} security configuration steps"
    }}
  ],
  "risk_heat_map_summary": {{
    "critical": 2,
    "high": 6,
    "medium": 12,
    "low": 8,
    "top_3_risks": ["ERP-SEC-001", "ERP-SEC-003", "ERP-SEC-007"]
  }},
  "erp_attack_surface": [
    {{
      "vector": "ERP web portal exposure",
      "description": "ERP login portal accessible from internet",
      "mitigation": "MFA, IP allowlisting, WAF"
    }}
  ],
  "third_party_risk": [
    {{
      "vendor": "{erp_system} vendor",
      "risk": "ERP vendor supply chain compromise",
      "controls": ["vendor security assessment", "monitoring vendor advisories", "patch SLA in contract"]
    }}
  ],
  "kri_dashboard": [
    {{"kri": "Failed login attempts > 50/day", "threshold": "10/day", "current": "monitor", "trend": "stable"}},
    {{"kri": "Unpatched critical CVEs > 30 days", "threshold": "0", "current": "monitor", "trend": "action required"}}
  ]
}}

Include 20-25 realistic risks covering all security domains relevant to {erp_system} in {industry}."""

    raw = get_ai_response(prompt, max_tokens=5500)
    return _extract_json(raw)


def _extract_json(raw: str) -> dict:
    """Extract JSON from AI response, handling markdown code fences."""
    import re
    if isinstance(raw, dict):
        return raw
    text = raw.strip()
    match = re.search(r"```(?:json)?\s*([\s\S]+?)```", text)
    if match:
        text = match.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            try:
                return json.loads(text[start:end])
            except json.JSONDecodeError:
                pass
    return {"raw_content": raw, "parse_error": "Could not parse JSON — raw content returned"}
