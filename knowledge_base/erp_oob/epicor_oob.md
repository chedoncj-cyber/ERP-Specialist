# Epicor ERP (Kinetic) — OOB Standard Implementation Reference

## Epicor Signature Baseline (Phase 1 Standard)
Epicor Kinetic delivers a standard manufacturing-focused implementation with pre-built chart of accounts, job types, work centers, and financial configurations for discrete manufacturers.

---

## Standard Chart of Accounts (OOB — Manufacturing US)
```
ASSETS
  1000 — Cash
  1100 — Accounts Receivable
  1110 — Allowance for Doubtful Accounts
  1200 — Inventory
    1210 — Raw Material Inventory
    1220 — WIP Inventory
    1230 — Finished Goods Inventory
  1300 — Prepaid Expenses
  1500 — Fixed Assets
  1600 — Accumulated Depreciation

LIABILITIES
  2000 — Accounts Payable
  2100 — Accrued Expenses
  2200 — Deferred Revenue
  2300 — Sales Tax Payable
  2400 — Short-Term Debt
  2500 — Long-Term Debt

EQUITY
  3000 — Common Stock
  3100 — Retained Earnings

REVENUE
  4000 — Product Sales Revenue
  4100 — Service Revenue
  4900 — Sales Returns and Discounts

COGS
  5000 — Material Cost
  5100 — Labor Cost
  5200 — Burden (Overhead) Cost
  5300 — Subcontracting Cost
  5400 — Outside Processing

EXPENSES
  6000 — Salaries and Wages
  6100 — Shop Overhead
  6200 — Selling Expense
  6300 — G&A Expense
  6400 — Depreciation
  6500 — Interest Expense
```

---

## Standard Company Configuration (OOB)

### Plants (OOB Setup)
| Plant | Description | Type |
|-------|-------------|------|
| MFG | Main Manufacturing Plant | Manufacturing |
| DIST | Distribution | Distribution |

### Sites (OOB Setup)
| Site | Plant | Description |
|------|-------|-------------|
| MAIN | MFG | Main production site |

---

## Standard Job Types (OOB — Manufacturing)
| Job Type | Description | Costing |
|----------|-------------|---------|
| MFG | Manufacturing job | Material + Labor + Burden |
| ENG | Engineering/R&D job | Time + Material |
| RPR | Repair job | T&M billing |
| SVC | Service job | Service billing |

### Job Status Flow (OOB)
```
Unfirmed → Engineering → Released → In Process →
Completed → Closed
```

---

## Standard Work Centers (OOB Template)
| Work Center | Description | Rate Type |
|-------------|-------------|-----------|
| ASSY | Assembly | Labor rate |
| MACH | CNC Machining | Machine rate |
| WELD | Welding | Labor rate |
| PACK | Packaging | Labor rate |
| QC | Quality Control | Labor rate |
| SHIP | Shipping/Receiving | Labor rate |

### Burden Rates (OOB — Example)
| Burden | Calculation | Rate |
|--------|-------------|------|
| Labor Overhead | % of direct labor | 150% |
| Machine Overhead | Per machine hour | $25/hr |
| Material Overhead | % of material | 5% |

---

## Standard Part Classes (OOB)
| Class | Description | Costing | Tracked |
|-------|-------------|---------|---------|
| RAW | Raw Material | Average | Yes |
| PURCH | Purchased Component | Average | Yes |
| MFG | Manufactured Part | Standard | Yes |
| SUBCON | Subcontracted Part | Actual | Yes |
| MISC | Miscellaneous | None | No |
| SVC | Service | None | No |

---

## Standard UoM (Units of Measure — OOB)
| UoM | Description |
|-----|-------------|
| EA | Each |
| LB | Pounds |
| KG | Kilograms |
| FT | Feet |
| M | Meters |
| HR | Hours |
| MIN | Minutes |
| BOX | Box |
| CASE | Case |

---

## Standard Procurement (OOB)

### Purchase Order Types (OOB)
| Type | Description |
|------|-------------|
| Standard | One-time purchase |
| Blanket | Scheduled releases over time |
| Drop Ship | Direct-to-customer delivery |
| Sub-Contract | Send material for outside processing |

### Receiving Inspection (OOB)
- All items: No inspection required (default)
- Critical items: Inspection required (configured per part)
- Lot-controlled: Inspection per lot

---

## Standard Sales (OOB)

### Order Types (OOB)
| Type | Description |
|------|-------------|
| Standard | Standard sales order |
| Blanket | Long-term customer agreement |
| Service | Field service order |
| Repair | RMA/repair order |

### Shipping Methods (OOB)
- GROUND — Ground shipping
- AIR — Air freight
- CUST PICKUP — Customer pickup

### Payment Terms (OOB)
- Net 30, Net 60, COD, 2/10 Net 30, CIA (Cash in Advance)

---

## Standard Financial Periods (OOB)
- 12 periods: January through December
- 13th period: Year-end adjustments
- Periods locked after close

---

## BPM (Business Process Management) OOB Rules

### Pre-Built BPM Conditions
| Rule | Trigger | Action |
|------|---------|--------|
| Credit Hold | Customer over credit limit | Auto-hold new orders |
| PO Approval | PO > $1,000 | Email to manager |
| Job Completion | Job reported complete | Notify shipping |
| Low Inventory | Below reorder point | Create purchase suggestion |

---

## Standard Reports (OOB — SSRS)
| Report | Category |
|--------|----------|
| Trial Balance | Finance |
| Aged AR | Finance |
| Aged AP | Finance |
| Job Cost Summary | Manufacturing |
| Open Orders | Sales |
| Open POs | Procurement |
| Inventory Value | Inventory |
| On-Hand Inventory | Inventory |
| WIP Report | Manufacturing |
| Shipping Backlog | Shipping |

---

## OOB Implementation Timeline (Epicor Signature)
| Phase | Duration | Activities |
|-------|----------|-----------|
| Initiate | 2-3 weeks | Kickoff, environment setup |
| Design | 6-8 weeks | Config decisions, data mapping |
| Build | 10-14 weeks | Configuration, DMT migration |
| Test | 4-6 weeks | SIT + UAT |
| Deploy | 3-4 weeks | Training, go-live |

---

## OOB Data Migration (DMT — Data Migration Tool)

### Standard DMT Templates
| Object | Template | Required Fields |
|--------|----------|----------------|
| GL Accounts | GLAccount.xlsx | AccountNum, AccountDesc, AccountType |
| Customers | Customer.xlsx | CustID, Name, Address |
| Suppliers | Vendor.xlsx | VendorID, Name |
| Parts | Part.xlsx | PartNum, PartDescription, TypeCode |
| Open AR | ARInvoice.xlsx | InvoiceNum, CustID, InvoiceAmt |
| Open AP | APInvoice.xlsx | InvoiceNum, VendorID, InvoiceAmt |
| Inventory | InventoryQty.xlsx | PartNum, Plant, WarehouseCode, Qty |
| Fixed Assets | AssetDtl.xlsx | AssetNum, Description, Cost |
