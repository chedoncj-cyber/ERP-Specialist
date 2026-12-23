# SAP S/4HANA — Out-of-Box (OOB) Standard Implementation Reference

## SAP Best Practices Explorer
SAP Best Practices (best.sap.com) provides pre-configured, ready-to-run business processes. Each scope item is a packaged best practice that can be activated using Rapid Activation / SAP Activate Fit-to-Standard approach. All configurations below reflect the standard SAP Best Practices baseline.

---

## Standard Organizational Structure (OOB Baseline)

### Company Code
- Standard country: US (USMF model), DE (DEMF model), GB (GBMF model)
- Fiscal year variant: K4 (Calendar year Jan-Dec) or V3 (Apr-Mar)
- Posting period variant: 0001 (12 posting periods + 4 special periods)
- Chart of accounts: INT (International) or CAUS (US GAAP)
- Currency: USD/EUR/GBP per company

### Standard Chart of Accounts — INT (International)
```
1xxxxx — Assets
  10xxxx — Current Assets
    100000 — Bank Account
    110000 — Accounts Receivable
    120000 — Inventory
  15xxxx — Non-Current Assets
    150000 — Fixed Assets
    150100 — Accumulated Depreciation
2xxxxx — Liabilities
  200000 — Accounts Payable
  210000 — Accrued Liabilities
  220000 — Tax Payable
3xxxxx — Equity
  300000 — Share Capital
  320000 — Retained Earnings
4xxxxx — Revenue
  400000 — Sales Revenue (Domestic)
  410000 — Sales Revenue (Export)
5xxxxx — Cost of Goods Sold
  500000 — Cost of Goods Sold
6xxxxx — Operating Expenses
  600000 — Personnel Costs
  610000 — Rent and Utilities
  620000 — Marketing Expenses
  640000 — Depreciation
7xxxxx — Other Income/Expense
  700000 — Interest Expense
  710000 — Foreign Exchange Gain/Loss
8xxxxx — Reconciliation Accounts
  800000 — Receivables Reconciliation
  800100 — Payables Reconciliation
```

### Plant / Storage Locations (OOB)
- Plant: 1000 (Main Plant)
- Storage locations: 0001 (Main Storage), 0002 (Goods Receipt), 0003 (Goods Issue)
- Purchasing Organization: 1000 (Central Purchasing)
- Sales Organization: 1000 | Distribution Channel: 10 (Direct) | Division: 00

### Controlling Area
- Controlling area: 1000 (linked to company code 1000)
- Cost center hierarchy: Standard hierarchy with functional areas (FIN, HR, OPS, MGMT, MKT)
- Profit center hierarchy: Standard hierarchy by product line

---

## Standard Business Processes (OOB Scope Items)

### Finance (SAP Best Practice Scope Items)
| Scope Item | Code | Description |
|------------|------|-------------|
| General Ledger | BDA | Period-end closing, journal entries, financial statements |
| Accounts Payable | J45 | Invoice processing, payment runs, automatic clearing |
| Accounts Receivable | OA4 | Customer billing, collections, dunning |
| Fixed Assets | J62 | Asset acquisition, periodic depreciation, retirement |
| Cash Management | J17 | Bank reconciliation, cash positioning |
| Tax Management | BJW | Tax determination, reporting |
| Overhead Cost Controlling | BKX | Cost center planning and actual reporting |
| Product Cost Planning | J11 | Standard cost estimate, cost component split |

### Procurement (OOB Flows)
**Standard Procure-to-Pay:**
1. Purchase Requisition (ME51N) → Approval → Convert to PO (ME21N)
2. Goods Receipt (MIGO - 101) → 3-way match
3. Invoice Verification (MIRO) → Payment (F110 payment run)

**Standard Purchasing Document Types:**
- NB = Standard Purchase Order
- FO = Framework Order (Blanket)
- RS = Request for Quotation
- MK = Contract

### Sales (OOB Flows)
**Standard Order-to-Cash:**
1. Inquiry (VA11) → Quotation (VA21) → Sales Order (VA01)
2. Delivery (VL01N) → Goods Issue (MIGO-601)
3. Billing (VF01) → Accounting Document

**Standard Sales Document Types:**
- OR = Standard Order
- RE = Returns
- CR = Credit Memo Request
- DR = Debit Memo Request
- QT = Quotation

**Standard Pricing Procedure:** RVAA01 (with condition types PR00, K004, K005, MWST, SKTO)

### Manufacturing (OOB MRP Settings)
- MRP Type: PD (MRP with BOM explosion)
- Lot sizing: EX (Lot-for-Lot) — OOB default
- Strategy Group: 10 (Make-to-Stock) or 20 (Make-to-Order)
- Scheduling: Forward + backward scheduling

---

## Standard Number Ranges (OOB)

| Object | Number Range | Description |
|--------|-------------|-------------|
| Company Code Documents | 01 (1-1999999999) | Accounting documents |
| Sales Orders | 0000000001-0009999999 | Standard orders |
| Purchase Orders | 4500000000-4599999999 | Standard POs |
| Production Orders | 000001000-000009999 | Production orders |
| Material Documents | 4900000000-4999999999 | Goods movements |
| Asset Numbers | 000000001-999999999 | Fixed assets |
| Customer Numbers | 1-499999 | Customer master |
| Vendor Numbers | 1-99999 | Vendor master |
| Material Numbers | 000000001-999999999 | Material master |

---

## Standard Document Types (OOB)

### FI Document Types
| Type | Description | Account Types |
|------|-------------|--------------|
| SA | G/L Account Document | G/L only |
| KR | Vendor Invoice | Vendor + G/L |
| KZ | Vendor Payment | Vendor + Bank |
| DR | Customer Invoice | Customer + G/L |
| DZ | Customer Payment | Customer + Bank |
| AB | Accounting Document | Any |
| AF | Depreciation | G/L only |

### MM Document Types
| Type | Description |
|------|-------------|
| NB | Standard Purchase Order |
| FO | Framework Order |
| UB | Stock Transfer Order |

---

## Standard Posting Keys (OOB)
- 40 = Debit G/L account
- 50 = Credit G/L account
- 01 = Customer invoice debit
- 11 = Customer credit memo
- 21 = Vendor credit memo
- 31 = Vendor invoice credit

---

## Standard GL Account Groups (OOB)
| Account Group | Number Range | Description |
|--------------|-------------|-------------|
| SAKG | 1-99999 | Balance Sheet Accounts |
| GUEF | 100000-199999 | P&L Accounts |
| BANK | 200000-299999 | Bank Accounts |
| DEBK | 300000-399999 | Reconciliation (Customers) |
| KRED | 400000-499999 | Reconciliation (Vendors) |

---

## Standard Output Condition Types (Forms/Outputs)

### MM (Procurement)
- NEU — New purchase order (PDF/email to vendor)
- MAHN — Dunning letter to vendor
- AUFB — PO confirmation to vendor

### SD (Sales)
- BA00 — Order confirmation to customer
- LIEF — Delivery note
- RD00 — Invoice (billing output)
- RD01 — Pro forma invoice

---

## Standard Tax Codes (OOB — US Configuration)
| Tax Code | Description | Rate |
|----------|-------------|------|
| I0 | Input tax 0% (exempt) | 0% |
| O0 | Output tax 0% (exempt) | 0% |
| US | Input tax (standard) | Jurisdiction-based |
| OS | Output tax (standard) | Jurisdiction-based |

---

## Standard Roles and Security (OOB — Fiori)

### Standard Business Roles (SAP Fiori)
| Role | Description | Key Apps |
|------|-------------|----------|
| SAP_BR_AP_ACCOUNTANT | Accounts Payable Accountant | Create Supplier Invoice, Manage Supplier Invoices |
| SAP_BR_AR_ACCOUNTANT | Accounts Receivable Accountant | Create Customer Invoice, Manage Customer Line Items |
| SAP_BR_GL_ACCOUNTANT | General Ledger Accountant | Post General Journal Entries, Display Financial Statements |
| SAP_BR_ASSET_ACCOUNTANT | Fixed Asset Accountant | Create Asset, Process Depreciation |
| SAP_BR_PURCHASING_MANAGER | Purchasing Manager | Manage Purchase Orders, Approve Purchase Orders |
| SAP_BR_SALES_MANAGER | Sales Manager | Manage Sales Orders, Approve Sales Orders |
| SAP_BR_PLANT_CONTROLLER | Plant Controller | Analyze Cost Centers, Plan Cost Centers |
| SAP_BR_PRODUCTION_PLANNER | Production Planner | Run MRP, Manage Production Orders |
| SAP_BR_EMPLOYEE | Employee Self-Service | My Timesheet, Travel Requests |
| SAP_BR_MANAGER | Manager Self-Service | Approve Leave, Team Calendar |

---

## Standard Fiori Apps (OOB — Key Apps by Role)

### Finance
- F0718 — Display Financial Statement
- F0843 — Manage Journal Entries
- F2167 — Create Supplier Invoice
- F0711 — Manage Supplier Line Items
- F0712 — Manage Customer Line Items
- F0842 — Bank Account Management

### Procurement
- ME53N — Display Purchase Requisition
- ME23N — Display Purchase Order
- MIGO — Goods Movement
- MIRO — Enter Incoming Invoice

### Sales
- VA03 — Display Sales Order
- VL03N — Display Delivery
- VF03 — Display Billing Document

---

## Standard Period-End Closing Process (OOB — Financial)

### Month-End Checklist (OOB)
1. Post all accruals and deferrals (FBS1)
2. Process recurring entries (F.14)
3. Post depreciation run (AFAB)
4. Clear GR/IR account (F.13)
5. Process foreign currency revaluation (F.05)
6. Cost center assessment/distribution (KSU5/KSV5)
7. Product cost settlement (KO8G/CO88)
8. Profitability analysis settlement (KE27)
9. Create financial statements (F.01)
10. Run balance carry-forward (F.16 at year-end)

---

## SAP Activate Standard Timeline (OOB Fit-to-Standard)

| Phase | Duration | Key OOB Activities |
|-------|----------|-------------------|
| Discover | 4-6 weeks | Trial system, OOB demo, fit assessment |
| Prepare | 4-6 weeks | System provisioning, team training, project standards |
| Explore | 8-12 weeks | Fit-to-Standard workshops per scope item, delta requirements |
| Realize | 12-20 weeks | OOB configuration, gap development, integration, testing |
| Deploy | 4-6 weeks | Training, data migration, cutover |
| Run | Ongoing | Support, optimization, continuous improvement |

---

## Standard Integration Content (OOB — SAP Integration Suite)
- SAP S/4HANA ↔ SAP SuccessFactors — Employee data, org data
- SAP S/4HANA ↔ SAP Ariba — Purchase orders, invoices
- SAP S/4HANA ↔ SAP Concur — Travel expense postings
- SAP S/4HANA ↔ SAP Analytics Cloud — Financial data for planning/reporting

---

## OOB Configuration Activation Sequence
1. Activate enterprise structure (Company Code, Plant, Sales Org, Purchasing Org)
2. Activate chart of accounts and fiscal year variant
3. Activate scope items using SAP Rapid Activation tool
4. Configure document types and number ranges
5. Set up tax configuration (tax codes, jurisdictions)
6. Configure payment methods (F110 configuration)
7. Activate output management (BRF+ framework for forms)
8. Set up business roles and Fiori catalogs
9. Run data migration (SAP Migration Cockpit)
10. Execute fit-to-standard validation testing
