# Epicor ERP / Infor CloudSuite / Sage Intacct / IFS Cloud — Error Codes Reference

---

## EPICOR ERP (KINETIC)

### Module: Finance

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| EPI-FIN-001 | "Fiscal period is closed" | Accounting period locked | Open period in Company Configuration → Fiscal Periods |
| EPI-FIN-002 | "Account &1 is not in the chart of accounts" | G/L account doesn't exist | Create account in General Ledger → Chart of Accounts |
| EPI-FIN-003 | "Journal entry is not balanced" | Debits ≠ Credits | Correct all journal lines so they net to zero |
| EPI-FIN-004 | "Currency conversion rate not found" | FX rate missing | Add rate in Company Configuration → Currency Maintenance |
| EPI-FIN-005 | "Bank account &1 has insufficient funds" | Bank account balance would go negative | Reconcile bank account or post missing receipts |
| EPI-FIN-006 | "Tax liability account not configured" | Sales tax account missing | Set up in Company Configuration → Tax → Tax Liability Account |
| EPI-FIN-007 | "Intercompany account not found for company &1" | IC posting account missing | Set up intercompany accounts in Company Configuration |

---

### Module: Manufacturing / Production

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| EPI-MFG-001 | "Bill of Materials for part &1 not found" | BOM missing | Create BOM in Engineering → Bill of Materials |
| EPI-MFG-002 | "No routing defined for part &1" | Production routing missing | Create routing in Engineering → Method of Manufacturing |
| EPI-MFG-003 | "Work center &1 is not active" | Work centre deactivated | Activate in Production Management → Work Centers |
| EPI-MFG-004 | "Job &1 is closed — no transactions allowed" | Job status is Closed | Create a new job or reopen the job |
| EPI-MFG-005 | "Quantity scrapped exceeds quantity completed" | More scrap reported than production output | Check quantity fields. Scrap + Good = Total started |
| EPI-MFG-006 | "Operation &1 not completed before starting &2" | Operations out of sequence | Complete earlier operations first — operations must be in order |
| EPI-MFG-007 | "Material issue: part &1 not on BOM" | Part not in the BOM for this job | Add the part to the BOM, or use a miscellaneous issue |
| EPI-MFG-008 | "Burden rate not found for work center &1" | Overhead rate missing | Set up burden rates in Work Center Maintenance |

---

### Module: Supply Chain / Inventory

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| EPI-SCM-001 | "Warehouse &1 does not exist" | Warehouse not set up | Create warehouse in Inventory Management → Warehouses |
| EPI-SCM-002 | "Part &1 is not stocked in warehouse &2" | Part/warehouse combination missing | Create the part-warehouse link in Inventory → Part Site Configuration |
| EPI-SCM-003 | "Quantity on hand would go negative" | Insufficient stock | Enable negative inventory or receive stock first |
| EPI-SCM-004 | "Purchase order &1 is not approved" | PO needs approval | Approver must action in Purchase Order → Approval Workbench |
| EPI-SCM-005 | "Vendor &1 is inactive" | Vendor is deactivated | Reactivate vendor in Supplier Management |
| EPI-SCM-006 | "Lot number required for part &1" | Lot-controlled part missing lot | Enter lot number on the transaction |
| EPI-SCM-007 | "DMT import: required field &1 is empty (row &2)" | Data Migration Tool import missing data | Add the missing field in your Excel DMT template |
| EPI-SCM-008 | "BPM rule violation: &1" | A Business Process Method rule triggered | Review BPM condition in BPM Management → Business Process Maintenance |

---

### Module: Sales

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| EPI-SLS-001 | "Customer &1 is on credit hold" | Credit block active | Release hold in Customer Credit Management |
| EPI-SLS-002 | "Price list not found for customer &1 part &2" | No pricing configured | Set up customer price list in Pricing Management |
| EPI-SLS-003 | "Sales order &1 cannot ship — not released" | Order hasn't been released for picking | Release the order in Sales Order Entry |
| EPI-SLS-004 | "Pack ID &1 does not exist" | Packing entry missing | Create pack in Shipping/Receiving → Pack Out |

---

## INFOR CLOUDSUITE

### Module: Financials

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| ICS-FIN-001 | "Accounting period is closed for entity &1" | Period locked | Open period in Accounting Entity → Periods → Open |
| ICS-FIN-002 | "Account &1 not found in chart of accounts &2" | Account missing | Create in Chart of Accounts maintenance |
| ICS-FIN-003 | "Journal entry &1 is not balanced" | Debits ≠ Credits | Fix journal lines to balance |
| ICS-FIN-004 | "Currency rate &1/&2 effective &3 not found" | Exchange rate missing | Add in Currency Rate Maintenance |
| ICS-FIN-005 | "Approval workflow: no approver for amount &1" | Approval routing gap | Check workflow approval levels and assign approver |
| ICS-FIN-006 | "Tax code &1 not valid for entity &2" | Tax code not applicable | Assign correct tax code for the entity |
| ICS-FIN-007 | "ION BOD rejected: &1" | Integration document failed | Check ION Desk → Failed Documents for specific error. Fix data and resubmit |
| ICS-FIN-008 | "BIRST report: data mart refresh required" | Analytics data is stale | Run BIRST data mart refresh in the admin console |

---

### Module: Manufacturing (SyteLine/CSI)

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| ICS-MFG-001 | "Work order &1 is closed" | Cannot post to closed work order | Reopen in Work Order Maintenance or create new |
| ICS-MFG-002 | "Item &1 BOM not approved" | BOM requires approval | Approve BOM in Bill of Material Maintenance → Approve |
| ICS-MFG-003 | "Work center &1 at capacity" | Work centre is overloaded | Adjust schedule or add shifts in Work Center Capacity |
| ICS-MFG-004 | "Material shortage for work order &1" | Components not in stock | Process purchase order for shortfall, or use substitutes |
| ICS-MFG-005 | "ION SyncItem BOD failed — item &1" | Item master sync from another system failed | Check ION Desk error. Usually a missing mandatory field in the source |

---

## SAGE INTACCT

### Module: General Ledger & Finance

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| SI-001 | "Period is closed — cannot post" | Period locked | Go to General Ledger → Open/Close Periods → Open the period |
| SI-002 | "Account &1 does not exist" | G/L account not in system | Create in General Ledger → Chart of Accounts |
| SI-003 | "Required dimension &1 is missing" | Mandatory dimension not filled | Enter the required dimension (Department, Location, etc.) on the transaction |
| SI-004 | "Duplicate invoice: &1 already exists for vendor &2" | Invoice already posted | Check if genuinely duplicate. Use unique reference if different |
| SI-005 | "Entity &1 is not accessible to this user" | Multi-entity access permission missing | Admin must grant entity access in Users → User Roles → Entity Access |
| SI-006 | "Approval workflow: escalation required" | Transaction stuck in workflow | Admin can reassign or escalate in Accounts Payable → Approvals |
| SI-007 | "Bill amount exceeds purchase order remaining balance" | Invoice exceeds PO | Increase PO amount or process partial invoice |
| SI-008 | "Dimension combination invalid: &1 + &2" | These dimensions can't be used together | Check dimension restrictions in Dimensions → Dimension Restrictions |
| SI-009 | "Bank feed: transaction already matched" | Bank transaction already reconciled | Clear the match flag or review reconciliation |
| SI-010 | "CSV import: row &1 — field &2 invalid format" | Import file has a formatting error | Check Sage Intacct CSV format guide. Dates must be MM/DD/YYYY |
| SI-011 | "API error: invalid credentials" | API key or session expired | Re-authenticate. API sessions expire after inactivity |
| SI-012 | "Consolidation failed: eliminations not configured" | Multi-entity consolidation missing elimination rules | Set up elimination rules in Consolidation → Elimination Journals |

---

### Module: Projects / Time & Expenses

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| SI-PROJ-001 | "Project &1 is not active" | Project closed or on hold | Reactivate in Projects → Edit → Status = In Progress |
| SI-PROJ-002 | "Task &1 is billable but has no billing rate" | No rate card for billable task | Set billing rate in Projects → Billing Rates |
| SI-PROJ-003 | "Timesheet: hours exceed &1 per day limit" | Daily hour limit exceeded | Check timesheet policy settings or enter hours across multiple days |
| SI-PROJ-004 | "Expense report: receipt required" | Missing receipt attachment | Attach expense receipt to the expense line |

---

## IFS CLOUD

### Module: Finance

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| IFS-FIN-001 | "Accounting period &1 is closed for company &2" | Period locked | Open in Accounting → Accounting Period → Open |
| IFS-FIN-002 | "Code string &1 is invalid" | The account code combination doesn't exist | Check code string configuration. All segments (Code A-E) must be valid |
| IFS-FIN-003 | "Journal entry is not balanced" | Debits ≠ Credits | Review all voucher rows. Sum must be zero |
| IFS-FIN-004 | "Currency &1 not enabled for company &2" | Currency not activated | Enable in Company → Currency Configuration |
| IFS-FIN-005 | "Tax code &1 not found for supply country &2" | Tax code not set up | Configure in Tax Configuration → Tax Codes |
| IFS-FIN-006 | "Supplier &1 is blocked" | Supplier has a hold | Remove block in Supplier → Edit → Blocked = No |
| IFS-FIN-007 | "AP invoice already matched to receipt &1" | Invoice already matched | Check invoice matching status. May already be posted |

---

### Module: EAM / Maintenance

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| IFS-EAM-001 | "Work order &1 status does not allow this operation" | Status transition not allowed | Check current status. Must follow: Created → Released → Started → Completed |
| IFS-EAM-002 | "Object &1 not found in functional location &2" | Equipment not in the correct location | Move object to correct location first, or correct the functional location |
| IFS-EAM-003 | "PM plan &1 is inactive" | Preventive maintenance plan deactivated | Activate PM plan in Preventive Maintenance → PM Plans |
| IFS-EAM-004 | "Spare part &1 not in warehouse &2" | Spare part inventory missing | Check inventory with Inventory Part In Stock. Order stock if zero |
| IFS-EAM-005 | "Work order cannot be closed — open requisitions exist" | Outstanding purchase requests linked to WO | Complete or cancel outstanding purchase requisitions |

---

### Module: Manufacturing / Projects

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| IFS-MFG-001 | "Production schedule &1 cannot be released — material shortage" | Components not in stock | Run material availability check. Purchase or transfer missing parts |
| IFS-MFG-002 | "Work center &1 is not available for date &2" | Work centre closed or on holiday | Check work centre calendar. Add capacity or reschedule |
| IFS-MFG-003 | "Shop order operation &1 not completed in sequence" | Out-of-order operation | Complete previous operations first |
| IFS-PROJ-001 | "Project &1 budget is exceeded" | Cost overrun on project | Request budget revision, or post to a valid activity with budget |
| IFS-PROJ-002 | "Activity &1 is not connected to project &2" | Project structure mismatch | Check project structure — activity must belong to the project |
| IFS-PROJ-003 | "Earned Value cannot be calculated — baseline not set" | No EVM baseline | Set the project baseline in Project Management → Set Baseline |
