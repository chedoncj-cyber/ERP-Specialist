# Sage Intacct & Sage X3 — ERP Knowledge Base

## Overview

### Sage Intacct
Sage Intacct is a cloud-first financial management platform designed for growing businesses, particularly in professional services, SaaS, nonprofit, healthcare, hospitality, and financial services. It is AICPA-preferred and known for its multi-entity/multi-dimensional financial management.

**Target Market:** SMB to mid-market (especially services and nonprofits)
**Deployment:** Cloud (SaaS only)

### Sage X3
Sage X3 is a comprehensive ERP solution for mid-sized companies in manufacturing, distribution, and services. It provides broader operational capabilities than Sage Intacct including manufacturing, WMS, and HR.

**Target Market:** Mid-market manufacturers and distributors
**Deployment:** Cloud, On-Premise, Hybrid

**Implementation Methodology:** Sage Intacct: Partner-led; Sage X3: Sage Implementation Methodology
**Certifications:** Sage Intacct Certified Consultant, Sage X3 Certified Consultant

---

## SAGE INTACCT — Modules and Functionality

### Core Financials
#### General Ledger
- Multi-dimensional chart of accounts (up to 10 dimensions: entity, department, location, project, class, fund, etc.)
- Statistical accounts for non-financial data
- Global consolidations (multi-entity, multi-currency, multi-book)
- Intercompany eliminations and transactions
- Journals and journal entry approval
- Financial close management
- GAAP and IFRS compliant

#### Accounts Payable
- Vendor bills and credits
- Three-way matching (PO/Receipt/Bill)
- Payment runs (check, ACH, EFT)
- Vendor management and 1099 reporting
- Approval workflows
- Purchasing cards (P-Card) reconciliation

#### Accounts Receivable
- Customer invoices (automatic from contracts or manual)
- Cash receipts
- Collections management
- Credit memos and adjustments
- Aging reports

#### Cash Management
- Bank accounts and bank transactions
- Bank reconciliation (automatic matching)
- Cash flow statements
- Multi-currency transactions

#### Fixed Assets
- Asset lifecycle (depreciation, disposal, transfers)
- Multiple depreciation books (GAAP, tax)
- Asset templates
- Asset reporting

#### Reporting and Dashboards
- Interactive financial reports (Income Statement, Balance Sheet, Cash Flow)
- Custom reporting with dimensions
- Role-based dashboards
- Benchmarking data

### Contract and Revenue Management (ASC 606)
- Contract-based billing
- Revenue recognition rules (milestone, percent-complete, straight-line, as-delivered)
- Revenue schedule management
- VSOE/SSP allocation
- Contract modifications

### Project Accounting
- Project hierarchy and WBS
- Time and expense tracking
- Project billing (T&M, fixed, retainer)
- Resource utilization
- Project profitability reporting
- Grant management (for nonprofits)

### Order Management
- Sales orders and fulfillment
- Return orders
- Order-based billing

### Purchasing
- Purchase requisitions
- Purchase orders
- Receiving and inspection
- Approval workflows

### Inventory Management (Basic)
- Item master
- Inventory transactions (issue, receipt, transfer)
- Inventory valuation

### Time and Expense Management
- Employee time sheets
- Project time entry
- Expense reports (mobile-enabled)
- Policy enforcement
- Manager approvals

### Nonprofit Module
- Fund accounting
- Grant management and tracking
- Pledge and donation management
- Allocations
- FASB/GAAP nonprofit compliance (ASC 958)
- Form 990 reporting assistance

### Healthcare Module
- Multi-entity clinical group management
- Patient-level reporting
- Statistical accounts for clinical KPIs
- Payor contract management

---

## SAGE X3 — Modules and Functionality

### Financial Management
- General Ledger — multi-company, multi-site, multi-currency
- Accounts Payable — supplier invoices, payments, credit notes
- Accounts Receivable — customer invoices, collections, cash
- Cash Management — bank reconciliation, cash flow
- Fixed Assets — depreciation, disposal, asset tracking
- Tax Management — VAT, GST, US sales tax
- Cost Accounting — cost centers, budgets, cost analysis
- Intercompany Accounting

### Sales and CRM
- Customer quotations and orders
- Price lists and promotions
- Order fulfillment and shipping
- Returns management
- Credit management
- After-sales service
- CRM integration (Sage CRM)
- Trade compliance

### Purchasing and Procurement
- Supplier quotations and purchase orders
- Receiving and quality inspection
- Supplier returns
- Contract management
- Blanket orders and call-offs

### Inventory and Warehouse Management
- Multi-site, multi-location inventory
- Serial number and lot tracking
- Warehouse operations (putaway, picking, packing, shipping)
- Physical inventory
- Inventory valuation methods
- Container management
- Quality control

### Manufacturing
- Bills of Materials (BOM)
- Routings and operations
- Work orders and production tracking
- MRP (Material Requirements Planning)
- MPS (Master Production Schedule)
- Subcontracting
- Quality control
- Product costing (actual, standard, FIFO)
- Manufacturing execution (time tracking, labor reporting)
- Co-products and by-products (process manufacturing)

### Project Management
- Project planning and budgeting
- Time and expense tracking
- Project invoicing
- Project cost tracking

### Human Resources (X3 People module)
- Employee records
- Organizational structure
- Payroll preparation
- HR analytics
- Time and attendance

---

## Technical Architecture

### Sage Intacct
- Multi-tenant SaaS
- Open API (REST) for integrations
- Marketplace integrations (300+ pre-built connectors)
- Platform Services — custom objects, workflows, dashboards
- Sage Intacct Dimensions — flexible reporting architecture
- Smart Events — trigger automation based on field changes

### Sage X3
- Three-tier architecture (client, application server, database)
- SAFE X3 scripting language for customization
- Web services (SOAP/REST)
- Business objects and screens framework
- Crystal Reports for operational reports
- Sage X3 web services connector

---

## Integration Ecosystem

### Sage Intacct Integrations
- Salesforce, HubSpot (CRM)
- ADP, Paychex, Gusto, Rippling (Payroll/HRIS)
- Bill.com (AP automation)
- Expensify, Concur (Expense management)
- Avalara AvaTax (Tax)
- Adaptive Insights (Planning)
- Tipalti (Global payments)
- Celigo, Boomi, MuleSoft (iPaaS)

### Sage X3 Integrations
- Sage CRM
- EDI (SPS Commerce, TrueCommerce)
- Warehouse automation systems
- MES (Manufacturing Execution Systems)
- Shipping (UPS, FedEx)
- E-commerce platforms

---

## Data Migration Approach

### Sage Intacct
- CSV import templates for all objects
- API-based migration for complex scenarios
- Intacct Platform Services for automation
- Objects: Chart of Accounts, Entities, Customers, Vendors, Items, AP/AR Open Items, Projects, Fixed Assets, Employees

### Sage X3
- X3 import templates (text files)
- SQL-based data migration for large volumes
- X3 Import function for structured data
- Objects: All master data, open transactions, historical balances

---

## Implementation Methodology

### Sage Intacct (Partner-Led)
1. **Discovery** — requirements, fit/gap
2. **Design** — solution design, chart of accounts design
3. **Build** — configuration, integrations
4. **Test** — SIT, UAT
5. **Deploy** — training, cutover, go-live
6. **Optimize** — post-go-live improvements

### Sage X3 Methodology
1. **Project Preparation** — kickoff, governance
2. **Business Blueprint** — requirements and design
3. **Realization** — configuration and development
4. **Final Preparation** — testing, training, cutover
5. **Go-Live** — launch and support

---

## Certification Paths

### Sage Intacct
- Sage Intacct Accounting Specialist Certification
- Sage Intacct Implementation Specialist
- Sage Intacct Advanced Reporting Certification

### Sage X3
- Sage X3 Certified Consultant — Finance
- Sage X3 Certified Consultant — Manufacturing
- Sage X3 Certified Consultant — Distribution
- Sage X3 Technical Certification

---

## Common Pain Points and Solutions

### Sage Intacct
- **Dimension design** → Plan dimensions with CFO input before configuration
- **Intercompany complexity** → Define elimination rules and intercompany accounts clearly
- **Inventory limitations** → Use partner WMS solutions for complex warehouse needs
- **Payroll** → Integrate with dedicated payroll provider (ADP, Gusto)

### Sage X3
- **Customization complexity** → Use SAFE X3 extensions within supported framework
- **Reporting** → Crystal Reports knowledge required; plan reporting early
- **Upgrade path** → Test all customizations after each version upgrade
- **Multi-site manufacturing** → Plan site architecture and routing carefully
