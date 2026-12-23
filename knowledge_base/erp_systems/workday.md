# Workday — ERP Knowledge Base

## Overview
Workday is a cloud-native enterprise application for finance and human resources. Known for its unified architecture (single system of record for HCM and Finance), it delivers real-time insights, mobile-first UX, and continuous innovation through bi-annual feature releases. Workday uses a unique object model — everything is a business object with effective-dated history.

**Target Market:** Mid-market to large enterprise
**Deployment:** Public Cloud (SaaS only — no on-premise option)
**Implementation Methodology:** Workday Deployment Methodology (WDM) / Workday Extend
**Certifications:** Workday Pro (HCM, Financials, Payroll, Recruiting, Learning, etc.)

---

## Core Modules and Functionality

### Workday Financial Management
#### Record to Report (R2R)
- Chart of accounts using worktags (Cost Center, Fund, Grant, Project, etc.)
- Accounting journals and journal lines
- Period close and year-end close
- Financial consolidation (multi-book, multi-currency)
- Intercompany accounting
- Tax accounting (VAT, GST, withholding)
- Compliance reporting

#### Procure to Pay (P2P)
- Requisitions and purchase orders
- Supplier invoices (manual, OCR, EDI)
- Three-way matching
- Supplier accounts and contracts
- Payment runs (ACH, check, wire, virtual card)
- Procurement analytics

#### Order to Cash (O2C)
- Customer accounts and contracts
- Customer invoices (manual and automated)
- Revenue management
- Cash application and settlements
- Collections management
- Customer analytics

#### Treasury and Risk
- Bank account management
- Bank statement reconciliation
- Cash forecasting
- Intercompany netting

#### Financial Planning
- Headcount planning
- Operational expense planning
- Capital planning
- Revenue planning
- Workforce planning integration

#### Expenses
- Employee expense reports
- Corporate card integration
- Policy enforcement rules
- Mobile expense capture
- Spend analytics

#### Asset Management
- Asset lifecycle (acquisition, depreciation, disposal)
- Depreciation schedules (SL, DB, etc.)
- Asset tracking and reporting

#### Projects
- Project hierarchy and phases
- Project budgeting
- Time tracking against projects
- Project invoicing
- Project reporting

### Workday Human Capital Management (HCM)
#### Core HCM
- Worker profiles (employee, contingent worker)
- Organizational hierarchy (management chain, supervisory org)
- Positions and job profiles
- Location and compensation grade structure
- Effective-dating for all changes
- Business process framework (hire, transfer, terminate)
- Absence management (time off plans, leave of absence)

#### Talent Management
- Performance reviews and calibration
- Goal management (individual and organizational)
- Development plans
- Career profiles and talent cards
- Succession planning and talent pools
- 9-box grid talent assessment

#### Recruiting
- Job requisitions
- Candidate pipeline and stages
- Interview scheduling and feedback
- Offer letters
- Background check integration
- Job posting to external boards
- Recruiting analytics and dashboards

#### Learning
- Learning catalog (courses, programs, blended learning)
- Compliance learning and tracking
- External content integration (LinkedIn Learning, Coursera)
- Learning recommendations (AI/ML)
- Completion tracking and reporting

#### Compensation
- Compensation grades and profiles
- Merit, bonus, and equity plans
- Compensation review cycles
- Total compensation statements
- Pay equity analysis

#### Benefits
- Benefit plans (medical, dental, vision, 401k, etc.)
- Open enrollment management
- Life event processing
- ACA (Affordable Care Act) compliance
- Benefits reporting

#### Payroll (US & Canada)
- Payroll calculation rules
- Tax setup (federal, state, local)
- Garnishments and deductions
- Payroll processing runs
- Tax filing and regulatory reporting
- W-2 and T4 processing
- Payroll costing

#### Time Tracking
- Time entry methods (time clock, web, mobile)
- Time off and absence
- Overtime calculations
- Shift scheduling
- Time tracking analytics

#### Workday Adaptive Planning
- Financial planning and analysis (FP&A)
- Workforce planning
- Sales planning
- Scenario modeling
- Rolling forecasts

### Workday Extend
- Custom applications built on Workday platform
- Custom fields, custom business objects
- Custom reports and dashboards
- Integration framework (RaaS, EIB, Workday Studio)
- Workday Prism Analytics — data augmentation

---

## Workday Configuration Concepts

### Worktags (Financial Dimensions)
- Cost Center, Region, Business Unit, Fund, Grant, Program, Project
- Used in lieu of traditional chart of accounts segments
- Flexible and extensible without customization

### Business Process Framework (BPF)
- All transactions go through configurable business processes
- Steps: Action, Approval, Checklist, Review, Routing
- Condition rules for routing logic
- Security groups for each step

### Domains and Security
- Security groups (role-based, user-based, organization-based, intersection)
- Domain security policies (view/modify access)
- Business process security policies
- Segment-based security (for financial data)
- Workday-delivered roles: HR Partner, Manager, Employee, Recruiter, etc.

### Integration Architecture
- **EIB (Enterprise Interface Builder)** — flat file imports/exports
- **RaaS (Report-as-a-Service)** — report-based integration output
- **Workday Studio** — complex integration development (Java-based, Eclipse IDE)
- **Workday REST/SOAP APIs** — web service integrations
- **Core Connectors** — pre-built connectors for benefits, payroll, etc.
- **Workday Integration Cloud** — managed integration platform
- **Document Transformation** — XSLT-based file transformations

---

## Data Migration Approach
- **iLoad / EIB (Enterprise Interface Builder)** — spreadsheet-based migration
- **Worker migration workbook** — structured HR data templates
- **Parallel payroll runs** — validate payroll before cutover
- Migration sequence: Foundation > Organization > Worker > Compensation > Benefits > Historical Transactions
- Data objects: Organizations, Positions, Workers, Job Profiles, Compensation, Benefits Elections, Open Requisitions, Financial Balances, Suppliers, Customers

---

## Implementation Methodology: WDM

### Initiate
- Project planning
- Workday tenant provisioning
- Team training (Workday Pro certification)

### Architect
- Requirements gathering
- Configuration decisions workbook (CDW)
- Tenant build preparation
- Integration design

### Configure
- Tenant configuration (multiple cycles)
- Integration development
- Data preparation

### Test
- Parallel testing
- End-to-end testing
- UAT (User Acceptance Testing)
- Payroll parallel (for payroll implementations)

### Deploy
- Training delivery
- Data cutover
- Go-live
- Hypercare

---

## Workday Release Model
- Two major feature releases per year (R1 in March, R2 in September)
- All customers on same version (no version fragmentation)
- Sandbox preview 4 weeks before production update
- Weekly service updates for minor fixes

---

## Key Configuration Areas
- Tenant setup (organization structure, location hierarchy)
- Fiscal year and accounting periods
- Chart of accounts (account posting rules, worktag assignments)
- Business process configuration
- Security group setup
- Compensation structure setup
- Benefits plan configuration
- Payroll tax setup (federal, state, local)
- Absence management rules
- Integration configuration

---

## Reporting and Analytics
- Standard Workday reports (pre-delivered)
- Custom reports (Simple, Advanced, Matrix, Composite, Trending, Search, Headcount)
- Calculated fields
- Workday Prism Analytics — blend Workday and external data
- Workday Adaptive Planning — planning and budgeting
- People Analytics — AI-driven workforce insights
- Discovery Boards — interactive dashboards

---

## Common Pain Points and Solutions
- **Business process complexity** → Map all processes before configuration; use condition rules carefully
- **Security design** → Start security design early; use security analysis report
- **Payroll parallel** → Allocate 2-3 parallel runs minimum; track variances systematically
- **Integration development** → Workday Studio has a steep learning curve; use connectors where possible
- **Reporting limitations** → Augment with Prism Analytics for complex analytics needs

---

## Certification Paths
- Workday Pro HCM
- Workday Pro Financial Management
- Workday Pro Payroll
- Workday Pro Recruiting
- Workday Pro Learning
- Workday Pro Compensation
- Workday Pro Benefits
- Workday Pro Time Tracking
- Workday Pro Adaptive Planning
- Workday Pro Integration

---

## Project Team Roles
- Executive Sponsor
- Workday Deployment Manager
- Customer Project Manager
- HCM Functional Consultant
- Financial Management Functional Consultant
- Payroll Functional Consultant
- Integration Developer (Workday Studio)
- Security Consultant
- Data Migration Lead
- Reporting Consultant
- Test Manager
- Training Lead
- Change Management Lead
