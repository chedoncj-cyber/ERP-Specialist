# Oracle NetSuite — ERP Knowledge Base

## Overview
Oracle NetSuite is the world's leading cloud ERP for small to mid-sized businesses. It provides a unified business management suite covering ERP, CRM, e-commerce, and professional services automation (PSA). NetSuite was acquired by Oracle in 2016 and is delivered exclusively as a cloud SaaS solution.

**Target Market:** SMB to mid-market (up to ~$1B revenue)
**Deployment:** Cloud (SaaS only)
**Implementation Methodology:** SuiteSuccess (Industry-specific, phased implementations)
**Certifications:** NetSuite Certified Administrator, NetSuite Certified ERP Consultant, NetSuite Certified SuiteFoundation

---

## Core Modules and Functionality

### Financial Management
#### General Ledger
- Chart of accounts (account types: income, expense, asset, liability, equity)
- Accounting periods and fiscal year
- Multi-currency and multi-subsidiary
- Intercompany transactions and eliminations
- OneWorld — global multi-company, multi-currency, multi-tax
- Journal entries (standard, intercompany, statistical)
- Period close checklists

#### Accounts Payable
- Vendor bills (manual entry, purchase order match)
- Vendor payments (checks, ACH, EFT)
- Vendor credits and returns
- Bill payment schedules
- Aging reports
- 1099 processing

#### Accounts Receivable
- Customer invoices (auto-generated from sales orders)
- Customer payments (cash, check, credit card, ACH)
- Customer statements
- Dunning letters
- Aging reports
- Credit memos and refunds

#### Banking and Reconciliation
- Bank account management
- Bank statement import (OFX, QBO, CSV)
- Bank reconciliation
- Check printing
- Electronic payment formats

#### Fixed Assets Management (NetSuite or FAM module)
- Asset records and depreciation schedules
- Depreciation books (GAAP, tax, book)
- Mass depreciation calculations
- Asset disposal and transfers

#### Tax Management
- Sales tax (US: AvaTax integration or native)
- VAT/GST (international subsidiaries)
- Tax codes, nexus, and tax groups
- Tax reporting

### Order Management
- Sales quotes and orders
- Order fulfillment and shipping
- Return merchandise authorization (RMA)
- Drop shipping
- Special orders
- Demand planning

### Inventory and Warehouse Management
- Multi-location inventory
- Bin and location management
- Serial and lot number tracking
- Item receipts and transfers
- Cycle counting
- Inventory valuation (FIFO, average, standard cost)
- Reorder points and preferred stock levels
- Advanced Inventory (demand planning)

### Procurement
- Purchase requisitions
- Purchase orders
- Vendor contracts
- Receiving
- Vendor return authorizations
- Bill of materials (for manufacturing)

### Manufacturing (NetSuite Manufacturing)
- Work orders
- Bill of materials (BOM) — single-level and multi-level
- Routings and work centers
- Backflush costing
- WIP (Work in Progress) tracking
- Planned vs. actual production reporting
- Quality management

### Project Management (NetSuite SRP — Services Resource Planning)
- Project templates and planning
- Resource allocation and utilization
- Time and expense tracking
- Project billing (time and materials, fixed fee, milestone)
- Revenue recognition
- Project profitability reporting

### CRM (Customer Relationship Management)
- Lead and prospect management
- Opportunity tracking and pipeline
- Quote management (integrated with ERP)
- Case management (customer support)
- Marketing campaigns
- Activity tracking (calls, tasks, events)

### E-Commerce (NetSuite SuiteCommerce)
- B2C and B2B e-commerce storefronts
- Product catalog management
- Order management integration
- Promotions and pricing
- Customer accounts and self-service

### Human Resources (NetSuite HR — basic)
- Employee records
- Job requisitions
- Performance reviews
- Benefits tracking
- Payroll integration (via SuitePeople — US only, or third-party)

### Professional Services Automation (PSA)
- Client projects
- Resource management
- Time and billing
- Revenue recognition (ASC 606)
- Project analytics

---

## NetSuite Platform — SuiteCloud

### SuiteScript
- JavaScript-based scripting platform
- Script types: Client Script, User Event Script, Scheduled Script, Map/Reduce Script, Portlet Script, RESTlet, Suitelet
- Used for custom validations, automation, integrations

### SuiteFlow (Workflow Automation)
- Visual workflow builder (no-code)
- Trigger-based automation (on create, edit, approve, etc.)
- Used for approvals, notifications, field updates

### SuiteBuilder (Customization)
- Custom fields, forms, records
- Custom lists and segments
- Custom transaction types
- Custom record types

### SuiteTalk (Web Services)
- SOAP-based web services API
- REST-based API (RESTlets + native REST)
- Used for external system integrations

### SuiteAnalytics
- Workbook (pivot-style analytics)
- Saved searches (powerful filtering and reporting)
- Dashboards and KPI scorecards
- SuiteAnalytics Connect (ODBC/JDBC access)

---

## SuiteSuccess Implementation Approach
- Industry-specific pre-configured solutions (Manufacturing, Wholesale Distribution, Services, Retail, Software, Nonprofits)
- Phased approach: Phase 1 (Core ERP), Phase 2 (Advanced modules)
- Built-in leading practices and KPIs
- Faster time-to-value (3-6 months typical for Phase 1)

### Implementation Phases
1. **Discovery** — requirements, gap/fit, project plan
2. **Configuration** — setup and configure SuiteSuccess baseline
3. **Customization** — SuiteScript, SuiteBuilder for gaps
4. **Data Migration** — CSV imports, data cleansing
5. **Integration** — SuiteTalk, third-party connectors
6. **Testing** — SIT, UAT
7. **Training** — role-based training
8. **Go-Live** — cutover and launch
9. **Post Go-Live** — support and optimization

---

## Data Migration Approach
- **CSV Import** — primary tool for most data types
- **SuiteScript Map/Reduce** — for complex transformations
- **Data import assistant** — guided CSV import with field mapping
- Migration objects: Accounts, Customers, Vendors, Items, Open AR/AP balances, Inventory on-hand, Open orders (PO/SO), Projects, Employees, Fixed Assets

---

## Key Configuration Areas
- Subsidiaries and legal entities (OneWorld)
- Accounting periods and fiscal year
- Tax nexus and tax codes
- Payment methods and terms
- Item types configuration (inventory, non-inventory, service, kit, assembly)
- Warehouse and location setup
- Customer and vendor forms
- Approval workflows (SuiteFlow)
- Saved searches and dashboards
- Role and permissions setup

---

## Security Model
- **Role-based permissions** — roles control record access, form access, task access
- **Subsidiary-level security** — restrict users to specific subsidiaries
- **Per-record permissions**
- **IP address restrictions**
- **Two-factor authentication (2FA)**
- **Single Sign-On (SSO)** via SAML 2.0

---

## Integration Ecosystem
- **Native integrations** — Outlook, Google Workspace, PayPal, Stripe, SPS Commerce (EDI)
- **SuiteApp Marketplace** — third-party add-ons (Celigo, Boomi connectors)
- **iPaaS platforms** — Celigo, Dell Boomi, MuleSoft, Jitterbit
- **Shopify, Magento, BigCommerce** — e-commerce connectors
- **Salesforce CRM** — bi-directional sync
- **ADP, Paychex** — payroll integrations
- **Avalara AvaTax** — tax compliance

---

## Reporting
- Saved searches (real-time, exportable)
- Financial reports (P&L, Balance Sheet, Cash Flow)
- SuiteAnalytics Workbook (drag-and-drop analytics)
- Dashboards with KPIs, charts, portlets
- SuiteAnalytics Connect (ODBC) for BI tools

---

## Common Pain Points and Solutions
- **CSV import limits** → Use Map/Reduce scripts for large data sets
- **Multi-subsidiary complexity** → Plan OneWorld structure and intercompany rules carefully
- **Reporting complexity** → Use SuiteAnalytics Workbook for advanced analysis
- **Script performance** → Use Map/Reduce scripts for batch processing
- **Integration maintenance** → Use dedicated iPaaS (Celigo) to manage integrations

---

## Certification Paths
- NetSuite Certified SuiteFoundation
- NetSuite Certified Administrator
- NetSuite Certified ERP Consultant
- NetSuite Certified SuiteCloud Developer II
- NetSuite Certified Financial User
- NetSuite Certified Procurement User

---

## Project Team Roles
- Project Manager
- Solution Architect
- NetSuite Functional Consultant
- SuiteScript Developer
- Data Migration Specialist
- Integration Developer
- Training Consultant
- Test Lead
- NetSuite Administrator (customer-side)
