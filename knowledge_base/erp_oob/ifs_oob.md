# IFS Cloud — OOB Standard Implementation Reference

## IFS Accelerated Value Program (AVP) Baseline
IFS Cloud ships with industry-specific pre-configurations for Aerospace & Defense, Engineering & Construction, Energy & Utilities, Manufacturing, and Field Service. The OOB configuration reflects IFS's 40+ years of domain expertise baked into the standard product.

---

## Standard Financial Structure (OOB)

### Company Structure (OOB)
```
Company: 1 (Primary Operating Company)
  ├── Accounting Currency: USD
  ├── Reporting Currency: USD
  ├── Tax Currency: USD
  └── Fiscal Year: Calendar (Jan-Dec)
```

### Standard Chart of Accounts (OOB — IFS Code String)
IFS uses a multi-segment "Code String" (similar to dimensions):
- Code A: Company (1-3 digits)
- Code B: Cost Center (4 digits)
- Code C: Account (5-6 digits)
- Code D: Product/Activity (optional)
- Code E: Project (optional)

```
ACCOUNTS (Code C)
  ASSETS
    10000 — Cash and Bank
    11000 — Trade Receivables
    12000 — Inventory
      12100 — Raw Material
      12200 — WIP
      12300 — Finished Goods
    13000 — Prepaid Assets
    14000 — Plant and Equipment
    14900 — Accumulated Depreciation
  
  LIABILITIES
    20000 — Trade Payables
    21000 — Accrued Liabilities
    22000 — Tax Liability
    23000 — Deferred Revenue
    25000 — Long-Term Loans
  
  EQUITY
    30000 — Share Capital
    31000 — Retained Earnings
  
  REVENUE
    40000 — Product Revenue
    41000 — Service Revenue
    42000 — Project Revenue
    43000 — MRO Revenue
  
  COGS
    50000 — Material Cost
    51000 — Labor Cost
    52000 — Overhead
    53000 — Subcontract Cost
  
  EXPENSES
    60000 — Personnel Cost
    61000 — Facilities
    62000 — IT and Technology
    63000 — Marketing
    64000 — Depreciation
    65000 — Finance Charges
```

---

## Standard Business Processes (OOB)

### Financial Close Process (OOB — Monthly)
1. Post all period transactions
2. Calculate and post depreciation
3. Run foreign currency revaluation
4. Close subledgers (AP, AR, FA)
5. Allocate overhead costs
6. Post intercompany eliminations (multi-company)
7. Generate financial reports
8. Close accounting period

### Procure-to-Pay (OOB)
```
Purchase Requisition → Approval → RFQ (optional) →
Purchase Order → Supplier Order Confirmation →
Goods Receipt → Inspection → Supplier Invoice →
Invoice Matching → Payment → GL Posting
```

### Order-to-Cash (OOB)
```
Customer Order → Order Confirmation → Delivery Planning →
Goods Issue → Customer Invoice → Cash Receipt → GL Posting
```

---

## IFS EAM — Asset Management (OOB)

### Standard Asset Hierarchy (OOB)
```
Functional Location (Site/Plant level)
  └── Object (Equipment / Asset)
        └── Object Part (Component)
              └── Serial/Lot
```

### Standard Object Types (OOB)
| Type | Description |
|------|-------------|
| PUMP | Centrifugal Pump |
| MOTOR | Electric Motor |
| VALVE | Control Valve |
| HVAC | HVAC Unit |
| VEHICLE | Company Vehicle |
| FACILITY | Building/Structure |

### Maintenance Work Order Status (OOB)
```
Created → Released → Started → Work Done → Completed → Closed
```

### PM (Preventive Maintenance) Plan Types (OOB)
| Type | Trigger | Example |
|------|---------|---------|
| Calendar | Fixed interval | Monthly service |
| Counter | Meter reading | Oil change at 5,000 miles |
| Condition | Threshold exceeded | Vibration > limit |
| Predictive | Sensor data (IoT) | AI-predicted failure |

### Standard Priority Codes (OOB — Work Orders)
| Priority | Response Time | Description |
|----------|-------------|-------------|
| 1 — Critical | Immediate | Safety/environmental |
| 2 — Urgent | 4 hours | Production stoppage |
| 3 — High | 24 hours | Significant impact |
| 4 — Medium | 3 days | Moderate impact |
| 5 — Low | 1 week | Planned/scheduled |

---

## IFS FSM — Field Service (OOB)

### Service Order Types (OOB)
| Type | Description | SLA |
|------|-------------|-----|
| Emergency | Critical breakdown | 4 hours response |
| Corrective | Fault-based repair | 24-48 hours |
| Preventive | Scheduled maintenance | Per PM schedule |
| Installation | New asset install | Scheduled |

### Scheduling Rules (OOB)
- Skill matching: Technician skills vs. required skills
- Location proximity: Nearest available technician
- Availability: Calendar + current workload
- Priority: Work order priority code

---

## Manufacturing (OOB — IFS Cloud)

### Work Center Types (OOB)
| Type | Efficiency | Capacity Planning |
|------|-----------|------------------|
| Machine | 85% OEE | Machine hours |
| Assembly | 90% | Labor hours |
| Testing | 95% | Labor hours |
| Subcontract | N/A | Supplier lead time |

### Production Schedule Status (OOB)
```
Preliminary → Planned → Released → Started → Partially Finished → Finished → Closed
```

### Cost Component Structure (OOB)
| Component | Account | Description |
|-----------|---------|-------------|
| Material | 50000 | Direct material cost |
| Labor | 51000 | Direct labor cost |
| Machine | 52000 | Machine/equipment cost |
| Subcontract | 53000 | Outside processing |
| Overhead | 52500 | Applied overhead |

---

## Project Management OOB (ETO/MTO)

### Project Types (OOB)
| Type | Description |
|------|-------------|
| Fixed Price | Lump sum billing |
| Time & Material | T&M billing |
| Cost Plus | Cost + fee |
| Internal | Capital/investment |

### Project Status (OOB)
```
Pre-Project → Planned → Started → Completed → Closed
```

### Earned Value Management (OOB)
- Planned Value (PV)
- Earned Value (EV)
- Actual Cost (AC)
- Schedule Performance Index (SPI = EV/PV)
- Cost Performance Index (CPI = EV/AC)

---

## Standard Security Roles (OOB — IFS Cloud)

| Role | Modules | Description |
|------|---------|-------------|
| Accountant | Finance | Journal entries, reconciliation |
| AP Clerk | Payables | Supplier invoices, payments |
| AR Clerk | Receivables | Customer invoices, receipts |
| Buyer | Procurement | Purchase orders |
| Planner | Manufacturing | Production planning, MRP |
| Shop Floor Operator | Manufacturing | Work order execution |
| Maintenance Planner | EAM | Work order planning |
| Field Technician | FSM | Mobile work order execution |
| Project Manager | Projects | Project planning, control |
| Asset Manager | EAM | Asset master data |
| System Administrator | All | Full administrative access |

---

## Standard Reports (OOB — IFS Cloud)
| Report | Module | Description |
|--------|--------|-------------|
| Trial Balance | Finance | Account balances |
| Aged AP | Finance | Supplier aging |
| Aged AR | Finance | Customer aging |
| Cash Flow Forecast | Finance | Projected cash |
| Cost Variance | Manufacturing | Budget vs actual |
| OEE Report | Manufacturing | Equipment effectiveness |
| Work Order Summary | EAM/FSM | Maintenance statistics |
| Asset Cost YTD | EAM | Asset maintenance spend |
| Project Status | Projects | EVM reporting |
| Resource Utilization | Projects | Capacity vs demand |

---

## IFS Cloud OOB Implementation Timeline (AVP)

| Phase | Duration | Focus |
|-------|----------|-------|
| Value Discovery | 3-4 weeks | ROI, scope, business case |
| Solution Design | 6-10 weeks | Blueprint, gap analysis |
| Build & Configure | 10-16 weeks | Config, extensions, integrations |
| Validate & Deploy | 6-8 weeks | UAT, training, go-live |
| Operate & Evolve | Ongoing | Support, optimization |

---

## OOB Data Migration (IFS Data Migration Framework)

| Object | Tool | Format |
|--------|------|--------|
| Chart of Accounts | IFS Migration Workbench | Excel |
| Customers | SyncCustomerParty | Excel/XML |
| Suppliers | SyncSupplierParty | Excel/XML |
| Items | SyncItem | Excel/XML |
| Fixed Assets | Asset Import | Excel |
| Open AP/AR | Transaction Import | Excel |
| Inventory Balance | Inventory Adjustment | Excel |
| Projects | Project Import | Excel |
| Objects (EAM) | Object Import | Excel |
| Maintenance Plans | PM Plan Import | Excel |
