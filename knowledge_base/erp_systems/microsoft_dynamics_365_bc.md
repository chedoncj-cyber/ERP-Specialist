# Microsoft Dynamics 365 Business Central — ERP Knowledge Base

## Overview
Microsoft Dynamics 365 Business Central (formerly Dynamics NAV / Navision) is Microsoft's all-in-one business management solution for small to medium-sized businesses. It covers financials, operations, sales, customer service, and project management in a single, cloud-based platform deeply integrated with Microsoft 365 (Teams, Outlook, Excel, Word).

**Target Market:** SMB to mid-market (typically up to $300M revenue)
**Deployment:** Cloud (SaaS on Azure), On-Premise, Private Cloud (Docker)
**Implementation Methodology:** Microsoft FastTrack for Business Central / Sure Step
**Certifications:** Microsoft Certified: Dynamics 365 Business Central Functional Consultant Associate (MB-800), Microsoft Certified: Dynamics 365 Business Central Developer Associate (MB-820)

---

## Core Modules and Functionality

### Financial Management
#### General Ledger
- Chart of accounts with up to 9 dimensions (Global, Shortcut dimensions)
- Accounting periods and fiscal years
- General journals and recurring journals
- Account schedules (financial reports)
- Consolidation (multi-company)
- Intercompany transactions
- Bank account management
- Multi-currency transactions and reporting

#### Accounts Payable
- Vendor invoices and credit memos
- Purchase journals
- Payment journals
- Vendor aging analysis
- Check printing and EFT payments
- 1099 reporting (US)
- SEPA credit transfer (EU)

#### Accounts Receivable
- Customer invoices and credit memos
- Cash receipt journals
- Payment terms and reminders
- Finance charges
- Customer aging analysis
- Direct debit (SEPA)

#### Bank Reconciliation
- Bank statement import (CSV, OFX, QIF)
- Automatic transaction matching
- Manual reconciliation
- Bank account ledger entries

#### Fixed Assets
- Asset acquisition and depreciation
- Multiple depreciation books
- Fixed asset reclassification
- Asset disposal and write-off
- FA integration with G/L

#### Cost Accounting
- Cost types (similar to G/L accounts)
- Cost centers
- Cost objects
- Cost allocation rules
- Cost budgets

#### VAT and Tax
- VAT posting groups
- VAT rates and reporting
- EC sales list
- Intrastat reporting
- US sales tax (with AvaTax integration)

### Supply Chain

#### Inventory
- Item master (inventory, non-inventory, service items)
- Item variants (color, size, etc.)
- Units of measure (base, purchasing, sales, reporting)
- Lot and serial number tracking
- Item tracking (FEFO, FIFO)
- Location and bin management (basic and advanced WMS)
- Item costing methods (FIFO, LIFO, average, standard, specific)
- Physical inventory and cycle counting
- Item attributes and categories

#### Purchasing
- Purchase quotes, orders, invoices, credit memos
- Blanket purchase orders
- Drop shipments
- Special orders
- Purchase price lists
- Approved vendors
- Requisition worksheet

#### Sales
- Sales quotes, orders, invoices, credit memos
- Blanket sales orders
- Drop shipments
- Sales price lists and line discounts
- Customer price groups
- ATP (Available to Promise)
- Shipping agents and shipping agents services
- Return order management

#### Warehouse Management
- Basic: Require Shipment/Receipt, Inventory Put-away/Pick
- Advanced: Directed put-away and pick, bins, zone management, RF scanning
- Cross-docking
- Internal pick/put-away
- Warehouse receipt and shipment

#### Assembly Management
- Assembly orders (Assemble-to-Order, Assemble-to-Stock)
- Assembly BOM
- Assembly planning (kitting)

### Manufacturing

#### Production Planning
- MRP (Material Requirements Planning) and MPS
- Planning worksheet
- Demand forecasting
- Requisition worksheet

#### Production Orders
- Planned, Firm Planned, Released, Finished
- Production BOM (Bills of Materials)
- Production routing
- Machine and work centers
- Capacity planning (infinite and finite)
- Forward and backward scheduling
- Production journals (output, consumption)
- Scrap and defect tracking

#### Shop Floor Control
- Time and material recording
- Production order completion
- Quality inspection (basic)

### Project Management (Jobs)
- Job cards with tasks and planning lines
- Time sheets for project time entry
- Job budgeting and WIP calculation
- Job invoicing (T&M, Fixed Price)
- Job reporting and analytics
- Resource management (employees, machines)

### Service Management
- Service items and contracts
- Service orders
- Service quotes
- Service price management
- Repair management
- Skills and response times

### Human Resources (Basic)
- Employee records
- Employee qualifications
- Absence tracking
- Employee bank accounts
- Payroll integration (via partners: PaySpace, ADP)

### CRM (Basic — or Dynamics 365 Sales integration)
- Contact management
- Interaction tracking
- Campaign management
- Opportunity management
- Integration with Dynamics 365 Sales (full CRM)

### E-Commerce (via integrations)
- Shopify connector (native)
- Magento connector (via partners)
- WooCommerce connector (via partners)

---

## Microsoft 365 Integration
- **Outlook Add-in** — create/view BC records from Outlook
- **Excel Integration** — edit BC data directly in Excel
- **Word** — use BC data in Word report templates
- **Teams** — share and access BC data in Teams channels
- **Power BI** — embedded analytics and dashboards
- **OneDrive** — attach and share documents
- **SharePoint** — document management integration

---

## Power Platform Integration
- **Power BI** — embedded reports and dashboards
- **Power Apps** — custom low-code apps connected to BC
- **Power Automate** — workflow automation from BC events
- **Power Virtual Agents** — chatbots with BC data access
- **Dataverse** — dual-write sync with D365 CE apps

---

## Technical Architecture

### AL Language (Application Language)
- Microsoft's proprietary extension language for BC
- Strongly typed, object-oriented
- Compiled to .app extension packages
- Extensions: Table Extension, Page Extension, Report Extension, Codeunit, Enum

### Extension Model (v2)
- All customizations via extensions (no base code modification)
- AppSource — ISV marketplace for BC apps
- Published via Extension Management in BC

### APIs and Integration
- **OData V4 / REST APIs** — native API endpoints
- **Webhooks** — event-based triggers
- **Business Central API** — companies, customers, vendors, items, GL entries
- **Power Automate connectors** — pre-built triggers/actions
- **Azure Integration Services** — Logic Apps, Service Bus
- **Data Exchange Framework** — EDI and bank formats

---

## Data Migration Approach
- **Configuration Packages** (RapidStart) — primary migration tool
- Excel-based templates per table
- API-based migration for modern implementations
- Migration Wizard (built-in for common data)
- Migration objects: Chart of Accounts, Customers, Vendors, Items, Fixed Assets, Open Balances (AR/AP/GL), Inventory, Open Purchase Orders, Open Sales Orders, Item Ledger Entries

---

## Implementation Methodology: Microsoft FastTrack for Business Central

### Initiate
- Project kickoff
- Environment setup (BC tenant provisioning)
- Team training

### Implement
- Fit-to-standard analysis
- Business process workshops
- Configuration
- Extensions/customization development
- Integration development
- Data migration
- Testing (SIT, UAT)

### Prepare and Operate
- Training delivery
- Cutover planning
- Go-live
- Hypercare (FastTrack support)

---

## Key Configuration Areas
- Company information and setup
- Chart of accounts and posting groups
- Fiscal year and accounting periods
- General posting setup (Gen. Bus. Posting Group x Gen. Prod. Posting Group)
- VAT posting setup
- Customer and vendor posting groups
- Inventory posting setup
- Dimension setup
- Number series setup
- Payment terms and reminder terms
- Shipping agents and services
- Warehouse setup (locations, bins, policies)
- Manufacturing setup (work centers, routings, BOMs)
- Jobs setup (WIP methods, reporting)

---

## AppSource Ecosystem
- Over 2,500 apps and extensions
- Categories: Finance, Manufacturing, Retail, Vertical Industries, HR
- Popular ISVs: LS Retail (Retail POS), Continia (Document Management/AP), INASOFT (Manufacturing), PayFlex (HR/Payroll)

---

## Reporting and Analytics
- Account Schedules — custom financial reports
- Standard reports (AR, AP, Inventory, Sales, Purchases)
- Report Layouts — Word and RDLC layouts
- Power BI content packs — pre-built BC dashboards
- Excel Reports
- Query-based analysis

---

## Security Model
- Permission sets (read, insert, modify, delete, execute per object)
- Security roles (permission set bundles)
- Row-level security (security filters)
- Azure Active Directory / Entra ID
- Multi-factor authentication (MFA)
- License types: Essential, Premium, Team Member, Device

---

## License Editions
- **Essential** — Finance, Sales, Purchasing, Inventory, Basic WMS, Jobs
- **Premium** — Essential + Manufacturing + Service Management
- **Team Member** — Light usage (read, approval tasks)
- **Device** — Shared device license (warehouse scanning)

---

## Common Pain Points and Solutions
- **Posting group complexity** → Map all posting groups in design before configuration
- **Dimension design** → Plan dimensions with accounting team early in project
- **Extension conflicts** → Test all ISV apps together in sandbox before production
- **Manufacturing scheduling** → Requires careful work center capacity setup
- **Report customization** → Use Word layouts for documents; RDLC for complex reports

---

## Certification Paths
- Microsoft Certified: Dynamics 365 Business Central Functional Consultant Associate (MB-800)
- Microsoft Certified: Dynamics 365 Business Central Developer Associate (MB-820)
- Microsoft Applied Skills: Business Central Finance (SC-5001)
- Microsoft Applied Skills: Business Central Sales and Purchasing (SC-5002)

---

## Project Team Roles
- Project Manager
- BC Solution Architect
- Functional Consultant (Finance, Operations, Manufacturing)
- AL Developer (for extensions)
- Data Migration Specialist
- Integration Developer (Power Platform / Azure)
- Training Lead
- Change Management Consultant
- BC Administrator (customer-side)
