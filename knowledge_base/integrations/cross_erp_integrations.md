# Cross-ERP Integration Reference — Multi-System Architecture Patterns

Organizations commonly run multiple ERP systems — one for HR, one for Finance, one for Manufacturing. This reference covers proven integration patterns, middleware options, data flows, and configuration for all major ERP-to-ERP combinations.

---

## PART 1: COMMON MULTI-ERP SCENARIOS

### Scenario A: Workday HR + D365 F&O Finance + SAP S/4HANA Manufacturing
**Industry:** Large enterprises with global operations
**Logic:** Best-of-breed — each ERP excels in its domain.

```
WORKDAY (System of Record: HR/Payroll)
  ├── Employees, Positions, Org Structure → D365 F&O (Cost Centre mapping)
  ├── Payroll Journals → D365 F&O GL (journal import)
  ├── Cost Centre / Worktags → SAP Cost Object mapping
  └── Headcount / FTE data → SAP PP (capacity planning)

D365 F&O (System of Record: Finance)
  ├── Chart of Accounts → Workday (Financial Dimensions)
  ├── Chart of Accounts → SAP (Account mapping table)
  ├── Intercompany transactions → SAP
  ├── AP invoices from SAP PO receipts → D365 F&O (3-way match)
  └── Consolidated financials ← SAP + D365 F&O

SAP S/4HANA (System of Record: Manufacturing / Procurement)
  ├── Purchase Orders → D365 F&O (AP accruals)
  ├── Goods Receipt → D365 F&O (inventory value)
  ├── Production Orders → D365 F&O (WIP / COGS)
  ├── Vendor Master → D365 F&O (AP vendor sync)
  └── Plant/Cost Centre → Workday (org sync)
```

**Middleware:** Azure Integration Services (Logic Apps + Service Bus) or MuleSoft Anypoint

---

### Scenario B: Workday HR + Oracle Fusion Finance + SAP Manufacturing
**Industry:** Global manufacturing with Oracle finance backbone

```
WORKDAY → Oracle Fusion:
  Employees, Positions, Cost Centres (via Workday PECI / HCM Connector)

SAP → Oracle Fusion:
  Purchase Orders, Goods Receipts, Production Costs (via Oracle Integration Cloud / OIC)

Oracle Fusion → SAP:
  Approved budgets, financial periods, chart of accounts
```

---

### Scenario C: SAP HR (SuccessFactors) + SAP Finance (S/4HANA) + Workday (Specific BUs)
**Middleware:** SAP Integration Suite (Cloud Integration)

---

### Scenario D: NetSuite Finance + Workday HR + Salesforce CRM
**Industry:** Professional Services / SaaS companies
```
Salesforce → NetSuite: Closed opportunities become Sales Orders
Workday → NetSuite: Payroll journals, headcount costs
NetSuite → Workday: Financial dimensions for Workday reporting
```

---

### Scenario E: D365 Business Central + Salesforce + Third-Party WMS
**Industry:** SMB distribution

---

### Scenario F: Infor CloudSuite Manufacturing + Sage Intacct Finance
**Industry:** Mid-market industrial manufacturers

---

## PART 2: INTEGRATION ARCHITECTURE BY ERP PAIR

### SAP S/4HANA ↔ Workday

| Data Object | Direction | Method | Frequency |
|------------|-----------|--------|-----------|
| Employee Master | Workday → SAP | Workday PECI / SAP HCI | Real-time / Daily |
| Org Structure / Cost Centres | Workday → SAP | SOAP API / IDocs | Daily batch |
| Payroll Journal Entries | Workday → SAP | EIB → SAP FBDI / BAPI | Per payroll run |
| GL Account Mapping | SAP → Workday | Manual / file | On change |
| Cost Object (WBS/CC) | SAP → Workday | File / API | Weekly |

**Integration Tools:** SAP Integration Suite (CPI), MuleSoft, Boomi, Azure Logic Apps
**SAP APIs:** IDoc (HRMD_A, PAMAS), BAPI_ACC_DOCUMENT_POST, SAP S/4HANA OData APIs
**Workday APIs:** PECI (Payroll Effective Change Interface), RaaS reports, REST API, EIB

**Data Mapping — Cost Centre:**
```
Workday Worktag (Cost Center CC-1001)
  → SAP Cost Centre (KOSTL 1001, CoCd 1000)
  → SAP Internal Order or WBS Element (project-based)
```

---

### SAP S/4HANA ↔ D365 F&O

| Data Object | Direction | Method | Frequency |
|------------|-----------|--------|-----------|
| Vendor Master | SAP → D365 | File / API | Daily |
| Purchase Orders | SAP → D365 | IDocs / REST | Real-time |
| Goods Receipts | SAP → D365 | IDocs | Real-time |
| GL Journal Entries | SAP → D365 | File / REST | Daily |
| Intercompany Invoices | Both | API | Real-time |
| Chart of Accounts | D365 → SAP | Manual mapping table | On change |

**Integration Tools:** Azure Integration Services, BizTalk Server, MuleSoft, SAP Integration Suite
**SAP APIs:** IDocs (ORDERS, INVOIC, DESADV), OData APIs, RFC/BAPI
**D365 F&O APIs:** Data Entities (VendorV2, PurchaseOrderHeaderV2), OData, DMF

---

### Workday ↔ D365 F&O

| Data Object | Direction | Method | Frequency |
|------------|-----------|--------|-----------|
| Employee / Worker | Workday → D365 | Workday REST → Logic Apps → D365 OData | Daily |
| Cost Centre / Org Unit | Workday → D365 | EIB → D365 DMF | On change |
| Payroll Journals | Workday → D365 | EIB CSV → D365 Data Management | Per payroll run |
| Financial Dimensions | D365 → Workday | D365 OData → Workday EIB | On change |
| Budget | D365 → Workday | Manual / API | Quarterly |

**Workday Connector for D365:** Available via Microsoft Power Automate connector

---

### Workday ↔ Oracle Fusion Cloud

| Data Object | Direction | Method |
|------------|-----------|--------|
| Employee Data | Workday → Oracle | Workday PECI → OIC → Oracle HCM (overlap avoidance) |
| Payroll Journals | Workday → Oracle | EIB → Oracle FBDI GL Journal import |
| Cost Centres / Segments | Oracle → Workday | Oracle BI Publisher → Workday EIB |

---

### SAP S/4HANA ↔ Oracle Fusion Cloud

| Data Object | Direction | Method |
|------------|-----------|--------|
| AP Invoice (Supplier Invoice) | SAP → Oracle | SAP IDocs → OIC → Oracle AP Invoice Interface |
| Supplier Master | Oracle → SAP | Oracle Supplier Portal → IDocs |
| GL Journal (Intercompany) | Both | OIC REST APIs |
| Procurement Data | SAP → Oracle | IDocs → OIC |

**Tool:** Oracle Integration Cloud (OIC) — pre-built SAP adapter available

---

### NetSuite ↔ Salesforce

| Data Object | Direction | Method |
|------------|-----------|--------|
| Account / Customer | Salesforce → NetSuite | Native Salesforce connector / Boomi |
| Opportunity → Sales Order | Salesforce → NetSuite | On Close Won trigger |
| Invoice Status | NetSuite → Salesforce | Webhook / Boomi |
| Item / Product Catalog | NetSuite → Salesforce | Scheduled sync |

**Tools:** Celigo (native NS-SF connector), Boomi, MuleSoft

---

### D365 Business Central ↔ Shopify / eCommerce

| Data Object | Direction |
|------------|-----------|
| Products | BC → Shopify |
| Orders | Shopify → BC |
| Inventory | BC → Shopify |
| Customers | Both |

**Tool:** Native BC-Shopify connector (Microsoft AppSource — built-in from BC 21+)

---

### IFS Cloud ↔ Workday / SAP

| Data Object | Direction | Method |
|------------|-----------|--------|
| Employees / Time entries | Workday/SAP HCM → IFS | IFS ION BOD SyncEmployee |
| Project actuals | IFS → Finance ERP | ION BOD SyncProjectEntry |
| Asset data | IFS → SAP AM | ION / REST |
| Work Orders | IFS FSM → ERP | ION BOD SyncWorkOrder |

---

## PART 3: MIDDLEWARE PLATFORMS COMPARISON

| Platform | Best For | Native ERP Connectors | Pricing Model |
|---------|---------|----------------------|---------------|
| **MuleSoft Anypoint** | Enterprise, complex transformations | SAP, Workday, Oracle, Salesforce, D365 | Per vCore/month |
| **Azure Integration Services** | Microsoft-stack orgs | D365, SAP (via SAP adapter), Power Platform | Pay per execution |
| **Oracle Integration Cloud (OIC)** | Oracle-stack orgs | Oracle ERP, SAP, Workday, Salesforce | Per message/hour |
| **SAP Integration Suite (CPI)** | SAP-centric | SAP S/4HANA, SuccessFactors, Ariba | Per message |
| **Dell Boomi AtomSphere** | Mid-market | 200+ connectors inc. all major ERPs | Per connection |
| **Celigo** | NetSuite-centric | NetSuite, Salesforce, Shopify, D365 | Per flow |
| **Workato** | Business-user friendly | All major ERPs and SaaS | Per recipe |
| **Informatica IICS** | Data integration / MDM | All ERPs | Per unit |
| **Infor ION** | Infor-centric | All Infor products + 3rd party BODs | Included in Infor |
| **SEEBURGER** | B2B / EDI / ERP | SAP, D365, Oracle, AS2/EDI | Per volume |

---

## PART 4: INTEGRATION DESIGN PATTERNS

### Pattern 1: Real-Time Event-Driven
- **Use when:** Inventory updates, order status, payment authorisation
- **Technology:** Webhooks, event bus (Azure Service Bus, AWS EventBridge, Kafka)
- **ERPs:** SAP OData change document events, Workday push notifications, D365 Business Events

### Pattern 2: Scheduled Batch File Transfer
- **Use when:** Payroll journals, master data sync, financial period-end
- **Technology:** SFTP, Azure Blob, S3 → middleware → ERP import
- **ERPs:** SAP IDocs batch, Oracle FBDI, Workday EIB, D365 DMF

### Pattern 3: API-First REST
- **Use when:** Real-time lookups, on-demand data fetch, mobile apps
- **Technology:** REST/JSON APIs, OAuth 2.0
- **ERPs:** All modern cloud ERPs expose OData/REST APIs

### Pattern 4: Master Data Management (MDM) Hub
- **Use when:** Multiple ERPs share same master data (customer, vendor, product, employee)
- **Technology:** Informatica MDM, SAP MDG, Azure Purview
- **Pattern:** Single golden record → distributed to all ERPs via middleware

### Pattern 5: Enterprise Service Bus (ESB)
- **Use when:** Many-to-many ERP integrations, complex routing, transformation
- **Technology:** MuleSoft, BizTalk, SAP Integration Suite
- **Hub-and-spoke:** Each ERP connects to bus, not directly to each other

---

## PART 5: DATA MAPPING STANDARDS

### Common Data Objects Across ERPs

#### Employee/Worker Record
| Field | SAP | Workday | D365 F&O | Oracle Fusion |
|-------|-----|---------|----------|---------------|
| Employee ID | PERNR | Worker_ID | PersonnelNumber | PersonId |
| Legal Name | NACHN, VORNA | Legal_Name | Name | LegalName |
| Cost Centre | KOSTL | Cost_Center_Worktag | DefaultDimension | BusinessUnit |
| Job Code | STELL | Job_Profile | Job | JobCode |
| Hire Date | BEGDA | Hire_Date | EmploymentStartDate | HireDate |
| Status | STAT2 | Active/Terminated | EmploymentStatus | PersonTypeCode |

#### Chart of Accounts Mapping
| Account Type | SAP (INT) | D365 USMF | Oracle Fusion | NetSuite | Workday |
|-------------|-----------|-----------|---------------|---------|---------|
| Cash | 100000 | 110110 | 01.000.1110.000.000.000 | 1000 | 1100 Worktag |
| AR | 140000 | 130100 | 01.000.1210.000.000.000 | 1100 | 1200 Worktag |
| AP | 210000 | 200100 | 01.000.2110.000.000.000 | 2000 | 2100 Worktag |
| Revenue | 400000 | 401100 | 01.000.4110.000.000.000 | 4000 | 4000 Worktag |

---

## PART 6: INTEGRATION GOVERNANCE

### Integration Inventory Template
Every integration should be documented with:
| Field | Description |
|-------|-------------|
| Integration ID | INT-001 |
| Name | Workday → D365 Employee Sync |
| Source System | Workday (Production) |
| Target System | D365 F&O (Production) |
| Data Objects | Worker, Position, Cost Centre |
| Direction | One-way: Source → Target |
| Frequency | Daily at 23:00 UTC |
| Volume | ~500 records/day |
| Technology | Azure Logic Apps + D365 OData |
| Error Handling | Dead-letter queue → email alert → manual retry |
| Owner | Integration Team |
| SLA | Completed before 06:00 business day |
| Monitoring | Azure Monitor dashboard |

### Integration Error Handling Standards
1. **Retry logic:** 3 attempts with exponential backoff (1min, 5min, 15min)
2. **Dead-letter queue:** Failed messages stored for manual review
3. **Alerting:** Email/Teams notification after 3 failures
4. **Reconciliation report:** Daily count of records sent vs received
5. **Audit log:** Every message logged with timestamp, status, payload hash

---

## PART 7: SECURITY FOR INTEGRATIONS

### Authentication Standards
| Method | When to Use | ERPs |
|--------|-------------|------|
| OAuth 2.0 (Client Credentials) | Service-to-service API calls | All cloud ERPs |
| SAML 2.0 | SSO / user federation | All ERPs |
| API Key | Simple, low-risk integrations | NetSuite, Sage |
| Basic Auth + TLS | Legacy / on-premise | SAP on-prem |
| X.509 Certificate | High-security (banking, government) | SAP, Oracle |
| Azure Managed Identity | Azure-hosted integrations | D365, Azure services |

### Data-in-Transit Encryption
- All integrations must use TLS 1.2 or higher
- No plain HTTP for any ERP integration
- Payload encryption for sensitive data (PII, payroll, financial)

### IP Allowlisting
Most cloud ERPs support IP allowlisting for inbound API calls — configure this for all production integrations.
