# Functional Design Document (FDD)
## ERP Implementation Specialist — AI Platform
**Version:** 2.0  
**Date:** 2026-12-27  
**Classification:** Internal — Platform Documentation  
**Author:** ERP Specialist Development Team  
**Status:** Approved  
**Reference:** ERP_Specialist_FRD_Platform_v2.0

---

## 1. Solution Overview

The **ERP Implementation Specialist AI Platform** is a cloud-hosted Flask application built on the **WAT Framework** (Workflows, Agents, Tools) that delivers AI-generated ERP implementation documentation, security access reports, ERP AI agent intelligence, and migration artefacts across all major enterprise ERP platforms.

### 1.1 Design Principles

| Principle | Implementation |
|---|---|
| **WAT Separation** | Probabilistic AI handles reasoning; deterministic Python handles execution |
| **Provider Agnostic** | 10 AI providers routed by task type; any provider can fail without breaking generation |
| **Knowledge-First** | ERP Data Caucus (Qdrant) augments every AI prompt with platform-specific knowledge |
| **Security by Default** | Security headers, rate limiting, probe blocking applied to all requests |
| **Stateless Generation** | Documents generated on-demand, not persisted; output served directly |
| **Zero-Config Fallback** | Each provider key is optional; platform degrades gracefully without it |

### 1.2 Deployed Architecture

```
User Browser
     │
     ▼
Azure Container Apps (UK South)
  erpspecialistacr.azurecr.io/erp-specialist:latest
     │
     ├── Flask App (app.py) — WAT Agent Layer
     │     ├── /app              Document Generator
     │     ├── /intelligence     Intelligence Hub
     │     ├── /access           Security Access Hub
     │     ├── /erp-ai-agents    ERP AI Agents Hub
     │     └── /migration        Migration Generator
     │
     ├── tools/                  WAT Tool Layer
     │     ├── ai_generator.py   AI prompt orchestration
     │     ├── providers.py      10-provider router
     │     ├── document_builder.py  Doc type registry + build orchestration
     │     ├── word_generator.py    .docx generation (python-docx)
     │     ├── excel_generator.py   .xlsx generation (openpyxl)
     │     ├── erp_rag.py           Qdrant RAG search
     │     ├── erp_corpus_builder.py Corpus seeder CLI
     │     └── email_delivery.py    Resend email wrapper
     │
     ├── ERP Data Caucus (Qdrant embedded)
     │     └── erp-knowledge collection (300+ entries)
     │
     └── External AI Providers
           ├── Anthropic API (claude-opus-4-8) — primary
           ├── Azure OpenAI (gpt-4o) — D365/Copilot
           ├── OpenRouter — routing + fallback
           ├── Groq, Cerebras, Mistral, Perplexity
           ├── Gemini, Cohere, LLM7.io
           └── Resend — email delivery
```

---

## 2. WAT Framework Architecture

### 2.1 Layer Responsibilities

**Layer 1 — Workflows** (`workflows/`)
- Markdown SOPs defining objectives, inputs, tools, and expected outputs
- One workflow per document type or report type
- Durable instructions; not modified without explicit review

**Layer 2 — Agents** (Flask routes in `app.py`)
- Reads workflows, orchestrates tool calls, handles failures
- Makes routing decisions (which AI provider, which template)
- Returns structured JSON or rendered HTML to the user

**Layer 3 — Tools** (`tools/`)
- Deterministic Python scripts
- API calls, vector search, file generation, email delivery
- Do not contain business logic; called by the Agent layer

### 2.2 Generation Flow

```
User Input (ERP, company, docs)
        │
        ▼
app.py → build_documents_async()          [Agent Layer]
        │
        ├── create_job() → job_id         [State management]
        │
        ├── For each document:
        │     ├── ai_generator.build_document()   [Tool Layer]
        │     │     ├── Select provider (providers.py)
        │     │     ├── Inject ERP Data Caucus context (erp_rag.py)
        │     │     ├── Call AI provider API
        │     │     └── Return structured content
        │     │
        │     ├── word_generator.create_word_doc() OR
        │     └── excel_generator.create_excel_workbook()
        │
        └── Job status available at /api/job/<id>
                │
                └── User downloads at /api/download/<filename>
```

---

## 3. Module Design

### 3.1 Document Generator (`/app`)

**Purpose:** Core document generation wizard — accepts inputs, triggers async generation, provides download.

**UI Flow:**
1. User selects ERP system from sidebar (10 ERP + D365 CRM + D365 CCaaS)
2. User selects document types (individual or all 24)
3. User enters company name, company size, industry
4. System creates job → triggers async generation
5. UI polls `/api/job/<id>` for progress
6. Documents available for download individually or as ZIP

**Key Components:**

| Component | File | Purpose |
|---|---|---|
| Sidebar ERP selector | `templates/index.html` | Platform selection, ERP branding |
| Document type grid | `templates/index.html` | 24 doc types with pillar grouping |
| Generation form | `templates/index.html` | Company inputs, trigger button |
| Progress tracker | `templates/index.html` | Real-time job polling + display |
| Download manager | `templates/index.html` | Per-file + ZIP download |
| Build orchestrator | `tools/document_builder.py` | Job creation, async coordination |
| AI generator | `tools/ai_generator.py` | Prompt construction + provider call |
| Word generator | `tools/word_generator.py` | .docx output (python-docx) |
| Excel generator | `tools/excel_generator.py` | .xlsx output (openpyxl) |

**Supported Input Parameters:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `erp_system` | string | Yes | ERP platform name from `ERP_SYSTEMS` registry |
| `company_name` | string | Yes | Client company name, injected into all documents |
| `company_size` | enum | Yes | SME / Mid-Market / Enterprise / Global Enterprise |
| `industry` | enum | No | Sector for industry-specific content |
| `document_types` | array | Yes | List of doc type keys from `DOCUMENT_TYPES` |
| `custom_erp` | string | No | Free-text ERP name for unlisted platforms |

---

### 3.2 Intelligence Hub (`/intelligence`)

**Purpose:** Live ERP intelligence aggregation — vendor news, blueprints, case studies, integrations, support links.

**Sub-sections:**

| Section | Data Source | Description |
|---|---|---|
| Live Intel Ticker | Hardcoded + refreshable | Scrolling ERP news items per platform |
| Vendor Sites | `intelligence_vendor_sites` | Official vendor documentation links |
| Blueprints | `intelligence_blueprints` | Implementation methodology frameworks |
| Case Studies | `intelligence_case_studies` | Real-world ERP deployment examples |
| Integrations | `intelligence_integrations` | Per-platform integration ecosystem |
| Data Caucus Search | `corpus_search` | Full-text Qdrant vector search |
| OOB Configuration | `intelligence_oob` | Out-of-box configuration references |

**Key Routes:**

| Route | Method | Description |
|---|---|---|
| `/intelligence` | GET | Render Intelligence Hub page |
| `/api/intelligence/search` | POST | Search intelligence data |
| `/api/intelligence/oob/<erp>` | GET | OOB configuration for ERP |
| `/api/intelligence/blueprints` | GET | Implementation blueprints |
| `/api/intelligence/case-studies` | GET | Case studies |
| `/api/intelligence/integrations/<erp>` | GET | Integration ecosystem |
| `/api/corpus/search` | POST | ERP Data Caucus RAG search |

---

### 3.3 Security Access Hub (`/access`)

**Purpose:** Generate AI-powered security access reports for ERP platforms — SOD analysis, user access review, PAM audit, compliance evidence.

**Tab Design:**

| Tab | Report Type | AI Prompt Strategy |
|---|---|---|
| SOD Analysis | `sod` | Platform-specific SOD rules + Claude SOX/GDPR alignment |
| User Access Review | `access_review` | Periodic recertification best practices per platform |
| Privileged Access | `privileged_access` | PAM controls, admin account governance |
| Compliance Evidence | `compliance_evidence` | SOX CC6.1/CC8.1, PCAOB IT Controls, GDPR, ISO 27001 |
| Security Corpus | — | Direct Qdrant corpus search (no AI, instant) |

**SOD Analysis Design:**

```
User selects: ERP Platform + Scope + Company
        │
        ▼
POST /api/access/report
        │
        ├── Build SOD prompt with platform-specific rules
        │     (SAP GRC AC / D365 XDS / Oracle AAC / etc.)
        │
        ├── Query ERP Data Caucus for security context
        │     (rag_search, vendor=platform, category="sod")
        │
        ├── Call AI provider (claude-opus-4-8)
        │
        └── Return structured SOD report as JSON
```

**Compliance Evidence Pack Types:**

| Pack | Standards Covered |
|---|---|
| SOX ITGC CC6.1 | Logical access controls, access provisioning |
| SOX ITGC CC8.1 | Change management, system access changes |
| SOX ITGC CC7.1 | System operations, monitoring controls |
| PCAOB IT Controls | General IT controls for public company audits |
| GDPR ERP Controls | Art.15 (access rights), Art.17 (right to erasure) |
| ISO 27001 Annex A | A.9 Access Control, A.12 Operations Security |
| Full Pack | All of the above in a single report |

**Key Routes:**

| Route | Method | Description |
|---|---|---|
| `/access` | GET | Render Security Access Hub |
| `/api/access/report` | POST | Generate SOD/UAR/PAM/compliance report |
| `/api/access/corpus-search` | POST | Search security corpus |

---

### 3.4 ERP AI Agents Hub (`/erp-ai-agents`)

**Purpose:** Centralised reference for all ERP platform AI agents — capabilities, use cases, and live Data Caucus search.

**Platform Cards Design:**
- 9 cards in a 3-column grid
- Each card: platform icon, brand name, AI agent name, 2-line capability summary
- Click → opens full detail panel (capabilities list + use cases)
- Each card links to the ERP Platform Intelligence Selector below

**Detail Panel Content Per Platform:**

| Section | Content |
|---|---|
| AI Capabilities | 8 bullet-point capabilities specific to the AI agent |
| Key Use Cases | 3 real-world deployment scenarios with before/after |
| Data Caucus Button | Pre-fills search with platform AI agent query |

**Data Caucus Integration:**
```
User types query OR clicks shortcut
        │
        ▼
POST /api/erp-ai-agents/search
  { query, vendor (optional), top_k }
        │
        ▼
tools/erp_rag.py → rag_search()
  → Qdrant vector search on erp-knowledge collection
  → Returns top_k results with metadata
        │
        ▼
Rendered as result cards in UI
  (vendor, category, text content, tags)
```

**Key Routes:**

| Route | Method | Description |
|---|---|---|
| `/erp-ai-agents` | GET | Render ERP AI Agents Hub |
| `/api/erp-ai-agents/search` | POST | Query Data Caucus for AI agent knowledge |

---

### 3.5 ERP Migration Generator (`/migration`)

**Purpose:** Generate migration-specific documentation for legacy-to-cloud ERP transitions.

**Input Parameters:**

| Parameter | Description |
|---|---|
| Source ERP | Legacy system being migrated from |
| Target ERP | Cloud platform being migrated to |
| Company details | Name, size, industry |
| Migration scope | Modules, data entities, integrations |
| Migration approach | Big Bang / Phased / Parallel Run |

**Migration Document Types:**

| Document | Description |
|---|---|
| Migration Strategy & Plan | Approach, timeline, risk register, rollback strategy |
| Data Migration Specification | Source/target mapping, transformation rules, validation |
| Cutover Runbook | Go-live weekend step-by-step execution plan |
| Data Migration Templates | Per-entity Excel templates (COA, customers, vendors, items) |
| Technical Integration Map | Legacy-to-new integration inventory and redesign |

---

### 3.6 ERP Data Caucus

**Purpose:** Living vector knowledge base powering AI generation, intelligence search, and security reporting across all modules.

**Technology:** Qdrant embedded mode (no external server)  
**Collection:** `erp-knowledge`  
**Embedding Model:** Hardcoded similarity search (cosine)

**Entry Schema:**

```json
{
  "rule_ref": "SAP-SEC-001",
  "ai_query": "SAP S/4HANA Zero Trust architecture implementation",
  "category": "Security Architecture",
  "doc_types": "technical_spec,security_architecture",
  "module": "SAP S/4HANA Security",
  "severity": "high",
  "tags": ["zero-trust", "sap", "security", "iam"],
  "vendor": "SAP",
  "region": "Global",
  "text": "<full content>"
}
```

**Seeder Architecture:**

```
tools/erp_corpus/seeders/
  ├── sap.py                  SAP S/4HANA knowledge
  ├── oracle.py               Oracle Cloud ERP knowledge
  ├── microsoft.py            D365, Copilot, Power Platform
  ├── workday.py              Workday HCM & Finance
  ├── cloud_erp.py            Multi-platform cloud patterns
  ├── manufacturing_erp.py    Epicor, Infor, IFS
  ├── global_best_practices.py Cross-platform methodology
  └── erp_security.py         Security architecture (49 entries)
        ├── ERPZeroTrustSeeder
        ├── SAPSecuritySeeder
        ├── OracleSecuritySeeder
        ├── D365SecuritySeeder
        ├── WorkdaySecuritySeeder
        ├── NetSuiteSecuritySeeder
        ├── ManufacturingERPSecuritySeeder
        ├── ERPSecurityTestingSeeder
        ├── ERPComplianceSecuritySeeder
        └── ERPIncidentResponseSeeder
```

**CLI Usage:**
```bash
python tools/erp_corpus_builder.py --source seed-sap
python tools/erp_corpus_builder.py --source seed-security
python tools/erp_corpus_builder.py --source seed-all
```

---

## 4. AI Provider Design

### 4.1 Provider Router (`tools/providers.py`)

**Routing Logic:**

```python
TASK_ROUTING = {
    "copilot_d365":    "azure_openai",    # D365/Copilot documents
    "solution_routing": "openrouter",     # Solution recommendation
    "error_lookup":    "groq",            # Fast error KB lookup
    "rapid_analysis":  "cerebras",        # Quick analysis tasks
    "eu_compliance":   "mistral",         # GDPR/EU-focused content
    "web_search":      "perplexity",      # Live documentation search
    "large_doc":       "gemini",          # 1M token large documents
    "rag_enhanced":    "cohere",          # RAG-augmented generation
    "*":               "anthropic",       # Default — all other tasks
}
```

**Fallback Chain:**
```
Primary Provider → Anthropic (fallback) → Error response
```

### 4.2 Prompt Architecture

All AI prompts follow a 3-layer structure:

```
1. SYSTEM PROMPT
   - Role definition (Principal ERP Consultant/Architect/etc.)
   - Platform-specific context (ERP_SYSTEMS knowledge)
   - Output format instructions

2. ERP DATA CAUCUS INJECTION
   - Top-5 relevant corpus entries retrieved via RAG
   - Injected as "Knowledge Base Context" section

3. USER PROMPT
   - Document type specification
   - Company-specific parameters (name, size, industry)
   - Content requirements and structure
```

---

## 5. Data Model

### 5.1 ERP Systems Registry (`tools/document_builder.py`)

```python
ERP_SYSTEMS = [
  { name, icon, color, modules[], description, vendor_url },
  ...  # 12 platforms
]
```

### 5.2 Document Types Registry

```python
DOCUMENT_TYPES = {
  "consultation_report": {
    "name": "ERP Consultation Report",
    "pillar": 1,
    "output": "docx",
    "task_type": "*",
    "template": "consultation"
  },
  ...  # 24 types
}
```

### 5.3 Job State

```python
# In-memory job store (resets on container restart)
{
  "job_id": {
    "status": "in_progress | complete | error",
    "docs": [
      {"name": str, "file": str, "status": str}
    ],
    "created_at": float,
    "erp_system": str,
    "company_name": str
  }
}
```

> **Design Note:** Job state is in-memory and non-persistent. For production scale, migrate to Redis or Azure Cache.

---

## 6. Security Design

### 6.1 Request Filtering (applied to all routes)

```python
@app.before_request
def _security_filter():
    # 1. Block web-shell extension probes (.php, .asp, .jsp, etc.)
    # 2. Block path traversal patterns (../, %2e%2e, /etc/passwd)
    # 3. Block scanner user agents (sqlmap, nikto, burp, etc.)
    # 4. Enforce rate limit: 40 req / 60s per IP
```

### 6.2 Security Headers (applied to all responses)

| Header | Value |
|---|---|
| `Content-Security-Policy` | `default-src 'self'; script-src 'self' 'unsafe-inline'` |
| `X-Frame-Options` | `DENY` |
| `X-Content-Type-Options` | `nosniff` |
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` |
| `Referrer-Policy` | `strict-origin-when-cross-origin` |
| `X-XSS-Protection` | `1; mode=block` |
| `Permissions-Policy` | `geolocation=(), microphone=(), camera=()` |

### 6.3 Secret Management

| Secret | Storage | Access |
|---|---|---|
| AI Provider Keys | Azure Container Apps env vars | App runtime only |
| Flask Secret Key | Azure env var | App runtime only |
| ACR Credentials | GitHub Actions Secrets | CI/CD only |
| Azure Credentials | GitHub Actions Secrets | CI/CD only |

---

## 7. Deployment Architecture

### 7.1 CI/CD Pipeline

```
Developer pushes to main
        │
        ▼
GitHub Actions: .github/workflows/azure-deploy.yml
        │
        ├── Azure login (service principal)
        ├── ACR login (erpspecialistacr.azurecr.io)
        ├── Docker build + push (image:sha + image:latest)
        └── az containerapp update
              --image image:sha
              --set-env-vars [all secrets from GitHub Secrets]
        │
        ▼
Azure Container Apps
  Container: erp-specialist
  Resource Group: erp-rg
  Region: UK South
  Ingress: HTTPS only
  Port: 5000
        │
        └── Health check: /health → HTTP 200
```

### 7.2 Dockerfile Design

```
Base: python:3.11-slim
  → Copy requirements.txt
  → pip install (cached layer)
  → Copy application code
  → EXPOSE 5000
  → CMD: gunicorn app:app --bind 0.0.0.0:5000
```

### 7.3 Environment Variables

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | Primary AI provider |
| `FLASK_SECRET_KEY` | Yes | Session security |
| `AZURE_OPENAI_API_KEY` | Yes | D365/Copilot documents |
| `AZURE_OPENAI_ENDPOINT` | Yes | Azure OpenAI resource URL |
| `AZURE_OPENAI_DEPLOYMENT` | Yes | Deployment name (gpt-4o) |
| `OPENROUTER_API_KEY` | Yes | Multi-model routing |
| `RESEND_API_KEY` | No | Email delivery |
| `GROQ_API_KEY` | No | Fast inference |
| `MISTRAL_API_KEY` | No | EU compliance tasks |
| `GEMINI_API_KEY` | No | Large document analysis |
| `PERPLEXITY_API_KEY` | No | Live web search |
| `COHERE_API_KEY` | No | RAG-enhanced generation |
| `OUTPUT_DIR` | No | Temp file directory (default: .tmp) |
| `PORT` | No | Server port (default: 5000) |

---

## 8. UI/UX Design

### 8.1 Navigation Structure

```
Landing Page (/)
  └── Nav: Features · Tools · Methodology · ERP AI Agents · ERP Systems · Documents · How It Works · FAQ
         └── CTA → /app

App Pages (all share sidebar):
  Sidebar:
    ├── ERP Platform List (selectable, 12 platforms)
    └── Tools Nav:
          ├── 📄 Document Generator  → /app
          ├── 🔎 Intelligence Hub    → /intelligence
          ├── 🔐 Access              → /access
          ├── 🤖 ERP AI Agents       → /erp-ai-agents
          └── 🔀 ERP Migration       → /migration
```

### 8.2 Color System

| Section | Gradient | Use |
|---|---|---|
| Document Generator | `#0F1F3D → #1A3A72` | Primary dark navy |
| Intelligence Hub | `#4C1D95 → #7C3AED` | Purple |
| Security Access | `#0F766E → #14B8A6` | Teal |
| ERP AI Agents | `#1E3A5F → #2563EB` | Deep blue |
| Migration | `#B45309 → #F59E0B` | Amber |

### 8.3 Landing Page Structure

```
1. Hero — headline, CTA, badge pills
2. Live Intel Ticker — scrolling ERP news
3. Features — 6-feature grid
4. ERP Systems — 12 platform cards
5. Tools — Intelligence Hub, Error KB, Document Parser, Solution Recommender
6. Methodology — 4-pillar visual
7. ERP AI Agents (#erp-ai-agents) — 9-platform brand grid + ERP Platform Intel Selector
8. Documents — 24 doc types grid
9. Solution Docs — Pillar 3 D365/Copilot documents
10. How It Works — 3-step visual
11. FAQ
12. Footer
```

---

## 9. Review & Approval

| Role | Name | Signature | Date |
|---|---|---|---|
| Product Owner | CJ | | 2026-12-27 |
| Platform Architect | — | | |
| Security Review | — | | |
| QA Sign-off | — | | |

---

## 10. Document History

| Version | Date | Author | Changes |
|---|---|---|---|
| 1.0 | 2026-12-27 | Development Team | Initial FDD — Document Generator, Intelligence Hub, Security Access Hub, ERP AI Agents Hub, Migration Generator, Data Caucus, AI Provider design, security design, deployment architecture |
| 2.0 | 2026-12-27 | Development Team | Added ERP AI Agents Hub module design, Security Access Hub SOD/compliance detail, 10th AI provider (OpenRouter), email delivery module, updated all route tables and env var registry |

---

*ERP Implementation Specialist Platform · FDD v2.0 · 2026-12-27*
