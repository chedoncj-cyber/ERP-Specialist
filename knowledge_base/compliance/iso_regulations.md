# ISO Standards, Regulations & Policies — ERP Implementation Reference

All ERP systems must be configured to support applicable ISO standards, industry regulations, and internal policies. This reference covers the primary compliance frameworks and how each ERP addresses them out-of-box.

---

## 1. ISO STANDARDS

### ISO 9001:2015 — Quality Management System (QMS)
**Applicable ERPs:** All 10 ERP systems
**Core Requirements:**
- Document control and version management
- Nonconformance tracking and corrective actions (CAPA)
- Internal audit trails
- Customer complaint management
- Supplier quality management
- Management review records

| ERP | OOB QMS Features | Configuration Required |
|-----|-----------------|----------------------|
| SAP S/4HANA | QM module (inspection lots, usage decisions, quality notifications) | Activate QM, define inspection plans, configure quality info records |
| D365 F&O | Quality management module (quality orders, nonconformances, quarantine) | Enable QM parameters, define test groups, configure quarantine warehouses |
| D365 Business Central | Item quality — limited OOB; use BC Quality Management app (AppSource) | AppSource extension required |
| Oracle Fusion Cloud | Quality Management Cloud module (inspections, CAPA, audit) | Enable QM Cloud module, configure inspection plans |
| Workday | No native QMS; integrate with QMS tools via Workday Studio/REST | Third-party integration required |
| Oracle NetSuite | Quality Management SuiteApp | Enable SuiteApp, configure item inspection groups |
| Infor CloudSuite | Quality module in CSI (inspection orders, CAPA) | Enable quality module, configure work center quality steps |
| Epicor ERP (Kinetic) | Quality Management (DMRs, inspections, CAPA, SPC) | Enable QC module, configure inspection attributes |
| Sage Intacct / X3 | Sage X3 Quality module (sampling, inspection, certification) | Enable X3 quality module, configure sampling rules |
| IFS Cloud | Quality Management (IFSQuality — nonconformance, CAPA, audit) | Enable IFS QM component, configure quality plans |

**Key Configuration Items for ISO 9001:**
- Document control: version numbering, approval workflows, retention policies
- Nonconformance types: Supplier NCR, Customer Complaint, Internal Audit Finding
- CAPA workflow: Identification → Root Cause → Corrective Action → Verification → Close
- Internal audit schedule and checklist management

---

### ISO 14001:2015 — Environmental Management System (EMS)
**Applicable ERPs:** Manufacturing, Energy, Construction ERPs
**Core Requirements:**
- Environmental aspect and impact register
- Legal and regulatory compliance tracking
- Environmental objectives and targets
- Incident reporting and corrective action
- Environmental audit management

| ERP | OOB EMS Support |
|-----|----------------|
| SAP S/4HANA | SAP Environment, Health & Safety (EHS) module — aspect/impact register, waste management, regulatory reporting |
| IFS Cloud | Environment module — environmental incidents, waste tracking, regulatory obligations register |
| Oracle Fusion | Governance, Risk & Compliance (GRC) + manual configuration |
| D365 F&O | Limited OOB — configure via custom dimensions and environmental tracking journals |
| Others | Third-party EMS software integration recommended |

---

### ISO 27001:2022 — Information Security Management System (ISMS)
**Applicable ERPs:** All ERP systems (data security)
**Core Requirements:**
- Access control and role-based permissions
- Audit logging of all system access and changes
- Data encryption (at rest and in transit)
- Incident response procedures
- Business continuity / disaster recovery
- Vendor security management

| ERP | Security Controls OOB |
|-----|----------------------|
| SAP S/4HANA | SAP GRC Access Control, SAP Identity Management, ABAP audit log, SoD analysis |
| D365 F&O | Azure AD / Entra ID integration, role-based security, database activity monitoring, Azure Security Center |
| D365 Business Central | Azure AD, permission sets, audit log, data classification |
| Oracle Fusion | Oracle Identity Governance, CASB, audit policies, data masking |
| Workday | Workday Security Groups, Audit Trail reports, SSO via SAML, MFA enforcement |
| Oracle NetSuite | Role-based access, login audit, two-factor authentication, IP allowlisting |
| Infor CloudSuite | Infor OS security, role-based, Azure AD integration, audit history |
| Epicor ERP | Menu security, user group permissions, system audit log |
| Sage Intacct | Role-based permissions, IP restrictions, audit trail, SSO |
| IFS Cloud | IFS Aurora security model, role-based, full audit trail, MFA |

**ISO 27001 Configuration Checklist:**
- [ ] Enable and retain full audit logs (minimum 12 months)
- [ ] Enforce MFA for all admin users
- [ ] Configure SoD (Segregation of Duties) rules
- [ ] Encrypt database and file storage
- [ ] Document data classification and retention policies
- [ ] Configure automated session timeout
- [ ] Define incident response escalation in system workflows

---

### ISO 45001:2018 — Occupational Health & Safety (OHS)
**Applicable ERPs:** Manufacturing, Construction, Energy
**Core Requirements:**
- Hazard identification and risk assessment
- Incident and near-miss reporting
- Safety observation and inspection management
- OHS legal register
- Training and competency records

| ERP | OOB OHS Features |
|-----|-----------------|
| SAP S/4HANA | SAP EHS — incident management, risk assessment, safety measures |
| IFS Cloud | Health & Safety module — incidents, risk assessments, safety inspections |
| D365 F&O | Manual configuration; integrate with safety software |
| Oracle Fusion | HCM safety incident module (limited) |
| Infor CloudSuite | Safety module in some industry editions |

---

### ISO 20000:2018 — IT Service Management
**Applicable ERPs:** All (IT service desk integration)
- ServiceNow, JIRA Service Management, or built-in ticketing
- ERP change management processes must align with ITIL/ISO 20000

---

### ISO 31000:2018 — Risk Management
**Applicable ERPs:** All ERP systems
**OOB Risk Features:**
- SAP GRC Risk Management
- Oracle GRC module
- D365 F&O Risk Management workspace
- NetSuite Risk Management SuiteApp
- IFS Cloud Risk module

---

### ISO 50001:2018 — Energy Management
**Applicable ERPs:** Energy, Manufacturing, Utilities
- SAP Energy Management (part of EHS)
- IFS Cloud Energy module
- Oracle Utilities Analytics

---

## 2. FINANCIAL REGULATIONS

### SOX — Sarbanes-Oxley Act (US Public Companies)
**Applicable to:** All ERP systems for US-listed companies
**Key Controls:**
- IT General Controls (ITGC): access management, change management, operations
- Application Controls: authorization, completeness, accuracy of financial data
- Segregation of Duties (SoD)
- Financial close process controls
- Journal entry approval and review

| ERP | SOX OOB Controls |
|-----|----------------|
| SAP S/4HANA | GRC Process Control, SoD rules in GRC Access Control, financial closing cockpit, document splitting |
| D365 F&O | Financial reporting controls, workflow approvals, audit workbench, Power BI SOX dashboards |
| Oracle Fusion | Advanced Controls (GRC), account reconciliation (ARCS), financial reporting compliance |
| Workday | Controls Assurance add-on, configurable approval chains, audit reports |
| NetSuite | SuiteApprovals, workflow-based approvals, saved search audit reports |
| D365 BC | Audit file export, approval workflows, change log |
| Infor CloudSuite | Segregation of duties, audit trail, financial workflow approvals |
| Epicor | Role-based security, approval workflows, audit log |
| Sage Intacct | Role-based security, approval workflows, multi-entity audit |
| IFS Cloud | Audit trail, approval management, access control reporting |

**SOX ITGC Requirements Mapping:**
- **CC6.1 — Logical Access:** Role-based access control, quarterly access reviews
- **CC7.1 — System Operations:** Batch job monitoring, error alerts, system availability
- **CC8.1 — Change Management:** Transport/change request process, release management
- **CC9.1 — Risk Mitigation:** Vendor assessments, contract controls, business continuity

---

### IFRS — International Financial Reporting Standards
**Applicable to:** Companies reporting under IFRS (most countries outside US)

| IFRS Standard | Area | ERP Configuration |
|---------------|------|------------------|
| IFRS 15 | Revenue Recognition | Multi-element arrangements, performance obligations, contract assets/liabilities |
| IFRS 16 | Lease Accounting | Right-of-use assets, lease liability amortization, disclosure schedules |
| IFRS 9 | Financial Instruments | Expected credit loss (ECL) model, hedge accounting |
| IFRS 17 | Insurance Contracts | Insurance contract measurement (specialized) |
| IAS 36 | Impairment | Asset impairment testing, CGU tracking |
| IAS 38 | Intangible Assets | Capitalisation criteria, amortisation |

**ERP IFRS Support:**
- **SAP S/4HANA:** Full IFRS 15 (SD Revenue Accounting), IFRS 16 (RE-FX), parallel ledgers for IFRS vs local GAAP
- **Oracle Fusion:** Revenue Management Cloud (IFRS 15), Lease Accounting (IFRS 16), parallel reporting
- **D365 F&O:** Revenue recognition module (IFRS 15), Asset leasing (IFRS 16), dual currency/reporting
- **Workday:** Revenue management, lease accounting, multi-book accounting for IFRS
- **NetSuite:** Multi-book accounting, Revenue Recognition module, Lease Management module
- **D365 BC:** IFRS compliant with proper configuration; parallel entries via dimensions

---

### US GAAP
**Applicable to:** US companies and subsidiaries
- ASC 606 Revenue Recognition → same as IFRS 15 in most ERPs
- ASC 842 Lease Accounting → same as IFRS 16 in most ERPs
- ASC 350 Intangibles/Goodwill → impairment testing
- ASC 326 Credit Losses (CECL) → expected credit loss model

---

### GDPR — General Data Protection Regulation (EU/UK)
**Applicable to:** Any company processing EU/UK personal data

| ERP | GDPR OOB Features |
|-----|------------------|
| SAP S/4HANA | SAP Data Privacy Management, data blocking, erasure requests, consent management |
| Oracle Fusion | HCM Data Privacy, data masking, consent management |
| D365 F&O | Person search (data subject requests), data masking, retention policies |
| Workday | Worker data privacy, right-to-be-forgotten workflows, consent tracking |
| NetSuite | Customer data masking, data retention policies, right-to-erasure SuiteScript |
| D365 BC | Privacy notices, data classification, change log retention |
| Infor CloudSuite | Data privacy manager, Infor OS consent management |
| Epicor | Customer/employee data masking, audit trails |
| Sage Intacct | Data retention policies, role-based access to PII |
| IFS Cloud | Data privacy compliance tools, data masking, consent management |

**GDPR Technical Controls in ERP:**
- Data subject access request (DSAR) workflow
- Right to erasure (data anonymisation, not deletion)
- Data retention and automatic archiving rules
- Consent management and audit trail
- Data breach notification workflow (72-hour rule)
- Data classification: Public / Internal / Confidential / Restricted

---

### HIPAA — Health Insurance Portability & Accountability Act (US Healthcare)
**Applicable to:** Healthcare companies using ERP for patient/member data
- PHI (Protected Health Information) must be encrypted at rest and in transit
- Access controls: minimum necessary access principle
- Audit controls: who accessed PHI and when
- Business Associate Agreements (BAA) with cloud ERP vendors
- **SAP, Oracle, Microsoft, Workday all offer HIPAA BAAs for cloud deployments**

---

### CCPA — California Consumer Privacy Act
Similar to GDPR for California residents. ERP data subject rights workflows apply.

---

## 3. INDUSTRY-SPECIFIC REGULATIONS

### Manufacturing & Supply Chain
| Regulation | Description | Applicable ERPs |
|-----------|-------------|----------------|
| FDA 21 CFR Part 11 | Electronic records and signatures for Life Sciences | SAP (with validation), Oracle, D365 |
| FDA 21 CFR Part 820 | Quality System Regulation for medical devices | SAP QM, Oracle QM, Infor |
| GMP (Good Manufacturing Practice) | Pharma/food manufacturing standards | SAP, Oracle, Infor, IFS |
| GS1 Standards | Barcode / RFID / product identification | All ERPs (via WMS/SCM modules) |
| REACH / RoHS | Chemical substance compliance (EU) | SAP EHS, Oracle PLM |
| FSMA | Food Safety Modernization Act (US) | SAP, Infor (food edition), Oracle |

### Financial Services
| Regulation | Description |
|-----------|-------------|
| Basel III/IV | Capital adequacy, liquidity ratios |
| MiFID II | Financial instrument reporting (EU) |
| DORA | Digital Operational Resilience Act (EU Financial) |
| AML/KYC | Anti-Money Laundering / Know Your Customer |

### Public Sector / Government
| Regulation | Description |
|-----------|-------------|
| ITAR/EAR | Export control (US Aerospace & Defense) — IFS Cloud, SAP |
| DCAA | Defense Contract Audit Agency compliance — Costpoint, Deltek preferred |
| FedRAMP | US Federal cloud security authorisation — D365 (GCC High), Oracle (FedRAMP) |
| PSAB/GASB | Public sector accounting standards |

### Energy & Utilities
| Regulation | Description |
|-----------|-------------|
| NERC CIP | Critical Infrastructure Protection (electricity) — IFS Cloud, SAP |
| PHMSA | Pipeline safety regulations |
| ISO 55000 | Asset management standard — IFS EAM, SAP PM |

---

## 4. INTERNAL POLICIES FRAMEWORK

### Segregation of Duties (SoD) Policy Matrix
Standard SoD conflicts that must be prevented in all ERP systems:

| Module | Incompatible Role Pair | Risk |
|--------|----------------------|------|
| AP | Create Vendor + Approve Payment | Fraudulent payment |
| AP | Enter Invoice + Release Payment | Unauthorised payment |
| AR | Create Customer + Apply Credit Memo | Revenue manipulation |
| GL | Post Journal Entry + Approve Journal Entry | Unauthorised entries |
| Procurement | Create PO + Approve PO | Unauthorised purchases |
| Procurement | Receive Goods + Enter AP Invoice | Phantom invoice |
| Payroll | Maintain Employee + Approve Payroll | Ghost employee fraud |
| Inventory | Adjust Inventory + Approve Adjustment | Inventory theft |

### Document Retention Policy (Standard)
| Document Type | Retention Period | Regulation Driver |
|--------------|-----------------|------------------|
| Financial statements | 7 years | SOX / local law |
| Tax records | 7–10 years | IRS / local tax authority |
| HR records | 7 years post-employment | Employment law |
| Contracts | Contract term + 7 years | Commercial law |
| Quality records | 10 years (medical devices: life of product) | ISO 9001, FDA |
| Environmental records | 5 years | ISO 14001, EPA |
| Payroll records | 7 years | Labor law |

### Change Management Policy (IT)
- All ERP system changes must go through Change Advisory Board (CAB)
- Production changes require: Development → UAT → Staging → Production
- Emergency changes must be retrospectively approved within 24 hours
- No direct changes to production database without change ticket
- All changes must have rollback plan documented

---

## 5. COMPLIANCE CONFIGURATION CHECKLIST (ALL ERPs)

### Pre-Go-Live Compliance Readiness
- [ ] Legal entity / company structure matches regulatory reporting requirements
- [ ] Chart of accounts aligned to local GAAP / IFRS
- [ ] Tax configuration: VAT/GST/Sales Tax setup and reporting
- [ ] SoD rules configured and tested
- [ ] Audit logging enabled for all financial transactions
- [ ] Document retention rules configured
- [ ] Data privacy (GDPR/CCPA) controls enabled
- [ ] User access reviews process established
- [ ] Disaster recovery tested and documented
- [ ] Regulatory reports tested (statutory financial statements, tax reports)
- [ ] Electronic signature controls enabled where required (FDA 21 CFR Part 11)
- [ ] Change management process documented and signed off
