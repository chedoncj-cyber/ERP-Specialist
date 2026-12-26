# Epicor ERP / Infor CloudSuite / Sage Intacct / IFS Cloud — Error Codes Reference
> Sources: Epicor EpicCare support portal, Epicor Community, Infor Support Portal, Infor ION documentation, Sage Intacct Community, Sage Intacct Support, IFS Community, IFS Docs, Partner implementation notes

---

## EPICOR ERP (KINETIC)

### Module: Finance / General Ledger

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| EPI-FIN-001 | "Fiscal period is closed" | Accounting period locked | Open period in Company Configuration → Fiscal Periods |
| EPI-FIN-002 | "Account &1 is not in the chart of accounts" | G/L account doesn't exist | Create account in General Ledger → Chart of Accounts |
| EPI-FIN-003 | "Journal entry is not balanced" | Debits ≠ Credits | Correct all journal lines so they net to zero |
| EPI-FIN-004 | "Currency conversion rate not found" | FX rate missing | Add rate in Company Configuration → Currency Maintenance |
| EPI-FIN-005 | "Bank account &1 has insufficient funds" | Bank account balance would go negative | Reconcile bank account or post missing receipts |
| EPI-FIN-006 | "Tax liability account not configured" | Sales tax account missing | Set up in Company Configuration → Tax → Tax Liability Account |
| EPI-FIN-007 | "Intercompany account not found for company &1" | IC posting account missing | Set up intercompany accounts in Company Configuration |
| EPI-FIN-008 | "AP invoice &1 already posted for vendor &2" | Duplicate invoice | Check if already paid. Use a unique number if genuinely different |
| EPI-FIN-009 | "Payment method not configured for vendor &1" | No payment method on vendor | Add payment method in Vendor Maintenance → Payment |
| EPI-FIN-010 | "Cash receipt: check number &1 already applied" | Duplicate check number | Verify the check hasn't already been applied. Use different reference if reissue |
| EPI-FIN-011 | "Budget exceeded for account &1" | Transaction would exceed budget | Request budget amendment or use a different account |
| EPI-FIN-012 | "Asset not found — cannot post depreciation" | Asset master record missing | Check Fixed Asset Maintenance. Create or relink asset |
| EPI-FIN-013 | "Year-end closing in progress" | Year-end close running | Wait for close to complete before posting new transactions |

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
| EPI-MFG-009 | "MRP run failed: infinite loop detected" | Circular BOM reference | Check BOM for circular dependencies — Part A → Part B → Part A |
| EPI-MFG-010 | "Lead time missing for purchased part &1" | No replenishment lead time | Add lead time in Part → Sites tab → Lead Time |
| EPI-MFG-011 | "ECO not approved for revision &1" | Engineering Change Order pending | Approve the ECO in Engineering → ECO Management |
| EPI-MFG-012 | "Production quantity would exceed maximum order size" | Exceeds max lot size | Check max lot size on the part site configuration |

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
| EPI-SCM-009 | "Bin &1 not found in warehouse &2" | Bin code doesn't exist | Create bin in Warehouse Maintenance → Bin Setup |
| EPI-SCM-010 | "Serial number &1 already exists" | Duplicate serial number | Serial is already in the system. Check Serial Number Search |
| EPI-SCM-011 | "Transfer order &1 not shipped — cannot receive" | Receipt before shipment | Ship the transfer order first at the source warehouse |
| EPI-SCM-012 | "Supplier price list not found for part &1" | No buying price | Create supplier price list in Supplier Price List Maintenance |

---

### Module: Sales & CRM

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| EPI-SLS-001 | "Customer &1 is on credit hold" | Credit block active | Release hold in Customer Credit Management |
| EPI-SLS-002 | "Price list not found for customer &1 part &2" | No pricing configured | Set up customer price list in Pricing Management |
| EPI-SLS-003 | "Sales order &1 cannot ship — not released" | Order hasn't been released for picking | Release the order in Sales Order Entry |
| EPI-SLS-004 | "Pack ID &1 does not exist" | Packing entry missing | Create pack in Shipping/Receiving → Pack Out |
| EPI-SLS-005 | "Quote &1 expired — cannot convert to order" | Quote validity date has passed | Update the quote expiry date before converting |
| EPI-SLS-006 | "Tax rate not found for ship-to state &1" | Sales tax missing for this state | Add sales tax rate for the state in Tax Maintenance |
| EPI-SLS-007 | "Customer &1 has exceeded credit limit" | Customer over credit limit | Increase credit limit in Customer Credit Maintenance |
| EPI-SLS-008 | "Freight carrier &1 is inactive" | Carrier not active | Reactivate carrier in Freight Carrier Maintenance |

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
| ICS-FIN-009 | "Cost center &1 is inactive" | Cost centre deactivated | Reactivate cost centre in Financial Dimension setup |
| ICS-FIN-010 | "Supplier invoice &1 duplicate detected" | Invoice already in system | Verify invoice reference. If different, add a unique suffix |
| ICS-FIN-011 | "Intercompany transaction: entity &1 not in IC group" | Entity not in intercompany setup | Add entity to the intercompany group configuration |
| ICS-FIN-012 | "Asset depreciation: method &1 not configured" | Depreciation rule missing | Set up the depreciation method in Fixed Assets → Depreciation Rules |

---

### Module: Manufacturing (SyteLine/CSI)

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| ICS-MFG-001 | "Work order &1 is closed" | Cannot post to closed work order | Reopen in Work Order Maintenance or create new |
| ICS-MFG-002 | "Item &1 BOM not approved" | BOM requires approval | Approve BOM in Bill of Material Maintenance → Approve |
| ICS-MFG-003 | "Work center &1 at capacity" | Work centre is overloaded | Adjust schedule or add shifts in Work Center Capacity |
| ICS-MFG-004 | "Material shortage for work order &1" | Components not in stock | Process purchase order for shortfall, or use substitutes |
| ICS-MFG-005 | "ION SyncItem BOD failed — item &1" | Item master sync from another system failed | Check ION Desk error. Usually a missing mandatory field in the source |
| ICS-MFG-006 | "Routing operation &1 missing labour rate" | No standard labour rate | Add labour rate in Routing Maintenance → Operations |
| ICS-MFG-007 | "MPS/MRP run in progress — cannot process" | Planning run is running | Wait for the planning run to complete. Check job status |
| ICS-MFG-008 | "Item &1 is a phantom — cannot stock" | Phantom item cannot be received into stock | Phantom items are assembled on-demand. Issue components directly |

---

### Module: HR & Payroll (Infor HCM)

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| ICS-HR-001 | "Employee position &1 not found" | Position doesn't exist | Create position in Position Management |
| ICS-HR-002 | "Payroll period &1 is closed" | Payroll period locked | Open payroll period in Payroll Administration |
| ICS-HR-003 | "Pay code &1 not assigned to employee &2" | Pay code not in employee pay profile | Add pay code to the employee's pay profile |
| ICS-HR-004 | "ION HR BOD failed: &1" | HR data sync failed | Check ION Desk. Usually a missing mandatory HR field in the source system |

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
| SI-013 | "Tax group &1 not configured for location &2" | Tax rule not mapped to this location | Map tax group to the location in Tax Configuration |
| SI-014 | "Credit card expense: card not assigned to employee" | Corporate card not linked | Assign corporate card to employee in Credit Card Maintenance |
| SI-015 | "Revenue schedule &1: recognition date in past" | Revenue recognition date already passed | Correct the recognition date or process a catch-up entry |
| SI-016 | "Contract &1 is expired — cannot add billing" | Contract billing period ended | Renew the contract or extend the billing end date |

---

### Module: Projects / Time & Expenses

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| SI-PROJ-001 | "Project &1 is not active" | Project closed or on hold | Reactivate in Projects → Edit → Status = In Progress |
| SI-PROJ-002 | "Task &1 is billable but has no billing rate" | No rate card for billable task | Set billing rate in Projects → Billing Rates |
| SI-PROJ-003 | "Timesheet: hours exceed &1 per day limit" | Daily hour limit exceeded | Check timesheet policy settings or enter hours across multiple days |
| SI-PROJ-004 | "Expense report: receipt required" | Missing receipt attachment | Attach expense receipt to the expense line |
| SI-PROJ-005 | "Resource &1 not assigned to project &2" | Staff member not on project team | Add resource to project team in Project → Resources |
| SI-PROJ-006 | "Billing invoice: project &1 has no billable items" | Nothing eligible to invoice | Check project tasks are marked billable. Post timesheets/expenses first |

---

### Module: AP & AR Automation

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| SI-AP-001 | "Vendor &1 does not exist" | Vendor master missing | Create vendor in Accounts Payable → Vendors |
| SI-AP-002 | "PO matching failed: price variance &1 exceeds tolerance" | Price difference too large | Adjust tolerance in AP Configuration, or correct the invoice amount |
| SI-AP-003 | "EFT payment: bank account not verified" | ACH/EFT setup incomplete | Verify vendor bank account in Vendor → Banking |
| SI-AR-001 | "Customer &1 is on credit hold" | Customer credit blocked | Release in Accounts Receivable → Customers → Credit Hold |
| SI-AR-002 | "Payment &1 already applied" | Payment already reconciled | Check Applied Payments. If wrong, unapply and reapply |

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
| IFS-FIN-008 | "Invoice date &1 is outside the allowed period" | Invoice date out of range | Change the invoice date to a valid open period date |
| IFS-FIN-009 | "Cost centre &1 not authorised for company &2" | Cost centre not shared | Share cost centre to the company in Cost Centre Setup |
| IFS-FIN-010 | "Payment method not defined for bank account &1" | Bank account missing payment setup | Add payment method in IFS Bank Account Setup |

---

### Module: EAM / Maintenance

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| IFS-EAM-001 | "Work order &1 status does not allow this operation" | Status transition not allowed | Check current status. Must follow: Created → Released → Started → Completed |
| IFS-EAM-002 | "Object &1 not found in functional location &2" | Equipment not in the correct location | Move object to correct location first, or correct the functional location |
| IFS-EAM-003 | "PM plan &1 is inactive" | Preventive maintenance plan deactivated | Activate PM plan in Preventive Maintenance → PM Plans |
| IFS-EAM-004 | "Spare part &1 not in warehouse &2" | Spare part inventory missing | Check inventory with Inventory Part In Stock. Order stock if zero |
| IFS-EAM-005 | "Work order cannot be closed — open requisitions exist" | Outstanding purchase requests linked to WO | Complete or cancel outstanding purchase requisitions |
| IFS-EAM-006 | "Inspection result missing for work order &1" | Quality inspection not recorded | Enter inspection result before closing the work order |
| IFS-EAM-007 | "Calibration due date has passed for object &1" | Instrument overdue for calibration | Complete calibration and update calibration record |
| IFS-EAM-008 | "Resource &1 not available for scheduled date" | Maintenance resource conflicts | Check resource schedule. Reassign to available resource |

---

### Module: Manufacturing / Projects / SCM

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| IFS-MFG-001 | "Production schedule &1 cannot be released — material shortage" | Components not in stock | Run material availability check. Purchase or transfer missing parts |
| IFS-MFG-002 | "Work center &1 is not available for date &2" | Work centre closed or on holiday | Check work centre calendar. Add capacity or reschedule |
| IFS-MFG-003 | "Shop order operation &1 not completed in sequence" | Out-of-order operation | Complete previous operations first |
| IFS-MFG-004 | "Part revision &1 not released for production" | Engineering revision not approved | Release the part revision in Part → Revision History |
| IFS-MFG-005 | "BOM component &1 is blocked" | BOM part has a purchase/production block | Unblock the part or use an alternative |
| IFS-PROJ-001 | "Project &1 budget is exceeded" | Cost overrun on project | Request budget revision, or post to a valid activity with budget |
| IFS-PROJ-002 | "Activity &1 is not connected to project &2" | Project structure mismatch | Check project structure — activity must belong to the project |
| IFS-PROJ-003 | "Earned Value cannot be calculated — baseline not set" | No EVM baseline | Set the project baseline in Project Management → Set Baseline |
| IFS-PROJ-004 | "Milestone &1 is not approved — cannot invoice" | Contract milestone not approved | Get milestone sign-off in Project → Milestones |
| IFS-SCM-001 | "Purchase order &1 cannot be received — goods receipt blocked" | Receipt hold on PO | Check PO notes. Remove receipt hold if appropriate |
| IFS-SCM-002 | "Inventory transaction: part &1 is lot-controlled but no lot provided" | Lot tracking mandatory | Enter lot number. Create lot if new stock arrival |
| IFS-SCM-003 | "Transfer order &1 ship-to location mismatch" | Destination doesn't match transfer order | Verify destination warehouse on the transfer order |
