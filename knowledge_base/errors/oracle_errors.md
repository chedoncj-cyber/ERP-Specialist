# Oracle Fusion Cloud ERP, Oracle NetSuite, Oracle JD Edwards & Oracle PeopleSoft — Error Codes Reference
> Sources: Oracle Help Center (docs.oracle.com), Oracle Support (support.oracle.com), Oracle Community, Oracle Cloud User Group, My Oracle Support, Oracle Fusion implementation notes, NetSuite Help, JDE documentation

---

## ORACLE FUSION CLOUD ERP

### Module: General Ledger

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| GL-00001 | Period is not open for the ledger | Accounting period closed | Open period in Accounting → Manage Accounting Periods → Open |
| GL-00002 | Account combination is invalid | Account string segments don't form a valid combination | Check cross-validation rules in General Ledger → Setup → Cross-Validation Rules |
| GL-00003 | Journal is out of balance | Debits don't equal credits | Review all journal lines — total debits must equal total credits |
| GL-00004 | Suspense account not defined | Unbalanced import journal can't post | Define suspense account in Ledger Options, or balance the journal before importing |
| GL-00005 | FBDI import: File format invalid | FBDI spreadsheet has formatting errors | Download correct FBDI template from Oracle. Check for hidden characters or merged cells |
| GL-00006 | Journal batch status: Error | Import batch failed | Open import batch and review error messages per line |
| GL-00007 | Accounting date is before the open period | Posting date in closed period | Change accounting date or open the historical period |
| GL-00008 | Budget exceeded | Transaction would exceed budget | Request budget adjustment or post to an account with available budget |
| GL-00009 | Intercompany journal: balancing segment mismatch | Intercompany transaction doesn't balance | Configure in Financials → Intercompany → Intercompany Balancing Rules |
| GL-00010 | Chart of accounts segment value does not exist | Segment value not set up | Create in General Ledger → Charts of Accounts → Manage Segment Values |
| GL-00011 | Currency conversion failed: exchange rate not found | Missing FX rate for the date | Add exchange rate in General Ledger → Currency Rates Manager |
| GL-00012 | Revaluation failed: no open period for adjustment | Period closed during revaluation run | Open an adjustment period for the fiscal period being revalued |
| GL-00013 | Secondary ledger not in sync with primary | Replication lag between primary and secondary ledger | Run Synchronise Secondary Ledger process from General Ledger → Period Close |
| GL-00014 | Journal category &1 is not assigned to a source | Posting source configuration missing | Assign journal category to a journal source in Manage Journal Sources |
| GL-00015 | Smart View: Connection failed — Oracle Essbase not responding | Planning/EPM analytics connection lost | Check Oracle EPM Cloud connectivity and Smart View client version |

---

### Module: Accounts Payable

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| AP-00001 | Invoice validation failed: match discrepancy | Invoice price/quantity doesn't match PO | Review matching details. Approve variance or correct the invoice |
| AP-00002 | Payment process request: no valid payment method | No payment method on supplier site | Set up payment method in Manage Suppliers → Sites → Payment |
| AP-00003 | Supplier site has a payment hold | Supplier blocked for payment | Remove hold in Manage Suppliers → Supplier Site → Payment Hold |
| AP-00004 | Tax not calculated on invoice | Tax code not assigned | Assign tax classification code on the invoice header or line |
| AP-00005 | Invoice already in a payment batch | Invoice cannot be added to a new payment run | Wait for current payment batch to complete or remove invoice from existing batch |
| AP-00006 | Supplier does not exist | Missing supplier record | Create supplier in Manage Suppliers. Verify DUNS or VAT number |
| AP-00007 | Duplicate invoice number &1 detected | Same invoice number already exists for this supplier | Check if already paid. If genuinely different, add a suffix to make unique |
| AP-00008 | Payment terms &1 not found | Payment terms not in system | Create payment terms in Manage Payment Terms |
| AP-00009 | Withholding tax calculation failed | WT rule not configured for supplier | Assign withholding tax classification on supplier site |
| AP-00010 | Invoice amount exceeds tolerance — matching blocked | Invoice total doesn't match PO within tolerance | Adjust invoice amount or update invoice tolerance settings in Payables Options |
| AP-00011 | Bank account for supplier &1 not verified | Supplier bank details not validated | Verify bank account in Manage Suppliers → Bank Accounts. External validation may be required |
| AP-00012 | Expense report &1: policy violation — receipt missing | Receipt not attached to expense claim | Attach original receipt scan to the expense line or get manager waiver |

---

### Module: Accounts Receivable

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| AR-00001 | Customer account does not exist | Missing customer master | Create customer in Manage Customers. Verify customer number |
| AR-00002 | Credit limit exceeded for customer &1 | Customer over their credit limit | Increase credit limit in Manage Customers → Credit Management tab |
| AR-00003 | Receipt cannot be applied — no open transactions | No outstanding invoices for this customer | Check open items in Customer Account. The invoices may already be paid |
| AR-00004 | AutoInvoice: Reference information missing | Invoice import missing required reference | Check AutoInvoice validation report. Add required reference fields in source data |
| AR-00005 | Transaction type &1 not found | Invoice transaction type missing | Create transaction type in Manage Transaction Types |
| AR-00006 | Statement cycle not found for customer &1 | Statement configuration missing | Assign statement cycle to customer account in Manage Customers |
| AR-00007 | Dunning letter failed: no overdue items found | Customer not overdue | Check customer ageing. Items may have been paid before dunning ran |
| AR-00008 | Revenue recognition schedule not created | Revenue schedule cannot be generated | Check item revenue recognition rules in Manage Revenue Scheduling Rules |
| AR-00009 | Invoice cannot be credited — payment applied | Fully paid invoice cannot be credited directly | Reverse the payment first, then issue the credit memo |

---

### Module: Procurement & Supply Chain

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| PO-00001 | Purchase order approval failed: no approver found | Approval hierarchy missing | Configure approval group in Manage Approval Groups or update supervisory hierarchy |
| PO-00002 | Supplier item &1 not on approved supplier list | Supplier not approved for this item | Add to approved supplier list in Manage Approved Supplier List |
| PO-00003 | Receipt quantity exceeds ordered quantity | GR quantity more than PO | Adjust PO quantity or enable over-receipt tolerance |
| PO-00004 | Requisition &1 not fully approved | PR has outstanding approvals | Approver must action the requisition workflow |
| PO-00005 | Tax code not found for purchase line | Tax determination failed | Verify tax configuration for the ship-to location |
| PO-00006 | Blanket purchase agreement &1 has expired | Agreement expired | Renew blanket agreement or create a new one |
| INV-00001 | Subinventory &1 does not exist | Storage subinventory missing | Create subinventory in Inventory → Manage Subinventories |
| INV-00002 | Lot &1 does not exist in subinventory &2 | Lot not found in expected location | Verify lot location in Inventory on-hand inquiry. Lot may be in a different subinventory |
| INV-00003 | On-hand quantity insufficient for item &1 | Not enough stock | Post receipt transactions first or adjust inventory |
| SCM-00001 | Transfer order &1 cannot be shipped | Transfer blocked | Check status and approval of transfer order. Ensure source inventory is available |
| SCM-00002 | Pick wave &1: no eligible lines | Pick wave created with no eligible lines | Verify picking criteria. Items may already be allocated or shipped |

---

### Module: Projects

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| PROJ-00001 | Project task &1 does not exist | Task not in project structure | Add task to project WBS or verify task number |
| PROJ-00002 | Expenditure type &1 not allowed for project &2 | Expenditure type restricted | Update project allowed expenditure types in Manage Project Templates |
| PROJ-00003 | Resource &1 is not assigned to project &2 | Missing project assignment | Assign resource in Manage Project Resources |
| PROJ-00004 | Revenue budget not defined | Cannot recognise revenue | Create revenue budget in Manage Financial Project Plan |
| PROJ-00005 | Customer agreement not found for billing | No customer contract to bill against | Create a customer contract in Manage Customer Contracts |

---

### Module: HCM

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| HCM-00001 | Person &1 not found | Employee record missing | Search in Manage Persons. Person may be in pending state |
| HCM-00002 | Assignment status &1 not allowed | Employment status transition invalid | Check valid assignment status in Manage Assignment Statuses |
| HCM-00003 | Grade rate not found for grade &1 | Salary grade missing compensation data | Define grade rate in Manage Grade Rates |
| HCM-00004 | Payroll run failed: element &1 error | Payroll element calculation failed | Check element setup in Manage Elements. Review fast formula |
| HCM-00005 | Absence plan &1 does not have an accrual formula | Absence accrual not configured | Add accrual formula to absence plan in Manage Absence Plans |
| HCM-00006 | Performance document &1 is locked | Another user editing the review | Wait for the other user to close or use administrator override |
| HCM-00007 | Benefits enrollment failed: eligibility rule &1 not met | Employee does not meet benefit eligibility | Check eligibility rules in Manage Benefits. Verify employee's hire date/hours/status |

---

## ORACLE NETSUITE

### Module: Accounting & Finance

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| NS-001 | TRAN_PERIOD_NOT_OPEN | Posting period is locked or not open | Open period in Setup → Accounting → Manage G/L → Manage Accounting Periods |
| NS-002 | INSUFFICIENT_PERMISSION | Current role cannot perform this action | Assign the correct NetSuite role or permission in Setup → Users/Roles |
| NS-003 | RCRD_DOESNT_EXIST | The record ID does not exist in this account | Verify the record ID. It may have been deleted or is in a different subsidiary |
| NS-004 | ACCT_PERIOD_REQD | Accounting period is required | Select an accounting period on the transaction |
| NS-005 | CURRENCY_NOT_FOUND | The specified currency code is not configured | Enable the currency in Setup → Currencies |
| NS-006 | AMOUNT_EXCEEDS_BAL | Payment amount exceeds the available balance | Reduce payment amount to match invoice balance |
| NS-007 | TAX_CODE_REQD | Tax code missing on transaction line | Select the appropriate tax code |
| NS-008 | INV_ALREADY_APPLIED | Invoice already fully applied | Invoice is paid. Create a new credit memo if a refund is needed |
| NS-009 | DUP_RCRD | Duplicate record detected | A record with the same external ID or key already exists. Use merge or update instead |
| NS-010 | REVENUE_RECOGNITION_PLAN | Revenue recognition plan validation failed | Check revenue recognition rules on the item and project |
| NS-011 | INTERCOMPANY_ELIMINATION | Intercompany elimination failed | Verify intercompany account mapping in Setup → Subsidiaries |
| NS-012 | BANK_ACCT_NOT_FOUND | Bank account not found | Set up bank account in Setup → Accounting → Banking → Bank Accounts |

---

### Module: Inventory & Order Management

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| NS-013 | ITEM_NOT_FOUND | Item does not exist in this subsidiary | Create item or verify item is associated with the subsidiary |
| NS-014 | INSUF_QTY_ON_HAND | Insufficient quantity on hand | Check item availability. Receive stock or adjust inventory |
| NS-015 | LOC_REQD | Location is required | Select a valid inventory location on the transaction |
| NS-016 | SHIP_DATE_IN_PAST | Ship date is in the past | Update ship date to a valid future date |
| NS-017 | ORDER_LOCKED | Order is locked for editing | Another process is editing the order. Wait and try again |
| NS-018 | CUSTRECORD_NOT_FOUND | Custom record type not found | Verify custom record type configuration in Customisation |
| NS-019 | FULFILLMENT_REQD | Fulfillment must be created before invoicing | Create item fulfillment first, then invoice from the fulfilment |

---

### Module: SuiteScript / Integration Errors

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| NS-020 | SSS_REQUEST_LIMIT_EXCEEDED | Governance points limit reached in script | Optimise SuiteScript governance usage. Reschedule script or implement queuing |
| NS-021 | SSS_SCHEMA_VALUE_NOT_FOUND | Invalid field or sublist referenced in script | Verify field IDs against the NetSuite record browser |
| NS-022 | UNEXPECTED_ERROR in SuiteScript | Unhandled script error | Check NetSuite execution log. Enable detailed logging to identify the failing line |
| NS-023 | RESTlet 403 | Unauthorised REST API call | Check OAuth credentials and role permissions for the RESTlet endpoint |
| NS-024 | TOKEN_EXPIRED | OAuth token has expired | Regenerate the token in Setup → Integration → Manage Tokens |

---

## ORACLE JD EDWARDS ENTERPRISEONE

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| JDE-FIN-001 | GL Date not in an open period | Posting date outside open periods | Check fiscal date pattern in AAI setup. Open period in P0010 |
| JDE-FIN-002 | Account &1 does not exist in business unit &2 | G/L account / BU combination missing | Add account to business unit in P0901 Chart of Accounts |
| JDE-FIN-003 | Insufficient funds in account &1 | Budget check failed | Request budget amendment or use a different account |
| JDE-MFG-001 | Work order &1 not found | Missing work order | Verify work order in P4801. Work order may have been completed or deleted |
| JDE-MFG-002 | BOM not set up for item &1 | No Bill of Materials for manufactured item | Create BOM in P3002 |
| JDE-MFG-003 | Routing not found for item &1 | No routing (operations) defined | Create routing in P3003 |
| JDE-PO-001 | Purchase order &1 is on hold | PO has a purchasing hold | Release hold in P4310 |
| JDE-PO-002 | Approval limit exceeded for approver &1 | PO value exceeds user's approval authority | Escalate to a higher authority approver |
| JDE-INV-001 | Item &1 not set up in branch/plant &2 | Item not extended to this location | Extend item to branch/plant in P41026 |
| JDE-INV-002 | Lot &1 expired | Lot has passed its expiry date | Use a valid unexpired lot or extend lot expiry in P4108 |
| JDE-INV-003 | Insufficient quantity on hand | Stock below required quantity | Check on-hand with P41021. Receive more stock first |
| JDE-AR-001 | Customer not set up | Customer master missing | Create customer in P03013 |
| JDE-AR-002 | Credit limit exceeded | Customer over approved credit | Increase credit limit in P03013 or release order manually |

---

## ORACLE PEOPLESOFT

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| PS-FIN-001 | Business unit &1 does not exist | Missing business unit configuration | Create business unit in Set Up Financials → Business Unit |
| PS-FIN-002 | ChartField combination &1 is not valid | Invalid account string | Check ChartField Combination Editing rules in Ledger configuration |
| PS-FIN-003 | Journal &1 is not balanced | Debits don't equal credits | Review journal lines and ensure total debits = total credits |
| PS-FIN-004 | Open item key &1 not found | Open item tracking reference missing | Verify open item key on the payment or voucher |
| PS-HR-001 | Effective date &1 is before hire date &2 | HR record effective date before hire | Correct the effective date to on or after the employee's hire date |
| PS-HR-002 | Job code &1 does not exist | Job code not in HR configuration | Create or verify job code in Set Up HCM → Job Codes |
| PS-HR-003 | Department &1 not found | Department missing | Add department in Set Up HCM → Foundation Tables → Department |
| PS-PAY-001 | Payroll run &1: missing tax data for employee &2 | Tax information not on employee record | Add federal/state tax data on the employee's Tax Data page |
| PS-PAY-002 | Payroll retroactive calculation failed | Cannot recalculate past payroll | Verify retroactive trigger setup and ensure prior period data is correct |
| PS-PROC-001 | Process Scheduler job &1 failed | Scheduled process encountered error | Check process monitor in PeopleTools → Process Scheduler → Process Monitor |
| PS-SEC-001 | User not authorised for component &1 | Security access missing | Assign correct permission list in PeopleTools → Security → User Profiles |
