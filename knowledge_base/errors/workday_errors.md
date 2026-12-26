# Workday — Error Codes & Validation Messages Reference
> Sources: Workday Community (community.workday.com), Workday Pro Certified consultants, Workday Help Center, Workday Integration Cookbook, Workday Docs, Partner implementation guides, Workday User Group forums

---

## Section: Financial Management

| Error / Validation | Plain English | Solution |
|-------------------|--------------|---------|
| "The accounting date is not in an open period" | Period is closed for posting | Open the period in Accounting Periods → Manage Accounting Periods |
| "Worktag is required for account &1" | A cost worktag (Cost Center, Project, etc.) is mandatory | Enter the required worktag on the transaction line |
| "Combination of worktags is not allowed" | The worktags you selected conflict with each other | Check Worktag Combination rules in Financials → Configuration |
| "Ledger account &1 does not exist in chart of accounts &2" | Account code not set up | Create the account in Financials → Chart of Accounts |
| "Journal lines are not balanced" | Debits ≠ Credits | Review all journal lines — they must net to zero |
| "Budget check failed — budget not available" | Transaction exceeds approved budget | Request budget adjustment, or use a different worktag with available budget |
| "Currency rate not found for &1 to &2" | Exchange rate missing | Add the rate in Currency Rates → Maintain Currency Rates |
| "Supplier invoice &1 already exists" | Duplicate invoice number for same supplier | Verify if already posted. Use a unique invoice reference if different |
| "Payment cannot be processed — bank account missing" | No bank account on supplier | Add bank account in Supplier → Edit → Banking |
| "Expense report: receipt required for amount over &1" | Receipt attachment is mandatory above a threshold | Attach the receipt image to the expense line |
| "Intercompany balance not reconciled" | Intercompany due-to / due-from accounts don't balance | Run the Intercompany Accounting report and post elimination entries |
| "Accounting rules not configured for this transaction" | Posting rules missing | Set up journal entry rules in Accounting Rules configuration |
| "Tax applicability rule not found" | No tax rule for this transaction/supplier/location combination | Configure tax applicability rules in Tax Configuration |
| "Spend category not allowed for this cost center" | Spend restriction rule triggered | Check Spend Category Restrictions in the cost center definition |
| "Account posting rule not found for transaction type &1" | Posting rule missing for this document type | Create account posting rule in Financials → Configuration → Account Posting Rules |
| "Invoice date must not be in the future" | Invoice date is ahead of today | Correct the invoice date — Workday doesn't allow future-dated invoices by default |
| "Supplier not active" | Supplier status is inactive | Reactivate supplier in Manage Suppliers or use a different active supplier |
| "Purchase order &1 is fully matched — cannot add more invoices" | PO quantity/value fully consumed | Create a PO amendment to increase quantity/value, then re-invoice |
| "Tax authority &1 not found" | Tax authority not configured | Add tax authority in Maintain Tax Authorities |
| "Withholding tax rate not found for &1" | Withholding tax setup incomplete | Configure withholding tax rate in Withholding Tax configuration |
| "Settlement run failed: no transactions matched" | Auto-settlement found no matching items | Verify settlement rules and check that invoices and payments share the same worktags |
| "Ledger migration in progress — transactions blocked" | Background ledger migration running | Wait for migration to complete or contact Workday Support |

---

## Section: HCM — Human Capital Management

| Error / Validation | Plain English | Solution |
|-------------------|--------------|---------|
| "Business process &1 requires additional approvals" | Workflow waiting for an approver | Check the approval chain. Approver needs to action via their Workday inbox |
| "Supervisory organization does not exist" | Org hierarchy is broken or org was deleted | Re-create the supervisory org or reassign the position |
| "Position is not available — already filled" | Position is at headcount limit | Create a new position or increase the headcount limit |
| "Hire date cannot be before the position effective date" | Hiring before the position was created | Correct the position effective date, or adjust the hire date |
| "Compensation grade not valid for this location / job profile" | Compensation eligibility rules not met | Check Compensation Eligibility Rules for this grade |
| "Employee already has active employment" | Trying to hire someone already employed | Terminate the existing employment first (or use Add Job for concurrent employments) |
| "Job classification required" | Job classification field is blank | Assign a job classification to the position |
| "Benefit plan &1: enrollment period closed" | Open enrollment is not active | Admin can trigger an eligibility event to allow enrollment outside open enrollment |
| "Time off balance insufficient" | Employee doesn't have enough leave | Check accrual rules. Admin can manually adjust balance if policy allows |
| "Pay group &1 not assigned to employee" | Employee not linked to a payroll group | Assign the employee to a pay group in Change Payment Elections |
| "Payroll calculation error: earning code &1 not configured" | Earning code missing configuration | Set up the earning code calculation rule in Payroll → Earning and Deduction Codes |
| "Direct deposit: bank account failed validation" | Routing or account number invalid | Employee must update bank details in Pay → Payment Elections |
| "Worker &1 does not have a primary job" | No active primary employment | Check employee's jobs. Add or reactivate the primary job |
| "Position is frozen" | Hiring freeze applied to this position | Unfreeze the position in Position Management or get HR Director approval |
| "Termination reason not found" | Termination reason code missing | Add valid termination reason in Maintain Termination Categories |
| "Transfer cannot reduce headcount below minimum" | Org headcount rule violated | Adjust minimum headcount limit on the source supervisory organization |
| "Employee age &1 does not meet minimum age requirement &2" | Age restriction on job/benefit | Verify employee's date of birth. Minimum age may be 18 for certain roles/benefits |
| "Probation period end date required" | Mandatory end date missing | Enter probation end date in the new hire details |
| "Job profile &1 is inactive" | Job profile has been deactivated | Activate job profile in Job Profiles or select an active alternative |
| "Organization &1 is inactive" | Supervisory org is deactivated | Reactivate the organization or move the position to an active org |
| "Required document not submitted for worker &1" | Missing compliance document | Upload the required document in Worker Profile → Documents |

---

## Section: Payroll

| Error / Validation | Plain English | Solution |
|-------------------|--------------|---------|
| "Pre-processing rule failed for employee &1" | A payroll rule couldn't run | Check the specific rule in payroll audit results. Usually a missing setup (tax code, benefit rate, etc.) |
| "Tax authority &1 not found for state &2" | State payroll tax not configured | Set up the tax withholding authority in Payroll Tax → Manage Tax Authorities |
| "Gross pay is zero — retro calculation skipped" | Employee has no pay for the period | Check if employee is active and has an active compensation package |
| "W-2/T4 data not complete for employee &1" | Year-end tax form missing data | Run the payroll audit report and resolve all missing fields before year-end processing |
| "Payroll run locked — another run in progress" | Two payroll runs can't run at the same time | Wait for the other payroll run to complete |
| "Benefit deduction &1: rate not effective for period" | Deduction rate expired | Update benefit deduction rates for the current period in Benefits → Rates |
| "Payroll input already exists for period &1" | Duplicate payroll input submitted | Check existing payroll inputs before resubmitting. Use Update instead of Add |
| "Pay component &1 is not in the pay group &2" | Pay element not configured for this pay group | Add the pay component to the pay group in Pay Group configuration |
| "Retro pay calculation overflow" | Retrospective pay calculation too complex | Break retro period into smaller date ranges and process sequentially |
| "FLSA threshold not met — no overtime owed" | Employee classified as exempt from overtime | Verify FLSA exemption status on the job profile |
| "Payroll freeze active — cannot submit changes" | Payroll period is locked | Wait for HR/Payroll admin to lift the freeze |
| "Tax election invalid: &1 is not a valid withholding code" | Tax withholding code not recognised | Use valid Federal W-4 / State withholding codes per the tax authority |

---

## Section: Procurement & Expenses

| Error / Validation | Plain English | Solution |
|-------------------|--------------|---------|
| "Requisition approval: no approver found for amount &1" | Approval routing has a gap | Check the approval chain rules for this spend category and amount |
| "Purchase order &1 is closed" | PO has been fully received and closed | Create a new PO, or reopen if partial receipt was missed |
| "Supplier not approved for procurement" | Supplier status is not Active | Activate supplier in Supplier → Edit → Status |
| "Expense item exceeds per diem limit of &1" | Daily allowance cap exceeded | Reduce the expense amount, or request an exception approval |
| "Mileage rate not configured for &1" | Mileage reimbursement rate missing | Set up mileage rate in Expenses → Mileage Rates |
| "Project not eligible for expense charges" | Project is closed or restricted | Check project status. Reopen project or use a different project |
| "Expense report: missing itemisation for hotel expense" | Hotel expense requires nightly breakdown | Itemise the hotel expense by night in the expense entry form |
| "Spend category &1 requires receipt" | Receipt mandatory for this category | Attach receipt image before submitting the expense report |
| "Expense amount in foreign currency requires exchange rate" | FX rate missing for the expense currency | Enter exchange rate on the expense line or update currency rates |
| "Purchase order line &1 is fully received" | GR has been completed | Create a new PO line to receive additional goods |
| "Supplier contract &1 has expired" | Purchasing contract is out of date | Renew the supplier contract in Manage Supplier Contracts |

---

## Section: Integrations & APIs

| Error / Validation | Plain English | Solution |
|-------------------|--------------|---------|
| "EIB import failed: mandatory field &1 missing" | Required column blank in EIB spreadsheet | Add the missing field to your EIB template file |
| "EIB import: data format error in field &1 (row &2)" | Value format is wrong (date, number, etc.) | Check format requirements — dates must be YYYY-MM-DD, numbers without commas |
| "Workday API: WSDL version mismatch" | API client using wrong API version | Update client to use the current Workday API version |
| "REST API: 401 — invalid credentials" | OAuth token expired or wrong | Re-authenticate using the correct Client ID / Client Secret |
| "PECI file rejected: employee &1 not found" | Payroll integration employee ID doesn't exist | Match employee IDs between source system and Workday |
| "RaaS report timeout" | Report took too long to run | Reduce the report date range, or schedule it as a background process |
| "ISU (Integration System User) not authorised for web service" | Integration user missing permissions | Add the ISU to the correct Integration Security Group in Workday |
| "Workday Studio integration: transformation error at step &1" | Studio integration has a data mapping error | Check Studio integration logs. Verify input/output mapping for the failing step |
| "Core Connector: field &1 not mapped" | Core Connector template missing a field mapping | Add the field mapping in the Core Connector template configuration |
| "EIB import row &1: referential integrity error" | A reference value doesn't exist in Workday | The referenced ID (manager, location, etc.) must exist in Workday before the import |
| "SFTP connection failed: authentication rejected" | SFTP credential mismatch | Verify SFTP hostname, port, username and SSH key/password in the integration configuration |
| "Integration: document version not found" | Integration referencing a retired WSDL version | Update the integration to use the latest supported API version |

---

## Section: Security & Administration

| Error / Validation | Plain English | Solution |
|-------------------|--------------|---------|
| "You are not authorised to complete this task" | Security group doesn't have this permission | Admin must add the domain security policy to the user's security group |
| "Business process is in progress and cannot be edited" | Workflow is active for this record | Cancel the in-progress business process first, or wait for it to complete |
| "Tenant configuration error: &1" | Workday tenant has a configuration issue | Contact your Workday implementation consultant or Workday Support |
| "Report &1 has exceeded memory limit" | Report is too large | Add more filters, reduce date range, or break into smaller reports |
| "Custom report: invalid BIRT syntax" | Custom report expression has an error | Fix the expression syntax in the report builder |
| "Delegation expired for worker &1" | Inbox delegation has ended | Worker must re-set up delegation in My Account → Manage Delegations |
| "Security group &1 not found" | Missing security group configuration | Create or restore the security group in Security Group Configuration |
| "Activate pending security policy changes" | Pending security changes not yet activated | Run Activate Pending Security Policy Changes from Security Domain → Security Configuration |
| "User &1 has conflicting roles" | Two security groups grant incompatible permissions | Review role assignments in Manage User account |
| "Background check: &1 not completed" | Pre-employment screening incomplete | Complete the background check in the onboarding process |
