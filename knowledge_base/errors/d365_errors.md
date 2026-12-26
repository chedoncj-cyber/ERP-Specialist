# Microsoft Dynamics 365 — Error Codes Reference
> Sources: Microsoft Learn (learn.microsoft.com), Microsoft FastTrack, Dynamics Community forums, D365 Community Blog, Yammer D365 groups, 3rd-party ISV documentation, Microsoft Support, Partner source library

---

## D365 FINANCE & OPERATIONS (F&O)

### Module: Finance / General Ledger

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| Budget_001 | Budget funds available check failed | Transaction would exceed approved budget | Get budget amendment approved, or post to an account with available budget headroom |
| Ledger_001 | Fiscal period is on hold or closed | Accounting period is locked | Open period in General ledger → Ledger calendars, or change the posting date |
| Ledger_002 | Account &1 does not allow manual entry | G/L account is automated-posting only | Use the correct sub-ledger route rather than posting directly to this account |
| Tax_001 | Sales tax code &1 not set up for customer/vendor | Tax code missing for this entity | Set up sales tax code in Tax → Indirect taxes → Sales tax → Sales tax codes |
| Tax_002 | Sales tax group is not assigned | No tax group on the transaction | Assign a sales tax group on customer/vendor master or on the transaction line |
| Currency_001 | Exchange rate not found for &1 to &2 on date &3 | FX rate missing for today | Add exchange rate in General ledger → Currencies → Currency exchange rates |
| Voucher_001 | Voucher &1 has already been used | Duplicate voucher number | Change or reset the number sequence in Organisation administration → Number sequences |
| Interco_001 | Intercompany transaction: legal entity &1 not configured | Intercompany accounting not set up | Configure in General ledger → Setup → Intercompany accounting |
| Recon_001 | Subledger journal not posted to general ledger | AR/AP/Asset out of sync with GL | Run periodic task: Subledger journal entries that have not yet been transferred |
| Dim_001 | Financial dimension &1 is not valid | Dimension value doesn't exist or is inactive | Check in Financial dimensions → Dimension values. Activate or create the value |
| Ledger_003 | The posting type &1 is not found | Required posting type missing in account structure | Review account structures in General ledger → Chart of accounts → Structures |
| Tax_003 | Sales tax calculation failed: no rates defined | Tax rate table is missing for this combination | Add tax rates in Tax → Indirect taxes → Sales tax → Sales tax codes → Values |
| Ledger_004 | Year-end close not completed for fiscal year &1 | Prior year not closed before posting to new year | Run year-end close in General ledger → Period close → Year end close |
| Budget_002 | Budget register entry &1 is not approved | Budget entry awaiting approval | Workflow approver must approve the budget register entry |
| Ledger_005 | Consolidation failed — exchange rate type missing | Consolidation FX rates not configured | Set up exchange rates for consolidation in General ledger → Consolidations |
| Dim_002 | Default dimension conflict — dimension &1 required | Mandatory dimension not on transaction | Add required financial dimension to the transaction or update the default dimension setup |

---

### Module: Accounts Payable

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| AP_001 | Vendor invoice &1 is pending workflow approval | Invoice waiting for approval | Check workflow status. Approver must act via their workflow tasks |
| AP_002 | Vendor &1 is on hold | Vendor has been blocked | Remove hold in Accounts payable → Vendors → All vendors → Edit → On hold = No |
| AP_003 | Invoice &1 cannot be posted — match discrepancy | 2-way or 3-way match failed | Check invoice matching details. Correct the invoice or approve variance |
| AP_004 | Payment journal: bank account &1 not found | Bank account not set up | Set up bank account in Cash and bank management → Bank accounts |
| AP_005 | Duplicate invoice detected: &1 already posted | Same invoice number from same vendor exists | Check if already paid. Use unique invoice number if genuinely different |
| AP_006 | Vendor is not approved for 1099 reporting | 1099 setup incomplete | Update vendor 1099 settings in Accounts payable → Vendors → Tax 1099 fields |
| AP_007 | Payment has been cancelled — cannot reverse | Reversing an already-cancelled payment | Payment is already cancelled. No further action needed |
| AP_008 | Prepayment invoice &1 cannot be settled — no purchase order | Prepayment not linked to PO | Create or link the prepayment to a purchase order before settling |
| AP_009 | Positive pay file generation failed: &1 | Bank positive pay export error | Check positive pay configuration in Cash and bank management → Positive pay setup |
| AP_010 | Invoice register journal &1 not posted | Invoice register not transferred | Post the invoice register journal before creating the approval journal |
| AP_011 | Cash discount cannot be applied — payment deadline passed | Cash discount period expired | Extend payment terms or manually post the cash discount journal if agreed with vendor |
| AP_012 | Vendor account &1 does not exist in &2 | Vendor not in this legal entity | Create vendor or share from another entity in Accounts payable → Vendors |

---

### Module: Accounts Receivable

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| AR_001 | Customer credit limit exceeded | Customer at credit limit | Release manually or increase credit limit in customer master → Manage credit tab |
| AR_002 | Customer &1 is on credit hold | Customer blocked by credit management | Credit manager must release via Credit management → Collections → Collections cases |
| AR_003 | Free text invoice &1: account not specified | G/L account missing on invoice line | Add G/L account on the invoice line item |
| AR_004 | Customer payment settlement: difference &1 exceeds tolerance | Payment and invoice differ beyond tolerance | Adjust tolerance in Accounts receivable parameters, or write off the difference |
| AR_005 | Invoice cannot be corrected — already settled | Crediting a fully paid invoice | Create a new credit note invoice instead |
| AR_006 | Interest note cannot be created: no open transactions | No overdue transactions | Customer is fully paid up. Check interest calculation trigger |
| AR_007 | Collection letter &1: customer has no overdue balance | Collection letter sent in error | Check ageing report. Customer may have paid since collection was scheduled |
| AR_008 | Customer account statement failed: no transactions in period | No transactions in selected date range | Adjust date range on the customer account statement parameters |
| AR_009 | Write-off journal: amount &1 exceeds the write-off limit | Write-off amount above configured limit | Increase write-off limit in Accounts receivable parameters, or split into smaller write-offs |

---

### Module: Supply Chain / Procurement

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| SCM_001 | Purchase order &1 is pending confirmation | PO not yet confirmed by vendor | Confirm PO in Procurement → Purchase orders → Confirm purchase order |
| SCM_002 | Product &1 is not approved for vendor &2 | Vendor not on the approved vendor list for this product | Add vendor to approved vendor list in Procurement → Vendor approved list |
| SCM_003 | Receiving quantity exceeds ordered quantity | GR quantity more than PO quantity | Verify quantity. Enable over-delivery tolerance in procurement parameters if intentional |
| SCM_004 | Purchase requisition &1 not approved | PR awaiting approval | PR approver must action workflow. Check in Purchase requisitions → Review |
| SCM_005 | Item &1 is blocked for procurement | Item has a procurement block | Remove block on the product master in Product information management |
| SCM_006 | Trade agreement &1: effective date has passed | Trade agreement expired | Renew trade agreement in Procurement → Trade agreements |
| SCM_007 | Inventory reservation failed: insufficient on-hand quantity | Not enough stock to reserve | Check on-hand in Inventory management → Enquiries. Receive more stock first |
| SCM_008 | Warehouse &1 is closed for transactions | Warehouse is inactive | Reopen warehouse in Warehouse management → Warehouses |
| SCM_009 | Product configuration: mandatory attribute &1 not set | Required configuration attribute missing | Select the required attribute value in the product configurator |
| SCM_010 | Sales order &1 cannot be invoiced — delivery not completed | Delivery not yet posted | Post the packing slip/delivery before invoicing in Sales → Deliveries |

---

### Module: Project Management

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| Proj_001 | Project &1 does not exist | Referenced project is missing | Verify project number in Project management → All projects |
| Proj_002 | Resource &1 is not available for the requested period | Resource already booked or inactive | Check resource calendar in Project management → Resources → Resource calendars |
| Proj_003 | Project contract &1 is on hold | Billing is blocked on this contract | Check project contract status and release the hold in Project management → Project contracts |
| Proj_004 | Expense report &1: policy violation | Expense exceeds company policy limit | Expense approver can override or employee must split/justify the expense |
| Proj_005 | Hour journal not approved | Timesheet awaiting manager approval | Manager must approve in Project management → Timesheets → My team timesheets |
| Proj_006 | WBS element &1 is not billable | Work breakdown structure element not set for billing | Update billing rules on the WBS element in the project |
| Proj_007 | Revenue recognition failed: completion percentage calculation error | Cannot calculate percentage complete | Verify project budget and actual costs are posted. Check recognition method in project group |

---

### Module: Workflow & System

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| WF_001 | Workflow &1 is not activated | Workflow not enabled | Activate workflow in Organisation administration → Workflows |
| WF_002 | No workflow participants found for step &1 | Workflow escalation has no assignee | Configure escalation rules or assign a user/role to the workflow step |
| WF_003 | Workflow history not available | Workflow log missing | Check workflow history in the document header. History purge may have cleared old records |
| SYS_001 | Batch job &1 failed with error &2 | Scheduled batch job encountered an error | Check batch job log in System administration → Batch jobs → Batch job history |
| SYS_002 | Data entity import failed: &1 | Data import via Data management framework failed | Check the import job error log in Data management → Import jobs. Fix data issues and re-import |
| SYS_003 | Integration key &1 already exists | Duplicate key on data import | Deselect duplicate records before importing or use an update import strategy |
| SYS_004 | Azure AD authentication failed | Single sign-on configuration error | Verify Azure AD app registration and F&O tenant configuration in System administration |
| SYS_005 | Performance monitor: Long-running query detected | Database query taking too long | Check SQL query plan. Engage Microsoft FastTrack or Dynamics support if recurring |
| SYS_006 | Dual-write synchronisation failed: &1 | F&O to Dataverse sync error | Check dual-write status in Data management → Dual-write. Verify entity mappings |

---

## D365 BUSINESS CENTRAL (BC)

### Module: Finance

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| BC_FIN_001 | Posting Date is not within the allowed range | Posting date outside open accounting periods | Check allowed posting periods in General Ledger Setup → Allow Posting From/To |
| BC_FIN_002 | G/L Account &1 is blocked | G/L account has been blocked for posting | Unblock account in Chart of Accounts or use an alternative account |
| BC_FIN_003 | There is no default dimension for &1 | Required dimension not set up | Set default dimensions in Dimensions → Default Dimensions for the entity |
| BC_FIN_004 | The document date cannot be earlier than the posting date | Date logic error on transaction | Correct the document date to match or precede the posting date |
| BC_FIN_005 | Dimension value &1 is blocked | Dimension value is inactive | Reactivate the dimension value or select a different valid dimension |
| BC_FIN_006 | Bank account &1 does not exist | Missing bank account master record | Create bank account in Bank Accounts and link to G/L account |
| BC_FIN_007 | Currency code &1 not found | Missing currency setup | Add currency in General Ledger → Currencies and set up exchange rates |
| BC_FIN_008 | The entry cannot be applied — entries are closed | Trying to apply a closed entry | Entries are already reconciled. Undo the application first if needed |

---

### Module: Sales & Purchases

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| BC_SALES_001 | Customer &1 is blocked | Customer has been blocked | Unblock in Customer Card → Blocked = blank |
| BC_SALES_002 | Credit limit exceeded for &1 | Customer over credit limit | Increase credit limit on Customer Card or get exception approval |
| BC_SALES_003 | Item &1 does not exist | Item not in item master | Create item or verify item number in Item List |
| BC_SALES_004 | There is no quantity on hand for item &1 | Insufficient inventory | Check availability in Item Availability by Date. Receive stock first |
| BC_SALES_005 | Payment terms code &1 not found | Missing payment terms | Add payment terms in Payments Terms or assign valid code on the document |
| BC_SALES_006 | Shipping agent &1 is not set up | Delivery carrier not configured | Set up shipping agent in Shipping Agents |
| BC_PURCH_001 | Vendor &1 is blocked | Vendor account blocked | Unblock in Vendor Card → Blocked = blank |
| BC_PURCH_002 | Purchase line &1: Quantity to Invoice cannot exceed Quantity Received | Invoicing more than received | Set Qty. to Invoice to match received quantity |
| BC_PURCH_003 | VAT Business Posting Group not set | Tax group missing | Assign VAT Business Posting Group on vendor or document |

---

### Module: Inventory & Warehouse

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| BC_INV_001 | Location &1 does not exist | Storage location not configured | Create location in Locations setup or use an existing location code |
| BC_INV_002 | Item tracking: Serial number &1 must be specified | Serial number required but missing | Enter the serial/lot number in item tracking lines |
| BC_INV_003 | Quantity on hand is insufficient for item &1 | Not enough stock | Post purchase receipt first or adjust inventory via Item Journal |
| BC_INV_004 | Bin &1 not found in location &2 | Bin code doesn't exist | Create bin in Warehouse → Bins or select a valid bin |
| BC_INV_005 | Warehouse shipment &1 already posted | Trying to post a shipment twice | Shipment is complete. Check posted shipments list |
| BC_INV_006 | Pick &1 already registered | Picking already completed | Check warehouse picks — the pick has already been registered |

---

### Module: Manufacturing & Projects

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| BC_MANUF_001 | Production BOM &1 is not certified | BOM not in certified status | Certify the BOM in Production BOMs → Change Status → Certified |
| BC_MANUF_002 | Routing &1 is not certified | Routing not approved | Certify routing in Routings → Change Status → Certified |
| BC_MANUF_003 | Work centre &1 does not exist | Work centre missing | Create work centre in Work Centres list |
| BC_PROJ_001 | Job &1 is closed | Job/project has been closed | Reopen the job or create a new job |
| BC_PROJ_002 | No budget defined for Job &1 | No project budget set | Set up job budget in Job Card → Budget → Job Budget Lines |

---

## D365 CRM (Customer Engagement) — Common Errors

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| CRM_001 | You do not have permission to perform this action | Missing security role | Assign the correct Dynamics 365 security role in Settings → Security → Users |
| CRM_002 | The email address &1 is already in use | Duplicate email on contact/lead/user | Merge duplicate records or update email on the existing record |
| CRM_003 | Plugin step &1 failed | Customisation plugin threw an error | Check plugin trace logs in Settings → Plugin Trace Log |
| CRM_004 | Business Rule validation failed: &1 | A required field or logic check failed | Review the business rule in Settings → Business Rules |
| CRM_005 | Power Automate flow &1 failed | Automation workflow encountered an error | Check flow run history in Power Automate. Review action that failed |
| CRM_006 | Relationship &1 not configured between entities | Custom relationship missing | Add relationship in Customise → Entities → Relationships |
| CRM_007 | Duplicate detection rule matched &1 | CRM detected a potential duplicate record | Review detected duplicates and merge or dismiss as appropriate |
| CRM_008 | Email router / server-side sync failed for &1 | Email integration error | Check email server profile in Settings → Email Configuration |
| CRM_009 | Queue &1 not found | Missing routing queue | Create queue in Settings → Service Management → Queues |
| CRM_010 | Solution import failed: component &1 conflict | Solution has a dependency conflict | Check solution import log. Resolve component conflicts by installing prerequisites first |
| CRM_011 | Record is inactive | Attempting to edit an inactive record | Activate the record from its status bar before editing |
| CRM_012 | Dataverse API: Request throttled (429) | API rate limit exceeded | Implement exponential backoff in integration code. Reduce API call frequency |

---

## D365 CONTACT CENTRE (CCaaS) — Common Errors

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| CC_001 | Agent cannot connect to omnichannel | Presence/session cannot be established | Check agent capacity profile and channel assignment in Omnichannel Admin Center |
| CC_002 | Queue &1 is not assigned to a workstream | Routing misconfiguration | Assign the queue to a workstream in Omnichannel Administration → Workstreams |
| CC_003 | Routing rule &1 failed — no eligible agents | No agents match the routing conditions | Review assignment rules — skill requirements may be too strict or agents not logged in |
| CC_004 | Azure Communication Services token expired | Session token for voice/chat expired | Reconnect the agent. Check ACS resource and token refresh configuration |
| CC_005 | Copilot Agent Assist not loading | Copilot configuration error | Check Copilot for Customer Service setup in Dynamics 365 Admin Center |
| CC_006 | Customer Voice survey failed to send | Survey delivery error | Check survey setup and email delivery settings in Customer Voice |
| CC_007 | Transcript not saving | Session transcript storage failure | Check Azure Blob Storage configuration for transcript persistence |
