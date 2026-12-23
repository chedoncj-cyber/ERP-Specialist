# Microsoft Dynamics 365 F&O — Out-of-Box (OOB) Standard Implementation Reference

## FastTrack for Dynamics 365 Standard Baseline
Microsoft ships D365 F&O with extensive pre-configured industry templates, demo data, and standard processes. The baseline below reflects the standard "USMF" (US Model Company) and "USSI" (US subsidiary) legal entity configurations used in all FastTrack engagements.

---

## Standard Legal Entity Configuration (USMF OOB)

### Company / Legal Entity
- Legal entity: USMF (Contoso Entertainment System USA)
- Country: USA
- Base currency: USD
- Fiscal year: Calendar year (Jan-Dec), 12 periods
- Ledger: USMF Ledger
- Account structure: Balance Sheet | Profit and Loss | Fixed Assets

### Standard Chart of Accounts (OOB — US GAAP)
```
ASSETS (1xxxx)
  10000 — Cash and cash equivalents
  11000 — Accounts receivable
  12000 — Allowance for doubtful accounts
  13000 — Inventories
  14000 — Prepaid expenses
  15000 — Property, plant and equipment
  15900 — Accumulated depreciation

LIABILITIES (2xxxx)
  20000 — Accounts payable
  21000 — Accrued liabilities
  22000 — Sales tax payable
  23000 — Short-term debt
  25000 — Long-term debt

EQUITY (3xxxx)
  30000 — Common stock
  31000 — Retained earnings
  32000 — Accumulated other comprehensive income

REVENUE (4xxxx)
  40000 — Sales revenue
  41000 — Service revenue
  43000 — Other income

COGS (5xxxx)
  50000 — Cost of goods sold
  51000 — Cost of services

OPERATING EXPENSES (6xxxx)
  60000 — Salaries and wages
  61000 — Rent expense
  62000 — Utilities
  63000 — Marketing and advertising
  64000 — Depreciation expense
  65000 — Professional fees
  69000 — Other operating expenses

OTHER (7xxxx)
  70000 — Interest expense
  71000 — Foreign exchange loss/gain
```

### Financial Dimensions (OOB Standard Set)
| Dimension | Values | Purpose |
|-----------|--------|---------|
| BusinessUnit | 001-Sales, 002-Finance, 003-IT, 004-Operations | Divisional reporting |
| Department | 022-Accounting, 023-HR, 024-IT, 025-Operations | Departmental reporting |
| CostCenter | CC-001 through CC-099 | Cost tracking |
| ItemGroup | Audio, Cabinet, TV (Manufacturing) | Product reporting |

---

## Standard Business Processes (OOB)

### Procure-to-Pay (OOB Flow)
```
Purchase Requisition → Workflow Approval → Purchase Order →
Vendor Confirmation → Product Receipt → Invoice Matching →
Invoice Approval → Payment → Vendor Settlement
```

**OOB Purchase Order Workflow:**
- Auto-approve POs under $500
- Single approver for $500-$5,000
- Manager + Finance Director for $5,000-$50,000
- CFO approval for $50,000+

**OOB Posting Profiles (Vendor):**
| Profile | Description | Account |
|---------|-------------|---------|
| GEN | General vendors | 20000 |
| DOM | Domestic suppliers | 20000 |
| INT | International suppliers | 20000 |

### Order-to-Cash (OOB Flow)
```
Sales Quotation → Sales Order → Picking List →
Packing Slip (Delivery) → Sales Invoice → Customer Payment →
Customer Settlement
```

**OOB Customer Posting Profiles:**
| Profile | Description | Account |
|---------|-------------|---------|
| GEN | General customers | 11000 |
| DOM | Domestic customers | 11000 |
| EXPORT | Export customers | 11000 |

**OOB Payment Terms (Standard):**
- Net30 — Net 30 days
- 2%10Net30 — 2% 10 days, net 30
- Net60 — Net 60 days
- COD — Cash on delivery
- Immediate — Due immediately

### Accounts Payable (OOB Configuration)
**Payment Journal OOB:**
- Payment method: CHECK (vendor checks, US)
- Payment method: EFT (electronic funds transfer)
- Payment method: WIRE (wire transfer)

**Vendor Payment Proposal:**
- Run on Fridays (scheduled batch)
- Filter: Due date within 7 days OR discount date within 3 days

### Accounts Receivable (OOB Configuration)
**Collection Letter Sequence (OOB):**
1. Collection letter 1: 15 days overdue — Reminder
2. Collection letter 2: 30 days overdue — Warning
3. Collection letter 3: 45 days overdue — Final notice
4. Collection letter 4: 60 days overdue — Legal action warning

**Interest Calculation:**
- Simple interest: 1.5% per month on overdue amounts

---

## Standard Tax Configuration (OOB — US)
| Tax Group | Code | Rate | State |
|-----------|------|------|-------|
| CA_Standard | CASTA | 7.25% | California |
| TX_Standard | TXSTA | 6.25% | Texas |
| NY_Standard | NYSTA | 4.00% | New York |
| FL_Standard | FLSTA | 6.00% | Florida |
| Exempt | EXEMPT | 0.00% | All states |

**OOB Tax Engine:** Standard US sales tax (by jurisdiction)
- Auto-determine from customer address
- Integration with Vertex available (ISV)

---

## Standard Inventory Configuration (OOB)

### Item Model Groups
| Group | Costing | Policy |
|-------|---------|--------|
| FIFO | FIFO | First in, first out |
| Average | Weighted Average | Moving average cost |
| Standard | Standard Cost | Variance tracking |
| STD_LIFO | LIFO | Last in, first out |

### OOB Warehouse Setup
- Site: 1 (Main Site)
- Warehouse: 11 (Seattle), 12 (Atlanta), 13 (Chicago) — standard demo
- Default picking workbench: Cluster picking

### OOB Item Types
| Item Type | Description |
|-----------|-------------|
| Stocked Product | Physical inventory item |
| Service | Non-inventoried service |
| BOM | Bill of materials item |
| Phantom | Phantom BOM component |

---

## Standard Manufacturing (OOB — Production)

### OOB Production Parameters
- Scheduling method: Operations scheduling (OOB default)
- Capacity planning: Finite scheduling
- Material reservation: Automatic
- Report as finished: Standard (no scrap tracking OOB)

### OOB BOM Types
- BOM = Standard Bill of Materials
- Formula = Process manufacturing formula

### Standard Production Journal Types
- Report as finished (RAF)
- Picking list journal
- Route card journal (operations)
- Job card journal (individual operations)

---

## Standard Costing (OOB)

### Standard Cost Sheet
```
Direct Material
+ Direct Labor
+ Manufacturing Overhead
= Total Manufacturing Cost
+ Variance adjustments
= Inventory Value
```

### OOB Cost Groups
| Cost Group | Type | Description |
|------------|------|-------------|
| Material | Direct | Raw material cost |
| Labor | Direct | Direct labor cost |
| OH | Indirect | Manufacturing overhead |
| SubCon | Outsourced | Subcontracted services |

---

## Standard Workflows (OOB — Pre-Built)

### Finance Workflows
| Workflow | Trigger | Default Approver |
|----------|---------|-----------------|
| Purchase Order Approval | PO created > threshold | Purchasing Manager |
| Purchase Requisition | PR created | Department Manager |
| Vendor Invoice Approval | Invoice entered | AP Manager |
| Free Text Invoice | Invoice created | AR Manager |
| Budget Plan | Budget plan submitted | CFO |
| Expense Report | Report submitted | Direct Manager |
| Travel Requisition | Request submitted | Direct Manager |

### Approval Hierarchy (OOB)
- Automatic escalation after 3 business days
- Email notifications at each step
- Delegation support when approver out of office

---

## Standard Reporting (OOB — Power BI Content Packs)

### Financial Analytics
- CFO Overview — KPIs: Revenue, EBITDA, Cash Position
- Trial Balance — All accounts by period
- Financial Performance — Actual vs Budget
- Aging Report — AR and AP aging

### Supply Chain Analytics
- Purchase Spend Analysis
- Inventory Turnover and Days on Hand
- On-Time Delivery Rate
- Supplier Performance Scorecard

### SSRS Standard Reports (OOB)
- Customer Account Statement
- Vendor Payment Proposal
- Inventory Transaction Report
- Purchase Order Status
- Sales Order Status
- Financial Period Journal

---

## Standard Security Roles (OOB)

| Role | Description | Key Duties |
|------|-------------|-----------|
| Accounting Manager | Financial management | Journal posting, period close |
| Accounts Payable Clerk | Invoice processing | Enter invoices, initiate payments |
| Accounts Receivable Clerk | Customer billing | Create invoices, apply payments |
| Purchasing Agent | Purchasing operations | Create POs, receive goods |
| Warehouse Manager | Warehouse operations | Manage inventory, process shipments |
| Production Planner | Manufacturing planning | Run MRP, create production orders |
| Sales Clerk | Sales order processing | Create/modify sales orders |
| System Administrator | System administration | Full access |

---

## D365 F&O OOB Deployment Timeline (FastTrack Standard)

| Phase | Duration | Activities |
|-------|----------|-----------|
| Initiate | 2-4 weeks | LCS provisioning, kickoff, team setup |
| Design | 8-12 weeks | Fit-gap, solution design, data mapping |
| Build | 12-20 weeks | Config, dev (X++), integration, migration |
| Test | 6-8 weeks | SIT, performance, UAT |
| Deploy | 4-6 weeks | Training, cutover, go-live |
| Operate | Ongoing | Support, release wave updates |

---

## OOB Data Migration (Standard D365 Data Entities)

### Priority Migration Objects
| Object | Entity Name | Format |
|--------|-------------|--------|
| Chart of Accounts | MainAccount | Excel |
| Customers | CustCustomerV3Entity | Excel |
| Vendors | VendVendorV2Entity | Excel |
| Items | EcoResReleasedProductCreationV2Entity | Excel |
| Open AR Balances | CustOpenTrans | Excel |
| Open AP Balances | VendOpenTrans | Excel |
| GL Opening Balances | LedgerJournalEntity | Excel |
| Fixed Assets | AssetAssetEntity | Excel |
| On-Hand Inventory | InventOnHandEntity | Excel |

---

## FastTrack Success Rates (OOB Baseline)
- 85%+ of requirements met by standard D365 configuration
- Typical custom development: 10-15% of requirements
- Average go-live: 6-9 months for mid-market
- Key KPIs: Month-end close reduction by 40-60%, PO processing reduction by 50%
