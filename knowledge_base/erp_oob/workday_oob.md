# Workday — OOB Standard Implementation Reference

## Workday Deployment Methodology (WDM) Baseline
Workday delivers a single version SaaS with all features available OOB. Standard implementation leverages pre-delivered business processes, security roles, reports, and worktag frameworks. Nothing is "turned on" separately — everything is configured, not coded.

---

## Standard Tenant Configuration (OOB)

### Organization Hierarchy (OOB)
```
Organization: Global Corp (Top Level)
  ├── Supervisory Org: Executive Leadership
  │     ├── Finance Department
  │     ├── Human Resources
  │     ├── Operations
  │     └── Technology
  └── (Org structure mirrors management chain)
```

### Worktag Framework (OOB — Financial Dimensions)
| Worktag Type | OOB Examples | Purpose |
|-------------|-------------|---------|
| Cost Center | CC-1000, CC-2000, CC-3000 | Departmental cost tracking |
| Region | North America, Europe, APAC | Geographic reporting |
| Business Unit | BU-Finance, BU-Sales | Business line reporting |
| Fund | Operating Fund, Capital Fund | Fund accounting (nonprofits) |
| Grant | GRANT-001 | Grant tracking |
| Program | PROG-001 | Program tracking |
| Project | PROJ-001 | Project cost allocation |
| Custom Worktag 1-5 | Configurable | Any additional dimension |

---

## Financial Management OOB

### Account Posting Rules (OOB Structure)
Workday uses Accounting Rules (not traditional COA) to map worktags to accounts.

**Standard Ledger Accounts (OOB Template)**
```
Cash:              1010xx
Accounts Receivable: 1110xx
Prepaid:           1210xx
Fixed Assets:      1510xx
Accum. Deprec.:    1520xx
Accounts Payable:  2010xx
Accrued Liabilities: 2110xx
Equity:            3010xx
Revenue:           4010xx
COGS:              5010xx
Operating Expense: 6010xx
Depreciation:      6510xx
Interest:          7010xx
```

### Accounting Periods (OOB)
- 12-month calendar or fiscal year
- 13-period option (4-4-5 or 5-4-4 accounting)
- Weekly periods option
- Period statuses: Open, Closed, Permanently Closed

### Currency (OOB)
- Base tenant currency: USD (configurable)
- Multi-currency: All ISO currencies available OOB
- Exchange rate types: Current, Average, Historical
- Spot rate input: Manual or FX feed integration

---

## Procure-to-Pay (OOB Business Process)

### Standard Requisition Business Process
```
Initiation (Employee) →
Requisition Approval (Manager) →
Procurement Review (Buyer) →
Source (Create PO) →
PO Acknowledgment (Supplier) →
Receipt →
Invoice Processing →
Payment →
Accounting
```

### OOB Purchase Order Types
| Type | Description |
|------|-------------|
| Purchase Order | Standard one-time PO |
| Blanket PO | Pre-agreed pricing, multiple deliveries |
| Receipt Required PO | 3-way match required |
| No Receipt Required PO | Invoice match only |

### Supplier Invoice Types (OOB)
- Standard Invoice (matched or unmatched)
- Credit Memo
- Pre-payment Invoice
- Expense Report (via Expenses module)

### Payment Types (OOB)
| Payment Type | Description |
|-------------|-------------|
| ACH | US domestic electronic payment |
| Wire | International wire transfer |
| Check | Printed check |
| Virtual Card | Virtual Mastercard |
| EFT | Electronic Funds Transfer |

### OOB Payment Run Process
1. Identify eligible invoices (due date filter)
2. Payment election (payment method per supplier)
3. Payment proposal review
4. Payment confirmation and file generation
5. Bank file transmission (ACH/wire)
6. Payment posting to ledger

---

## Order-to-Cash (OOB Business Process)

### Customer Invoice Types (OOB)
| Type | Description |
|------|-------------|
| Invoice | Standard customer billing |
| Credit Adjustment | Customer credit |
| Debit Adjustment | Additional charge |
| Prepayment | Customer advance |

### Revenue Recognition (OOB — ASC 606)
- Performance obligation identification
- Transaction price allocation
- Recognition schedule (point-in-time vs. over-time)
- Contract modification handling
- SSP (Standalone Selling Price) configuration

---

## HCM (Human Capital Management) OOB

### Standard Business Processes (OOB — Pre-Delivered)
| Process | Trigger | Steps |
|---------|---------|-------|
| Hire | New employee | Initiation → To Do → Checklist → Complete |
| Transfer | Position change | Initiation → Approval → HR Review → Complete |
| Promote | Compensation increase | Initiation → Manager → HR → Complete |
| Terminate | Employment end | Initiation → Manager → HR → IT Checklist |
| Change Benefits | Life event / Open enrollment | Employee → Review → Finalize |
| Time Off | Absence request | Employee → Manager Approval |
| Expense Report | Expense submission | Employee → Manager → AP |

### Standard Security Groups (OOB — Pre-Delivered)
| Security Group | Type | Description |
|---------------|------|-------------|
| All Employees | Role-Based | Base access for all workers |
| Manager | Role-Based | Team management access |
| HR Partner | Role-Based | HR administration |
| Benefits Partner | Role-Based | Benefits administration |
| Payroll Partner | Role-Based | Payroll processing |
| Recruiter | Role-Based | Recruiting management |
| Compensation Partner | Role-Based | Compensation review |
| Finance Partner | Role-Based | Financial data access |
| IT Support | User-Based | Technical administration |

### Standard Domains (OOB Security)
- Worker Data: Self-Service
- Worker Data: HR Partners
- Payroll Data (restricted)
- Benefits Data
- Compensation Data
- Recruiting Data

---

## Payroll (OOB — US)

### Standard Earning Codes (OOB)
| Code | Description | Type |
|------|-------------|------|
| REG | Regular Pay | Earnings |
| OT | Overtime (1.5x) | Earnings |
| DT | Double Time (2x) | Earnings |
| HOL | Holiday Pay | Earnings |
| VAC | Vacation Pay | Earnings |
| SICK | Sick Pay | Earnings |
| BONUS | Discretionary Bonus | Earnings |
| COMM | Commission | Earnings |

### Standard Deduction Codes (OOB)
| Code | Description | Pre/Post-Tax |
|------|-------------|-------------|
| FIT | Federal Income Tax | Pre |
| SIT | State Income Tax | Pre |
| SS | Social Security | Pre |
| MED | Medicare | Pre |
| 401K | 401(k) Employee | Pre-Tax |
| ROTH | Roth 401(k) | Post-Tax |
| MED-EE | Medical Premium | Pre-Tax |
| DEN-EE | Dental Premium | Pre-Tax |
| VIS-EE | Vision Premium | Pre-Tax |

### Payroll Frequencies (OOB)
- Weekly (52 periods)
- Bi-weekly (26 periods)
- Semi-monthly (24 periods)
- Monthly (12 periods)

---

## Time Tracking (OOB)

### Time Entry Types
| Type | Description |
|------|-------------|
| Regular Hours | Standard work hours |
| Overtime | Hours > 40/week |
| Time Off | Vacation, sick, holiday |
| Project Time | Billable/non-billable project hours |

### Standard Overtime Rules (OOB)
- Daily overtime: 8+ hours/day → 1.5x
- Weekly overtime: 40+ hours/week → 1.5x
- California OT: Special rules (8/40 rule)

---

## Workday Reporting (OOB — Standard Reports)

### Pre-Delivered Reports
| Report Name | Category | Description |
|-------------|----------|-------------|
| headcount | HCM | Total headcount by org |
| compensation_history | HCM | Pay change history |
| time_off_balance | HCM | Remaining PTO balances |
| payroll_tax_summary | Payroll | Tax filings summary |
| trial_balance | Finance | GL trial balance |
| AP_aging | Finance | Accounts payable aging |
| AR_aging | Finance | Accounts receivable aging |
| supplier_invoices_not_yet_paid | Finance | Open AP |
| budget_vs_actual | Finance | Budget comparison |
| expenses_by_cost_center | Finance | Expense report by CC |

### Standard Calculated Fields (OOB)
- Age, Tenure, Headcount Growth %, Pay Grade Compa-Ratio
- Days Outstanding (AR/AP), Payment Discount Captured

---

## Benefits (OOB Configuration)

### Standard Benefit Plan Types (OOB)
| Plan Type | Description |
|-----------|-------------|
| Medical | Health insurance plans |
| Dental | Dental coverage |
| Vision | Vision coverage |
| Life Insurance | Basic and supplemental life |
| Disability | Short-term and long-term |
| 401(k) | Retirement savings |
| FSA | Flexible spending account |
| HSA | Health savings account |
| EAP | Employee assistance program |

### Open Enrollment (OOB)
- Annual enrollment window: 2-4 weeks
- Life event triggers: Marriage, divorce, birth, adoption, job change
- Proof of coverage requirements

---

## Workday OOB Implementation Timeline

| Phase | Duration | Key Activities |
|-------|----------|---------------|
| Initiate | 4 weeks | Tenant provisioning, Pro certification |
| Architect | 6-8 weeks | CDW completion, design decisions |
| Configure | 8-14 weeks | Tenant build (HCM + Finance) |
| Test | 4-6 weeks | Parallel payroll, end-to-end testing |
| Deploy | 3-4 weeks | Training, cutover, go-live |
| Operate | Ongoing | Semi-annual R1/R2 updates |

**Standard Timeline: 6-12 months depending on scope**

---

## Workday OOB Data Migration (iLoad / EIB Sequence)

| Sequence | Object | Tool |
|----------|--------|------|
| 1 | Organizations (Supervisory, Location) | iLoad |
| 2 | Positions | iLoad |
| 3 | Workers (Employee records) | iLoad |
| 4 | Job Profiles and Grades | iLoad |
| 5 | Compensation | iLoad |
| 6 | Benefits Elections | iLoad |
| 7 | Open Requisitions | EIB |
| 8 | Suppliers | EIB |
| 9 | Customers | EIB |
| 10 | Financial Balances | Journal Entry EIB |
