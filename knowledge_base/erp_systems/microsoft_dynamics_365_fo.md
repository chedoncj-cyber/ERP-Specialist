# Microsoft Dynamics 365 Finance & Operations (F&O) — ERP Knowledge Base

## Overview
Microsoft Dynamics 365 Finance & Operations (now split into D365 Finance and D365 Supply Chain Management) is Microsoft's cloud-based enterprise ERP solution. Built on Azure, it provides deep financial management, supply chain, manufacturing, retail, and project capabilities for mid to large enterprises.

**Target Market:** Mid-market to large enterprise
**Deployment:** Cloud (SaaS on Azure), On-Premise (limited), Hybrid
**Implementation Methodology:** Microsoft FastTrack for Dynamics 365 / Sure Step
**Certifications:** Microsoft Certified: Dynamics 365 Finance Functional Consultant Associate, Dynamics 365 Supply Chain Management Functional Consultant Associate

---

## Core Modules and Functionality

### Finance (D365 Finance)
- General Ledger — chart of accounts, financial dimensions, financial periods
- Accounts Payable — vendor invoices, payment journals, vendor aging
- Accounts Receivable — customer invoices, collections, customer aging
- Cash and Bank Management — bank reconciliation, cash flow forecasting
- Budgeting — budget planning, budget control, budget register entries
- Fixed Assets — asset book, depreciation methods, asset disposal
- Tax — sales tax codes, sales tax groups, tax engine (GTE)
- Financial Reporting — Management Reporter, FSR reports
- Consolidation and Elimination
- Global Finance (multi-currency, multi-entity, intercompany)
- Electronic Reporting (ER) Framework
- Credit Management

**Key Forms:** GeneralJournalEntry, VendInvoiceJournal, CustFreeTextInvoice, BudgetPlanHeader
**Key Tables:** LedgerJournalTrans, VendInvoiceJour, CustInvoiceJour, MainAccount

### Supply Chain Management (D365 SCM)
- Procurement and Sourcing — purchase orders, purchase agreements, vendor catalog
- Inventory Management — item master, warehousing, inventory transactions
- Warehouse Management (WMS) — put-away, pick, pack, ship processes
- Transportation Management (TMS) — freight orders, carrier selection, route planning
- Sales and Marketing — sales orders, sales agreements, trade allowances
- Master Planning (MRP/MPS) — planned orders, demand forecasting
- Manufacturing — production orders, bill of materials, routing
- Product Information Management — released products, product variants, BOM designer
- Quality Management — quality orders, quality tests, non-conformance
- Advanced Warehousing — mobile device, license plate, work creation

**Key Forms:** PurchTable, SalesTable, WMSOrderTrans, ProdTable
**Key Tables:** PurchTable, PurchLine, SalesTable, SalesLine, InventTable

### Project Operations / Project Management
- Project contracts and project quotations
- Time and expense management
- Project budgeting and forecasting
- Resource scheduling
- Project invoicing
- Revenue recognition
- Intercompany project transactions
- Project reporting and analytics

### Human Resources (D365 Talent / HR)
- Employee records and positions
- Leave and absence management
- Benefits administration
- Compensation plans
- Performance management
- Recruiting (integration with LinkedIn Talent Hub)
- Learning management
- Payroll integration (via partner solutions)

### Retail and Commerce (D365 Commerce)
- Point of Sale (POS) — Cloud POS, MPOS
- Channel management (online, in-store, call center)
- Merchandising — product assortments, pricing, promotions
- Inventory replenishment
- Loyalty programs
- E-commerce integration (Dynamics 365 Commerce Storefront)
- Call center operations

### Field Service (D365 Field Service)
- Work orders and scheduling
- Field technician mobile app
- Resource Scheduling Optimization (RSO)
- Inventory and purchase management for field
- Customer assets and service agreements
- IoT integration (Connected Field Service)

### Customer Engagement / CRM
- Sales — lead, opportunity, quote, order management
- Customer Service — case management, knowledge base, SLAs
- Marketing — campaign management, customer journeys, email marketing
- Field Service (linked above)
- Power Apps model-driven apps

### Power Platform Integration
- Power Apps — custom apps on Dataverse
- Power Automate — workflow automation
- Power BI — embedded analytics and dashboards
- Power Virtual Agents — chatbots

---

## Implementation Methodology: Microsoft FastTrack

### Phase 1: Initiate
- Project kickoff
- Environment setup
- Subscription provisioning

### Phase 2: Implement (Design, Build, Test)
- Solution blueprinting
- GAP/FIT analysis
- Configuration and customization (X++ development)
- Data migration preparation
- Integration development
- Unit testing
- System integration testing (SIT)
- User acceptance testing (UAT)

### Phase 3: Prepare
- Training delivery
- Cutover planning
- Performance testing
- Go-live readiness review

### Phase 4: Operate
- Go-live support
- Hypercare
- Continuous updates (Microsoft release waves)

---

## Extensions and Customization
- **X++ Development** — Microsoft's proprietary language for D365 F&O
- **Extension model** — event-based extensions (CoC — Chain of Command), form extensions, table extensions
- **ISV Solutions** — Independent Software Vendor add-ons via AppSource
- **Data Entities** — for import/export and integrations
- **Business Events** — trigger external workflows
- **Dual-Write** — real-time synchronization between F&O and Dataverse (CE)
- **Virtual Entities** — surface F&O data in Power Platform without replication

---

## Key Integration Points
- Microsoft Azure Integration Services (Logic Apps, API Management, Service Bus)
- Dual-Write for D365 Customer Engagement
- Power Platform Dataverse
- Azure Data Lake (Export to Data Lake)
- Azure Synapse Analytics
- Microsoft 365 (Teams, Outlook, SharePoint)
- Electronic Data Interchange (EDI)
- Third-party payroll (ADP, Paychex)
- Banking integrations (BAI2, MT940, SWIFT)

---

## Data Migration Approach
- **Data Management Framework (DMF)** — primary import/export tool
- **Data Entities** — pre-built entities for each data area
- **BYOD (Bring Your Own Database)** — export to external SQL database
- **Excel Add-In** — for smaller data loads
- Migration objects: Chart of Accounts, Customers, Vendors, Items, Open Balances (AR/AP/GL), Fixed Assets, Inventory on-hand, Open Purchase Orders, Open Sales Orders, Projects

---

## Security and Authorization
- **Role-based security** — Security roles, duties, privileges
- **Security policies** — row-level security
- **Security diagnostics** — user permission analysis
- **Azure Active Directory / Entra ID** — user authentication
- **Multi-factor Authentication (MFA)**
- **Privileged Identity Management (PIM)**

---

## Environments
- Production
- UAT/Staging
- Development
- Sandbox (Build)
- All managed via Microsoft Lifecycle Services (LCS)

---

## Key Configuration Areas
- Legal entities and operating units
- Chart of accounts and financial dimensions
- Fiscal years and periods
- Number sequences
- Workflow configurations
- Tax setup (sales tax codes, groups, item groups)
- Warehouse and site configuration
- Procurement categories
- Product category hierarchies
- Payment terms and methods of payment
- Bank accounts and posting profiles

---

## Reporting and Analytics
- Financial Reporter / Management Reporter
- SSRS (SQL Server Reporting Services) reports
- Power BI embedded analytics
- Aggregate data stores / ODATA entities for Power BI
- Export to Excel
- Azure Synapse Analytics for enterprise BI

---

## Common Pain Points and Solutions
- **Complex financial dimension design** → Plan dimensions upfront with accounting team
- **Performance in large data sets** → Use aggregate data stores, avoid full table scans
- **Upgrade impact** → Use Extension model to minimize breaking changes
- **Integration complexity** → Use Azure Integration Services as middleware
- **User adoption** → Leverage in-product guidance (Task Recorder, Help pane)

---

## Certification Paths
- Microsoft Certified: Dynamics 365 Finance Functional Consultant Associate (MB-310)
- Microsoft Certified: Dynamics 365 Supply Chain Management Functional Consultant Associate (MB-330)
- Microsoft Certified: Dynamics 365 Supply Chain Management, Manufacturing Functional Consultant Associate (MB-335)
- Microsoft Certified: Dynamics 365 Finance and Operations Apps Developer Associate (MB-500)
- Microsoft Certified: Dynamics 365 Finance and Operations Apps Solution Architect Expert (MB-700)
- Microsoft Certified: Dynamics 365 Project Operations Functional Consultant Associate (MB-340)

---

## Project Team Roles
- Executive Sponsor
- Project Manager
- Solution Architect
- Functional Consultants (Finance, SCM, HR, Retail)
- Technical Developer (X++ / Azure)
- Data Migration Specialist
- Integration Developer
- Test Lead
- Training Lead
- Change Management Consultant
- LCS Administrator
