# SAP S/4HANA — ERP Knowledge Base

## Overview
SAP S/4HANA is SAP's next-generation intelligent ERP suite built on the SAP HANA in-memory database. It simplifies business processes across finance, logistics, manufacturing, procurement, sales, and services. S/4HANA supports cloud, on-premise, and hybrid deployments. It is the successor to SAP ECC (ERP Central Component).

**Target Market:** Large enterprise, upper mid-market
**Deployment:** Public Cloud, Private Cloud, On-Premise, RISE with SAP
**Implementation Methodology:** SAP Activate (Explore, Prepare, Explore, Realize, Deploy, Run)
**Certifications:** SAP Certified Application Associate, SAP Certified Technology Associate, SAP Certified Integration Associate

---

## Core Modules and Functionality

### FI – Financial Accounting
- General Ledger (G/L) Accounting with Universal Journal (ACDOCA)
- Accounts Payable (AP) — vendor invoice management, payment runs, automatic clearing
- Accounts Receivable (AR) — customer billing, dunning, credit management
- Asset Accounting — asset lifecycle, depreciation, asset transfers
- Bank Accounting — bank statement processing, cash management
- Special Purpose Ledger
- Financial Closing Cockpit
- Document Splitting for segment reporting
- New Asset Accounting (FI-AA)
- Travel Management (FI-TV)

**Key Transactions:** FB50, FB60, FB70, F-02, F110, FB1S, AS01, MIRO
**Key Tables:** ACDOCA, BKPF, BSEG, ANLA, LFA1, KNA1

### CO – Controlling
- Cost Center Accounting (CCA)
- Profit Center Accounting (PCA)
- Internal Orders
- Product Costing (CO-PC) — standard costing, actual costing, material ledger
- Profitability Analysis (CO-PA) — costing-based and account-based
- Activity-Based Costing (ABC)
- Cost Element Accounting
- Results Analysis

**Key Transactions:** KS01, KP06, CO01, KKS1, KE30
**Key Tables:** CSKA, CSKS, AUFK, COEP

### MM – Materials Management
- Purchasing (PR, PO, RFQ, Contract, Scheduling Agreement)
- Inventory Management (goods receipt, goods issue, stock transfer)
- Warehouse Management (WM) / Extended Warehouse Management (EWM)
- Invoice Verification (MIRO, MIR7)
- Material Master management
- Vendor Master management
- Batch Management
- Serial Number Management
- Special Procurement types (subcontracting, consignment, third-party)
- Quota Arrangement
- Source List

**Key Transactions:** ME21N, MIGO, MIRO, MB52, MM01, XK01
**Key Tables:** EKKO, EKPO, MSEG, MARA, MARD, LFM1

### SD – Sales and Distribution
- Sales Order Management (quotation, order, delivery, billing)
- Pricing and Conditions (pricing procedure, condition types)
- Credit Management
- Available-to-Promise (ATP)
- Customer Returns and Complaints (RMA)
- Intercompany Sales
- Consignment
- Customer Master (sold-to, ship-to, bill-to, payer)
- Rebate Management
- Revenue Recognition

**Key Transactions:** VA01, VL01N, VF01, VK11, XD01
**Key Tables:** VBAK, VBAP, LIKP, VBRK, KNA1

### PP – Production Planning
- Master Data (BOM, Routing, Work Center, Production Version)
- Demand Management (PIR, Customer Requirements)
- MRP (Material Requirements Planning)
- Production Orders
- Process Orders
- Repetitive Manufacturing
- KANBAN
- Plant Maintenance integration
- Capacity Planning
- Shop Floor Control

**Key Transactions:** MD01, CO01, MD04, CS01, CA01, CR01
**Key Tables:** PLAF, AFKO, AFPO, MAST, PLAS

### QM – Quality Management
- Quality Planning (inspection plan, control chart)
- Quality Inspection (goods receipt, in-process, final)
- Quality Certificates
- Quality Notifications
- Statistical Process Control (SPC)
- Quality Management in Procurement
- Quality Management in Sales

**Key Transactions:** QM01, QA01, QE01, QA32
**Key Tables:** QMEL, QMFE, QAVE

### PM – Plant Maintenance
- Equipment and Functional Location Master Data
- Preventive Maintenance (maintenance plans, maintenance items)
- Breakdown Maintenance
- Maintenance Notifications
- Maintenance Orders
- Work Center Management
- Calibration

**Key Transactions:** IL01, IE01, IP10, IW21, IW31
**Key Tables:** EQUI, IFLOT, VIAUFKST

### HR / HCM – Human Capital Management
- Personnel Administration (PA)
- Organizational Management (OM)
- Time Management (TM)
- Payroll
- Benefits Administration
- Recruitment
- Training and Events Management
- Personnel Development
- Compensation Management

**Key Transactions:** PA40, PP01, PA30, PT60, PC00_M99_CALC
**Key Tables:** PA0001, PA0002, T001P, HRP1000

### PS – Project System
- Work Breakdown Structure (WBS)
- Networks and Activities
- Milestones
- Project Budgeting and Cost Planning
- Time Scheduling (Gantt Chart)
- Resource Planning
- Project Cost Reporting
- Integration with FI/CO/MM/SD

**Key Transactions:** CJ01, CJ20N, CN21, CJ30
**Key Tables:** PROJ, PRPS, AUFK

### EWM – Extended Warehouse Management
- Warehouse Structure (warehouse number, section, bin)
- Inbound/Outbound Processing
- Putaway and Picking Strategies
- Cross-Docking
- Labor Management
- Value-Added Services (VAS)
- Yard Management
- RF Framework

### TM – Transportation Management
- Freight Order Management
- Carrier Selection and Tendering
- Transportation Planning and Optimization
- Freight Settlement
- Track and Trace

### GRC – Governance, Risk and Compliance
- Access Control (SoD conflict detection)
- Process Control
- Risk Management
- Audit Management

### SAP Analytics Cloud (SAC) Integration
- Financial Planning and Analysis
- Predictive Analytics
- Business Intelligence Dashboards
- Consolidation

---

## Implementation Methodology: SAP Activate

### Phase 1: Discover
- Fit-to-Standard workshops
- Trial system access
- Business case development

### Phase 2: Prepare
- Project governance
- System provisioning
- Team onboarding
- Project standards

### Phase 3: Explore
- Fit-to-Standard analysis
- Delta requirements identification
- Solution design
- Configuration baseline

### Phase 4: Realize
- System configuration (3 cycles: MVP, Full, Quality)
- Custom development (RICEFW: Reports, Interfaces, Conversions, Enhancements, Forms, Workflows)
- Integration development
- Data migration preparation
- Testing (Unit, Integration, UAT)

### Phase 5: Deploy
- Cutover planning
- Data migration execution
- Go-live preparation
- Hypercare planning

### Phase 6: Run
- Hypercare support
- System optimization
- Continuous improvement

---

## RICEFW Objects (Custom Development)
- **R** – Reports (custom reporting, BW/BEX queries)
- **I** – Interfaces (APIs, iDocs, BAPIs, RFCs)
- **C** – Conversions (data migration — LSMW, BDC, BAPI)
- **E** – Enhancements (BADIs, user exits, enhancement spots)
- **F** – Forms (SAPscript, SmartForms, Adobe Forms)
- **W** – Workflows (SAP Business Workflow, SAP BPM)

---

## Key Integration Points
- SAP SuccessFactors (HR Cloud)
- SAP Ariba (Procurement)
- SAP Concur (Travel and Expense)
- SAP Customer Experience (CX/CRM)
- SAP IBP (Integrated Business Planning)
- Third-party systems via SAP Integration Suite (formerly SAP Cloud Platform Integration)
- EDI/iDoc processing

---

## Data Migration Approach
- SAP Migration Cockpit (MIGX) for cloud
- LTMC (Legacy Transfer Migration Cockpit) for on-premise
- LSMW (Legacy System Migration Workbench)
- Direct Input, BAPI, BDC programs
- Data objects: Customers, Vendors, Materials, Open items (AR/AP), Asset Balances, G/L Balances, Inventory, Open Purchase Orders, Open Sales Orders

---

## Security and Authorization
- Role-based access control (RBAC)
- Authorization objects and profiles
- SU24 — Transaction authorization check maintenance
- PFCG — Role maintenance
- Segregation of Duties (SoD)
- GRC Access Control for risk analysis

---

## Key Configuration Areas (IMG)
- Company Code, Chart of Accounts, Fiscal Year Variant
- Sales Organization, Distribution Channel, Division
- Plant, Storage Location, Purchasing Organization
- Controlling Area, Cost Center hierarchy
- MRP type, Planning strategy
- Pricing procedure, Condition types
- Tax codes and jurisdiction codes
- Number ranges for all objects

---

## Common Pain Points and Solutions
- **Complex authorization design** → Use GRC and role mining tools
- **Data quality for migration** → Start data cleansing 6 months early
- **Change management resistance** → Executive sponsorship and end-user training
- **Performance issues** → Leverage HANA in-memory capabilities, avoid custom ABAP
- **Integration complexity** → Use SAP Integration Suite/BTP for middleware

---

## Certification Paths
- SAP Certified Application Associate — SAP S/4HANA Finance
- SAP Certified Application Associate — SAP S/4HANA Sourcing and Procurement
- SAP Certified Application Associate — SAP S/4HANA Manufacturing
- SAP Certified Application Associate — SAP S/4HANA Sales
- SAP Certified Application Associate — SAP S/4HANA Logistics
- SAP Certified Technology Associate — SAP HANA 2.0 SPS05
- SAP Certified Integration Associate — SAP Integration Suite

---

## Project Team Roles
- Executive Sponsor
- Project Manager (SAP)
- Project Manager (Customer)
- Solution Architect
- Functional Consultants (by module: FI, CO, MM, SD, PP, etc.)
- Technical Consultant (ABAP Developer)
- Basis Administrator
- Security Consultant
- Data Migration Lead
- Change Management Lead
- Training Lead
- Test Manager
