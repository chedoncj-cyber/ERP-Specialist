# Oracle NetSuite — OOB Standard Implementation Reference (SuiteSuccess)

## SuiteSuccess Baseline
NetSuite SuiteSuccess delivers industry-specific pre-configured solutions with built-in KPIs, workflows, roles, and best practices. Each edition (Manufacturing, Distribution, Services, Retail, Nonprofit, Software) comes with a pre-built foundation layer.

---

## Standard Chart of Accounts (OOB — US GAAP Standard)

```
ASSETS
  1000 — Bank Accounts
    1001 — Petty Cash
    1002 — Checking Account
    1003 — Savings Account
  1100 — Accounts Receivable
  1110 — Unbilled Revenue
  1200 — Inventory Assets
    1201 — Inventory in Transit
    1202 — Work in Process
  1300 — Prepaid Expenses
    1301 — Prepaid Insurance
    1302 — Prepaid Rent
  1400 — Other Current Assets
  1500 — Fixed Assets
    1501 — Computer Equipment
    1502 — Office Equipment
    1503 — Vehicles
    1504 — Buildings
    1505 — Leasehold Improvements
  1600 — Accumulated Depreciation
    1601 — Accum Dep — Equipment
    1602 — Accum Dep — Buildings

LIABILITIES
  2000 — Accounts Payable
  2100 — Credit Cards Payable
  2200 — Accrued Expenses
    2201 — Accrued Payroll
    2202 — Accrued PTO
  2300 — Deferred Revenue
  2400 — Customer Deposits
  2500 — Sales Tax Payable
  2600 — Payroll Liabilities
  2700 — Long-Term Debt

EQUITY
  3000 — Common Stock
  3100 — Additional Paid-In Capital
  3200 — Retained Earnings
  3300 — Owner's Draw

INCOME
  4000 — Product Revenue
    4001 — Product Sales
    4002 — Product Returns (contra)
    4003 — Product Discounts (contra)
  4100 — Service Revenue
    4101 — Professional Services
    4102 — Support Revenue
    4103 — Subscription Revenue
  4200 — Other Revenue
    4201 — Interest Income
    4202 — Other Income

COST OF GOODS SOLD
  5000 — Cost of Products Sold
  5100 — Cost of Services
  5200 — Cost of Subscriptions

EXPENSES
  6000 — Payroll Expense
    6001 — Salaries — Officers
    6002 — Salaries — Employees
    6003 — Employer Payroll Taxes
    6004 — Employee Benefits
  6100 — Rent Expense
  6200 — Utilities
  6300 — Travel and Entertainment
    6301 — Travel
    6302 — Meals and Entertainment
  6400 — Marketing and Advertising
  6500 — Professional Fees
    6501 — Legal Fees
    6502 — Accounting Fees
  6600 — Depreciation
  6700 — Insurance
  6800 — Office Supplies
  6900 — Bad Debt Expense

OTHER
  7000 — Interest Expense
  7100 — Income Tax Expense
```

---

## Standard Subsidiary Setup (OneWorld OOB)

### Single-Entity Setup
- Subsidiary: Parent Company (US)
- Currency: USD
- Tax nexus: State-specific (configured by state)

### Multi-Entity Setup (OneWorld)
```
Parent Subsidiary (USD)
  ├── US Operating Company (USD)
  ├── UK Subsidiary (GBP)
  ├── Canada Subsidiary (CAD)
  └── Australia Subsidiary (AUD)
```

**Intercompany accounts OOB:**
- Due From (1800) — Intercompany receivable
- Due To (2800) — Intercompany payable

---

## Standard Item Types (OOB)

| Item Type | Description | Tracks Inventory |
|-----------|-------------|-----------------|
| Inventory Item | Physical product | Yes (FIFO/Average/Standard) |
| Non-Inventory Item | Non-stocked product | No |
| Service Item | Service offering | No |
| Assembly Item | Kit / BOM | Yes |
| Kit Item | Bundle without build | Yes |
| Description Item | Memo/comment line | No |
| Discount Item | Percentage/amount discount | No |
| Subtotal Item | Line subtotal | No |
| Group Item | Display only grouping | No |

### Item Costing Methods (OOB)
- Average (moving weighted average) — **Default OOB**
- FIFO
- Standard Cost (requires standard cost entry per item)
- LIFO (available, not recommended)
- Lot-Specific

---

## Standard Business Processes (OOB)

### Procure-to-Pay
```
Purchase Request → Purchase Order → Item Receipt →
Vendor Bill → Bill Payment → Bank Reconciliation
```

**OOB Purchase Order Approval (SuiteFlow):**
- PO < $500: Auto-approve
- PO $500-$5,000: Department Manager
- PO > $5,000: VP Operations + CFO

### Order-to-Cash
```
Lead → Opportunity → Quote → Sales Order →
Fulfillment/Pick-Pack-Ship → Invoice → Customer Payment
```

**OOB Billing Types:**
- Sales order automatically creates invoice upon fulfillment
- Milestone billing for projects
- Subscription billing (recurring invoices)

### Billing Schedule Types (OOB — SuiteSuccess)
| Type | Description |
|------|-------------|
| Charge-Based | Bill upon fulfillment |
| Time-Based | Bill on schedule (weekly/monthly) |
| Milestone | Bill upon event completion |
| Customer Contract | Per contract terms |

---

## Standard Saved Searches (OOB — Pre-Built)

### Finance
- Open AR by Customer (aging)
- Open AP by Vendor (aging)
- Cash Balance by Bank Account
- Revenue by Month (last 12 months)
- Budget vs. Actual by Department
- Trial Balance

### Operations
- Inventory Below Reorder Point
- Open Purchase Orders
- Overdue Sales Orders
- Orders Pending Fulfillment
- Items Out of Stock

### CRM
- Open Opportunities by Rep
- Leads by Source
- Cases by Status and Age
- Customer Profitability

---

## Standard Workflows (SuiteFlow — OOB)

| Workflow | Trigger | Default Action |
|----------|---------|---------------|
| Purchase Order Approval | PO saved (pending approval) | Email manager + in-app task |
| Sales Order Approval | SO over credit limit | Hold for AR Manager approval |
| Expense Report Approval | ER submitted | Email direct manager |
| Vendor Bill Approval | Bill entered | Two-step AP approval |
| Quote Approval | Quote discount > 20% | Sales Manager approval |
| Customer Credit Hold | Overdue > 90 days | Auto-hold new orders |

---

## Standard Roles and Permissions (OOB)

| Role | Access Level | Key Permissions |
|------|-------------|----------------|
| Administrator | Full | All records, setup, admin |
| Accountant | Finance | GL, AR, AP, reports |
| A/R Clerk | AR only | Customer invoices, payments |
| A/P Clerk | AP only | Vendor bills, payments |
| Purchasing | Procurement | POs, receipts, vendor mgmt |
| Warehouse | Fulfillment | Pick/pack/ship, receipts |
| Sales Rep | Sales | Leads, opportunities, orders |
| CSR | Customer Service | Cases, orders, RMAs |
| Controller | Finance Management | All finance + advanced reports |
| CEO/Executive | Read only + KPIs | Dashboards, key reports |

---

## Standard Dashboards (OOB — SuiteSuccess KPIs)

### Executive Dashboard
- Revenue MTD / QTD / YTD
- EBITDA
- Cash Balance
- AR Days Outstanding (DSO)
- AP Days Outstanding (DPO)
- Inventory Turns
- Gross Margin %

### Finance Dashboard
- Open AR ($ and count)
- Open AP ($ and count)
- Cash forecast (30/60/90 days)
- Budget vs. Actual variance

### Sales Dashboard
- Pipeline by Stage
- Win Rate %
- Sales by Rep
- Quota Attainment %

---

## SuiteSuccess Implementation Timeline (OOB)

| Phase | Duration | Activities |
|-------|----------|-----------|
| Discovery | 2-4 weeks | Fit/gap vs SuiteSuccess baseline |
| Phase 1 Config | 6-10 weeks | Core finance + operations |
| Phase 1 Testing | 3-4 weeks | SIT + UAT |
| Phase 1 Go-Live | 1 week | Cutover + launch |
| Phase 2 | 6-10 weeks | Advanced modules |

**Key OOB advantage: 40-60% configuration already done by SuiteSuccess baseline**

---

## OOB Data Migration (CSV Import — Standard Objects)

| Object | CSV Import Type | Mandatory Fields |
|--------|---------------|-----------------|
| Accounts | Chart of Accounts Import | Number, Name, Type |
| Customers | Customer/Project Import | Name, email, currency |
| Vendors | Vendor Import | Name, email, currency |
| Items | Item Import | Name, type, rate/price |
| Open AR | Transaction Import | Customer, date, amount |
| Open AP | Transaction Import | Vendor, date, amount |
| Inventory | Inventory Adjustment | Item, qty, location |
| Fixed Assets | Asset Import | Asset name, cost, date |
| Employees | Employee Import | Name, email, department |

---

## NetSuite OOB Tax Configuration

### SuiteTax (Native — OOB)
- Standard rate lookup by US state
- Nexus determination by ship-to address
- Automatic rate lookup

### Avalara AvaTax Integration (OOB Connector)
- Real-time tax calculation
- Automatic nexus filing
- Multi-state returns
- Strongly recommended over manual configuration

---

## Standard Number Formatting (OOB)
- Customer: CUST-00001 (auto-sequence)
- Vendor: VEND-00001 (auto-sequence)
- Sales Order: SO-00001
- Purchase Order: PO-00001
- Invoice: INV-00001
- Bill: BILL-00001
- Journal Entry: JE-00001
