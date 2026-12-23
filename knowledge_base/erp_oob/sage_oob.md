# Sage Intacct & Sage X3 — OOB Standard Implementation Reference

---

## SAGE INTACCT — OOB Standard Configuration

### Standard Chart of Accounts (OOB — US GAAP)
```
ASSETS
  1000 — Checking Account (default bank account)
  1050 — Savings Account
  1100 — Accounts Receivable
  1200 — Inventory
  1300 — Prepaid Expenses
  1500 — Fixed Assets
  1600 — Accumulated Depreciation

LIABILITIES
  2000 — Accounts Payable
  2100 — Accrued Liabilities
  2200 — Deferred Revenue
  2300 — Payroll Liabilities
  2500 — Long-Term Debt

EQUITY
  3000 — Common Stock
  3100 — Retained Earnings

REVENUE
  4000 — Product Revenue
  4100 — Service Revenue
  4200 — Subscription Revenue
  4900 — Discounts and Returns (contra)

COGS
  5000 — Cost of Revenue — Products
  5100 — Cost of Revenue — Services

EXPENSES
  6000 — Payroll Expenses
  6100 — Facilities and Rent
  6200 — Technology Expenses
  6300 — Marketing Expenses
  6400 — Travel and Entertainment
  6500 — Professional Services
  6600 — Depreciation
  6700 — Interest Expense
  6900 — Other Expenses
```

### Standard Dimensions (OOB — Sage Intacct)
| Dimension | OOB Name | Examples |
|-----------|----------|---------|
| Entity/Company | Auto-created per subsidiary | US, UK, Canada |
| Department | User-defined | Finance, Engineering, Sales |
| Location | User-defined | New York, London, Remote |
| Project | Project module | PROJ-001, PROJ-002 |
| Class | Custom segment | Product Line, Division |
| Customer | AR module | Customer codes |
| Vendor | AP module | Vendor codes |
| Item | Inventory module | Item codes |
| Employee | Employees module | Employee IDs |
| Fund | Nonprofits module | Operating, Capital |
| Grant | Nonprofits module | GRANT-001 |

### Standard Entities (Multi-Entity OOB)
- Parent entity: Consolidation entity (no transactions)
- Child entities: Each legal entity with transactions
- Eliminations: Automatic intercompany elimination entries

---

### Standard Approval Workflows (OOB — Sage Intacct)
| Document | Approval Level | Threshold |
|----------|---------------|-----------|
| AP Bill | Manager | All bills (configurable) |
| Purchase Order | Manager + Controller | > $1,000 |
| Expense Report | Direct Manager | All reports |
| Journal Entry | Controller | Manual entries |
| Payment | CFO | > $10,000 |

### Standard Payment Types (OOB)
| Method | Description |
|--------|-------------|
| Check | Printed check |
| ACH | US electronic payment |
| Wire | Domestic/international wire |
| EFT | Electronic funds transfer |
| Credit Card | Corporate card payment |

---

### Standard Report Definitions (OOB — Sage Intacct)
| Report | Type | Description |
|--------|------|-------------|
| Balance Sheet | Financial | Assets, liabilities, equity |
| Income Statement | Financial | Revenue and expenses |
| Statement of Cash Flows | Financial | Cash movement |
| AR Aging | Operational | Customer aging |
| AP Aging | Operational | Vendor aging |
| Trial Balance | Financial | All account balances |
| Budget vs Actual | Planning | Variance analysis |
| Consolidated P&L | Consolidation | Multi-entity P&L |

### OOB Time & Expense Workflow
```
Employee Expense Entry → Manager Approval → Finance Review →
Bill Payment (via AP module) → GL Posting
```

---

### Sage Intacct OOB Implementation Timeline
| Phase | Duration | Key Activities |
|-------|----------|---------------|
| Discovery | 2-3 weeks | Requirements, COA design |
| Configuration | 4-8 weeks | Setup, dimensions, integrations |
| Testing | 2-3 weeks | UAT |
| Go-Live | 1 week | Cutover, training |

**Typical SMB: 6-10 weeks total**

---

### OOB Data Migration (Sage Intacct — CSV Import)
| Object | Import Type | Key Fields |
|--------|-------------|-----------|
| GL Accounts | Chart of Accounts | AccountNo, Title, AccountType |
| Customers | Customer Import | CUSTOMERID, NAME, CURRENCY |
| Vendors | Vendor Import | VENDORID, NAME, CURRENCY |
| AR Open Invoices | AR Transaction | CUSTOMERID, DATE, AMOUNT |
| AP Open Bills | AP Bill | VENDORID, DATE, AMOUNT |
| GL Opening Balance | Journal Entry | DATE, ACCOUNTNO, AMOUNT |
| Employees | Employee Import | EMPLOYEEID, NAME, DEPARTMENT |

---

## SAGE X3 — OOB Standard Configuration

### Standard Ledger Accounts (OOB — France/International)
Sage X3 uses a standard European (French PCG-inspired) account structure internationally, adapting to local GAAP by country.

```
CLASS 1 — Capital Accounts
  10 — Capital and Reserves
  11 — Carried Forward
  12 — Results

CLASS 2 — Fixed Assets
  21 — Tangible Fixed Assets
  26 — Investments
  28 — Accumulated Depreciation

CLASS 3 — Stock
  31 — Raw Materials
  33 — WIP
  35 — Finished Products

CLASS 4 — Third-Party Accounts
  40 — Suppliers
  41 — Customers
  42 — Employees
  44 — Tax and Duties

CLASS 5 — Financial Accounts
  51 — Bank and Cash
  53 — Cash

CLASS 6 — Expenses
  60 — Purchases
  61 — External Services
  62 — Other External Services
  63 — Taxes and Duties
  64 — Payroll Expenses
  65 — Other Management Charges
  66 — Financial Charges
  68 — Depreciation Charges

CLASS 7 — Revenue
  70 — Sales of Products
  71 — Stored Production
  72 — Self-Constructed Assets
  74 — Grants
  75 — Other Operating Revenue
  76 — Financial Income
```

### Standard Business Processes (OOB — Sage X3)

#### Procure-to-Pay (OOB)
```
Purchase Request → RFQ (optional) → Purchase Order →
Receipt and Inspection → Supplier Invoice → Payment → GL
```

#### Order-to-Cash (OOB)
```
Customer Quote → Sales Order → Picking → Delivery →
Invoicing → Cash Receipt → GL
```

#### Manufacturing (OOB)
```
Work Order → Material Issue → Operation Recording →
Production Reporting → Quality Control → Stock Receipt
```

---

### Standard Manufacturing Setup (Sage X3 OOB)

#### Work Centers (OOB)
| Code | Description | Efficiency % |
|------|-------------|-------------|
| ASM01 | Assembly Line 1 | 85% |
| MCH01 | CNC Machine 1 | 90% |
| PKG01 | Packaging | 80% |
| QC01 | Quality Control | 100% |

#### BOM Levels (OOB)
- Single-level BOM (default)
- Multi-level (phantoms allowed)
- Max 20 BOM levels

#### Routing Operations (OOB)
| Op Type | Description |
|---------|-------------|
| INTERNAL | Internal work center |
| EXTERNAL | Subcontracted operation |
| PARALLEL | Parallel operation |

---

### Sage X3 OOB Implementation Timeline
| Phase | Duration | Activities |
|-------|----------|-----------|
| Preparation | 4 weeks | Blueprint, team setup |
| Realization | 10-16 weeks | Configuration, development |
| Validation | 4-6 weeks | Testing |
| Go-Live | 2-3 weeks | Training, cutover |

---

### OOB Sage X3 Data Import
| Object | Tool | Format |
|--------|------|--------|
| Accounts | Account Import | CSV |
| Business Partners (Customers/Vendors) | BP Import | CSV |
| Products | Product Import | CSV |
| Suppliers | Supplier Import | CSV |
| Stock | Stock Entry | CSV |
| Open Entries | Accounting Entry | CSV |
