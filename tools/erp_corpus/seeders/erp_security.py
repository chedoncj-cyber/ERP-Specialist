"""
ERP Security Architecture Corpus Seeder
Sources: ERP Security Architecture Development Document v2.0

Covers ALL ERP platforms:
  - Zero Trust Architecture (universal)
  - IAM / SSO per platform (SAP, Oracle, D365, Workday, NetSuite, Mfg ERPs)
  - SOD configuration per platform (with specific rule refs and transaction codes)
  - Development / Configuration / Deployment Security per platform
  - Security Testing (pen test scope, code review, UAT scripts, post go-live audit)
  - Compliance controls (SOX ITGC, PCAOB, GDPR, ISO 27001) per platform
  - Incident Response Playbooks (ERP-specific)

This seeder replicates the ERP_Security_Architecture_Development_Document_v2 findings
into the ERP Data Caucus so every document generation request benefits from
platform-specific security intelligence via RAG injection.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from tools.erp_corpus.seeder_base import ERPVendorSeeder


# ── SYSTEM PROMPT OVERRIDE for security seeders ──────────────────────────────
# (Used by the AI call chain — the seeder_base uses _SEED_SYSTEM but we keep
#  the same interface and pass our security-specific queries to it)

_SECURITY_PERSONA = (
    "You are a Principal ERP Security Architect with Big-4 advisory background. "
    "You have designed and audited security architectures for SAP S/4HANA, Oracle Fusion Cloud, "
    "Microsoft D365 F&O, Workday, NetSuite, and Manufacturing ERPs (Infor/IFS/Epicor). "
    "You specialise in Zero Trust architecture, Segregation of Duties (SOD) configuration, "
    "IAM/SSO federation, development/configuration/deployment security controls, SOX ITGC, "
    "PCAOB IT controls, GDPR, and ERP-specific security testing (penetration testing, code "
    "review, UAT security scripts). Provide precise, actionable, platform-specific security "
    "guidance (200-300 words). No markdown headers — write in technical prose."
)


class ERPZeroTrustSeeder(ERPVendorSeeder):
    """Zero Trust and Universal IAM controls — platform-agnostic foundation."""
    vendor = "All ERP Platforms"
    region = "Global"

    @property
    def seed_queries(self):
        return [
            ("ZT-001 Zero Trust ERP Architecture",
             "Explain Zero Trust Architecture applied to ERP systems: the three principles (Verify Explicitly, "
             "Use Least Privilege, Assume Breach) and how they apply to SAP, Oracle Fusion, D365, Workday, "
             "and NetSuite. Include Conditional Access, Continuous Access Evaluation (CAE), micro-segmentation "
             "between ERP modules, and how to implement Zero Trust for both cloud SaaS and on-premise ERPs.",
             "Security", "Security Architecture,FRD", "Zero Trust Architecture", "Critical",
             "security,zero_trust,iam,conditional_access,erp,all_platforms"),

            ("ZT-002 ERP IAM SSO Federation",
             "Describe SSO federation patterns for major ERP platforms: SAP S/4HANA using IAS/IPS with Azure AD "
             "or Okta via SAML 2.0; Oracle Fusion using IDCS with SAML/OIDC; D365 F&O native Azure AD OAuth 2.0; "
             "Workday SAML 2.0 as Service Provider; NetSuite SAML 2.0. Include MFA enforcement approach, "
             "device compliance via Conditional Access, and joiner-mover-leaver automation for each.",
             "Security", "Security Architecture,Config", "IAM and SSO", "Critical",
             "security,sso,saml,azure_ad,okta,iam,federation,mfa"),

            ("ZT-003 ERP Privileged Access Management",
             "Explain Privileged Access Management (PAM) for ERP systems: SAP EAM firefighter IDs with session "
             "logging and GRAC_EAM workflow; D365 F&O Azure PIM JIT activation for System Administrator role; "
             "Workday named-only tenant admin with separate admin accounts; Oracle IDCS time-limited admin role "
             "activation; NetSuite administrator role restricted to named users with IP restriction and 2FA. "
             "Include CyberArk/BeyondTrust integration for on-premise ERP admin accounts.",
             "Security", "Security Architecture,Config", "Privileged Access Management", "Critical",
             "security,pam,eam,firefighter,pim,privileged_access,cyberark"),

            ("ZT-004 ERP Network Security Architecture",
             "Describe network security architecture for ERP deployments: cloud ERP network zones (internet-facing "
             "vs application vs data tier), WAF configuration for ERP portals, TLS 1.3 enforcement, "
             "API gateway (Azure APIM/MuleSoft) for ERP REST/SOAP APIs, VPN/ExpressRoute for on-premise ERP, "
             "SAP Web Dispatcher hardening, Oracle Cloud network security groups, D365 Azure Virtual Network "
             "integration, micro-segmentation to prevent lateral movement between ERP modules.",
             "Security", "Security Architecture,Config", "Network Security", "Critical",
             "security,network,waf,tls,api_gateway,vpn,expressroute,segmentation"),

            ("ZT-005 ERP Data Security and Encryption",
             "Explain data security controls for ERP platforms: encryption at rest (AES-256) and in transit "
             "for SAP HANA, Oracle Autonomous DB, Azure SQL (D365), Workday cloud storage, NetSuite cloud; "
             "field-level security for PII/sensitive financial data in each platform; data masking in non-production "
             "environments (SAP client copy masking, Oracle sandbox masking, D365 environment data scrub); "
             "DLP policies to prevent bulk data export; GDPR-required data minimisation in ERP roles.",
             "Security", "Security Architecture,Config", "Data Security", "Critical",
             "security,encryption,data_masking,pii,dlp,gdpr,data_protection"),

            ("ZT-006 ERP API Security",
             "Describe API security controls for ERP REST and SOAP APIs: OAuth 2.0 / API key authentication "
             "per platform (SAP OData OAuth, Oracle REST OAuth/IDCS, D365 AAD app registration, Workday REST "
             "OAuth clients, NetSuite token-based authentication); API gateway rate limiting and throttling; "
             "input validation and injection prevention for ERP API endpoints; SAP UCON (Unified Connectivity) "
             "for RFC call authorisation; audit logging of all API calls with anomaly detection.",
             "Security", "Security Architecture,Config", "API Security", "Critical",
             "security,api,oauth,rest,soap,odata,authentication,rate_limiting"),
        ]


class SAPSecuritySeeder(ERPVendorSeeder):
    """SAP S/4HANA Security — SOD, Dev/Config/Deploy, IAM, Testing, Compliance."""
    vendor = "SAP S/4HANA"
    region = "Global"

    @property
    def seed_queries(self):
        return [
            # ── SAP SOD ────────────────────────────────────────────────────────
            ("SAP-SEC-SOD-001 SAP GRC Access Control SOD Configuration",
             "Explain SAP GRC Access Control 12.0 SOD (Segregation of Duties) configuration: how to set up the "
             "SOD ruleset (530+ standard rules), risk levels (Critical/High/Medium/Low), business function "
             "mapping, running batch SOD analysis (GRAC_BATCH_RISK_ANALYSIS), remediation workflow, and "
             "mitigating controls. Include specific P2P SOD examples: Create Vendor (FK01) vs Approve Vendor, "
             "Post AP Invoice (FB60) vs Release Payment (F110), and how to configure GRC AC to detect these.",
             "Security", "Security Architecture,Config", "SOD Configuration", "Critical",
             "security,sod,grc,access_control,segregation_duties,sap,f110,fb60,fk01"),

            ("SAP-SEC-SOD-002 SAP Emergency Access Management EAM",
             "Describe SAP Emergency Access Management (EAM) firefighter configuration: firefighter ID "
             "creation, firefighter role assignment (not composite roles), owner/controller assignment, "
             "session logging activation (GRAC_EAM transaction), log review workflow, automatic session "
             "termination after timeout, firefighter report (GRAC_EAM_DISPLAY), SOX audit evidence "
             "requirements. Include best practices for firefighter ID naming, approval process, and "
             "ensuring firefighter usage is reviewed within 24 hours.",
             "Security", "Security Architecture,Config", "Emergency Access Management", "Critical",
             "security,eam,firefighter,grc,sox,privileged_access,sap,session_logging"),

            ("SAP-SEC-SOD-003 SAP Role Design and PFCG",
             "Explain SAP S/4HANA role design methodology using PFCG: single roles vs composite roles vs "
             "derived roles, naming convention best practices (Z_FI_AP_CLERK vs Y_ prefix), menu tab "
             "configuration, authorisation object assignment, authorisation field value restrictions, "
             "role transport via CTS, Fiori business role to launchpad tile mapping. Include common "
             "mistakes in SAP role design and how they create SOD conflicts or privilege escalation risks.",
             "Security", "Security Architecture,Config", "Role Design", "Critical",
             "security,pfcg,role_design,authorisation,fiori,sap,sod,transport"),

            # ── SAP Development Security ───────────────────────────────────────
            ("SAP-SEC-DEV-001 SAP Development Environment Security",
             "Explain SAP S/4HANA development environment security controls: developer key registration "
             "(S_DEVELOP authorisation object with ACTVT=02 for change), debug-and-replace restriction in "
             "production (ACTVT=03 display-only debug), SE16N display-only configuration in production "
             "(auth/no_check_in_some_cases parameter), system change option (SE06) set to Not Modifiable "
             "in production, object lock via SE03, and how the Change and Transport System (CTS) enforces "
             "that all code changes flow through the transport route.",
             "Security", "Security Architecture,Config", "Development Security", "Critical",
             "security,sap,development,developer_key,s_develop,debug,se16n,cts,transport"),

            ("SAP-SEC-DEV-002 SAP Configuration Security SPRO IMG",
             "Describe SAP S/4HANA configuration security: restricting SPRO/IMG access to functional "
             "configuration team only, mandatory Customising request creation for all IMG changes (SE10), "
             "client settings via SCC4 (No changes allowed in PRD client), system change option (SE06) "
             "setting to block direct production changes, cross-client vs client-specific settings in T000, "
             "RFC destination security (SM59 — no stored passwords in production RFCs), and how to "
             "audit configuration changes via table change logs.",
             "Security", "Security Architecture,Config", "Configuration Security", "Critical",
             "security,sap,spro,img,configuration,scc4,se06,customising,rfc,sm59"),

            ("SAP-SEC-DEV-003 SAP Transport Management System Security",
             "Explain SAP Transport Management System (STMS) security controls: defining the transport "
             "landscape (DEV > QAS > PRD), blocking direct DEV-to-PRD imports, quality gate approval "
             "process before production import, pre-import syntax and dependency checks, SE01/SE09/SE10 "
             "transport audit log (who released, when imported, objects changed), emergency transport "
             "procedure with EAM firefighter, rollback procedure for failed imports, and how transport "
             "approvals provide SOX CC8.1 change management evidence.",
             "Security", "Security Architecture,Config,Go-Live Checklist", "Deployment Security", "Critical",
             "security,sap,stms,transport,change_management,sox,cc8,deployment,quality_gate"),

            ("SAP-SEC-DEV-004 SAP Basis Hardening",
             "Describe SAP S/4HANA Basis security hardening: RFC gateway security parameter "
             "(gw/reg_no_conn_info, gw/acl_mode), UCON (Unified Connectivity) for RFC call authorisation, "
             "SAP* and DDIC default password change and locking, Security Audit Log activation (SM19) and "
             "analysis (SM20) with event classes (AU1-AU6), ICM (Internet Communication Manager) HTTPS-only "
             "configuration, SAP Web Dispatcher TLS setup, kernel patch cadence, and Security Note "
             "monitoring via SAP Launchpad.",
             "Security", "Security Architecture,Config", "Basis Security Hardening", "Critical",
             "security,sap,basis,rfc_gateway,ucon,sm19,sm20,icm,web_dispatcher,hardening,patches"),

            # ── SAP Compliance ─────────────────────────────────────────────────
            ("SAP-SEC-COMP-001 SAP SOX ITGC Controls Evidence",
             "Explain how SAP S/4HANA provides evidence for SOX ITGC controls: CC6.1 Logical Access — "
             "SU01 user change log, SM20 security audit log, GRC AC SOD risk analysis report, role "
             "transport log; CC8.1 Change Management — SE01 transport log, SCC4 screenshot, TMS import "
             "queue documentation; CC7.1 System Operations — SM21 system log, security monitoring via "
             "SIEM; CC9.2 Risk Mitigation — compensating control documentation, EAM usage log. Include "
             "how to extract and format this evidence for external auditors.",
             "Security", "Compliance Assessment,Security Architecture", "SOX ITGC", "Critical",
             "security,sox,itgc,cc6,cc8,sap,audit_evidence,pcaob,compliance"),

            ("SAP-SEC-TEST-001 SAP Security Testing Penetration Test Scope",
             "Describe SAP S/4HANA penetration testing scope: RFC gateway vulnerability scan "
             "(rsec/ssf_library_path check, gw/acl_mode bypass), ABAP injection test via SE16N "
             "and report writer, SAP Web Dispatcher bypass attempt, Fiori CSRF token validation "
             "testing, OS command injection via SM49/SM69 (CALL SYSTEM ABAP command), SAP Security "
             "Note gap analysis (un-patched notes), SE16N direct table modification test in production, "
             "SAP* account access test, DDIC password test. Include recommended testing tools "
             "(ERPScan, SAP-specific Nessus plugins) and testing frequency.",
             "Security", "Security Architecture", "Security Testing", "Critical",
             "security,sap,penetration_test,vulnerability,abap_injection,rfc,fiori,erpscan"),
        ]


class OracleSecuritySeeder(ERPVendorSeeder):
    """Oracle Fusion Cloud Security — SOD, Dev/Config/Deploy, AAC, Testing."""
    vendor = "Oracle Fusion Cloud"
    region = "Global"

    @property
    def seed_queries(self):
        return [
            ("ORA-SEC-SOD-001 Oracle Fusion Advanced Access Controls SOD",
             "Explain Oracle Fusion Advanced Access Controls (AAC) SOD configuration: how to define SOD "
             "rule sets for Oracle Fusion (AP, AR, GL, Procurement, HR), risk levels, running on-demand "
             "and continuous SOD analysis, remediation workflow, and mapping Oracle job roles to SOD "
             "conflict rules. Include specific examples: AP Specialist role conflicting with Cash Manager "
             "payment processing role (AP_SOD_001), Supplier Manager conflicting with AP Invoice Entry "
             "(AP_SOD_002), and how to configure Oracle AAC to detect these automatically.",
             "Security", "Security Architecture,Config", "SOD Configuration", "Critical",
             "security,oracle,aac,sod,access_controls,fusion,ap,gl,segregation_duties"),

            ("ORA-SEC-SOD-002 Oracle Fusion Security Console Role Design",
             "Describe Oracle Fusion Security Console role design: data roles vs function roles, role "
             "hierarchy design, automatic role provisioning conditions, data access set (DAS) restricting "
             "ledger and business unit visibility, row-level security via data roles, field-level security "
             "for sensitive data, role inheritance and aggregation rules, and how to prevent privilege "
             "escalation via data role stacking. Include Oracle IDCS role provisioning integration.",
             "Security", "Security Architecture,Config", "Role Design", "Critical",
             "security,oracle,security_console,role_design,data_access,idcs,row_level_security"),

            ("ORA-SEC-DEV-001 Oracle Fusion Development and Configuration Security",
             "Explain Oracle Fusion Cloud development and configuration security: sandbox environment "
             "isolation for all configuration changes, sandbox-to-production promotion gate controls "
             "(manager approval + test evidence required), Setup and Maintenance task list security "
             "(each setup task restricted by job role), profile option change logging (FND_AUDIT_TRAIL), "
             "Oracle Security Console change auditing, VBCS and OIC extension deployment controls "
             "(development > test > production promotion), and Oracle Integration Cloud (OIC) connection "
             "security (dedicated service accounts, no shared credentials).",
             "Security", "Security Architecture,Config", "Development and Configuration Security", "Critical",
             "security,oracle,fusion,sandbox,configuration,vbcs,oic,deployment,audit_trail"),

            ("ORA-SEC-DEV-002 Oracle Fusion Deployment and Patch Security",
             "Describe Oracle Fusion Cloud deployment and patch security: Oracle-managed patching "
             "approach (no customer direct database access), quarterly Critical Patch Update (CPU) "
             "process (January/April/July/October), customer responsibility for validation in test "
             "before production CPU application, Oracle Cloud Console change approval process, "
             "ESS job submission controls and audit logging, FBDI bulk data load security controls "
             "(control totals, file integrity), and Oracle Cloud shared responsibility model for "
             "infrastructure security vs customer configuration security.",
             "Security", "Security Architecture,Config", "Deployment Security", "Critical",
             "security,oracle,cpu,patching,deployment,fbdi,shared_responsibility,change_management"),

            ("ORA-SEC-TEST-001 Oracle Fusion Security Testing",
             "Describe Oracle Fusion Cloud security testing scope: Oracle IDCS session fixation and "
             "SAML assertion replay tests, Oracle REST API token replay and authentication bypass, "
             "OTBI cross-organisation data leakage test (verify report cannot access other business "
             "units' data), Security Console misconfiguration exploitation test (data role stacking "
             "privilege escalation), OIC API key exposure audit, FBDI file injection test, "
             "Oracle Digital Assistant (ODA) authentication bypass test. Include Oracle-specific "
             "security review methodology and testing frequency aligned to Oracle CPU schedule.",
             "Security", "Security Architecture", "Security Testing", "Critical",
             "security,oracle,penetration_test,otbi,idcs,oic,saml,vulnerability"),

            ("ORA-SEC-COMP-001 Oracle Fusion SOX ITGC Evidence",
             "Explain Oracle Fusion Cloud SOX ITGC evidence collection: CC6.1 Logical Access — "
             "Oracle Security Console role provisioning history, AAC SOD conflict report, Audit Trail "
             "report (FND_AUDIT_TRAIL), IDCS provisioning log; CC8.1 Change Management — change "
             "management tickets for configuration changes, Oracle Cloud patch log, sandbox promotion "
             "approval evidence; CC7.1 System Operations — Oracle Cloud Audit API feed to SIEM, "
             "ESS job execution log. Include how Oracle Cloud's shared responsibility model affects "
             "SOX evidence requirements.",
             "Security", "Compliance Assessment,Security Architecture", "SOX ITGC", "Critical",
             "security,oracle,sox,itgc,audit_evidence,pcaob,compliance,fusion"),
        ]


class D365SecuritySeeder(ERPVendorSeeder):
    """Microsoft D365 Finance & Operations Security — SOD, Dev/Config/Deploy, Azure AD."""
    vendor = "Microsoft D365 F&O"
    region = "Global"

    @property
    def seed_queries(self):
        return [
            ("D365-SEC-SOD-001 D365 F&O Segregation of Duties Framework",
             "Explain Microsoft D365 F&O Segregation of Duties configuration: how to set up SOD rule "
             "sets in D365 (System Administration > Security > Segregation of Duties > Rules), conflict "
             "detection on role assignment, exception workflow with business justification requirement. "
             "Include specific SOD rules: PaymJournalPost (AP payment posting) conflicting with "
             "VendInvoiceCreate (AP invoice creation); GL Journal posting conflicting with GL Journal "
             "approval; PO creation conflicting with PO approval via release policy; and how D365 SOD "
             "framework generates a conflict report for SOX CC6.1 evidence.",
             "Security", "Security Architecture,Config", "SOD Configuration", "Critical",
             "security,d365,sod,segregation_duties,finance,operations,sox,cc6"),

            ("D365-SEC-SOD-002 D365 Security Roles and Extensible Data Security",
             "Describe D365 F&O security architecture: security roles composed of Duties > Privileges > "
             "Permissions hierarchy, Extensible Data Security (XDS) policies for row-level security "
             "(company, business unit, dimension-based), data entity security for integration access, "
             "how to design D365 security roles using principle of least privilege, and how Azure AD "
             "Conditional Access integrates with D365 F&O access. Include XDS policy design for "
             "multi-entity deployments and common XDS bypass vulnerabilities to avoid.",
             "Security", "Security Architecture,Config", "Role Design and XDS", "Critical",
             "security,d365,xds,roles,duties,privileges,azure_ad,row_level_security"),

            ("D365-SEC-DEV-001 D365 Development Security Azure DevOps",
             "Explain D365 F&O development security controls: Azure DevOps branch protection for main "
             "and release branches (mandatory pull request, minimum 2 reviewers, no direct push), "
             "SonarQube / Checkmarx integration in Azure DevOps CI pipeline for X++ code security "
             "scanning, D365 Extension model requirement (no overlayering in S+), cloud-hosted "
             "developer VM isolation via LCS (no direct sandbox/production access for developers), "
             "and X++ code review checklist for security vulnerabilities (injection, privilege "
             "escalation via AOT, insecure direct object reference).",
             "Security", "Security Architecture,Config", "Development Security", "Critical",
             "security,d365,azure_devops,cicd,sonarqube,x++,extension_model,branch_protection"),

            ("D365-SEC-DEV-002 D365 LCS Deployment Security and Change Management",
             "Describe D365 F&O Lifecycle Services (LCS) deployment security: LCS user roles and "
             "principle of least privilege (Project Owner / Environment Manager / Business Analyst / "
             "Developer), mandatory CAB approval gate before Production deployment via LCS, deployable "
             "package (no raw code to production), post-deployment smoke test requirement, LCS "
             "deployment history as immutable audit log (SOX CC8.1 evidence), 8-hour rollback window "
             "and procedure, Power Platform DLP policy enforcement across D365 and Power Apps, and "
             "Azure PIM JIT activation for D365 System Administrator role with approval and time limit.",
             "Security", "Security Architecture,Config,Go-Live Checklist", "Deployment Security", "Critical",
             "security,d365,lcs,deployment,cab,change_management,pim,power_platform,sox"),

            ("D365-SEC-TEST-001 D365 Security Testing Scope",
             "Describe D365 F&O security testing: Azure AD token theft simulation via phishing "
             "(test Conditional Access response), Conditional Access policy bypass test, RSAT test "
             "account privilege escalation check, D365 XDS (Extensible Data Security) policy bypass "
             "test (attempt to access data outside authorised company/dimension), D365 System "
             "Administrator access via X++ extension code test, Power Platform DLP policy bypass "
             "test, AOT customisation code security review (SonarQube for X++ injection/privilege "
             "escalation), LCS deployable package manipulation test. Include testing frequency and "
             "Azure Security Benchmark alignment.",
             "Security", "Security Architecture", "Security Testing", "Critical",
             "security,d365,penetration_test,xds,azure_ad,power_platform,x++,vulnerability"),

            ("D365-SEC-COMP-001 D365 SOX ITGC and Azure Compliance",
             "Explain D365 F&O SOX ITGC evidence collection: CC6.1 Logical Access — D365 security "
             "role report, D365 SOD framework conflict report, Azure PIM activation history, Azure AD "
             "Audit Log for user provisioning; CC8.1 Change Management — LCS deployment history with "
             "CAB approval reference, Azure DevOps PR log, deployable package hash verification; "
             "CC7.1 System Operations — Microsoft Sentinel for D365 activity monitoring, Azure Monitor "
             "logs. Include how D365 on Azure inherits Microsoft SOC 2 and ISO 27001 for infrastructure "
             "layer, and what the customer is still responsible for.",
             "Security", "Compliance Assessment,Security Architecture", "SOX ITGC", "Critical",
             "security,d365,sox,itgc,azure,sentinel,compliance,audit_evidence,pcaob"),
        ]


class WorkdaySecuritySeeder(ERPVendorSeeder):
    """Workday Security — Domain security, SOD, ISU, Dev/Deploy, Testing."""
    vendor = "Workday"
    region = "Global"

    @property
    def seed_queries(self):
        return [
            ("WD-SEC-SOD-001 Workday Security Groups and SOD Configuration",
             "Explain Workday SOD (Segregation of Duties) configuration: Workday security group types "
             "(role-based, user-based, intersection, organisation-based), how intersection security "
             "groups act as compensating controls for SOD, specific SOD rules (AP Specialist conflicting "
             "with AP Supervisor for Supplier Invoice Approval domain; Payroll Specialist conflicting "
             "with Payroll Manager for Payroll Processing domain; HR Hire Worker conflicting with "
             "Payroll Processing), running the SOD conflict report in Workday, and quarterly SOD "
             "access certification process.",
             "Security", "Security Architecture,Config", "SOD Configuration", "Critical",
             "security,workday,sod,security_groups,domain_security,segregation_duties,payroll,ap"),

            ("WD-SEC-SOD-002 Workday Domain and Business Process Security",
             "Describe Workday domain security policies and business process security policies: "
             "how domain security controls what data and functionality users can access, business "
             "process security controlling who can initiate/approve/deny each business process step, "
             "how to design security without over-privileging, Workday Tenant Admin security group "
             "restriction to named individuals, Security Audit Reports (Security Group Membership, "
             "Domain Security Policy, Business Process Security Policy reports), and how Workday "
             "Audit Logs capture all security configuration changes.",
             "Security", "Security Architecture,Config", "Domain and Business Process Security", "Critical",
             "security,workday,domain_security,business_process,tenant_admin,audit_logs"),

            ("WD-SEC-DEV-001 Workday Integration System User and Extend Security",
             "Explain Workday Integration System User (ISU) security: creating dedicated ISU accounts "
             "per integration (not shared), scoping ISU to minimum required domains (principle of least "
             "privilege), OAuth client registration per integration with specific scope, rotating OAuth "
             "client secrets quarterly, monitoring ISU access via Workday API Audit Log, Workday Extend "
             "app security (development in sandbox > production activation requires security review and "
             "project lead approval), and Workday Studio integration deployment (Implementation Tenant "
             "only for development — production via Workday-managed promotion).",
             "Security", "Security Architecture,Config", "Integration and Development Security", "Critical",
             "security,workday,isu,integration_system_user,oauth,extend,studio,development"),

            ("WD-SEC-DEV-002 Workday Tenant Deployment and Production Security",
             "Describe Workday production tenant security controls: Workday-controlled tenant activation "
             "(no customer can directly activate production — Workday project sign-off required), no "
             "direct database access for any customer (fully SaaS), mandatory security audit before "
             "production activation (SOD report clean, domain policies reviewed, ISU scope verified), "
             "post-activation security review at Day 1/30/60, Workday weekly patch auto-apply process "
             "(customer notified, regression test required for major releases twice per year), and "
             "tenant move (Sandbox > Production) security checklist.",
             "Security", "Security Architecture,Config,Go-Live Checklist", "Deployment Security", "Critical",
             "security,workday,tenant,deployment,production,patching,sod,go_live"),

            ("WD-SEC-TEST-001 Workday Security Testing",
             "Describe Workday security testing: SAML assertion manipulation test (IdP-initiated SSO "
             "bypass attempt), ISU OAuth token scope expansion test (attempt to call API beyond granted "
             "domain), Workday Extend app authentication bypass test, domain security policy gap "
             "analysis (identify domains with View access that should be restricted), business process "
             "security override test (attempt to bypass approval step), Workday report data leakage "
             "across organisations test (verify report cannot return data from other Supervisory "
             "Organisations), and Workday API audit log completeness verification.",
             "Security", "Security Architecture", "Security Testing", "Critical",
             "security,workday,penetration_test,saml,isu,oauth,domain_security,testing"),

            ("WD-SEC-COMP-001 Workday SOX ITGC and GDPR Compliance",
             "Explain Workday SOX ITGC evidence collection: CC6.1 Logical Access — Security Group "
             "Membership report (point-in-time at audit date), Workday Audit Log for user provisioning, "
             "ISU access scope report, SOD conflict report; CC8.1 Change Management — business process "
             "change history, security policy change log, Workday tenant activation evidence; CC9.2 — "
             "compensating control documentation. For GDPR: Workday worker anonymisation procedure "
             "(right to erasure), Worker Data Privacy extract (right of access), data hosting location "
             "per contract, and processing under employment contract lawful basis.",
             "Security", "Compliance Assessment,Security Architecture", "SOX ITGC and GDPR", "Critical",
             "security,workday,sox,itgc,gdpr,compliance,audit_evidence,pcaob,worker_data"),
        ]


class NetSuiteSecuritySeeder(ERPVendorSeeder):
    """NetSuite Security — Roles, SOD, SuiteScript, 2FA, Deployment."""
    vendor = "Oracle NetSuite"
    region = "Global"

    @property
    def seed_queries(self):
        return [
            ("NS-SEC-SOD-001 NetSuite Role and SOD Configuration",
             "Explain NetSuite SOD (Segregation of Duties) configuration: NetSuite role permission "
             "levels (Full/Edit/View/None) and how to design roles preventing conflicting permissions, "
             "specific SOD rules (Enter Vendor Bills Full cannot have Approve Vendor Bills Full/Edit; "
             "Create Customer Edit cannot have Receive Payment Full; Administrator role to named users "
             "only), NetSuite's built-in permission matrix review, quarterly access certification process "
             "using NetSuite's saved search for user role assignments, and how to document SOD "
             "compensating controls for SOX audit evidence.",
             "Security", "Security Architecture,Config", "SOD Configuration", "Critical",
             "security,netsuite,sod,roles,permissions,segregation_duties,ap,ar,sox"),

            ("NS-SEC-DEV-001 NetSuite SuiteScript and SDF Deployment Security",
             "Describe NetSuite development and deployment security: SuiteScript 2.x deployment controls "
             "(development account > production via SuiteBundler or SDF change set), SuiteCloud "
             "Development Framework (SDF) change set approval workflow (no ad-hoc script deployment to "
             "production), script status controls (only Released status scripts execute in production — "
             "Testing status does not execute), SuiteScript code review requirements (ESLint with "
             "netsuite-eslint-plugin security rules, injection vulnerability checks), sandbox refresh "
             "from production with PII masking, and SDF version control in Git.",
             "Security", "Security Architecture,Config", "Development and Deployment Security", "Critical",
             "security,netsuite,suitescript,sdf,deployment,suitebundler,code_review,eslint"),

            ("NS-SEC-CONFIG-001 NetSuite Administrator and Configuration Security",
             "Explain NetSuite configuration security: Administrator role restriction to named individuals "
             "with 2FA mandatory and IP address restriction, global permission audit report to review "
             "all Admin-level configuration changes (reviewed monthly), Setup category permissions not "
             "included in operational roles, country/subsidiary restrictions for data isolation, "
             "NetSuite login audit trail report for privileged access monitoring, NetSuite release "
             "preview account (provided 2 weeks before quarterly release for testing), and change "
             "management requirement for all production NetSuite changes via ITSM ticket.",
             "Security", "Security Architecture,Config", "Configuration Security", "Critical",
             "security,netsuite,administrator,2fa,ip_restriction,audit_trail,change_management"),
        ]


class ManufacturingERPSecuritySeeder(ERPVendorSeeder):
    """Manufacturing ERP Security — Infor, IFS Cloud, Epicor Kinetic."""
    vendor = "Manufacturing ERP"
    region = "Global"

    @property
    def seed_queries(self):
        return [
            ("MFG-SEC-SOD-001 Manufacturing ERP SOD Configuration",
             "Explain SOD (Segregation of Duties) configuration for manufacturing ERPs: Epicor Kinetic "
             "Group security model preventing Purchase Agent + Purchase Authorisation + Receiver groups "
             "from overlapping; IFS Cloud permission sets separating Supplier Master Maintenance from "
             "AP Invoice Entry and Payment Authorisation; Infor CloudSuite security groups preventing "
             "Vendor Setup + AP Posting + Cash Management overlap. Include P2P SOD for manufacturing "
             "(Create PO / Approve PO / Receive Goods / Post Invoice separation), production SOD "
             "(Create Work Order / Close Work Order / Post Costs), inventory SOD (Create Transfer / "
             "Approve Transfer / Post).",
             "Security", "Security Architecture,Config", "SOD Configuration", "Critical",
             "security,manufacturing,erp,sod,epicor,ifs,infor,segregation_duties,p2p"),

            ("MFG-SEC-IAM-001 Manufacturing ERP IAM and Access Security",
             "Describe IAM and access security for manufacturing ERPs: Infor OS (Operating Service) "
             "security with IFS and Ming.le role-based access, Infor ION security for integration flows; "
             "IFS Cloud IAM with permission sets, company-based data isolation, IFS Aurena permission "
             "groups, mobile device security for field engineers using IFS FSM; Epicor Kinetic company "
             "and site-level security, menu security (hide/show functionality per group), BPM "
             "(Business Process Management) security for custom logic. Include SSO federation patterns "
             "for each manufacturing ERP platform.",
             "Security", "Security Architecture,Config", "IAM and Access", "Critical",
             "security,manufacturing,ifs,infor,epicor,iam,sso,access_control,permission_sets"),
        ]


class ERPSecurityTestingSeeder(ERPVendorSeeder):
    """ERP Security Testing Programme — pen tests, code review, UAT scripts, post go-live."""
    vendor = "All ERP Platforms"
    region = "Global"

    @property
    def seed_queries(self):
        return [
            ("SEC-TEST-001 ERP UAT Security Test Scripts",
             "Describe the mandatory security test scripts that must be included in every ERP UAT phase: "
             "(1) Access Denied negative test — attempt to access a transaction outside the user's role "
             "and confirm denial; (2) SOD conflict assignment test — attempt to assign conflicting roles "
             "and confirm system prevents or alerts; (3) privilege escalation test — URL manipulation "
             "and API call to admin functions from standard user; (4) data isolation test — user "
             "restricted to Company A attempts to view Company B data; (5) terminated user access test — "
             "confirm access revoked within 15 minutes; (6) audit trail completeness test — confirm all "
             "required fields captured (user, timestamp, before/after, IP). Provide pass/fail criteria.",
             "Security", "Security Architecture,UAT Scripts", "UAT Security Testing", "Critical",
             "security,uat,test_scripts,access_control,sod,audit_trail,negative_testing"),

            ("SEC-TEST-002 ERP Post Go-Live Security Audit",
             "Describe the ERP post go-live security audit programme: Day 1 audit — user access "
             "verification (all production users have correct roles), SOD conflict scan (zero critical "
             "conflicts), privileged account audit, emergency access deactivation; Day 30 audit — "
             "user access review (joiners/movers/leavers processed), SOD report, audit log review; "
             "Day 60 audit — full access certification (users certify own access), integration account "
             "review, security monitoring effectiveness review; Day 90 audit — targeted penetration "
             "test, quarterly SOD review baseline, SOX ITGC evidence package compilation. Include "
             "responsible parties and evidence documentation requirements.",
             "Security", "Security Architecture,Go-Live Checklist", "Post Go-Live Security", "Critical",
             "security,post_golive,audit,access_review,sod,sox,penetration_test,certification"),

            ("SEC-TEST-003 ERP Code Security Review Standards",
             "Explain code security review standards for ERP customisations: SAP ABAP — SAP Code "
             "Vulnerability Analyser (CVA) for injection, hardcoded credentials, insecure CALL SYSTEM "
             "usage; D365 X++ — SonarQube with D365 plugin for injection, privilege escalation, "
             "insecure direct object reference; Oracle VBCS/ADF — Oracle Security Advisor plus manual "
             "review for CSRF, XSS, hardcoded secrets; NetSuite SuiteScript — ESLint with "
             "netsuite-eslint-plugin for SQL injection via dynamic queries, nlapiRequestURL misuse; "
             "Workday Extend — peer code review for over-scoped permissions, data leakage. Include "
             "OWASP Top 10 applicability to ERP customisation code.",
             "Security", "Security Architecture", "Code Security Review", "Critical",
             "security,code_review,sast,abap,x++,suitescript,sonarqube,eslint,owasp"),

            ("SEC-TEST-004 ERP Vulnerability Management and Patch Cadence",
             "Describe ERP vulnerability management and patch cadence: SAP — monthly SAP Tuesday "
             "Security Notes (HotNews/CVSS 10, Priority 1/2/3 patch categories), SAP Launchpad "
             "monitoring, testing in DEV before transporting to PRD; Oracle — quarterly CPU "
             "(January/April/July/October), customer validates in test environment first; Microsoft "
             "D365 — monthly Patch Tuesday, Microsoft-managed for cloud; Workday — weekly auto-patching "
             "(customer regression test for major releases twice per year); NetSuite — quarterly "
             "release with 2-week preview; Epicor/IFS/Infor — vendor-specific release schedule. "
             "Include SIEM integration for CVE alerting and patch SLA requirements.",
             "Security", "Security Architecture", "Vulnerability Management", "Critical",
             "security,vulnerability,patching,sap_notes,oracle_cpu,patch_tuesday,cve,siem"),
        ]


class ERPComplianceSecuritySeeder(ERPVendorSeeder):
    """SOX ITGC, PCAOB, GDPR, ISO 27001 — ERP compliance controls and evidence."""
    vendor = "All ERP Platforms"
    region = "Global"

    @property
    def seed_queries(self):
        return [
            ("COMP-SEC-001 SOX ITGC Controls for ERP — CC6 Logical Access",
             "Explain SOX CC6 Logical Access controls for ERP systems: access provisioning evidence "
             "(screenshot/export of provisioning request, approval, role assignment for all production "
             "users per platform), access deprovisioning evidence (terminated user report showing access "
             "removed within 24 hours of HR notification), privileged access log (SAP EAM session log, "
             "D365 PIM activation log, Workday Admin audit log, Oracle IDCS privileged access log), "
             "quarterly access certification evidence. Include how to present this evidence to external "
             "auditors and what PCAOB inspectors look for in IT general controls.",
             "Security", "Compliance Assessment,Security Architecture", "SOX CC6 Logical Access", "Critical",
             "security,sox,itgc,cc6,logical_access,provisioning,deprovisioning,pcaob,audit_evidence"),

            ("COMP-SEC-002 SOX ITGC Controls for ERP — CC8 Change Management",
             "Explain SOX CC8 Change Management controls for ERP systems: SAP transport log (SE01) "
             "showing developer, release date, production import with approver; Oracle change management "
             "ticket plus sandbox promotion approval evidence; D365 LCS deployment history with CAB "
             "approval reference and Azure DevOps PR log; Workday business process change history and "
             "tenant activation evidence; NetSuite SDF deployment log with ITSM ticket reference. "
             "Include what constitutes a change (code vs configuration vs data), emergency change "
             "procedure for each platform, and minimum evidence required for PCAOB IT controls.",
             "Security", "Compliance Assessment,Security Architecture", "SOX CC8 Change Management", "Critical",
             "security,sox,itgc,cc8,change_management,pcaob,transport,lcs,audit_evidence"),

            ("COMP-SEC-003 GDPR Controls for ERP Systems",
             "Explain GDPR compliance controls specific to ERP systems: Right of Access (Art. 15) — "
             "SAP PA0001/PA0002 personal data extraction, Oracle HCM DSAR tooling, Workday Worker Data "
             "Privacy extract, D365 personal data package; Right to Erasure (Art. 17) — SAP RPUDELPN "
             "blocking and deletion, Oracle HCM personal data deletion workflow, Workday worker "
             "anonymisation, NetSuite customer PII scrub; Data Minimisation (Art. 5) — field-level "
             "security restricting PII access to minimum necessary roles; Cross-Border Transfer (Art. "
             "46) — ERP hosting location documentation per platform, SCCs/adequacy decisions; "
             "72-hour breach notification procedure using ERP audit logs as evidence.",
             "Security", "Compliance Assessment,Security Architecture,GDPR DPIA", "GDPR ERP Controls", "Critical",
             "security,gdpr,data_privacy,right_to_erasure,dsar,erp,compliance,personal_data"),

            ("COMP-SEC-004 ISO 27001 Annex A Controls for ERP",
             "Describe ISO 27001 Annex A control mapping to ERP security: A.9 Access Control — "
             "ERP role-based access, privileged access management, access review (mapped to each "
             "platform's native access review tooling); A.12 Operations Security — ERP patch "
             "management, malware protection for on-premise ERP, backup and recovery; A.14 System "
             "Development and Maintenance — secure development (CTS/LCS/SDF deployment gates, "
             "code security review, security testing in SDLC); A.16 Incident Management — ERP "
             "incident response playbooks (data breach, ransomware, insider threat), forensic "
             "evidence preservation in ERP audit logs. Include evidence documentation requirements "
             "for ISO 27001 certification audit.",
             "Security", "Compliance Assessment,Security Architecture", "ISO 27001 ERP", "Critical",
             "security,iso27001,annex_a,access_control,operations,development,incident_management,erp"),
        ]


class ERPIncidentResponseSeeder(ERPVendorSeeder):
    """ERP Incident Response Playbooks — data breach, ransomware, insider threat."""
    vendor = "All ERP Platforms"
    region = "Global"

    @property
    def seed_queries(self):
        return [
            ("IR-ERP-001 ERP Data Breach Incident Response",
             "Describe the ERP data breach incident response playbook: detection (SIEM alert on bulk "
             "data export >500 records, unusual off-hours access, anomalous query patterns), "
             "containment (immediately disable user account across all ERP systems, revoke active "
             "sessions, isolate affected segment for on-premise), evidence preservation (preserve "
             "ERP audit logs — SAP SM20, Oracle Audit Trail, D365 Activity Log, Workday Audit Log — "
             "do not alter), assessment (what data accessed/exported, volume, sensitivity), "
             "notification (GDPR 72-hour supervisory authority notification for personal data, "
             "FCA notification for financial data), remediation (credential rotation, access review, "
             "patch exploitation vector), post-incident review within 5 business days.",
             "Security", "Security Architecture", "Incident Response", "Critical",
             "security,incident_response,data_breach,siem,gdpr,notification,erp,forensics"),

            ("IR-ERP-002 ERP Ransomware Response",
             "Describe the ERP ransomware incident response: detection (file encryption indicators, "
             "rapid file modification SIEM alert, anti-malware alert on ERP servers), containment "
             "(isolate affected servers from network, suspend ERP access for all users, activate DR "
             "plan), SaaS ERP considerations (Oracle/Workday/NetSuite/D365 — platform manages "
             "infrastructure; customer disables integrations and external access immediately), "
             "evidence preservation (snapshot before remediation, memory dump, process list, "
             "network connections), recovery (restore from clean backups, verify backup integrity; "
             "for SAP on-premise — HANA backup + redo logs), validation (security scan all restored "
             "systems before reconnection, verify no persistence mechanisms), notification to "
             "senior leadership, insurers, regulators.",
             "Security", "Security Architecture", "Incident Response", "Critical",
             "security,ransomware,incident_response,dr,backup,saas,erp,recovery"),

            ("IR-ERP-003 ERP Insider Threat Response",
             "Describe the ERP insider threat incident response: detection (SIEM alert on unusual "
             "privileged access patterns, GRC firefighter overuse, bulk data download by admin, "
             "access outside normal hours or location), investigation (preserve audit logs "
             "immediately — SAP SM20, GRC EAM session recordings, D365 PIM activation history, "
             "Workday Admin Audit Log; do not tip off suspect; legal/HR/security team involved "
             "before any action), containment (confirmed threat — immediately revoke access, suspend "
             "account, confiscate device, preserve chain of custody for evidence), legal steps "
             "(HR disciplinary process, criminal referral consideration, regulatory notification "
             "for financial misconduct), remediation (audit all insider actions, reverse unauthorised "
             "transactions, notify affected parties).",
             "Security", "Security Architecture", "Incident Response", "Critical",
             "security,insider_threat,incident_response,audit_logs,grc,eam,forensics,erp"),
        ]
