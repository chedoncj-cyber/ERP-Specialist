# Epicor ERP — ERP Knowledge Base

## Overview
Epicor ERP (now Epicor Kinetic) is a manufacturing-focused ERP solution designed for mid-sized discrete, process, and mixed-mode manufacturers. Built as a cloud-first, browser-based application (Epicor Kinetic), it provides deep manufacturing, supply chain, financial, and service capabilities. Epicor is particularly strong in job shop, make-to-order, and engineer-to-order manufacturing environments.

**Target Market:** Mid-market manufacturers and distributors
**Deployment:** Cloud (SaaS — Epicor Kinetic), On-Premise, Private Cloud
**Implementation Methodology:** Epicor Signature — Deploy for Kinetic
**Certifications:** Epicor Certified Consultant (ECC), Epicor Kinetic Certification

---

## Core Modules and Functionality

### Financial Management
#### General Ledger
- Multi-company, multi-currency, multi-book
- Flexible chart of accounts (up to 10 segments)
- Consolidated financial reporting
- Intercompany transactions
- Budget and forecast management
- Period-end close procedures
- Journal entry workflows

#### Accounts Payable
- Vendor invoice processing
- Automatic three-way matching (PO/Receipt/Invoice)
- Payment runs (check, EFT, wire)
- Vendor management
- 1099 reporting
- Cash requirements forecast

#### Accounts Receivable
- Customer invoicing (auto from shipment or manual)
- Cash receipts and application
- Credit management and credit holds
- Dunning and collections
- Aging and DSO reporting
- Electronic funds transfer (EFT)

#### Cash Management
- Bank account management
- Bank reconciliation
- Cash flow forecasting
- Electronic bank statements

#### Fixed Assets
- Asset books and depreciation methods
- Periodic depreciation calculation
- Asset disposal and transfer
- Capital budgeting

#### Tax
- Sales tax and use tax (US)
- VAT/GST (international)
- Vertex and Avalara integration
- Tax jurisdiction setup

### Manufacturing

#### Engineering (BOM and Routing)
- Bills of Materials (single-level and multi-level)
- Engineering BOM vs. Manufacturing BOM
- Routing operations and work centers
- Machine and resource setup
- Engineering Change Orders (ECO)
- Part revisions

#### Job Management (Make-to-Order / Job Shop)
- Job orders (engineered, production, time and material)
- Job scheduling (forward, backward, finite/infinite)
- Job costing (material, labor, burden, subcontract)
- Job traveler (shop packet)
- Milestone billing from jobs
- Subcontracting management

#### Production Management
- Production planning and scheduling
- MRP (Material Requirements Planning)
- Finite scheduling (Epicor Advanced MES)
- Kanban production
- Production detail (work queue, MES integration)

#### Quality Assurance
- Non-conformance tracking
- CAPA (Corrective and Preventive Action)
- Inspection processing
- Quality control for inbound, in-process, outbound
- First Article Inspection
- Quality certificates

#### Project Management
- Milestones and WBS
- Resource planning
- Project costing and billing
- Project T&M (Time and Materials) management
- Integration with Job Management

#### Field Service Management
- Service orders and calls
- Contract management
- Warranty management
- Field technician dispatching
- Mobile field service

### Supply Chain Management

#### Inventory Management
- Part master (standard, purchased, manufactured, phantom)
- Lot and serial number tracking
- Multi-plant, multi-warehouse
- Bin/location management
- Inventory valuation (average, FIFO, standard, lot-specific)
- Physical inventory and cycle counting
- Inventory transfers

#### Purchasing and Procurement
- Requisitions
- Purchase orders (standard, blanket, drop ship)
- Supplier RFQ
- Receiving inspection
- Landed cost management
- Supplier performance tracking
- Procurement reporting

#### Demand Management
- Sales forecasting
- Demand analysis
- Inventory replenishment
- Safety stock calculation

#### Order Management (Sales)
- Sales quotes and orders (standard, blanket, kit)
- Order promising (ATP/CTP)
- Shipping and delivery confirmation
- Customer returns (RMA)
- Commission management
- EDI processing

#### Warehouse Management
- Pick, pack, and ship process
- Barcode scanning
- Packing workbench
- Shipping integrations (UPS, FedEx, USPS)
- Advanced Shipping Notices (ASN)

### CRM (Customer Relationship Management)
- Contact management
- Sales force automation
- Opportunity and quote management (integrated with ERP)
- Activity tracking
- Case management
- Marketing campaigns

### Human Resources
- Employee records
- Position management
- Benefits administration
- Payroll integration (ADP, Paychex)
- Time and expense

---

## Epicor Kinetic Architecture

### Epicor Kinetic (Cloud-Native)
- Browser-based UI (no client install required)
- Responsive design (desktop and tablet)
- Epicor Functions — cloud-based serverless extensibility
- REST API — comprehensive API coverage
- Epicor Configurator — product and quote configurator (CPQ)
- Epicor AI — embedded AI for demand forecasting, anomaly detection

### Customization and Extension
- **BPM (Business Process Management)** — no-code/low-code workflow automation
- **Customization** — custom fields, custom forms, custom reports
- **Epicor Functions** — serverless API extensions
- **UD Tables** — user-defined tables for custom data
- **BAQ (Business Activity Query)** — custom queries and reporting
- **Epicor Service Connect** — integration orchestration

### Integration
- Epicor Data Discovery (EDD) — real-time BI
- REST API and OData endpoints
- Epicor Service Connect — workflow and integration engine
- EDI (Electronic Data Interchange) — trading partner connectivity
- Epicor IoT Advisor — IoT connectivity for machines

---

## Data Migration Approach
- **DMT (Data Migration Tool)** — primary bulk import tool (CSV templates)
- Excel-based data templates for each object
- API-based migration for complex transformations
- Migration objects: Chart of Accounts, Customers, Parts, Suppliers, Open AR/AP, Inventory on-hand, Open Jobs, Open Purchase Orders, Open Sales Orders, Fixed Assets, Employee Records

---

## Implementation Methodology: Epicor Signature

### Initiate
- Project kickoff and governance
- Environment provisioning
- Team training

### Design
- Fit/gap analysis
- Solution design
- Process mapping
- Configuration decisions workbook

### Build
- System configuration
- Custom development (BPM, functions)
- Integration development
- Data migration preparation

### Validate
- Unit testing
- Integration testing
- User acceptance testing (UAT)
- Performance testing

### Deploy
- Training delivery
- Cutover execution
- Go-live
- Hypercare

---

## Key Configuration Areas
- Company setup (multi-company configuration)
- Plant and warehouse setup
- Chart of accounts and account segments
- Fiscal year and periods
- Part classes and product groups
- Inventory parameters (costing method, lot tracking)
- Shop floor setup (work centers, resources, calendars)
- Sales order parameters
- Purchasing parameters
- Document printing setup (Crystal Reports / SSRS)
- Tax setup

---

## Reporting
- **BAQ (Business Activity Query)** — custom ad-hoc queries
- **SSRS (SQL Server Reporting Services)** — operational reports
- **Crystal Reports** — legacy report format
- **Epicor Data Discovery (EDD)** — real-time BI dashboards
- **Power BI connector** — Epicor data in Power BI

---

## Security Model
- User account management
- Security groups and permissions
- Company and plant-level security
- Function security (menu access)
- Row-level security via BAQ
- Active Directory integration
- SSO support

---

## Common Pain Points and Solutions
- **Complex job costing setup** → Map burden rates and work center rates carefully
- **MRP reliability** → Clean up demand and supply data before MRP runs
- **Customization upgrade risk** → Use BPM and Epicor Functions instead of direct code changes
- **Reporting gaps** → Use BAQ and EDD for operational reporting needs
- **EDI complexity** → Use certified EDI partners from Epicor marketplace

---

## Certification Paths
- Epicor Kinetic Certified Consultant — Financial Management
- Epicor Kinetic Certified Consultant — Manufacturing
- Epicor Kinetic Certified Consultant — Supply Chain
- Epicor Certified System Administrator

---

## Industries Best Served
- Automotive parts manufacturing
- Aerospace and defense (contract manufacturing)
- Electronics and high-tech manufacturing
- Metal fabrication
- Industrial machinery
- Plastics and rubber
- General job shop manufacturing
