# Oracle Fusion Cloud ERP — OOB Standard Implementation Reference

## Oracle Rapid Implementation (RI) Baseline
Oracle Fusion Cloud ships with Rapid Implementation (RI) spreadsheets and pre-configured enterprise structures that allow go-live in weeks for standard configurations. The RI approach uses FBDI CSV templates to load all foundation data at once.

---

## Standard Enterprise Structure (OOB)

### Hierarchy (OOB Example — US Single Entity)
```
Enterprise: Global Corp
  └── Legal Entity: US Operations LLC
        └── Business Unit: US Business Unit
              └── Ledger: US Primary Ledger
                    ├── Primary Ledger Currency: USD
                    ├── Accounting Calendar: Monthly (Jan-Dec)
                    └── Subledger Accounting Method: Standard Accrual
```

### Chart of Accounts (OOB — US Standard 6-Segment Structure)
| Segment | Label | Length | Example Values |
|---------|-------|--------|---------------|
| 01 | Company | 3 | 100=US Entity, 200=CA Entity |
| 02 | Cost Center | 4 | 1000=Finance, 2000=Sales |
| 03 | Account | 6 | 101000=Cash, 401000=Revenue |
| 04 | Sub-Account | 3 | 000=None, 001=Detail |
| 05 | Product | 4 | 0000=None, 1000=Hardware |
| 06 | Intercompany | 3 | 000=None, 100=Interco |

### Standard Account Ranges (OOB)
```
Assets:      101xxx — 199xxx
Liabilities: 201xxx — 299xxx
Equity:      301xxx — 399xxx
Revenue:     401xxx — 499xxx
Expenses:    501xxx — 699xxx
Other:       701xxx — 799xxx
```

### Standard Natural Accounts (OOB — Oracle Fusion)
```
101000 — Cash and cash equivalents
101100 — Petty cash
111000 — Accounts receivable
112000 — Allowance for doubtful accounts
121000 — Inventory
131000 — Prepaid expenses
141000 — Property, plant and equipment
142000 — Accumulated depreciation — PP&E
201000 — Accounts payable
211000 — Accrued liabilities
221000 — Tax liability
231000 — Deferred revenue
301000 — Common stock
311000 — Additional paid-in capital
321000 — Retained earnings
401000 — Product revenue
411000 — Service revenue
421000 — Subscription revenue
501000 — Cost of goods sold
511000 — Cost of services
601000 — Salaries and benefits
611000 — Rent and facilities
621000 — Travel and entertainment
631000 — Marketing expenses
641000 — Depreciation and amortization
651000 — Professional services
701000 — Interest expense
711000 — Foreign exchange gain/loss
```

---

## Standard Business Unit Setup (OOB)

### Business Functions per Business Unit (Default)
- Customer Payments ✓
- Customer Contracts ✓
- Payables Invoicing ✓
- Payables Payments ✓
- Procurement ✓
- Requisitions ✓
- Project Accounting ✓
- Receipt Accounting ✓

---

## Accounts Payable (OOB Standard Configuration)

### Payment Terms (OOB)
| Name | Description | Days |
|------|-------------|------|
| Immediate | Due upon receipt | 0 |
| Net 15 | Net 15 days | 15 |
| Net 30 | Net 30 days | 30 |
| Net 45 | Net 45 days | 45 |
| Net 60 | Net 60 days | 60 |
| 1/10 Net 30 | 1% discount if paid in 10 days | 30 |
| 2/10 Net 30 | 2% discount if paid in 10 days | 30 |

### Payment Methods (OOB)
| Method | Type | Description |
|--------|------|-------------|
| Check | Printed check | Standard US check |
| ACH | Electronic | US domestic ACH transfer |
| Wire | Electronic | Wire transfer (domestic/international) |
| EFT | Electronic | Electronic Funds Transfer |
| Virtual Card | Card | Virtual Visa card payment |

### Invoice Types (OOB)
- Standard Invoice
- Credit Memo
- Debit Memo
- Prepayment Invoice
- Expense Report (from Expenses module)

### Supplier Sites (OOB Standard)
| Site Purpose | Description |
|-------------|-------------|
| PRIMARY | Default purchasing and payment site |
| ALTERNATE | Additional ship-from site |

---

## Accounts Receivable (OOB Configuration)

### Customer Transaction Types (OOB)
| Type | Class | Description |
|------|-------|-------------|
| Invoice | Invoice | Standard customer invoice |
| Credit Memo | Credit Memo | Returns and adjustments |
| Debit Memo | Debit Memo | Additional charges |
| Chargeback | Chargeback | Customer chargeback |
| Deposit | Receipt | Customer deposit |

### AutoLockbox (OOB)
- BAI2 format (standard bank lockbox)
- Matching order: Invoice number, PO number, Customer reference
- Auto-apply threshold: 100% match (configurable)

### Dunning Letters (OOB)
1. 15 days: Friendly reminder
2. 30 days: Second notice
3. 45 days: Final notice before collections

---

## Fixed Assets (OOB Configuration)

### Asset Books (OOB)
| Book | Purpose | Depreciation |
|------|---------|-------------|
| US CORP | Corporate (GAAP) | Straight-line |
| US TAX | Tax reporting | MACRS |

### Depreciation Methods (OOB Available)
| Method | Code | Description |
|--------|------|-------------|
| Straight Line | STL | Equal annual depreciation |
| Declining Balance | DB1 | 150% DB |
| Double Declining Balance | DB2 | 200% DB |
| Sum of Years Digits | SYD | Accelerated |
| Units of Production | UOP | Usage-based |
| MACRS | Various | US Tax (10 tables) |

### Asset Categories (OOB)
| Category | Life | Method |
|----------|------|--------|
| Computer Equipment | 3-5 years | DB2 → STL |
| Office Furniture | 5-7 years | STL |
| Vehicles | 5 years | DB2 → STL |
| Buildings | 39 years | STL |
| Land Improvements | 15 years | STL |
| Leasehold Improvements | Lease term | STL |

---

## Procurement (OOB Standard Configuration)

### Document Types
| Type | Description | Approval |
|------|-------------|---------|
| Standard PO | One-time purchase | Manager |
| Blanket PO | Pre-negotiated pricing | Procurement Manager |
| Contract PO | Legal contract reference | Legal + Procurement |
| Planned PO | Linked to planning | Auto from requisition |

### Approval Hierarchy (AME — OOB Rules)
```
Requisition Amount < $1,000:    → Auto-approve
$1,000 - $10,000:              → Department Manager
$10,000 - $50,000:             → Department Manager + Finance
$50,000 - $250,000:            → VP + Finance
$250,000+:                     → CFO + CEO
```

### Purchasing Categories (OOB — UNSPSC Standard)
- 43 — IT equipment and supplies
- 80 — Management/advisory services
- 72 — Travel and accommodation
- 81 — Engineering services
- 11 — Mineral and textile raw materials

---

## Tax Configuration (OOB)

### Tax Regime (OOB — US)
| Tax | Regime | Class |
|-----|--------|-------|
| US Sales Tax | US_SALES_TAX | Sales |
| VAT | UK_VAT (UK entity) | Sales + Purchases |
| GST | CA_GST (Canada entity) | Sales + Purchases |

### Vertex/Avalara Integration (OOB Supported)
- Automatic tax determination from customer address
- Rate lookup for all US jurisdictions
- Returns filing integration

---

## Standard OTBI Subject Areas (OOB Reporting)

### Finance
- Financials — GL Balances
- Financials — AP Invoices and Payments
- Financials — AR Transactions and Balances
- Financials — Fixed Assets
- Financials — Expenses

### Procurement
- Procurement — Purchase Orders
- Procurement — Requisitions
- Procurement — Agreements

### Projects
- Projects — Project Costing
- Projects — Project Billing
- Projects — Project Performance Reporting

---

## Standard Security (OOB Job Roles)

| Job Role | Description | Key Duty Roles |
|----------|-------------|---------------|
| General Accountant | Day-to-day accounting | Journal entry, reconciliation |
| Accounts Payable Specialist | AP processing | Enter invoices, process payments |
| Accounts Receivable Specialist | AR processing | Create invoices, apply receipts |
| Financial Analyst | Reporting and analysis | Run reports, BI dashboards |
| Purchasing Manager | Procurement | Approve POs, manage suppliers |
| Procurement Buyer | Day-to-day purchasing | Create POs, receive goods |
| General Ledger Manager | GL management | Period close, account maintenance |
| Fixed Assets Manager | Asset management | Add assets, run depreciation |
| Cash Manager | Treasury | Bank reconciliation, cash positioning |

---

## Oracle Fusion OOB Implementation Timeline

| Phase | Duration | OOB Focus |
|-------|----------|-----------|
| Inception | 2-4 weeks | Scope, project plan, team setup |
| Elaboration | 6-10 weeks | RI configuration, business process design |
| Construction | 10-16 weeks | FBDI loads, extensions, integration, testing |
| Transition | 4-6 weeks | UAT, training, data cutover |
| Production | Ongoing | Quarterly updates, optimization |

---

## FBDI (File-Based Data Import) — OOB Standard Templates

| Object | Template File | Sheet Count |
|--------|--------------|-------------|
| Chart of Accounts | GlAccountUploadTemplate.xlsx | 2 |
| Customers | CustAccountAndSiteUpload.xlsx | 6 |
| Suppliers | SuppliersUpload.xlsx | 8 |
| Fixed Assets | FaMassAdditionsUpload.xlsx | 3 |
| GL Journal | GlJournalImportTemplate.xlsx | 2 |
| AP Invoices | ApInvoiceUpload.xlsx | 4 |
| AR Transactions | ArTransactionUpload.xlsx | 3 |
| Employees | HcmDataLoader — multiple | Multiple |

All FBDI templates downloadable from Oracle Cloud Help > File-Based Data Import Guide
