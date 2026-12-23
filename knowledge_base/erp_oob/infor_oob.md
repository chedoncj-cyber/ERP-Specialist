# Infor CloudSuite — OOB Standard Implementation Reference

## Infor FastStart / IIM Baseline
Infor CloudSuite ships with industry-specific pre-configured data and processes accessible via the Infor Application Platform. Standard configurations are delivered via Infor ION BOD flows and Application Configuration worksheets.

---

## Standard Chart of Accounts (OOB — Infor Financials US)

```
ASSETS (1xxxxx)
  100000 — Cash and Cash Equivalents
  110000 — Accounts Receivable
  111000 — Allowance for Doubtful Accounts
  120000 — Inventory
    121000 — Raw Materials
    122000 — Work-in-Progress
    123000 — Finished Goods
  130000 — Prepaid Assets
  140000 — Property Plant & Equipment
  150000 — Accumulated Depreciation

LIABILITIES (2xxxxx)
  200000 — Accounts Payable
  210000 — Accrued Expenses
  220000 — Short-Term Loans
  230000 — Deferred Revenue
  240000 — Tax Payable
  250000 — Long-Term Debt

EQUITY (3xxxxx)
  300000 — Common Stock
  310000 — Retained Earnings

INCOME (4xxxxx)
  400000 — Product Sales
  410000 — Service Revenue
  420000 — Other Income

COGS (5xxxxx)
  500000 — Cost of Goods Sold
  510000 — Manufacturing Labor
  520000 — Manufacturing Overhead

EXPENSES (6xxxxx)
  600000 — Payroll and Benefits
  610000 — Rent and Facilities
  620000 — Utilities
  630000 — Marketing
  640000 — Depreciation
  650000 — Professional Services
  660000 — Travel and Entertainment
```

## Standard Accounting Entities (OOB)
| Entity | Currency | Type |
|--------|----------|------|
| US Operations | USD | Operating |
| UK Subsidiary | GBP | Operating |
| Canada Subsidiary | CAD | Operating |

---

## Standard Business Processes (OOB — Infor ION BODs)

### Procure-to-Pay (Standard ION Flow)
```
Requisition (SyncRequisition BOD) →
Purchase Order (SyncPurchaseOrder BOD) →
Receipt (SyncReceiveDelivery BOD) →
Invoice (SyncSupplierInvoice BOD) →
Payment (SyncPayment BOD) →
GL Posting (SyncJournalEntry BOD)
```

### Order-to-Cash (Standard ION Flow)
```
Sales Order (SyncSalesOrder BOD) →
Shipment (SyncShipment BOD) →
Invoice (SyncCustomerPartyInvoice BOD) →
Payment (SyncReceivable BOD) →
GL Posting (SyncJournalEntry BOD)
```

---

## Standard Inventory Configuration (OOB)

### Inventory Locations (OOB)
| Location | Type | Description |
|----------|------|-------------|
| MAIN | Stock | Main stock location |
| QC | Quality | Quality control hold |
| SCRAP | Non-stock | Scrap/disposal |
| TRANSIT | Transit | In-transit between locations |

### Inventory Valuation (OOB Options)
- Average Cost (default OOB)
- Standard Cost
- FIFO
- LIFO

### Item Classes (OOB)
| Class | Description | Inventory Tracked |
|-------|-------------|------------------|
| MFGD | Manufactured item | Yes |
| PURCH | Purchased item | Yes |
| SERVICE | Service item | No |
| MISC | Miscellaneous | No |

---

## Standard Manufacturing (OOB — SyteLine/CSI)

### Work Centers (OOB Standard)
| Work Center | Type | Standard Rate |
|-------------|------|--------------|
| ASSY-001 | Assembly | $45/hr |
| MACH-001 | Machining | $65/hr |
| PACK-001 | Packaging | $35/hr |
| QC-001 | Quality Control | $40/hr |

### Production Order Status Flow (OOB)
```
Planned → Released → Started → Partially Complete → Complete → Closed
```

### MRP Planning Parameters (OOB Default)
- Planning horizon: 90 days
- Lot-for-lot: Default for OOB
- Safety stock: 0 (configured per item)
- Lead time: From item/vendor master

---

## Infor ION Integration (OOB Connections)
| Connection | Direction | BOD |
|------------|-----------|-----|
| Infor CS → Infor WMS | Both | SyncInventoryAdjustment |
| Infor CS → Infor HCM | Inbound | SyncEmployee |
| Infor CS → BIRST | Outbound | All financial BODs |
| 3rd Party (via ION API) | Both | Standard BODs |

---

## Standard Security Groups (OOB)
| Group | Module Access | Description |
|-------|-------------|-------------|
| Finance-AP | AP only | Accounts payable clerks |
| Finance-AR | AR only | Accounts receivable clerks |
| Finance-GL | GL only | General ledger accountants |
| SCM-Procurement | Procurement | Buyers and purchasing |
| SCM-Inventory | Inventory | Warehouse staff |
| Manufacturing | Production | Shop floor users |
| Management | Read-only all | Management reporting |
| Administrator | Full | System administration |

---

## Infor BIRST — Standard Analytics (OOB)
| Dashboard | KPIs |
|-----------|------|
| Financial Summary | Revenue, EBITDA, Cash |
| AR Aging | 0-30, 31-60, 61-90, 90+ |
| AP Aging | 0-30, 31-60, 61-90, 90+ |
| Inventory | Turns, Days-on-Hand, Stockouts |
| Manufacturing | OEE, Scrap Rate, On-Time Production |
| Purchasing | Spend by Vendor, PO Compliance |

---

## OOB Implementation Timeline (IIM)
| Phase | Duration | OOB Focus |
|-------|----------|-----------|
| Discover | 4-6 weeks | FastStart assessment |
| Design | 6-8 weeks | Config worksheets, ION design |
| Build | 10-16 weeks | Configuration, ION setup, testing |
| Test | 4-6 weeks | SIT + UAT |
| Deploy | 3-4 weeks | Training, cutover |

---

## OOB Data Migration (Infor)
| Object | Tool | Format |
|--------|------|--------|
| Chart of Accounts | Application Import | CSV |
| Customers | SyncCustomerParty BOD | XML/CSV |
| Vendors | SyncSupplierParty BOD | XML/CSV |
| Items | SyncItem BOD | XML/CSV |
| Inventory Balance | SyncInventoryAdjustment | XML |
| Open AP/AR | Transaction Upload | CSV |
| Fixed Assets | Asset Import | CSV |
