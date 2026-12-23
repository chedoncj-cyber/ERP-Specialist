# Oracle Fusion Cloud ERP & NetSuite — Error Codes Reference

---

## ORACLE FUSION CLOUD ERP

### Module: General Ledger

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| GL-00001 | Period is not open for the ledger | Accounting period is closed | Open the period in Accounting → Manage Accounting Periods → Open |
| GL-00002 | Account combination is invalid | The account string segments don't form a valid combination | Check cross-validation rules in General Ledger → Setup → Cross-Validation Rules |
| GL-00003 | Journal is out of balance | Debits don't equal credits | Review all journal lines. Total debits must equal total credits |
| GL-00004 | Suspense account not defined | Unbalanced import journal can't post | Define a suspense account in Ledger Options, or balance the journal before importing |
| GL-00005 | FBDI import: File format invalid | The FBDI spreadsheet has formatting errors | Download the correct FBDI template from Oracle. Check for hidden characters or merged cells |
| GL-00006 | Journal batch status: Error | Import batch failed | Open the import and review error messages per line |
| GL-00007 | Accounting date is before the open period | Posting date is in a closed period | Change the accounting date or open the historical period |
| GL-00008 | Budget exceeded | Transaction would exceed budget | Request a budget adjustment, or post to an account with available budget |
| GL-00009 | Intercompany journal: balancing segment mismatch | Intercompany transaction doesn't balance by segment | Configure intercompany rules in Financials → Intercompany → Intercompany Balancing Rules |
| GL-00010 | Chart of accounts segment value does not exist | Segment value (company, cost centre, etc.) not set up | Create the segment value in General Ledger → Charts of Accounts → Manage Segment Values |

---

### Module: Accounts Payable

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| AP-00001 | Invoice validation failed: match discrepancy | Invoice price or quantity doesn't match the PO | Review matching details on the invoice. Approve variance or correct the invoice |
| AP-00002 | Payment process request: no valid payment method | No payment method on supplier site | Set up payment method on the supplier site (Manage Suppliers → Sites → Payment) |
| AP-00003 | Supplier site has a payment hold | Supplier is blocked for payment | Remove hold in Manage Suppliers → Supplier Site → Payment Hold |
| AP-00004 | Tax not calculated on invoice | Tax regime / rules not triggering | Check the tax determination in Transaction Taxes. Verify tax regime, rule, and rate |
| AP-00005 | Duplicate invoice warning: Invoice &1 from supplier &2 | Same invoice number detected | Verify it is a genuine duplicate. If different invoice, change the invoice number |
| AP-00006 | Invoice amount exceeds tolerance: &1 | Invoice amount larger than received goods | Approve the tolerance exception or send back to vendor for credit note |
| AP-00007 | Payment bank account: branch code invalid | Bank routing number not valid | Update the bank account branch/routing code in Manage Banks |
| AP-00008 | FBDI import: supplier &1 does not exist | Supplier in import file not found in system | Create the supplier first, or correct the supplier name in the FBDI file |
| AP-00009 | Expense report: expense type not allowed | Expense category not permitted for this employee | Check expense type policy in Expenses → Manage Expense Policies |
| AP-00010 | Invoice cannot be posted — accounting period mismatch | Invoice date and accounting date in different periods | Align the accounting date with an open period |

---

### Module: Accounts Receivable

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| AR-00001 | Transaction batch: unbalanced | Debits and credits don't match in the AR batch | Review all transaction lines. Ensure the receivables account is correct |
| AR-00002 | Customer account status: Inactive | Customer is inactive in the system | Reactivate the customer in Manage Customers |
| AR-00003 | Receipt cannot be applied — transaction locked | Another user or process has the transaction locked | Wait and retry, or check for active background processes |
| AR-00004 | Credit memo exceeds original invoice amount | Credit is larger than the invoice | Reduce credit memo amount to match or split into multiple credits |
| AR-00005 | AutoInvoice: mandatory field missing (&1) | Required field blank in AutoInvoice import | Check the AutoInvoice interface table and populate the missing field (LINES_ALL) |
| AR-00006 | Revenue scheduling rule not found | Revenue recognition rule missing | Assign a revenue scheduling rule to the transaction type |
| AR-00007 | Bill-to customer is required | Invoice has no customer | Enter the customer on the invoice header |

---

### Module: Fixed Assets

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| FA-00001 | Asset is fully depreciated | Asset has zero net book value | No further depreciation needed. Asset can be retired |
| FA-00002 | Depreciation method not defined | No depreciation method on asset book | Assign a depreciation method in Manage Asset Books |
| FA-00003 | Asset retirement: date before asset in-service date | Can't retire before the asset was placed in service | Correct the retirement date |
| FA-00004 | Mass addition import failed: cost must be positive | FBDI has negative or zero cost | Correct the cost in the FBDI file. Use Retirement for disposals |
| FA-00005 | DPIS (Date Placed in Service) is in future period | Asset in-service date is in a future period | Either change the DPIS or wait until that period opens |

---

### Module: Procurement / Purchasing

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| PO-00001 | Requisition approval: approver not found | Workflow can't find the approver | Check approval hierarchy in Manage Approval Rules. Employee must have a manager assigned |
| PO-00002 | Purchase order: supplier price tolerance exceeded | Invoice price doesn't match PO within tolerance | Accept the price variance in the PO, or send back to buyer for update |
| PO-00003 | Receipt: item quantity exceeds PO quantity | Receiving more than ordered | Create a PO amendment, or return excess goods |
| PO-00004 | Sourcing rule: no agreement found | Blanket PO or contract not set up for item | Create a purchasing agreement for this item/supplier |
| PO-00005 | Buyer not assigned to purchasing category | Buyer assignment missing | Assign buyer in Manage Purchasing Categories |

---

### Module: Projects

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| PROJ-00001 | Project status does not allow cost transactions | Project is closed or on hold | Change project status to Active, or open the project task |
| PROJ-00002 | Transaction control: expenditure type not allowed | This expense type is blocked for this project | Update transaction controls in Manage Projects → Transaction Controls |
| PROJ-00003 | Budget baseline not defined | No approved budget to check against | Create and baseline the project budget in Manage Project Budget |
| PROJ-00004 | Resource assignment not found for employee | Employee not on the project team | Add the employee as a project resource |

---

## ORACLE NETSUITE

### Module: General / System

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| SSS_MISSING_REQD_ARGUMENT | Script is missing a required argument | A SuiteScript has a code error | Check the SuiteScript log for the exact missing argument. Fix the script or update the field |
| SSS_INVALID_UI_OBJECT_TYPE | Invalid UI object type referenced | SuiteScript referencing wrong field type | Review script code — field type mismatch (text vs select, etc.) |
| INVALID_FLD_VALUE | Field value is invalid | A field value doesn't pass validation | Check field constraints (e.g., list values, numeric format, date format) |
| RCRD_LOCKED | Record is locked | Another user or process has this record open | Wait for the lock to release or check for stuck workflows |
| INSUFFICIENT_PERMISSION | You do not have permission to perform this action | Role missing the required permission | Go to Setup → Users/Roles → Manage Roles and add the permission |

---

### Module: Financials

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| NS_FIN_001 | "Posting period is closed" | Period locked | Reopen in Setup → Accounting → Manage Accounting Periods |
| NS_FIN_002 | "Account &1 does not exist" | G/L account missing | Create the account in Lists → Accounting → Chart of Accounts |
| NS_FIN_003 | "Journal entry is not in balance" | Debits ≠ Credits | Review all journal lines. Total must balance |
| NS_FIN_004 | "Currency &1 not enabled" | Foreign currency not set up | Enable currency in Lists → Accounting → Currencies |
| NS_FIN_005 | "The exchange rate for &1 is not defined" | FX rate missing | Add rate in Lists → Accounting → Currency Exchange Rates |
| NS_FIN_006 | "Tax code &1 not valid for nexus &2" | Tax code/nexus combination invalid | Set up the tax code for the correct nexus in Setup → Tax |
| NS_FIN_007 | "Subsidiary &1 not accessible" | User can't access this subsidiary | Update role permissions to include the subsidiary |
| NS_FIN_008 | "Intercompany account not configured" | IC elimination account missing | Set up intercompany accounts in Setup → Accounting → Intercompany Accounts |

---

### Module: Inventory / Supply Chain

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| NS_INV_001 | "Quantity on hand would go negative" | Insufficient stock | Enable negative inventory in Item record, or receive stock first |
| NS_INV_002 | "Item &1 requires lot number" | Lot number mandatory but missing | Enter a lot number on the transaction |
| NS_INV_003 | "Bin location not found" | Bin location doesn't exist in this warehouse | Create the bin location in Lists → Supply Chain → Bins |
| NS_INV_004 | "Work order cannot be released — BOM not approved" | BOM approval required | Approve the Bill of Materials in Lists → Manufacturing → Bills of Materials |

---

### Module: SuiteScript / Workflow

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| UNEXPECTED_ERROR | An unexpected error has occurred | Generic SuiteScript or workflow error | Check Execution Logs in Customization → Scripting → Script Deployments |
| WF_CONDITION_NOT_MET | Workflow condition not met | SuiteFlow condition didn't evaluate to true | Check workflow condition logic in Customization → Workflow |
| CSV_IMPORT_001 | CSV Import: record type not found | CSV import template doesn't match a valid record type | Download the correct template from Setup → Import/Export |
| CSV_IMPORT_002 | CSV Import: mandatory field missing | Required column blank in import file | Add the missing field to your CSV file |
| SOAP_001 | Web services: invalid credentials | API username/password wrong | Regenerate token-based authentication credentials in Setup → Users |
| REST_001 | REST API: 401 Unauthorized | OAuth token expired or invalid | Refresh the OAuth 2.0 token or regenerate integration credentials |
