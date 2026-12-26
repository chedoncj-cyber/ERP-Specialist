# SAP S/4HANA & SAP Business One — Error Codes Reference
> Sources: SAP Help Portal (help.sap.com), SAP Notes, SAP Community, SAP for Me support, 3rd-party SAP consultancy knowledge bases, SAPinsider, ASUG forums

---

## Module: FI — Financial Accounting

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| F5 001 | Account &1 requires an assignment to a CO object | P&L account posted without a Cost Centre or Internal Order | Enter Cost Centre or Internal Order in the Controlling Object field on the journal entry |
| F5 702 | Balancing field "Profit Center" in line item &1 is not filled | Profit Centre mandatory but empty | Enter a valid Profit Centre. If using document splitting, check derivation rules in FAGL_SEGM |
| F5 808 | No account assigned for account type & | Automatic account determination missing | Go to OBYC (for MM) or VKOA (for SD) and configure the account determination for this transaction key |
| FS 215 | Period &1/&2 is not open for account type &3 | Accounting period closed or not yet opened | Open the period in OB52 for the company code, account type, and period range |
| F5 507 | Posting only possible in periods &1 to &2 | Posting date outside allowed periods | Change the posting date, or open the period in OB52 |
| F5 360 | The difference is &1 &2; it is too large for clearing | Open item and clearing amount don't match within tolerance | Check payment vs invoice. Adjust tolerance in OBA3 or post partial payment |
| F5 354 | No offsetting entry possible for account &1 | Zero-balance clearing can't find the offsetting G/L | Configure zero-balancing account in FAGL_FC_VAL or check document splitting |
| F5 166 | Field &1 in company code &2 is a required field | A mandatory field is empty on the posting | Fill in the required field. Check field status variant in OBC4 |
| F5 052 | Account &1 &2 does not exist | G/L account not in company code chart of accounts | Create account in FS00 and extend to the company code |
| FSCM 001 | Credit limit exceeded for customer & | Customer exceeded approved credit limit | Release sales order in VKM3, or increase credit limit in FD32 |
| F5 599 | The debit and credit amounts are not equal | Journal entry is out of balance | Verify total debits equal total credits. Check for rounding errors in currency conversion |
| F-28 001 | No open items found for account &1 in company code &2 | No outstanding invoices exist for this vendor/customer | Verify vendor account and company code. Check if items already cleared in FBL1N/FBL5N |
| FAGL 001 | Document splitting: Document type &1 not permitted | Document type restricted by document splitting rules | Check document type configuration in FAGLSPLINFO or use an allowed document type |
| FBL1N 001 | Vendor &1 does not exist in company code &2 | Vendor account not extended to this company code | Extend vendor in MK01 (Purchasing view) or create company code data in FK01 |
| FB50 001 | Enter a posting key | Posting key missing on G/L line item | Enter debit (40) or credit (50) posting key depending on the account type |
| F5 020 | Withholding tax code &1 is not assigned to company code &2 | Withholding tax configuration missing | Assign withholding tax code to company code in OBWW |
| F5 455 | Net due date &1 is earlier than the invoice date | Payment terms produce a due date before the invoice date | Check payment terms in OBB8/OBB9 and verify invoice date is correct |
| FI 013 | Exchange rate type &1 not found for currency &2 | Missing exchange rate configuration | Maintain exchange rate in OB08 or OB07 for the required currency pair and date |
| F5 731 | The tax amount entered exceeds the calculated tax | Manual tax amount higher than what SAP calculated | Verify tax code percentage in FTXP. Use the Calculate Tax checkbox to let SAP compute it |
| BSEG 001 | The document number &1 already exists | Duplicate document number assignment | Check number range in FBN1. Reset number range or allow external number assignment |
| FPCJ 001 | Bank account &1 not set up for electronic payment | House bank account missing payment method config | Set up payment method in FBZP for the house bank account |
| APP 001 | No items selected by payment run &1 | Automatic payment programme found no eligible items | Check payment run parameters in F110 — due date, company code, and payment method filters |
| F110 001 | Payment medium: No payment orders created | F110 payment run produced no output | Check FBZP setup: payment methods, house bank, bank accounts. Ensure items are in due period |
| FBV0 001 | Parked document &1 not found | Parked document doesn't exist or was already posted | Check FBV3 for parked documents. Document may have already been posted or deleted |

---

## Module: MM — Materials Management

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| M7 021 | Deficit of &1 &2 in storage location &3 plant &4 | Issuing more stock than available | Check stock in MMBE. Reduce quantity or post a goods receipt first |
| M7 022 | Deficit of &1 &2; document &3 | Goods issue fails due to insufficient stock | Post missing stock with MIGO movement type 501 or verify unrestricted stock |
| ME 038 | Purchase order &1 has not yet been approved | PO in workflow awaiting approval | Approver must act in ME29N or ME28. Check workflow status in SWI5 |
| M8 108 | Item &1: Quantity &2 exceeds GR quantity by &3 % | Invoice quantity greater than goods received | Verify delivery note against invoice. Process excess as a subsequent credit memo |
| ME 361 | No source of supply found for material &1 plant &2 | SAP can't determine the vendor | Create a source list (ME01) or info record (ME11) linking material to vendor |
| ME 395 | Purchasing document type & not permitted for this document category | Wrong PO document type | Use correct type: NB for standard PO, FO for framework order |
| M8 889 | Invoice &1 is already posted | Duplicate invoice entry | Check in MIRO. Enable duplicate check in OMRDC for company code |
| MIGO 001 | Movement type &1 is not defined for plant &2 | Goods movement type not configured for plant | Check OMJJ for movement type settings or use a supported movement type |
| M3 133 | Material &1 is not maintained for sales org &2 / DC &3 | Material not extended to sales area | Extend material in MM01 → Sales: Sales Org 1 and Sales Org 2 views |
| ME 062 | No item category defined for material &1 account assignment &2 | Item category determination failed in purchasing | Check item category settings in OMHF |
| M7 092 | Material document &1 &2 does not exist | Referenced material document not found | Verify document number and year in MIGO history. Document may have been reversed |
| ME 003 | Vendor &1 is blocked for purchasing | Vendor has a purchasing block | Remove block in MK05 or XK05 for the relevant purchasing org |
| MRRL 001 | No items found for evaluated receipt settlement | ERS invoicing found no eligible deliveries | Verify vendor has ERS flag in info record (ME11) and GRs are ERS-relevant |
| MB21 001 | Reservation &1 does not exist | Referenced reservation is missing | Check MB23 for reservations. Reservation may have expired or been deleted |
| ME 400 | Framework order &1: Value limit &2 exceeded | Blanket PO value limit reached | Increase the value limit in the framework order (ME22N) or create a new order |
| MR11 001 | GR/IR account cannot be cleared — balance &1 | GR/IR account has unmatched entries | Use MR11 to clear the GR/IR account. Identify and post missing goods receipts or invoices |
| M8 081 | PO item &1 fully invoiced | Trying to post another invoice for a fully invoiced item | Check if GR-based IV is active. Deselect Final Invoice flag in MIRO if more deliveries expected |
| ME 523 | Delivery date &1 is in the past | PO delivery date is before today | Update delivery date in ME22N |
| M7 053 | Reorder point reached for material &1 | Stock fell below reorder point (for info only) | Use MRP (MD01/MD02) to generate replenishment proposals |
| MB_MSG_LOCKED | The material document is locked | Another user editing the material document | Wait for user to release lock or check SM12 |

---

## Module: SD — Sales & Distribution

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| V1 115 | Customer &1 does not exist in company code &2 | Customer not linked to this company code | Extend customer in XD01 or create company code data in FD01 |
| VL 037 | Delivery &1: Goods issue already posted | Attempting to post goods issue twice | Check goods issue status in VL03N. Delivery is already complete |
| VF 073 | Billing document &1 cannot be generated | Billing blocked — usually pricing or account determination issue | Check incomplete log in VA02. Verify pricing procedure and account determination (VKOA) |
| V2 017 | Customer &1 is blocked for &2 | Customer has billing or delivery block | Remove block in XD05. Contact credit management if credit block |
| V3 069 | Cannot determine shipping point | Shipping point determination failed | Check OVL2: plant/shipping condition/loading group → shipping point mapping |
| SD 059 | Output type &1 not found | Print/email output (invoice, order confirmation) cannot generate | Check output determination in NACE and ensure condition records exist for the output type |
| V2 075 | The requested delivery date &1 is in the past | Requested delivery date before today | Update requested delivery date in VA02 |
| VF 047 | Billing not possible for item &1 | Item has billing block or not relevant for billing | Check billing relevance in item category (VOV7). Remove billing blocks in VA02 |
| VE 141 | Pricing error: Condition type &1 not found | Required pricing condition is missing | Check condition records in VK13. Run pricing analysis in VA02 → Conditions tab |
| V2 006 | No shipping data could be found | Shipping conditions not maintained for this combination | Check shipping condition on customer master (XD03) and sales area data |
| VL 021 | Picking quantity &1 &2 for item &3 is too large | Picking quantity exceeds delivery quantity | Reduce picked quantity to match delivery quantity in VL02N |
| V1 801 | The order &1 is not complete | Incompletion log has open items | Use VA02 → Edit → Incompletion Log to identify and fill missing fields |
| VT11 001 | Transportation planning for route &1 not possible | Route determination failed | Check route determination in OVR1 (departure zone / shipping condition / destination zone) |
| VF 196 | Tax code &1 for jurisdiction &2 is not defined | Tax code missing for jurisdiction | Maintain tax code in FTXP for the country/jurisdiction combination |
| SD CREDIT 002 | Automatic credit check: Maximum document value exceeded | Single order exceeds the per-document credit limit | Release in VKM3 or change credit check settings in OVA8 |
| V1 014 | Sales area &1 &2 &3 is not defined | Invalid combination of sales org/distribution channel/division | Check if sales area is configured in OVXG and customer is extended to it |
| VL 032 | Goods issue posting date &1 not in open period | GI posting date outside open accounting periods | Change posting date, or open the period in OB52 |

---

## Module: PP — Production Planning & Manufacturing

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| MF 630 | No work center found | Production order has no work centre | Check routing in CA03 — work centre must be assigned to each operation |
| CO 398 | Material &1 could not be confirmed in plant &2 | Goods issue for production cannot be completed | Check stock in MMBE. Post missing components first |
| CO 116 | Order &1 is locked by user &2 | Production order is open in another session | Ask user to close the order or wait for the lock to release |
| MF 450 | Routing for material &1 not found | No routing (operations) defined | Create a routing in CA01 for the material and plant |
| CO 249 | Order &1: No goods movements allowed | Production order status prevents goods movements | Check order status in CO03. Release the order (REL status) first |
| MF 185 | Work center &1 / &2: Capacity category &3 not defined | Capacity planning configuration missing | Add capacity category to work centre in CR01/CR02 |
| CO 324 | Material &1 not found in BOM | Component missing from Bill of Materials | Add component to BOM in CS01/CS02 for the production material |
| CO 101 | Production order &1 does not exist | Referenced order number invalid | Verify order number in CO03. Order may have been deleted or is in wrong plant |
| MRP 001 | Material &1 plant &2: MRP type not set | MRP not activated for material | Set MRP type (e.g. PD for deterministic MRP) in MM02 → MRP 1 view |
| CO 532 | Confirmation &1: Work center &2 not found in order | Work centre on confirmation doesn't match order routing | Use correct work centre from the production order routing |
| MD 004 | Stock/requirements list: Material &1 plant &2 not found | Material has no MRP data | Check if material is extended to the plant in MM02 (MRP views) |
| MF 064 | Cannot release order: Insufficient stock for component &1 | Missing parts would prevent production | Use availability check in CO01/CO02. Post missing stock or reduce order quantity |
| QM 001 | Quality inspection lot &1 already exists for material document | Duplicate inspection lot | Only one inspection lot per goods receipt. Use QA32 to process existing inspection lot |
| CO 418 | Settlement rule for order &1 is not complete | Production order has no settlement rule | Add settlement rule in CO02 → Settlement → Receiver (usually cost centre or G/L account) |

---

## Module: PM — Plant Maintenance / Asset Management

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| IA 030 | Functional location &1 does not exist | Referenced functional location missing | Create the functional location in IL01 or verify the structure in IFLOT |
| IP 010 | Maintenance plan &1 does not exist | Maintenance plan cannot be found | Verify plan in IP03. Check client and system |
| IM 101 | Investment program &1 does not exist | Investment program not found | Create or check investment program in IM01 |
| IA 019 | Equipment &1 does not exist | Equipment master record missing | Create equipment in IE01 or search in IE05 |
| IW 041 | Notification &1 does not exist | Maintenance notification not found | Verify notification number in IW23/IW53 |
| IW 085 | Order &1 cannot be completed: Confirmations missing | Work order cannot be closed with open operations | Confirm all operations in IW41 or IW42 before marking order as complete |
| IA 066 | Measurement document &1 does not exist | Counter reading entry not found | Verify measurement document in IK07/IK17 |
| IP 030 | Maintenance plan &1: Planning plant &2 not assigned | Planning plant not configured for maintenance plan | Assign planning plant in IP02 for the maintenance plan |
| IW 061 | Order type &1 is not permitted for plant &2 | Order type not configured for this plant | Check plant assignment for order type in OIY4 |

---

## Module: HR / HCM

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| HR 050 | No valid personal area / subarea | Employee org assignment incomplete | Check PA10/PA20 — Personnel Area and Subarea must be valid in configuration |
| PY 301 | Wage type &1 not permitted for employee &2 | Payroll wage type restriction violation | Check wage type permissibility in V_T511 for this employee group/subgroup |
| HR 320 | Cluster B2 for period &1/&2 not found | Payroll results for period don't exist | Run payroll first (PC00_M99_CALC) before processing downstream reports |
| RP 500 | Payroll area &1 is locked | Payroll is running and locked | Wait for payroll to complete or release lock via PA03 |
| PY 540 | Tax class &1 not defined for wage type &2 | Tax class not assigned to wage type | Assign tax class to wage type in V_T512W (Cumulations) |
| HR 101 | Infotype &1 not activated for action &2 | HR infotype not configured for the action type | Activate infotype in action menu configuration (T588D) |
| PA 200 | Personnel number &1 does not exist | Employee record not found | Verify personnel number in PA20. Employee may be in a different company code or system |
| PY 100 | Payroll period &1/&2 is not in table T549Q | Payroll period missing in configuration | Add payroll period to T549Q using PA03 Generate Payroll Periods |
| OM 032 | The organisational unit &1 does not exist | Org unit missing from org management | Create or check org unit in PO13/PPOME |
| HR 405 | No valid record found for infotype &1 | Required HR infotype record is missing for the employee | Create the missing infotype record in PA30 |

---

## Module: FI-CA / PSCD — Contract Accounts

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| CA 001 | Contract account &1 does not exist | FI-CA account missing | Create contract account in CAA1 or verify number in CAA3 |
| CA 002 | Business partner &1 does not exist | Business partner not in system | Create BP in BP01 or verify BUPA data |
| CA 010 | Posting key &1 not defined in FI-CA | FI-CA posting key missing | Configure posting key in EFK7 customising |
| CA 100 | Clearing not possible: Document &1 cleared | Document has already been cleared | Check document status in CA53 or FPL9 |

---

## Module: FICO — Common Cross-Module

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| RW 002 | Tax code &1 not defined for country &2 | Tax code missing for the country | Create tax code in FTXP for the country |
| RW 604 | No tax base amount | Tax computed but base amount is zero | Check pricing conditions — net value must be positive before tax |
| BAPI 001 | BAPI_ACC_DOCUMENT_POST failed | Accounting BAPI call rejected | Check BAPI return table for specific messages — usually missing field or period |
| LOCK 001 | Object locked by user &1 | Record being edited by another user | Wait for release or use SM12 to delete stale locks |
| AUTH 001 | You are not authorised to use transaction & | Missing authorisation | Contact system administrator to grant the required SAP authorisation object |
| SPRO 001 | Configuration table &1 does not have entry for & | Customising setting missing | Go to SPRO → find the missing entry and add it |
| RFC 001 | RFC error: &1 | Remote Function Call to another system failed | Check RFC destination in SM59 — verify network and credentials |
| SM21 001 | System log: Critical error in client &1 | SAP system error logged | Check SM21 for full details. May require Basis support |
| ST22 DUMP | Runtime error &1 at program &2 | SAP crashed with ABAP dump | Check ST22 for full dump. Usually a code or data error — engage developer |
| WE19 001 | IDoc &1 in error status | Incoming/outgoing IDoc failed | Check WE02/BD87 for status and error message. Fix data and reprocess in BD87 |
| SM58 001 | tRFC call failed: &1 | Transactional RFC failed | Check SM58. Restart the RFC in SM59 or investigate connection issues |
| AL11 001 | File &1 not found on application server | Expected file missing on SAP server | Verify file path in AL11. Check if the program that creates the file ran successfully |
| SU53 001 | Authorisation check failed for object &1 | Missing authorisation object | Run SU53 immediately after failure to see the missing authorisation. Raise to Basis/security |
| BASIS SM50 | Work process &1 in PRIV mode | Background job consuming all resources | Use SM50 to identify blocking work process. May need to restart it in SM50 |

---

## Module: Basis / Technical / Integration

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| TMS 001 | Transport &1 cannot be released — errors in objects | Transport has object inconsistencies | Check transport log in SE01/SE09 and fix all errors before releasing |
| TMS 002 | Transport &1 returned code 8 | Transport applied with warnings | Review warnings in STMS. Code 8 = warnings; Code 12 = errors (must be fixed) |
| SY-SUBRC ≠ 0 | ABAP return code non-zero | A program step returned an error | Debug in SE38/SE80 — check return code meaning for the function |
| BASIS 001 | SAP GUI: Connection to message server &1 failed | Cannot connect to SAP application server | Verify SAP hostname and system number in SAPLogon. Check firewall/network |
| BASIS 002 | No licence for system type &1 | SAP licence expired or missing | Contact SAP licence management and upload new licence in SLICENSE |
| BGRFC 001 | Background RFC function module &1 failed | Scheduled background RFC task failed | Check SBGRFCMON for failed tasks. Investigate in SM37 |
| ALE 001 | Distribution model &1 does not exist | ALE/IDOC distribution model missing | Create model in BD64 and activate |
| BW 001 | Data source &1 not activated in source system | BI extraction source not ready | Activate data source in RSA5 (source system) and replicate in RSA3 |
| PI 001 | Integration scenario failed: &1 | SAP PI/PO/CPI integration error | Check in PI Integration Directory and RWB runtime workbench. Review payload and mappings |
| BASIS SM66 | Cancelled long-running transaction | User cancelled a long-running background job | Reschedule with appropriate background job parameters in SM36 |

---

## SAP Business One — Specific Errors

| Error Code | Message | Plain English | Solution |
|-----------|---------|--------------|---------|
| SAP B1 -5002 | Cannot create an A/R invoice for a BP whose account balance has exceeded the credit limit | Customer over credit limit | Update credit limit in BP master data → Payment Terms or change BP credit status |
| SAP B1 -1029 | Sales Order does not exist | Referenced sales order number invalid | Verify order number in Sales → Order. Order may have been closed or deleted |
| SAP B1 -4007 | Exchange rate not defined for &1/&2 on date &3 | Missing currency exchange rate | Add exchange rate in Administration → Exchange Rates and Indexes |
| SAP B1 -1035 | Item &1 is not defined as a Purchase Item | Attempting to purchase a non-purchase item | Check item master → Purchasing Data tab → Purchase Item checkbox |
| SAP B1 -4006 | VAT code not defined for this combination | Tax code missing | Configure tax code in Administration → Setup → Financials → Tax → Tax Codes |
| SAP B1 -1030 | Record already exists | Duplicate entry detected | Check for duplicate document with same number or reference |
| SAP B1 2028 | Period not defined | Posting date outside fiscal year | Check posting periods in Administration → System Initialization → Posting Periods |
| SAP B1 -131 | Warehouse &1 does not exist | Referenced warehouse missing | Create warehouse in Inventory → Warehouses → Define Warehouses |
| SAP B1 -5007 | The document date must be within the fiscal year | Posting date outside fiscal year | Verify document date matches the open fiscal year in Posting Periods |
| SAP B1 MRP 001 | No item data found for MRP run | MRP has no demand or supply to process | Verify open sales orders and production orders exist. Check MRP wizard filters |
