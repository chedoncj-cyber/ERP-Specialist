# Additional ERP Error Codes Reference
> Unit4, Acumatica, SYSPRO, Odoo, SAP Business One, Microsoft Dynamics GP, Zoho ERP
> Sources: Vendor support portals, community forums, official documentation, ISV partner knowledge bases

---

## UNIT4 BUSINESS WORLD (FORMERLY AGRESSO)

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| U4-FIN-001 | "Period &1 is not open for posting in unit &2" | Accounting period closed | Open period in Administration → Period Control |
| U4-FIN-002 | "Account &1 does not exist in account plan &2" | G/L account missing | Create account in Account Plan Maintenance |
| U4-FIN-003 | "Free balance insufficient for attribute &1" | Budget exceeded | Increase budget or use a different attribute/account |
| U4-FIN-004 | "Order value cannot exceed remaining budget" | Procurement budget exhausted | Amend the budget or split across different budget lines |
| U4-FIN-005 | "Supplier &1 not approved" | Vendor approval pending | Complete supplier approval in Supplier Registration workflow |
| U4-FIN-006 | "Dimension &1 is not valid for period &2" | Dimension value not active | Check dimension validity dates in Dimension Maintenance |
| U4-FIN-007 | "Invoice already matched to purchase order &1" | Duplicate invoice match | Verify invoice is already in the system under a different reference |
| U4-HR-001 | "Employee &1 position is not effective for date &2" | Position date range mismatch | Adjust position effective dates in HR Position Maintenance |
| U4-HR-002 | "Pay element &1 not assigned to employee group &2" | Pay setup incomplete | Add pay element to the employee group in Payroll Configuration |
| U4-HR-003 | "Leave entitlement calculation failed for &1" | Leave balance calculation error | Check leave type configuration and accrual rules |
| U4-INT-001 | "Web services authentication failed" | API credentials rejected | Verify API key / certificate in Web Services Configuration |
| U4-INT-002 | "File import: mandatory column &1 missing" | Import template incomplete | Add missing column to your import file |

---

## ACUMATICA CLOUD ERP

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| ACU-FIN-001 | "The financial period &1 is closed" | Period closed | Open period in Finance → Manage Financial Periods |
| ACU-FIN-002 | "Account &1 is not found in the chart of accounts" | G/L account missing | Create account in Finance → Chart of Accounts |
| ACU-FIN-003 | "Document is out of balance" | Debits ≠ Credits | Review all transaction lines and balance them |
| ACU-FIN-004 | "Exchange rate not found for &1 on date &2" | FX rate missing | Add exchange rate in Finance → Currency Management → Exchange Rates |
| ACU-FIN-005 | "Vendor &1 is on hold" | Vendor blocked | Remove hold in Accounts Payable → Vendors → Edit |
| ACU-FIN-006 | "Bill &1 already exists for vendor &2" | Duplicate bill | Check if bill already posted. If different, use unique external ref |
| ACU-FIN-007 | "Payment method &1 is inactive" | Payment method deactivated | Reactivate in Finance → Payment Methods |
| ACU-FIN-008 | "Credit limit exceeded for customer &1" | Customer over credit limit | Increase limit in Accounts Receivable → Customers → Credit tab |
| ACU-INV-001 | "Warehouse &1 does not exist" | Missing warehouse | Create in Inventory → Warehouses |
| ACU-INV-002 | "Item &1 is not stocked in warehouse &2" | Item/warehouse not linked | Link item to warehouse in Inventory → Items → Warehouses |
| ACU-INV-003 | "Quantity on hand would go negative for &1" | Insufficient inventory | Enable negative quantities in Inventory Preferences, or receive stock |
| ACU-INV-004 | "Lot/serial number required for item &1" | Tracking number missing | Enter lot or serial number on the transaction line |
| ACU-MFG-001 | "Bill of material &1 is not approved" | BOM requires approval | Approve BOM in Manufacturing → Bills of Material |
| ACU-MFG-002 | "Production order &1 cannot be released — insufficient components" | Component shortage | Check component availability report. Issue a purchase order |
| ACU-WMS-001 | "Pick list &1: bin &2 not found" | Bin code doesn't exist | Verify bin codes in Inventory → Warehouses → Bin Locations |
| ACU-API-001 | "OData query limit exceeded" | Too many records returned by API | Add $top parameter to limit results to 1000 or fewer |
| ACU-API-002 | "Webhook delivery failed: &1" | Integration callback error | Check webhook URL and authentication in Integration → Webhooks |

---

## SYSPRO

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| SYS-FIN-001 | "Financial period &1 is locked" | Period closed | Open period in Finance → Accounting Period Control |
| SYS-FIN-002 | "General ledger account &1 does not exist" | G/L account missing | Create in Finance → General Ledger → Chart of Accounts |
| SYS-FIN-003 | "Journal is not in balance" | Journal debits ≠ credits | Correct transaction lines |
| SYS-FIN-004 | "Tax code &1 is inactive" | Tax code deactivated | Activate in Finance → Tax Configuration |
| SYS-FIN-005 | "Supplier invoice &1 already posted" | Duplicate invoice | Verify if already in system. If new, use unique reference |
| SYS-INV-001 | "Warehouse &1 is not defined" | Warehouse doesn't exist | Create in Inventory → Warehouse Maintenance |
| SYS-INV-002 | "Stock item &1 not found in warehouse &2" | Item not in this location | Link item to warehouse in Inventory → Stock Code Warehouse |
| SYS-INV-003 | "Insufficient quantity on hand for &1" | Not enough stock | Check on-hand via Inventory Query. Receive stock first |
| SYS-INV-004 | "Lot &1 expired — cannot transact" | Expired lot | Use unexpired lot. Check expiry dates in Lot Tracking |
| SYS-INV-005 | "Serial number &1 already allocated" | Serial in use | Verify serial assignment. If error, release serial from previous transaction |
| SYS-MFG-001 | "Bill of materials not set up for &1" | BOM missing | Create BOM in Engineering → Bill of Materials |
| SYS-MFG-002 | "Work in progress account not configured" | WIP account missing | Set up WIP account in Costing Configuration |
| SYS-MFG-003 | "Job &1 status does not allow issues" | Job not released | Release the job in Manufacturing → Work in Progress |
| SYS-MFG-004 | "Routing missing for manufactured item &1" | No operations defined | Create routing in Engineering → Work Centre Routings |
| SYS-PO-001 | "Purchase order &1 is not authorised" | PO requires approval | Authorise in Purchase Orders → Purchase Order Authorisation |
| SYS-PO-002 | "Supplier &1 is on stop" | Supplier stopped | Remove stop in Accounts Payable → Supplier Maintenance |
| SYS-SO-001 | "Customer &1 account is on hold" | Customer blocked | Release hold in Accounts Receivable → Customer Maintenance |
| SYS-SO-002 | "Sales order line &1 is back-ordered — cannot invoice" | Delivery not complete | Ship remaining quantity first, then invoice |
| SYS-WH-001 | "Bin &1 is not associated with warehouse &2" | Bin/warehouse mismatch | Check bin configuration in Inventory → Bin Setup |
| SYS-WH-002 | "GRN cannot be completed — PO &1 fully received" | PO already received | PO is complete. Create new PO if more stock needed |

---

## ODOO

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| ODO-FIN-001 | "You cannot access a closed period" | Accounting period locked | Open period in Accounting → Configuration → Lock Date |
| ODO-FIN-002 | "Account &1 is deprecated — please use a child account" | Parent account used for posting | Select a leaf account (child of this account) for the transaction |
| ODO-FIN-003 | "The journal &1 is not meant to be used for this type of entry" | Wrong journal for transaction type | Use the correct journal: Sales, Purchase, Bank, Misc. etc. |
| ODO-FIN-004 | "Reconciliation: amount mismatch" | Payment and invoice don't match | Verify amounts. Use partial reconciliation or write-off for differences |
| ODO-FIN-005 | "Tax &1 not found in fiscal position &2" | Tax mapping incomplete | Add tax mapping in Accounting → Fiscal Positions |
| ODO-FIN-006 | "Invoice date required" | Missing invoice date | Enter the invoice date before posting |
| ODO-FIN-007 | "Currency &1 rate not set for today" | Exchange rate missing | Add currency rate in Accounting → Configuration → Currencies |
| ODO-INV-001 | "Insufficient quantities available for &1" | Not enough stock to fulfil | Check product availability. Enable backorders or receive stock first |
| ODO-INV-002 | "Location &1 does not exist" | Inventory location missing | Create location in Inventory → Configuration → Locations |
| ODO-INV-003 | "Lot/serial number already exists for product &1" | Duplicate tracking number | Lots must be unique per product. Use a different number |
| ODO-INV-004 | "No replenishment rule defined for &1" | Auto-reorder not set up | Create reorder rule in Inventory → Replenishment |
| ODO-MFG-001 | "Bill of materials not found for product &1" | BOM missing | Create BOM in Manufacturing → Bills of Materials |
| ODO-MFG-002 | "Work centre &1 is at full capacity" | No capacity available | Adjust workload or add capacity in Work Centres |
| ODO-MFG-003 | "Manufacturing order cannot be validated — operations incomplete" | Work not finished | Mark all operations as complete before validating |
| ODO-CRM-001 | "Lead &1 is already converted" | CRM opportunity already created | Check existing opportunity in CRM → Pipeline |
| ODO-WEB-001 | "Website eCommerce: product &1 is out of stock" | Zero available quantity | Replenish stock or disable out-of-stock display on eCommerce settings |
| ODO-WEB-002 | "Payment provider &1: transaction failed" | Online payment gateway error | Check payment provider configuration and API keys in eCommerce → Payment Providers |
| ODO-API-001 | "XMLRPC: access denied" | Insufficient API permissions | Check API user has the correct access rights/groups in Settings → Users |
| ODO-API-002 | "Too many sessions" | Maximum concurrent API sessions reached | Close idle sessions or upgrade to higher tier plan |

---

## SAP BUSINESS ONE (SAP B1)

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| B1-FIN-001 | "Period status is Locked / Closing" | Posting period closed | Change period status in Administration → System Initialization → Posting Periods |
| B1-FIN-002 | "G/L account &1 does not exist" | Account missing from chart | Create in Financials → Chart of Accounts |
| B1-FIN-003 | "Automatic G/L account determination failed" | Posting account not configured | Check Account Determination settings for the transaction type |
| B1-FIN-004 | "BP &1 (business partner) does not exist" | Customer or vendor missing | Create business partner in Business Partner Master Data |
| B1-FIN-005 | "Exchange rate not found for &1" | FX rate missing | Add in Administration → Exchange Rates and Indexes |
| B1-FIN-006 | "Tax definition &1 is missing" | Tax code not set up | Create tax definition in Administration → Setup → Financials → Tax |
| B1-FIN-007 | "Document total exceeds authorised amount for user" | User approval limit exceeded | Escalate to a user with higher authorisation |
| B1-INV-001 | "Item &1 is not managed in warehouse &2" | Item/warehouse link missing | Add warehouse to item in Item Master Data → Inventory Data |
| B1-INV-002 | "Negative inventory not allowed for item &1" | Stock would go below zero | Enable 'Negative Inventory' in item/warehouse settings, or receive stock first |
| B1-INV-003 | "Batch/serial for item &1 is not defined" | Lot/serial number required | Assign batch or serial number on the document line |
| B1-MFG-001 | "Bill of materials not found for item &1" | BOM missing | Create in Production → Bills of Materials |
| B1-MFG-002 | "Production order &1 is closed" | Cannot post to closed order | Release a new production order |
| B1-MFG-003 | "Planned quantity exceeds available component &1" | Component shortage | Check available stock. Issue a purchase order for the shortfall |
| B1-PO-001 | "Purchase order &1 requires approval" | Approval workflow pending | Approver must action via Business Partner → Approval Procedures |
| B1-SO-001 | "Customer &1 is blocked" | Customer hold active | Remove hold in Business Partner Master Data → Blocked = No |
| B1-SO-002 | "Credit limit exceeded for customer &1" | Customer over limit | Increase credit limit in Business Partner → Credit tab |
| B1-DI-001 | "DI API: Company database not found" | SAP B1 SDK connection error | Verify company database name and connection string in DI API settings |
| B1-DI-002 | "DI API: User logon failed" | API authentication error | Check username, password and company DB in the DI connection parameters |

---

## MICROSOFT DYNAMICS GP (GREAT PLAINS)

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| GP-FIN-001 | "Fiscal period is not open for posting" | Period closed | Open in Financial → Fiscal Periods Setup or Tools → Setup → Financial |
| GP-FIN-002 | "Account number &1 does not exist" | G/L account missing | Create in Financial → Chart of Accounts |
| GP-FIN-003 | "Batch is out of balance" | Journal batch debits ≠ credits | Check batch totals in Financial → Batch Recovery |
| GP-FIN-004 | "Exchange rate not found for date &1" | FX rate missing | Add in Financial → Exchange Table Maintenance |
| GP-FIN-005 | "Vendor &1 is on hold" | Vendor blocked | Remove hold in Purchasing → Vendor Maintenance |
| GP-FIN-006 | "Duplicate invoice: &1 already exists for vendor &2" | Invoice already posted | Check Invoice Inquiry. If new, use different invoice number |
| GP-FIN-007 | "Bank reconciliation is in process" | Bank rec locked | Complete or cancel the open bank reconciliation |
| GP-FIN-008 | "Year is not set up for the fiscal calendar" | Fiscal year configuration missing | Set up fiscal year in Tools → Setup → Company → Fiscal Periods |
| GP-AR-001 | "Customer &1 is on hold" | Customer blocked | Remove hold in Sales → Customer Maintenance |
| GP-AR-002 | "Credit limit exceeded for customer &1" | Over credit limit | Increase limit in Sales → Customer Maintenance → Credit tab |
| GP-INV-001 | "Site &1 does not exist" | Inventory site missing | Create in Inventory → Site Maintenance |
| GP-INV-002 | "Item &1 does not exist in inventory" | Item not in item master | Create in Inventory → Item Maintenance |
| GP-INV-003 | "Quantity on hand would go negative" | Insufficient stock | Enable 'Allow Backorders' in Inventory Setup or receive stock first |
| GP-INV-004 | "Serial/lot number required for item &1" | Tracking number missing | Assign serial or lot number on the transaction |
| GP-MFG-001 | "Bill of materials &1 not found" | BOM missing | Create in Manufacturing → Bill of Materials Maintenance |
| GP-SYS-001 | "Cannot post — user activity detected on batch &1" | Another user editing the batch | Have the other user close the batch or use Batch Recovery |
| GP-SYS-002 | "SQL connection timeout" | Database query took too long | Check SQL Server performance. Contact IT to review blocking queries |
| GP-SYS-003 | "Dynamics GP update required" | Installed version out of date | Apply the latest Dynamics GP service pack/year-end update |

---

## ZOHO ERP (ZOHO BOOKS / ZOHO INVENTORY / ZOHO COMMERCE)

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| ZHO-BKS-001 | "Account period is locked" | Accounting period closed | Go to Accountant → Close Books. Check lock date |
| ZHO-BKS-002 | "Account &1 is inactive" | G/L account deactivated | Reactivate in Chart of Accounts |
| ZHO-BKS-003 | "Contact &1 does not exist" | Customer/vendor missing | Create in Contacts |
| ZHO-BKS-004 | "Tax rate not configured for &1" | Tax rule missing | Set up in Settings → Taxes |
| ZHO-BKS-005 | "Exchange rate not available for &1 on &2" | FX rate missing | Add exchange rate in Settings → Currencies |
| ZHO-BKS-006 | "Invoice already paid — cannot void" | Invoice fully settled | Cannot void a paid invoice. Issue a credit note instead |
| ZHO-BKS-007 | "Bill exceeds purchase order total" | Invoice more than PO | Increase PO amount or create a separate bill for the overage |
| ZHO-INV-001 | "Quantity on hand is insufficient" | Not enough stock | Check On Hand in Inventory. Receive or adjust stock |
| ZHO-INV-002 | "Warehouse &1 does not exist" | Warehouse missing | Create in Inventory → Warehouses |
| ZHO-INV-003 | "Serial number &1 already in use" | Duplicate serial | Serial numbers must be unique. Use a different number |
| ZHO-INV-004 | "Item &1 is not tracked in inventory" | Inventory tracking disabled | Enable inventory tracking on the item → Edit → Track Inventory |
| ZHO-CRM-001 | "Lead &1 already converted" | CRM lead already has an associated deal | Check CRM → Deals for existing record from this lead |
| ZHO-API-001 | "API limit exceeded: &1 requests per day" | Daily API quota hit | Upgrade API plan or implement request throttling |
| ZHO-API-002 | "OAuth token expired" | Authentication token invalid | Refresh the OAuth token using the refresh token endpoint |
| ZHO-DESK-001 | "Ticket &1 is already closed" | Support ticket closed | Reopen the ticket or create a new one |
