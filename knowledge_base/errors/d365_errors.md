# Microsoft Dynamics 365 (F&O & Business Central) — Error Codes Reference

---

## D365 FINANCE & OPERATIONS (F&O)

### Module: Finance / General Ledger

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| Budget_001 | Budget funds available check failed | The transaction would exceed the approved budget | Either get budget amendment approved, or post to a different account that has budget headroom |
| Ledger_001 | Fiscal period is on hold or closed | The accounting period is locked | Open the period in General ledger → Ledger calendars, or change the posting date |
| Ledger_002 | Account &1 does not allow manual entry | The G/L account is set to automated posting only | Use the correct posting route (e.g., post via sub-ledger transaction rather than directly) |
| Tax_001 | Sales tax code &1 not set up for customer/vendor | Tax code missing for this entity | Set up sales tax code in Tax → Indirect taxes → Sales tax → Sales tax codes |
| Tax_002 | Sales tax group is not assigned | No tax group on the transaction | Assign a sales tax group on the customer/vendor master or on the transaction line |
| Currency_001 | Exchange rate not found for &1 to &2 on date &3 | The system can't find the FX rate for today | Add exchange rate in General ledger → Currencies → Currency exchange rates |
| Voucher_001 | Voucher &1 has already been used | Duplicate voucher number | Change the number sequence, or allow gaps in the number sequence setup |
| Interco_001 | Intercompany transaction: legal entity &1 not configured | Intercompany accounting not set up for this entity pair | Configure intercompany relationships in General ledger → Setup → Intercompany accounting |
| Recon_001 | Subledger journal not posted to general ledger | AR/AP/Asset sub-ledger out of sync with GL | Run periodic task "Subledger journal entries that have not yet been transferred" |
| Dim_001 | Financial dimension &1 is not valid | The dimension value doesn't exist or is inactive | Check dimension values in Financial dimensions → Dimension values. Activate or create the value |

---

### Module: Accounts Payable

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| AP_001 | Vendor invoice &1 is pending workflow approval | Invoice is waiting for someone to approve it | Check workflow status in the invoice. Approver must action it via their workflow tasks |
| AP_002 | Vendor &1 is on hold | The vendor has been blocked | Remove hold in Accounts payable → Vendors → All vendors → Edit → On hold = No |
| AP_003 | Invoice &1 cannot be posted — match discrepancy | 2-way or 3-way match failed | Check invoice matching details. Either correct the invoice or approve the price/quantity variance |
| AP_004 | Payment journal: bank account &1 not found | Bank account not set up for this legal entity | Set up bank account in Cash and bank management → Bank accounts |
| AP_005 | Duplicate invoice detected: &1 already posted | Same invoice number from same vendor already exists | Check if the invoice was already paid. If genuinely different, use a unique invoice number |
| AP_006 | Vendor is not approved for 1099 reporting | 1099 setup incomplete | Update vendor's 1099 settings in Accounts payable → Vendors → Tax 1099 fields |
| AP_007 | Payment has been cancelled — cannot reverse | Attempting to reverse an already-cancelled payment | Payment is already cancelled. No further action needed |

---

### Module: Accounts Receivable

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| AR_001 | Customer credit limit exceeded | Customer has hit their credit limit | Release the order manually, or increase credit limit in customer master (Manage credit tab) |
| AR_002 | Customer &1 is on credit hold | Customer blocked by credit management | Credit manager must release via Credit management → Collections → Collections cases |
| AR_003 | Free text invoice &1: account not specified | G/L account missing on invoice line | Add the G/L account on the invoice line item |
| AR_004 | Customer payment settlement: difference &1 exceeds tolerance | Payment and invoice amounts differ beyond allowed tolerance | Adjust tolerance in Accounts receivable parameters, or write off the small difference |
| AR_005 | Invoice cannot be corrected — already settled | Trying to credit a fully paid invoice | Create a new credit note invoice instead of correcting |
| AR_006 | Interest note cannot be created: no open transactions | No overdue transactions to calculate interest on | Customer is fully paid up. Interest calculation was triggered incorrectly |

---

### Module: Supply Chain Management (SCM)

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| SCM_001 | On-hand inventory is negative | Stock went below zero | Enable "Allow physical negative inventory" in item model group, or investigate receiving errors |
| SCM_002 | Purchase order &1: Status does not allow changes | PO is confirmed/received and locked | Create a purchase order change request. If before confirmation, reset to Draft |
| SCM_003 | BOM &1 version is not active | Bill of Materials version not approved | Activate the BOM version in Product information → Bills of materials |
| SCM_004 | Route/operation &1 not found | No routing defined for this item | Create a route in Production control → Routes for the relevant item |
| SCM_005 | MRP: Item &1 coverage group not assigned | Item has no replenishment rules | Assign a coverage group in Item master → Plan tab |
| SCM_006 | Transfer order &1: warehouse &2 does not exist | Destination warehouse not set up | Create the warehouse in Warehouse management → Setup → Warehouses |
| SCM_007 | Item &1 batch number required but not entered | Batch-tracked item missing batch | Enter batch number on the transaction. Enable auto batch ID if appropriate |
| SCM_008 | Picking list registration: insufficient quantity | Not enough stock to pick for the production order | Check on-hand in inventory. Post missing stock receipts first |

---

### Module: Project Management & Accounting

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| PROJ_001 | Project &1 is closed | Posting to a completed project | Re-open the project or post to a valid project ID |
| PROJ_002 | Project category &1 not valid for project type &2 | Wrong category for this project type | Use a category that matches the project type (Time & material, Fixed price, etc.) |
| PROJ_003 | Revenue recognition not configured | Revenue schedule cannot be run | Set up revenue recognition method in the project contract |
| PROJ_004 | Hour journal: worker &1 not assigned to project | Employee not on the project resource list | Add the worker to the project in Projects → Project management |

---

## D365 BUSINESS CENTRAL (BC)

### Module: Finance

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| BC_FIN_001 | "The Posting Date is not within your range of allowed posting dates" | Period is closed | Change posting date, or open period in General Ledger Setup → Allow Posting From/To |
| BC_FIN_002 | "G/L Account does not allow direct posting" | Account is an indirect posting account (e.g., a heading or total) | Use a detail account, not a total/heading account |
| BC_FIN_003 | "Bal. Account must have a value in Gen. Journal Line" | Balancing account is blank | Enter the balancing G/L account or bank account in the journal line |
| BC_FIN_004 | "There is no dimension value within the filter" | Dimension value entered doesn't match the filter / doesn't exist | Check dimension values in Dimensions → Dimension Values |
| BC_FIN_005 | "A dimension used in &1 has caused an error" | Dimension combination is blocked | Check allowed dimension combinations in General Ledger → Dimension Combinations |
| BC_FIN_006 | "The transaction cannot be completed because it will cause inconsistencies in the G/L entry table" | Posting would create an imbalance | Check all lines sum to zero. Debit = Credit |
| BC_FIN_007 | "You cannot post because the VAT period is closed" | VAT period already submitted | Reverse the VAT return if needed, or use a later posting date |

---

### Module: Sales

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| BC_SALES_001 | "Credit limit for customer &1 has been exceeded" | Customer over credit limit | Increase limit in Customer card → Credit Limit, or release the order manually |
| BC_SALES_002 | "Item &1 is not in inventory" | Item out of stock | Check availability with Item Availability by Date. Back-order or purchase more stock |
| BC_SALES_003 | "This document cannot be shipped because the warehouse requires Warehouse Shipment" | WMS is enabled but order processed wrong way | Create a Warehouse Shipment from the sales order instead of posting directly |
| BC_SALES_004 | "Nothing to post" | Sales order is already fully shipped/invoiced | Order is complete. Create a new order for additional items |

---

### Module: Purchase

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| BC_PUR_001 | "Expected Receipt Date must be filled in" | Delivery date missing | Enter expected receipt date on the PO line |
| BC_PUR_002 | "Vendor &1 is blocked" | Vendor has a block | Remove block in Vendor card → Blocked = All (change to blank) |
| BC_PUR_003 | "Invoice &1 already exists for vendor &2" | Duplicate invoice number | Check if invoice already posted. Use unique invoice number |
| BC_PUR_004 | "Quantity to Receive cannot be greater than Outstanding Quantity" | Receiving more than ordered | Update the PO quantity, or post as over-receipt if allowed |

---

### Module: Manufacturing (BC Premium)

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| BC_MFG_001 | "No BOM Component lines exist for Production Order &1" | Production BOM is empty | Check Production BOM is attached to item and has component lines |
| BC_MFG_002 | "Routing No. must have a value" | Routing not assigned | Assign a routing to the item in Item card → Routing No. |
| BC_MFG_003 | "Output Quantity cannot exceed the Expected Output Quantity by more than &1%" | Over-producing beyond tolerance | Adjust the output quantity or update tolerance in Manufacturing Setup |

---

### Common BC Errors

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| BC_SYS_001 | "The record in table &1 already exists" | Duplicate primary key | Change the code/number to a unique value, or check number series |
| BC_SYS_002 | "You do not have permission to &1" | Missing user permissions | System admin must grant permission set in Users → User Permission Sets |
| BC_SYS_003 | "The change was successfully saved" / posting stuck | This is a confirmation, but posting didn't complete | Refresh the page. If stuck, check if background job is running in Job Queue Entries |
| BC_SYS_004 | "An error occurred in the server" | Generic server error | Check BC event viewer / admin centre for detailed log. Usually a timeout or extension conflict |
