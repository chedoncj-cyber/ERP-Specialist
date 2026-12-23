# Microsoft Dynamics 365 Business Central — OOB Standard Implementation Reference

## RapidStart / Standard Baseline (CRONUS International Ltd.)
Business Central ships with the CRONUS demo company and RapidStart configuration packages that represent standard best practices for SMB/mid-market implementations.

---

## Standard Chart of Accounts (OOB — US GAAP "W1" Template)
```
BALANCE SHEET
  Current Assets
    1010 — Bank Account, Checking
    1020 — Bank Account, Savings
    1100 — Accounts Receivable
    1110 — Accounts Receivable, Foreign
    1200 — Inventory
    1300 — Prepaid Expenses
  Non-Current Assets
    1700 — Fixed Assets
    1750 — Accumulated Depreciation
  Current Liabilities
    2000 — Accounts Payable
    2010 — Accounts Payable, Foreign
    2200 — Sales Tax Payable
    2300 — Accrued Expenses
    2400 — Deferred Revenue
  Long-Term Liabilities
    2500 — Long-Term Debt
  Equity
    3000 — Common Stock
    3100 — Retained Earnings
INCOME STATEMENT
  Revenue
    4000 — Sales — Products
    4100 — Sales — Services
    4900 — Sales Discounts (contra)
  COGS
    5000 — COGS — Products
    5100 — COGS — Services
  Expenses
    6000 — Wages
    6100 — Rent
    6200 — Utilities
    6500 — Marketing
    6700 — Depreciation
    6800 — Interest Expense
    6900 — Other Expenses
  Taxes
    7000 — Income Tax Expense
```

## Standard Posting Groups (OOB)

### General Business Posting Groups
| Code | Description |
|------|-------------|
| DOMESTIC | Domestic customers/vendors |
| EU | European Union customers/vendors |
| EXPORT | Export customers/vendors |

### General Product Posting Groups
| Code | Description |
|------|-------------|
| RETAIL | Retail inventory items |
| SERV | Services |
| RAWMAT | Raw materials |
| MISCELLANEOUS | Miscellaneous charges |

### VAT Business Posting Groups
| Code | Description | Rate |
|------|-------------|------|
| DOMESTIC | Domestic 20% VAT (UK) / 0% (US) | Varies |
| EU | EU transactions | Varies |
| EXPORT | Exports — zero rated | 0% |

### Gen. Posting Setup Matrix (OOB — Key Accounts)
| Bus. PG | Prod. PG | Sales Account | COGS Account | Inventory Account |
|---------|---------|--------------|-------------|------------------|
| DOMESTIC | RETAIL | 4000 | 5000 | 1200 |
| DOMESTIC | SERV | 4100 | 5100 | — |
| EXPORT | RETAIL | 4000 | 5000 | 1200 |

---

## Standard Payment Terms (OOB)
| Code | Description | Due Date Calculation |
|------|-------------|---------------------|
| 10 DAYS | Net 10 days | +10D |
| 14 DAYS | Net 14 days | +14D |
| 30 DAYS | Net 30 days | +1M |
| CM | Current month | CM |
| COD | Cash on delivery | 0D |

## Standard Payment Methods (OOB)
| Code | Description | Bal. Account |
|------|-------------|-------------|
| ACCOUNT | Payment to bank account | 1010 |
| CASH | Cash payment | 1010 |
| CHECK | Check payment | 1010 |
| CREDIT CARD | Credit card | 1010 |

---

## Standard Number Series (OOB)
| Object | Series | Start | End |
|--------|--------|-------|-----|
| G/L Journals | GJNL-GEN | G00001 | G99999 |
| Sales Orders | S-ORD | SO-0001 | SO-9999 |
| Purchase Orders | P-ORD | PO-0001 | PO-9999 |
| Sales Invoices | S-INV | SI-0001 | SI-9999 |
| Purchase Invoices | P-INV | PI-0001 | PI-9999 |
| Sales Credit Memos | S-CR | SCR-001 | SCR-999 |
| Customers | C | C00010 | C99999 |
| Vendors | V | V00010 | V99999 |
| Items | ITEM | 1000 | 99999 |
| Fixed Assets | FA | FA-00001 | FA-99999 |
| Transfer Orders | T-ORD | TO-0001 | TO-9999 |

---

## Standard Item Configuration (OOB)

### Item Types
| Type | Description | Tracks Inventory |
|------|-------------|-----------------|
| Inventory | Physical stocked item | Yes |
| Non-Inventory | Non-stocked (drop ship) | No |
| Service | Service item | No |

### Costing Methods (OOB)
| Method | Description | Best For |
|--------|-------------|---------|
| FIFO | First in, first out | Perishables, standard goods |
| Average | Weighted average cost | Commodity goods |
| LIFO | Last in, first out | (Country specific) |
| Specific | Item-specific cost | High-value items |
| Standard | Fixed standard cost | Manufacturing |

### Item Tracking (OOB Options)
- No tracking (default)
- Serial number (one unit per serial)
- Lot number (batch tracking)
- FEFO (First Expired, First Out) — requires lot expiry dates

---

## Standard Sales Process (OOB)

### Document Flow
```
Blanket Sales Order → Sales Quote → Sales Order →
Posted Sales Shipment → Posted Sales Invoice
```

### Standard Sales Discount Structure
- Customer Discount Groups
- Item Discount Groups
- Sales Line Discount table (matrix pricing)
- Invoice Discount % per customer

### Standard Sales Posting
- Shipping: Post shipment only (invoice separately)
- Combined: Post shipment + invoice together (SMB typical)

---

## Standard Purchase Process (OOB)
```
Purchase Quote → Blanket Purchase Order → Purchase Order →
Posted Purchase Receipt → Posted Purchase Invoice
```

### Standard 3-Way Match
- PO → Receipt → Invoice (quantity and price match)
- Tolerance: OOB 0% quantity, 0% price variance
- Configurable to allow % tolerance

---

## Standard Warehouse (OOB Options)

### Basic Warehouse (No WMS — OOB Default)
- Require Shipment: No
- Require Receipt: No
- No bin management
- Simple pick/put-away

### Advanced Warehouse (OOB WMS)
- Directed put-away and pick
- Bin mandatory
- Warehouse employees required
- RF scanner integration ready

---

## Standard Financial Reporting (OOB Account Schedules)

### Pre-Built Account Schedules
| Name | Description |
|------|-------------|
| BALANCE | Balance Sheet |
| INCOME | Income Statement |
| CASHFLOW | Cash Flow Statement |
| RETAINED | Retained Earnings |
| TRIAL | Trial Balance |

### Standard Column Layouts
| Name | Description |
|------|-------------|
| DEFAULT | Actual current period |
| BUDGET | Budget vs. Actual |
| TREND | 12-month trend |
| COMPARE | Current year vs. Prior year |

---

## Standard Dimensions (OOB)

### Global Dimensions (2 max — OOB)
- Global Dimension 1: DEPARTMENT (Sales, Finance, IT, Production)
- Global Dimension 2: PROJECT (Project codes)

### Shortcut Dimensions (Additional 6 — OOB)
- Dimension 3: AREA (Geographic region)
- Dimension 4: SALESPERSON (Sales rep codes)

---

## Standard Approval Workflows (OOB — Built-in)
| Workflow | Trigger | Default Setup |
|----------|---------|--------------|
| Purchase Order Approval | PO amount > threshold | Purchase Manager |
| Sales Order Approval | Sales credit limit exceeded | Sales Manager |
| Purchase Invoice Approval | Invoice posted | AP Manager |
| Customer Credit Limit Approval | Limit change requested | Finance Manager |

---

## Standard Permission Sets (OOB)
| Permission Set | Description |
|----------------|-------------|
| D365 FULL | Full access — all areas |
| D365 BUS FULL | Business user — no setup |
| D365 ACCOUNTANT | Finance and accounting |
| D365 SALES | Sales and CRM |
| D365 PURCHASE | Purchasing |
| D365 INVENTORY | Inventory management |
| D365 MANUFACTURING | Production |
| D365 TEAM MEMBER | Light user (read + approve) |

---

## Business Central OOB Integration Points
| Integration | Method | OOB Available |
|-------------|--------|--------------|
| Microsoft Outlook | Add-in | Yes (OOB) |
| Microsoft Excel | Add-in | Yes (OOB) |
| Microsoft Teams | Collaboration | Yes (OOB) |
| Microsoft Word | Report templates | Yes (OOB) |
| Power BI | Pre-built content pack | Yes (OOB) |
| Power Automate | Connectors | Yes (OOB) |
| Shopify | Native connector | Yes (OOB — v21+) |
| OneDrive | Document storage | Yes (OOB) |

---

## Standard Timeline (OOB FastTrack for BC)
| Phase | Weeks | Key Deliverables |
|-------|-------|-----------------|
| Initiate | 2 | Environment, kickoff, team training |
| Implement | 8-16 | Config, extensions, data migration, testing |
| Prepare | 2-4 | Training, cutover, go-live prep |
| Operate | Ongoing | Support, wave updates (2x/year) |

**Typical Go-Live: 3-6 months for standard implementation**

---

## OOB Data Migration (RapidStart Packages)

### Standard Configuration Packages (Excel-based)
| Table | Description |
|-------|-------------|
| 15 | G/L Account |
| 18 | Customer |
| 23 | Vendor |
| 27 | Item |
| 5600 | Fixed Asset |
| 81 | General Journal |
| 83 | Item Journal (inventory) |
| 254 | VAT Entry |

### OOB Migration Sequence
1. Company setup and posting group configuration
2. Chart of accounts
3. Customers and vendors
4. Items and inventory groups
5. Fixed assets
6. Opening balances (G/L Journal)
7. Open AR/AP entries
8. Inventory opening quantities (Item Journal)
