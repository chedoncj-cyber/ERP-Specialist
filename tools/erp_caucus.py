"""
ERP Data Caucus v4 — AI Routing Layer

Parallel search + ERP-software-routed synthesis across 13 providers.
7-provider failover chain. Deduplication. In-memory caching.

Solution Flow:
  Step 1  — ERP system + topic identified from request
  Step 2  — OOB knowledge loaded from erp_oob_knowledge module
  Step 3  — get_healthy_providers() filters providers not in skip window
  Step 4  — LAYER 1: Parallel search: Perplexity + Tavily + Exa + GDELT fire simultaneously
  Step 5  — Results merged and deduplicated (first 60 chars lowercased)
  Step 6  — LAYER 2: ERP router selects synthesis provider priority from ERP_SYNTHESIS_MAP
  Step 7  — LAYER 3: First healthy synthesis provider synthesises merged results
  Step 8  — On failure: next provider in ERP chain tried automatically
  Step 9  — Synthesised content returned (and optionally streamed via SSE)
  Step 10 — Result cached in _CAUCUS_CACHE keyed by (erp, topic, modules_hash)
"""

import os
import re
import time
import hashlib
import requests
import threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError
from typing import Optional

from tools.provider_health import (
    get_healthy_providers, record_success, record_failure,
    classify_error, SKIP_WINDOW,
)

# ── ERP Synthesis Priority Map ────────────────────────────────────────────────
# Mirrors REGION_SYNTHESIS_MAP from CASS — routes by ERP vendor affinity.
# SAP → Mistral (EU/German), D365 → Azure OpenAI (Microsoft-native), etc.

ERP_SYNTHESIS_MAP: dict[str, list[str]] = {
    # SAP — EU/German → Mistral first, then reliable fallbacks
    "SAP S/4HANA":                                           ["mistral", "openrouter", "perplexity", "cohere", "gemini", "groq", "cerebras", "llm7"],
    # Microsoft Dynamics 365 — Azure OpenAI first (Microsoft-native), then OpenRouter/Perplexity
    "Microsoft Dynamics 365 F&O":                            ["azure_openai", "openrouter", "perplexity", "mistral", "cohere", "gemini", "groq", "cerebras", "llm7"],
    "Microsoft Dynamics 365 Business Central":               ["azure_openai", "openrouter", "perplexity", "mistral", "cohere", "gemini", "groq", "cerebras", "llm7"],
    "Microsoft Dynamics 365 CRM (Customer Engagement)":      ["azure_openai", "openrouter", "perplexity", "mistral", "cohere", "gemini", "groq", "cerebras", "llm7"],
    "Microsoft Dynamics 365 Contact Centre (CCaaS)":         ["azure_openai", "openrouter", "perplexity", "mistral", "cohere", "gemini", "groq", "cerebras", "llm7"],
    # Oracle — Gemini first, then OpenRouter/Perplexity
    "Oracle Fusion Cloud ERP":                               ["gemini", "openrouter", "perplexity", "cohere", "mistral", "groq", "cerebras", "llm7"],
    "Oracle NetSuite":                                       ["gemini", "openrouter", "perplexity", "groq", "cerebras", "cohere", "mistral", "llm7"],
    # Workday — Cerebras (speed) first, then OpenRouter
    "Workday":                                               ["cerebras", "openrouter", "perplexity", "groq", "gemini", "cohere", "mistral", "llm7"],
    # IFS — Nordic/EU → Mistral first
    "IFS Cloud":                                             ["mistral", "openrouter", "perplexity", "cohere", "groq", "cerebras", "gemini", "llm7"],
    # Sage — Cohere RAG strength for SME docs
    "Sage Intacct / Sage X3":                                ["cohere", "openrouter", "perplexity", "mistral", "groq", "cerebras", "gemini", "llm7"],
    # Epicor — Manufacturing focus → Groq (fast) first
    "Epicor ERP":                                            ["groq", "openrouter", "perplexity", "cerebras", "cohere", "mistral", "gemini", "llm7"],
    # Infor — Google Cloud partnership → Gemini first
    "Infor CloudSuite":                                      ["gemini", "openrouter", "perplexity", "cohere", "mistral", "groq", "cerebras", "llm7"],
    # Recommended additions
    "Unit4 ERP":                                             ["mistral", "openrouter", "perplexity", "cohere", "groq", "cerebras", "gemini", "llm7"],
    "Acumatica":                                             ["groq", "openrouter", "perplexity", "cerebras", "cohere", "mistral", "gemini", "llm7"],
    "SYSPRO":                                                ["cohere", "openrouter", "perplexity", "groq", "cerebras", "mistral", "gemini", "llm7"],
    "Odoo":                                                  ["groq", "openrouter", "perplexity", "cerebras", "cohere", "mistral", "gemini", "llm7"],
    "Deltek Vantagepoint":                                   ["cohere", "openrouter", "perplexity", "mistral", "groq", "cerebras", "gemini", "llm7"],
    "Netsmart myAvatar / Netsmart CareLogic":                ["groq", "openrouter", "perplexity", "cerebras", "cohere", "mistral", "gemini", "llm7"],
}

# Default chain for unknown ERPs — openrouter + perplexity early as reliable always-available fallbacks
_DEFAULT_CHAIN = ["openrouter", "perplexity", "mistral", "cohere", "gemini", "groq", "cerebras", "llm7"]

# ── In-memory cache ───────────────────────────────────────────────────────────
_CAUCUS_CACHE: dict[str, dict] = {}
_CACHE_TTL = 3600  # 1 hour
_cache_lock = threading.Lock()


def _cache_key(erp: str, topic: str, modules: list[str]) -> str:
    raw = f"{erp}::{topic}::{','.join(sorted(modules))}"
    return hashlib.md5(raw.encode()).hexdigest()


def _get_cached(key: str) -> Optional[dict]:
    with _cache_lock:
        entry = _CAUCUS_CACHE.get(key)
        if entry and (time.time() - entry["ts"]) < _CACHE_TTL:
            return entry["data"]
    return None


def _set_cached(key: str, data: dict):
    with _cache_lock:
        _CAUCUS_CACHE[key] = {"ts": time.time(), "data": data}


# ── Snippet Persistence ───────────────────────────────────────────────────────

_SNIPPETS_DIR = Path(os.environ.get("OUTPUT_DIR", ".tmp")) / "caucus_snippets"
_snippets_lock = threading.Lock()


def _save_rich_snippets(query: str, snippets: list[dict]):
    """Persist search snippets (text + URL + source) to disk under caucus_snippets/."""
    try:
        _SNIPPETS_DIR.mkdir(parents=True, exist_ok=True)
        # One file per day to keep it manageable
        import json as _json
        from datetime import date
        fname = _SNIPPETS_DIR / f"snippets_{date.today().isoformat()}.json"
        with _snippets_lock:
            existing = []
            if fname.exists():
                try:
                    existing = _json.loads(fname.read_text(encoding="utf-8"))
                except Exception:
                    existing = []
            # Deduplicate by URL before appending
            known_urls = {e.get("url", "") for e in existing if e.get("url")}
            new_entries = [
                {
                    "ts":    time.time(),
                    "query": query,
                    "text":  s.get("text", "")[:800],
                    "url":   s.get("url", ""),
                    "title": s.get("title", ""),
                    "source": s.get("source", ""),
                }
                for s in snippets
                if s.get("url") and s["url"] not in known_urls
            ]
            existing.extend(new_entries)
            # Cap at 5000 entries
            if len(existing) > 5000:
                existing = existing[-5000:]
            fname.write_text(_json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def load_stored_snippets_rich(erp_system: str = "", max_results: int = 100) -> list[dict]:
    """Return stored snippets optionally filtered by ERP system name."""
    import json as _json
    all_snippets = []
    if not _SNIPPETS_DIR.exists():
        return []
    for f in sorted(_SNIPPETS_DIR.glob("snippets_*.json"), reverse=True)[:7]:
        try:
            entries = _json.loads(f.read_text(encoding="utf-8"))
            all_snippets.extend(entries)
        except Exception:
            pass
    if erp_system:
        kw = erp_system.lower().split()[0]
        all_snippets = [s for s in all_snippets if kw in s.get("query", "").lower()
                        or kw in s.get("title", "").lower()]
    return all_snippets[-max_results:]


# ── ERP Platform Intelligence — Pillar Frameworks & AI Capabilities ───────────
# Source: official vendor documentation, Microsoft FastTrack, SAP RISE, Oracle Lift, etc.
# Used by: AI Copilot Guide generation, Intelligence Hub, sidebar info panel

ERP_PLATFORM_INTELLIGENCE: dict[str, dict] = {
    "Microsoft Dynamics 365 F&O": {
        "framework": "Six Pillars of the Intelligent Platform",
        "vendor_framing": "Microsoft's official framing — used heavily by FastTrack partners and in implementation methodology",
        "pillars": [
            {"name": "Finance & Operations",       "desc": "Core financials, GL, AP/AR, Fixed Assets, Budgeting, Cost Management, Cash & Bank Management"},
            {"name": "Procurement and Sourcing",   "desc": "Strategic sourcing, vendor management, purchase orders, contracts, supplier collaboration"},
            {"name": "Supply Chain Intelligence",  "desc": "Inventory, procurement, warehouse management, manufacturing execution, IoT integration"},
            {"name": "Manufacturing",              "desc": "Production control, MRP/MPS, quality management, shop floor control, batch orders"},
            {"name": "Field Service & Assets",     "desc": "Work orders, predictive maintenance, IoT-connected asset management, mobile field workers"},
            {"name": "People & Commerce",          "desc": "HR, payroll, talent management, Retail & Commerce, D2C/B2B, Power Platform"},
        ],
        "ai_layer": "Microsoft Copilot woven through all six pillars — Copilot in Finance, Copilot in Supply Chain, Sales Copilot, Field Service Copilot",
        "ai_brand": "Microsoft Copilot",
        "ai_capabilities": [
            "Natural language queries across Finance, Sales & Supply Chain",
            "Draft emails and proposals contextually within D365",
            "Predict demand, flag anomalies, suggest reorder points",
            "Autonomous agents via Copilot Studio (no-code/low-code)",
            "Meeting summaries and action items via Teams integration",
            "Copilot in Finance: account reconciliation suggestions",
            "Copilot in Supply Chain: disruption prediction & mitigation",
            "AI-generated account summaries in Sales",
        ],
    },
    "Microsoft Dynamics 365 Business Central": {
        "framework": "Unified Business Management Platform",
        "vendor_framing": "Microsoft FastTrack for Business Central — single unified ERP for mid-market companies",
        "pillars": [
            {"name": "Financial Management",   "desc": "GL, AP/AR, cash management, bank reconciliation, cost accounting, multi-currency"},
            {"name": "Purchasing & Procurement","desc": "Purchase orders, vendor invoices, requisitions, approval workflows, three-way matching"},
            {"name": "Sales & Order Management","desc": "Quotes, orders, shipping, returns, customer management, pricing"},
            {"name": "Inventory & Warehouse",  "desc": "Stock control, bin management, item tracking, cycle counting, lot/serial tracking"},
            {"name": "Manufacturing",          "desc": "BOM, routing, production orders, capacity planning, MRP, agile manufacturing"},
            {"name": "Projects & Service",     "desc": "Job costing, resource management, service orders, fixed assets, HR"},
        ],
        "ai_layer": "Copilot for Business Central — embedded at the point of work in finance, sales and inventory",
        "ai_brand": "Microsoft Copilot for Business Central",
        "ai_capabilities": [
            "Copilot-generated sales order lines from email or file attachment",
            "AI marketing text generation for item descriptions",
            "Bank reconciliation AI suggestions",
            "Inventory forecasting and demand signals",
            "Cash flow forecasting with AI predictions",
            "Smart document summarisation and intelligent search",
        ],
    },
    "Microsoft Dynamics 365 CRM (Customer Engagement)": {
        "framework": "Customer Engagement Platform — Five Pillars",
        "vendor_framing": "Microsoft Dynamics 365 Customer Engagement — official Microsoft CRM platform for sales, service and marketing",
        "pillars": [
            {"name": "Sales",               "desc": "Pipeline, opportunities, CPQ, AI lead scoring, Sales Copilot, revenue forecasting"},
            {"name": "Customer Service",    "desc": "Case management, omnichannel, Copilot Agent Assist, knowledge base management"},
            {"name": "Customer Insights",   "desc": "Unified customer profiles (CDP), real-time segments, predictive analytics"},
            {"name": "Marketing",           "desc": "Journey orchestration, email, SMS, event management, Copilot content generation"},
            {"name": "Field Service",       "desc": "Work orders, intelligent scheduling, IoT alerts, mobile technician app"},
        ],
        "ai_layer": "Microsoft Copilot for Sales & Customer Service — autonomous agents, real-time assist, generative content",
        "ai_brand": "Microsoft Copilot for Sales & Service",
        "ai_capabilities": [
            "AI-generated account summaries in D365 Sales",
            "Copilot Agent Assist — real-time service suggestions during cases",
            "Autonomous AI agents built in Copilot Studio",
            "Opportunity scoring and pipeline forecasting",
            "AI email drafts from CRM context",
            "Customer sentiment analysis and churn prediction",
        ],
    },
    "Microsoft Dynamics 365 Contact Centre (CCaaS)": {
        "framework": "AI-First Contact Centre Platform",
        "vendor_framing": "Microsoft Dynamics 365 Contact Center — cloud-native CCaaS built on Azure Communication Services and Copilot",
        "pillars": [
            {"name": "Omnichannel Routing",   "desc": "Voice, chat, email, social — unified AI-driven intelligent routing"},
            {"name": "AI Agent Assist",       "desc": "Real-time Copilot suggestions for agents during live customer interactions"},
            {"name": "Autonomous Bots",       "desc": "Self-service AI agents handling end-to-end interactions without human involvement"},
            {"name": "Quality & Compliance",  "desc": "Call recording, transcription, QA scoring, regulatory compliance and analytics"},
            {"name": "Supervisor Analytics",  "desc": "Real-time dashboards, sentiment, adherence, CSAT, operational KPIs"},
        ],
        "ai_layer": "Copilot AI embedded throughout — Agent Assist, autonomous bots, sentiment analysis, post-call summaries",
        "ai_brand": "Copilot for Dynamics 365 Contact Centre",
        "ai_capabilities": [
            "Real-time agent guidance and suggestions during live calls",
            "Autonomous customer self-service agents",
            "Sentiment analysis and automatic escalation triggers",
            "AI-generated post-call summaries and action items",
            "Intelligent IVR with natural language understanding",
            "Quality scoring automation and compliance monitoring",
        ],
    },
    "SAP S/4HANA": {
        "framework": "RISE with SAP / Clean Core",
        "vendor_framing": "SAP's transformation framework — cloud ERP with Clean Core principle to minimise customisation debt",
        "pillars": [
            {"name": "Finance",        "desc": "Financial accounting, management accounting, treasury, group reporting, revenue recognition"},
            {"name": "Supply Chain",   "desc": "Inventory management, materials management, production planning, logistics execution"},
            {"name": "Procurement",    "desc": "Strategic sourcing, operational procurement, supplier management, contract management"},
            {"name": "Manufacturing",  "desc": "Discrete, process and repetitive manufacturing; quality management; plant maintenance"},
            {"name": "Human Resources","desc": "Core HR, payroll, talent management, workforce analytics (via SAP SuccessFactors)"},
        ],
        "ai_layer": "SAP Joule — generative AI copilot across S/4HANA and SuccessFactors, powered by SAP Business Technology Platform",
        "ai_brand": "SAP Joule",
        "ai_capabilities": [
            "Natural language copilot across SAP S/4HANA and SuccessFactors",
            "Predictive analytics on HANA in-memory platform",
            "Generative AI embedded in SAP Business Technology Platform (BTP)",
            "Intelligent document processing and OCR for invoices",
            "AI-driven cash flow forecasting and payment prediction",
            "Process automation via SAP Build Process Automation",
            "Skills-based talent matching in SuccessFactors",
        ],
    },
    "Oracle Fusion Cloud ERP": {
        "framework": "Oracle Fusion Cloud — Six Pillars",
        "vendor_framing": "Oracle Cloud Lift / OUM — Oracle's unified cloud ERP covering finance, procurement, projects, risk, SCM and HCM",
        "pillars": [
            {"name": "Financials",     "desc": "GL, AP/AR, cash management, fixed assets, revenue management, financial consolidation"},
            {"name": "Procurement",    "desc": "Strategic sourcing, supplier qualification, operational purchasing, self-service procurement"},
            {"name": "Projects",       "desc": "Project costing, billing, revenue recognition, resource management"},
            {"name": "Risk Management","desc": "Controls monitoring, financial compliance, audit management, access governance"},
            {"name": "SCM",            "desc": "Inventory, order management, manufacturing, planning, logistics execution"},
            {"name": "HCM",            "desc": "Core HR, payroll, talent management, workforce management, learning"},
        ],
        "ai_layer": "Oracle AI & Autonomous Cloud — self-patching, self-tuning, embedded ML across all Fusion modules",
        "ai_brand": "Oracle AI & Autonomous Cloud",
        "ai_capabilities": [
            "Autonomous Finance — self-patching, self-tuning, self-securing database",
            "AI-suggested journal entries and automated period-close",
            "Fraud detection and expense anomaly identification",
            "Intelligent AP invoice recognition and automation",
            "Predictive workforce analytics and attrition modelling",
            "AI-assisted sourcing and supplier risk scoring",
        ],
    },
    "Salesforce": {
        "framework": "Customer 360 Platform — Five Pillars",
        "vendor_framing": "Salesforce Customer 360 — unified platform connecting sales, service, marketing, commerce and analytics",
        "pillars": [
            {"name": "Sales",      "desc": "Pipeline, opportunity scoring, CPQ, revenue intelligence, Sales Cloud"},
            {"name": "Service",    "desc": "Case management, omnichannel routing, field service, self-service portals"},
            {"name": "Marketing",  "desc": "Journey builder, account-based marketing, personalisation, Marketing Cloud"},
            {"name": "Commerce",   "desc": "B2B/B2C storefronts, order management, subscriptions, Commerce Cloud"},
            {"name": "Analytics",  "desc": "CRM Analytics, Tableau, revenue intelligence, pipeline forecasting"},
        ],
        "ai_layer": "Einstein AI and Agentforce — predictive scoring, generative CRM, autonomous sales and service agents",
        "ai_brand": "Einstein AI & Agentforce",
        "ai_capabilities": [
            "Einstein Copilot — conversational AI across Sales, Service and Commerce",
            "Agentforce — autonomous AI agents for sales prospecting and service triage",
            "Predictive lead and opportunity scoring",
            "Generative CRM summaries, email drafts and call transcription",
            "Einstein Forecasting — AI-driven pipeline and revenue prediction",
            "Einstein Bots — intelligent self-service conversational agents",
        ],
    },
    "Oracle NetSuite": {
        "framework": "Unified Business Platform — Four Pillars",
        "vendor_framing": "SuiteSuccess — NetSuite's cloud ERP for mid-market companies with industry-specific editions",
        "pillars": [
            {"name": "Financials",        "desc": "Accounting, AP/AR, fixed assets, multi-currency, revenue recognition, consolidation"},
            {"name": "Operations",        "desc": "Inventory, supply chain, procurement, warehouse management, manufacturing"},
            {"name": "Commerce",          "desc": "SuiteCommerce — unified B2B/B2C e-commerce, POS, order management"},
            {"name": "Human Resources",   "desc": "SuitePeople — HR, payroll, performance management, workforce analytics"},
        ],
        "ai_layer": "NetSuite AI — intelligent document processing, anomaly detection, demand forecasting embedded across modules",
        "ai_brand": "NetSuite AI",
        "ai_capabilities": [
            "Intelligent bill and receipt capture automation",
            "Anomaly detection flagging unusual transactions and spend",
            "Text Enhance — AI-generated descriptions for items and records",
            "Cash flow forecasting with ML-driven prediction models",
            "AI-powered demand planning for inventory optimisation",
            "Automated expense report processing and policy enforcement",
        ],
    },
    "Workday": {
        "framework": "Power of One Architecture — Three Pillars",
        "vendor_framing": "Workday Deployment Methodology (WDM) — single system for finance and HR built on a unified data model",
        "pillars": [
            {"name": "Finance",    "desc": "Financial management, accounting, planning and analysis, revenue management, expenses"},
            {"name": "HR",         "desc": "Core HCM, payroll, benefits, talent acquisition, learning, compensation, DEI analytics"},
            {"name": "Planning",   "desc": "Workday Adaptive Planning — financial, workforce, operational and scenario modelling"},
        ],
        "ai_layer": "Workday AI & ML — workforce intelligence, skills matching, anomaly detection embedded throughout finance and HR",
        "ai_brand": "Workday AI & ML",
        "ai_capabilities": [
            "Workforce planning predictions and headcount modelling",
            "Skills Cloud — AI-driven skills intelligence and talent marketplace",
            "Payroll anomaly detection and compliance monitoring",
            "Workday Assistant — conversational AI for HR and Finance queries",
            "Predictive attrition and retention analytics",
            "Generative AI for job descriptions and performance reviews",
        ],
    },
    "Infor CloudSuite": {
        "framework": "Industry-Specific Suites (varies by vertical)",
        "vendor_framing": "Infor Implementation Methodology (IIM) — industry-specific cloud ERP with deep vertical process knowledge",
        "pillars": [
            {"name": "Industrial Manufacturing","desc": "CloudSuite Industrial — discrete and process manufacturers; Infor LN"},
            {"name": "Healthcare",             "desc": "Financial management, supply chain, HR for health systems"},
            {"name": "Distribution",           "desc": "Inventory, warehouse, transportation, 3PL management"},
            {"name": "Food & Beverage",        "desc": "Recipe management, compliance, lot traceability, quality management"},
            {"name": "Fashion & Retail",       "desc": "PLM, demand planning, omnichannel, supplier collaboration"},
        ],
        "ai_layer": "Infor Coleman AI — embedded intelligence across CloudSuite with NLP, predictive maintenance and demand forecasting",
        "ai_brand": "Infor Coleman AI",
        "ai_capabilities": [
            "Coleman AI embedded intelligence across all CloudSuite apps",
            "Predictive maintenance for industrial assets and equipment",
            "AI-driven demand forecasting for manufacturing and distribution",
            "Natural language querying across ERP data via Coleman NLP",
            "Quality control anomaly detection in F&B and manufacturing",
            "Infor Birst embedded analytics with ML-powered insights",
        ],
    },
    "Epicor ERP": {
        "framework": "Manufacturing Excellence — Five Pillars",
        "vendor_framing": "Epicor Signature — cloud ERP purpose-built for manufacturers, distributors and retailers",
        "pillars": [
            {"name": "Finance",       "desc": "Financial management, multi-company accounting, cash management, project accounting"},
            {"name": "Manufacturing", "desc": "MES integration, job costing, production management, MRP/MPS, shop floor"},
            {"name": "Supply Chain",  "desc": "Procurement, inventory, supplier management, demand planning, WMS"},
            {"name": "HR",            "desc": "HR, payroll, time and attendance, expense management, workforce analytics"},
            {"name": "Analytics",     "desc": "Epicor Data Analytics — embedded BI, operational dashboards, KPI monitoring"},
        ],
        "ai_layer": "Epicor AI & Automation — Kinetic AI for production scheduling, predictive maintenance and intelligent procurement",
        "ai_brand": "Epicor AI & Automation (Kinetic AI)",
        "ai_capabilities": [
            "Kinetic AI for production scheduling and capacity planning",
            "AI-assisted purchase order management and supplier recommendations",
            "Automated invoice processing and three-way matching",
            "Predictive maintenance from machine sensor data",
            "Demand sensing and AI-driven inventory replenishment",
            "Smart natural language search across all ERP data",
        ],
    },
    "IFS Cloud": {
        "framework": "Asset & Service-Centric ERP — Six Pillars",
        "vendor_framing": "IFS Accelerated Value Program (AVP) — purpose-built for asset-intensive and field service industries",
        "pillars": [
            {"name": "Finance",           "desc": "Financial management, AP/AR, treasury, cost accounting, project accounting"},
            {"name": "EAM",               "desc": "Enterprise Asset Management — full asset lifecycle, IoT integration, compliance"},
            {"name": "FSM",               "desc": "Field Service Management — work orders, scheduling, mobile technicians, contracts"},
            {"name": "Manufacturing",     "desc": "Discrete, process and ETO/MTO manufacturing; quality management"},
            {"name": "Supply Chain",      "desc": "Procurement, inventory, demand planning, order management, WMS/TMS"},
            {"name": "HCM",               "desc": "HR, payroll, time and attendance, project resource management"},
        ],
        "ai_layer": "IFS.ai — embedded AI across EAM, FSM and manufacturing with predictive maintenance and scheduling optimisation",
        "ai_brand": "IFS.ai",
        "ai_capabilities": [
            "Predictive maintenance from IoT and sensor data streams",
            "AI-powered field service scheduling optimisation",
            "Intelligent demand forecasting for supply chain",
            "Document understanding and automated data extraction",
            "AI-driven quality inspection and anomaly detection",
            "IFS.ai embedded intelligence across all modules",
        ],
    },
}

# ── Official vendor site map — used by update queries ─────────────────────────

ERP_OFFICIAL_SITES = {
    "SAP S/4HANA":                                      "site:help.sap.com OR site:community.sap.com OR site:news.sap.com",
    "Microsoft Dynamics 365 F&O":                       "site:learn.microsoft.com OR site:docs.microsoft.com OR site:techcommunity.microsoft.com",
    "Microsoft Dynamics 365 Business Central":          "site:learn.microsoft.com OR site:docs.microsoft.com OR site:techcommunity.microsoft.com",
    "Microsoft Dynamics 365 CRM (Customer Engagement)":"site:learn.microsoft.com OR site:docs.microsoft.com OR site:techcommunity.microsoft.com",
    "Microsoft Dynamics 365 Contact Centre (CCaaS)":   "site:learn.microsoft.com OR site:docs.microsoft.com OR site:techcommunity.microsoft.com",
    "Oracle Fusion Cloud ERP":                          "site:docs.oracle.com OR site:community.oracle.com OR site:blogs.oracle.com",
    "Workday":                                          "site:community.workday.com OR site:blog.workday.com OR site:workday.com/en-us/resources",
    "Oracle NetSuite":                                  "site:netsuite.com OR site:docs.oracle.com OR site:community.oracle.com",
    "Infor CloudSuite":                                 "site:infor.com OR site:community.infor.com",
    "Epicor ERP":                                       "site:epicor.com OR site:community.epicor.com",
    "Sage Intacct / Sage X3":                           "site:sage.com OR site:community.sage.com",
    "IFS Cloud":                                        "site:ifs.com OR site:community.ifs.com",
    "Oracle JD Edwards EnterpriseOne":                  "site:docs.oracle.com/en/applications/jd-edwards OR site:community.oracle.com",
    "Oracle PeopleSoft":                                "site:docs.oracle.com/en/applications/peoplesoft OR site:community.oracle.com",
    "SAP Business One":                                 "site:help.sap.com/docs/SAP_BUSINESS_ONE OR site:community.sap.com/topics/business-one",
    "Microsoft Dynamics GP (Great Plains)":             "site:learn.microsoft.com/en-us/dynamics-gp OR site:community.dynamics.com/gp",
    "Zoho ERP (Zoho Books / Zoho One)":                "site:help.zoho.com OR site:www.zoho.com/books/kb",
}


# ── Support Ticket Links (official vendor portals) ────────────────────────────

ERP_SUPPORT_LINKS: dict[str, dict] = {
    "SAP S/4HANA": {
        "primary": {
            "label": "SAP for Me — Raise Incident",
            "url": "https://me.sap.com/createincident",
            "description": "Official SAP support portal (SAP for Me). Requires S-User ID.",
        },
        "secondary": [
            {"label": "SAP Support Launchpad (Legacy)", "url": "https://launchpad.support.sap.com"},
            {"label": "SAP Community Forums", "url": "https://community.sap.com"},
            {"label": "SAP Help Portal", "url": "https://help.sap.com"},
            {"label": "SAP Best Practices Explorer", "url": "https://go.support.sap.com/bestpractices/"},
        ],
        "sla_note": "Priority 1 (Very High) — 1-hour initial response. Priority 2 (High) — 4 hours.",
    },
    "Microsoft Dynamics 365 F&O": {
        "primary": {
            "label": "Lifecycle Services (LCS) — Support Ticket",
            "url": "https://lcs.dynamics.com",
            "description": "Create a support request via LCS → Support → Submit incident. Requires Azure AD sign-in.",
        },
        "secondary": [
            {"label": "Microsoft 365 Admin Center", "url": "https://admin.microsoft.com"},
            {"label": "Power Platform Admin Center", "url": "https://admin.powerplatform.microsoft.com"},
            {"label": "D365 F&O Docs", "url": "https://learn.microsoft.com/en-us/dynamics365/finance/"},
            {"label": "Tech Community Forum", "url": "https://techcommunity.microsoft.com/t5/dynamics-365/ct-p/Dynamics365"},
        ],
        "sla_note": "Severity A (Critical) — 1-hour response with active Microsoft account support plan.",
    },
    "Microsoft Dynamics 365 Business Central": {
        "primary": {
            "label": "Microsoft 365 Admin Center — New Support Request",
            "url": "https://admin.microsoft.com",
            "description": "Sign in → Support → New Support Request. Partners can also use Partner Center.",
        },
        "secondary": [
            {"label": "Partner Center Support", "url": "https://partner.microsoft.com/en-us/support"},
            {"label": "Business Central Docs", "url": "https://learn.microsoft.com/en-us/dynamics365/business-central/"},
            {"label": "BC Tech Community", "url": "https://techcommunity.microsoft.com/t5/dynamics-365-business-central/ct-p/Dynamics365BusinessCentral"},
        ],
        "sla_note": "Severity A (Critical) — 1-hour response. Business hours response for lower severities.",
    },
    "Microsoft Dynamics 365 CRM (Customer Engagement)": {
        "primary": {
            "label": "Power Platform Admin Center — Help + Support",
            "url": "https://admin.powerplatform.microsoft.com",
            "description": "Navigate to Help + Support → New Support Request. Requires admin role.",
        },
        "secondary": [
            {"label": "Microsoft 365 Admin Center", "url": "https://admin.microsoft.com"},
            {"label": "D365 CE Docs", "url": "https://learn.microsoft.com/en-us/dynamics365/customerengagement/on-premises/overview"},
            {"label": "Power Platform Community", "url": "https://powerusers.microsoft.com"},
        ],
        "sla_note": "Severity A — 1-hour initial response under Unified/Premier support plans.",
    },
    "Microsoft Dynamics 365 Contact Centre (CCaaS)": {
        "primary": {
            "label": "Power Platform Admin Center — Help + Support",
            "url": "https://admin.powerplatform.microsoft.com",
            "description": "Help + Support → New Support Request. For CCaaS / Contact Centre issues.",
        },
        "secondary": [
            {"label": "Microsoft 365 Admin Center", "url": "https://admin.microsoft.com"},
            {"label": "Contact Centre Docs", "url": "https://learn.microsoft.com/en-us/dynamics365/contact-center/"},
            {"label": "D365 Community Forum", "url": "https://techcommunity.microsoft.com/t5/dynamics-365/ct-p/Dynamics365"},
        ],
        "sla_note": "Severity A — 1-hour initial response under Unified/Premier support plans.",
    },
    "Oracle Fusion Cloud ERP": {
        "primary": {
            "label": "My Oracle Support (MOS) — Create Service Request",
            "url": "https://support.oracle.com",
            "description": "My Oracle Support portal. Navigate to Service Requests → Create SR. Requires Oracle SSO.",
        },
        "secondary": [
            {"label": "Oracle Cloud Console", "url": "https://cloud.oracle.com"},
            {"label": "Oracle Docs", "url": "https://docs.oracle.com/en/cloud/saas/financials/index.html"},
            {"label": "Oracle Community", "url": "https://community.oracle.com"},
            {"label": "Oracle Cloud Readiness", "url": "https://www.oracle.com/webfolder/technetwork/tutorials/obe/fmw/oel/cloud/index.html"},
        ],
        "sla_note": "Severity 1 (Critical) — 1-hour response. Oracle Cloud Premier Support included.",
    },
    "Workday": {
        "primary": {
            "label": "Workday Community — Raise a Support Case",
            "url": "https://community.workday.com",
            "description": "Sign in to Workday Community → Support → Create Case. Requires Workday tenant credentials.",
        },
        "secondary": [
            {"label": "Workday Support Homepage", "url": "https://www.workday.com/en-us/services/workday-support.html"},
            {"label": "Workday Docs", "url": "https://doc.workday.com"},
            {"label": "Workday Status Page", "url": "https://status.workday.com"},
        ],
        "sla_note": "Severity 1 (Production down) — 1-hour response. Named contacts required for case creation.",
    },
    "Oracle NetSuite": {
        "primary": {
            "label": "NetSuite Help Center — Raise a Case",
            "url": "https://netsuite.custhelp.com",
            "description": "NetSuite Customer Support portal. Log in → Ask a Question / New Case. Requires NetSuite login.",
        },
        "secondary": [
            {"label": "My Oracle Support (MOS)", "url": "https://support.oracle.com"},
            {"label": "NetSuite SuiteAnswers", "url": "https://suiteanswers.custhelp.com"},
            {"label": "NetSuite Community", "url": "https://community.oracle.com/customerconnect/categories/netsuite"},
            {"label": "NetSuite Docs", "url": "https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/index.htm"},
        ],
        "sla_note": "Severity 1 (Critical) — 1-hour response under Standard, Premium or Basic plans.",
    },
    "Infor CloudSuite": {
        "primary": {
            "label": "Infor Support Portal — Create Case",
            "url": "https://support.infor.com",
            "description": "Infor Support (formerly Xtreme). Sign in → Create Case. Requires Infor login.",
        },
        "secondary": [
            {"label": "Infor Community", "url": "https://community.infor.com"},
            {"label": "Infor Docs", "url": "https://docs.infor.com"},
            {"label": "Infor Status Page", "url": "https://status.infor.com"},
        ],
        "sla_note": "Severity 1 — 2-hour response. Business Critical support available 24/7.",
    },
    "Epicor ERP": {
        "primary": {
            "label": "Epicor Customer Success Center — Submit Case",
            "url": "https://epicor.custhelp.com",
            "description": "Epicor ERP support portal. Log in → Ask a Question / New Case.",
        },
        "secondary": [
            {"label": "Epicor Support Page", "url": "https://www.epicor.com/en-us/services/support/"},
            {"label": "Epicor Community", "url": "https://community.epicor.com"},
            {"label": "Epicor Docs", "url": "https://docs.epicor.com"},
            {"label": "Epicor Status Page", "url": "https://status.epicor.com"},
        ],
        "sla_note": "Severity 1 (System down) — 2-hour response. EpicCare support plans required.",
    },
    "Sage Intacct / Sage X3": {
        "primary": {
            "label": "Sage Intacct Support — Create Case",
            "url": "https://support.intacct.com",
            "description": "Sage Intacct customer support portal. Log in with your Intacct credentials.",
        },
        "secondary": [
            {"label": "Sage General Support", "url": "https://www.sage.com/en-us/support/"},
            {"label": "Sage City Community", "url": "https://www.sagecity.com"},
            {"label": "Sage Intacct Docs", "url": "https://www.intacct.com/ia/docs/en_US/help_action/Sage_Intacct_Online_Help.htm"},
            {"label": "Sage X3 Support", "url": "https://www.sage.com/en-us/products/sage-x3/support/"},
        ],
        "sla_note": "Severity 1 (Critical) — 2-hour response. Platinum support 24/7.",
    },
    "IFS Cloud": {
        "primary": {
            "label": "IFS Support Portal — Raise a Case",
            "url": "https://support.ifs.com",
            "description": "IFS Customer Portal. Create a support case with priority, component, and description.",
        },
        "secondary": [
            {"label": "IFS Community", "url": "https://community.ifs.com"},
            {"label": "IFS Docs", "url": "https://docs.ifs.com"},
            {"label": "IFS Academy", "url": "https://academy.ifs.com"},
            {"label": "IFS Status Page", "url": "https://status.ifs.com"},
        ],
        "sla_note": "Severity 1 (Critical) — 1-hour response. Requires active IFS maintenance contract.",
    },
    "Oracle JD Edwards EnterpriseOne": {
        "primary": {
            "label": "My Oracle Support (MOS) — Create Service Request",
            "url": "https://support.oracle.com",
            "description": "My Oracle Support portal. Navigate to Service Requests → Create SR. Requires Oracle SSO.",
        },
        "secondary": [
            {"label": "JDE World / EnterpriseOne Community", "url": "https://community.oracle.com/customerconnect/categories/oracle-jd-edwards"},
            {"label": "JDE Docs", "url": "https://docs.oracle.com/en/applications/jd-edwards/"},
            {"label": "Oracle Cloud Console", "url": "https://cloud.oracle.com"},
        ],
        "sla_note": "Severity 1 (Critical) — 1-hour response under Oracle Premier Support.",
    },
    "Oracle PeopleSoft": {
        "primary": {
            "label": "My Oracle Support (MOS) — Create Service Request",
            "url": "https://support.oracle.com",
            "description": "My Oracle Support portal. Navigate to Service Requests → Create SR.",
        },
        "secondary": [
            {"label": "PeopleSoft Community", "url": "https://community.oracle.com/customerconnect/categories/oracle-peoplesoft"},
            {"label": "PeopleSoft Docs", "url": "https://docs.oracle.com/en/applications/peoplesoft/"},
            {"label": "PeopleSoft Update Manager", "url": "https://support.oracle.com"},
        ],
        "sla_note": "Severity 1 (Critical) — 1-hour response under Oracle Premier Support.",
    },
    "SAP Business One": {
        "primary": {
            "label": "SAP for Me — Raise Incident",
            "url": "https://me.sap.com/createincident",
            "description": "SAP for Me portal (same as S/4HANA). Requires S-User ID. Select product: SAP Business One.",
        },
        "secondary": [
            {"label": "SAP Business One Community", "url": "https://community.sap.com/topics/business-one"},
            {"label": "SAP B1 Help Portal", "url": "https://help.sap.com/docs/SAP_BUSINESS_ONE"},
            {"label": "SAP Partner Portal", "url": "https://partneredge.sap.com"},
        ],
        "sla_note": "Priority 1 (Very High) — 1-hour response. Ticket raised through partner if implementation partner manages support.",
    },
    "Microsoft Dynamics GP (Great Plains)": {
        "primary": {
            "label": "Microsoft 365 Admin Center — New Support Request",
            "url": "https://admin.microsoft.com",
            "description": "Sign in → Support → New Support Request. Select Dynamics GP as the product.",
        },
        "secondary": [
            {"label": "Dynamics GP Community Forum", "url": "https://community.dynamics.com/gp"},
            {"label": "GP Docs (Microsoft Learn)", "url": "https://learn.microsoft.com/en-us/dynamics-gp/"},
            {"label": "Partner Center Support", "url": "https://partner.microsoft.com/en-us/support"},
        ],
        "sla_note": "Note: Microsoft Dynamics GP mainstream support ended April 2029 (extended to 2031). Raise via admin.microsoft.com or partner.",
    },
    "Zoho ERP (Zoho Books / Zoho One)": {
        "primary": {
            "label": "Zoho Support — Raise a Ticket",
            "url": "https://support.zoho.com/portal/zohoone/newticket",
            "description": "Zoho Support portal. Select the product (Zoho Books, Zoho Inventory, etc.) and submit a ticket.",
        },
        "secondary": [
            {"label": "Zoho Help Centre", "url": "https://help.zoho.com"},
            {"label": "Zoho Community", "url": "https://help.zoho.com/portal/en/community"},
            {"label": "Zoho Books Help", "url": "https://www.zoho.com/books/kb/"},
            {"label": "Zoho Status Page", "url": "https://status.zoho.com"},
        ],
        "sla_note": "Response within 24 hours (Standard) or 8 hours (Premium plan).",
    },
}


def get_erp_support_links(erp_system: str = "") -> dict | list:
    """Return support ticket links for one ERP or all if no system specified."""
    if erp_system and erp_system in ERP_SUPPORT_LINKS:
        return ERP_SUPPORT_LINKS[erp_system]
    if erp_system:
        # partial match
        for key, val in ERP_SUPPORT_LINKS.items():
            if erp_system.lower() in key.lower():
                return val
    return ERP_SUPPORT_LINKS


# ── Vendor Blueprint / Case Study Sites ───────────────────────────────────────

ERP_BLUEPRINT_SITES: dict[str, dict] = {
    "SAP S/4HANA": {
        "blueprints": "https://go.support.sap.com/bestpractices/",
        "case_studies": "https://www.sap.com/about/customer-stories.html",
        "solution_explorer": "https://go.support.sap.com/solutionexplorer/",
        "site_operators": "site:sap.com/documents OR site:sap.com/about/customer-stories OR site:go.support.sap.com/bestpractices",
    },
    "Microsoft Dynamics 365 F&O": {
        "blueprints": "https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/fin-ops/get-started/",
        "case_studies": "https://customers.microsoft.com/en-us/search?sq=%22Dynamics+365%22&ff=&p=0&so=story_publish_date%20desc",
        "solution_explorer": "https://learn.microsoft.com/en-us/dynamics365/guidance/",
        "site_operators": "site:customers.microsoft.com OR site:learn.microsoft.com/en-us/dynamics365/guidance",
    },
    "Microsoft Dynamics 365 Business Central": {
        "blueprints": "https://learn.microsoft.com/en-us/dynamics365/business-central/",
        "case_studies": "https://customers.microsoft.com/en-us/search?sq=%22Business+Central%22",
        "solution_explorer": "https://learn.microsoft.com/en-us/dynamics365/guidance/",
        "site_operators": "site:customers.microsoft.com OR site:learn.microsoft.com/en-us/dynamics365/business-central",
    },
    "Microsoft Dynamics 365 CRM (Customer Engagement)": {
        "blueprints": "https://learn.microsoft.com/en-us/dynamics365/customerengagement/",
        "case_studies": "https://customers.microsoft.com/en-us/search?sq=%22Dynamics+365+Customer+Engagement%22",
        "solution_explorer": "https://learn.microsoft.com/en-us/dynamics365/guidance/",
        "site_operators": "site:customers.microsoft.com OR site:learn.microsoft.com/en-us/dynamics365",
    },
    "Microsoft Dynamics 365 Contact Centre (CCaaS)": {
        "blueprints": "https://learn.microsoft.com/en-us/dynamics365/contact-center/",
        "case_studies": "https://customers.microsoft.com/en-us/search?sq=%22Contact+Centre%22",
        "solution_explorer": "https://learn.microsoft.com/en-us/dynamics365/contact-center/",
        "site_operators": "site:customers.microsoft.com OR site:learn.microsoft.com/en-us/dynamics365/contact-center",
    },
    "Oracle Fusion Cloud ERP": {
        "blueprints": "https://docs.oracle.com/en/cloud/saas/financials/index.html",
        "case_studies": "https://www.oracle.com/customers/",
        "solution_explorer": "https://www.oracle.com/erp/",
        "site_operators": "site:oracle.com/customers OR site:docs.oracle.com/en/cloud/saas",
    },
    "Workday": {
        "blueprints": "https://doc.workday.com",
        "case_studies": "https://www.workday.com/en-us/customers.html",
        "solution_explorer": "https://www.workday.com/en-us/resources.html",
        "site_operators": "site:workday.com/en-us/customers OR site:workday.com/en-us/resources",
    },
    "Oracle NetSuite": {
        "blueprints": "https://docs.oracle.com/en/cloud/saas/netsuite/ns-online-help/index.htm",
        "case_studies": "https://www.netsuite.com/portal/resource/articles/erp/customer-success.shtml",
        "solution_explorer": "https://www.netsuite.com/portal/solutions.shtml",
        "site_operators": "site:netsuite.com/portal/resource OR site:netsuite.com/portal/solutions",
    },
    "Infor CloudSuite": {
        "blueprints": "https://docs.infor.com",
        "case_studies": "https://www.infor.com/en-us/resources/customer-stories",
        "solution_explorer": "https://www.infor.com/en-us/solutions",
        "site_operators": "site:infor.com/en-us/resources/customer-stories OR site:infor.com/en-us/solutions",
    },
    "Epicor ERP": {
        "blueprints": "https://docs.epicor.com",
        "case_studies": "https://www.epicor.com/en-us/resource-library/?type=customer-success",
        "solution_explorer": "https://www.epicor.com/en-us/solutions/",
        "site_operators": "site:epicor.com/en-us/resource-library OR site:epicor.com/en-us/solutions",
    },
    "Sage Intacct / Sage X3": {
        "blueprints": "https://www.intacct.com/ia/docs/en_US/help_action/Sage_Intacct_Online_Help.htm",
        "case_studies": "https://www.sage.com/en-us/success-stories/",
        "solution_explorer": "https://www.sage.com/en-us/solutions/",
        "site_operators": "site:sage.com/en-us/success-stories OR site:sage.com/en-us/solutions",
    },
    "IFS Cloud": {
        "blueprints": "https://docs.ifs.com",
        "case_studies": "https://www.ifs.com/en/customer-stories/",
        "solution_explorer": "https://www.ifs.com/en/solutions/",
        "site_operators": "site:ifs.com/en/customer-stories OR site:ifs.com/en/solutions",
    },
    "Oracle JD Edwards EnterpriseOne": {
        "blueprints": "https://docs.oracle.com/en/applications/jd-edwards/",
        "case_studies": "https://www.oracle.com/customers/",
        "solution_explorer": "https://www.oracle.com/erp/jd-edwards-erp/",
        "site_operators": "site:oracle.com/customers OR site:docs.oracle.com/en/applications/jd-edwards",
    },
    "Oracle PeopleSoft": {
        "blueprints": "https://docs.oracle.com/en/applications/peoplesoft/",
        "case_studies": "https://www.oracle.com/customers/",
        "solution_explorer": "https://www.oracle.com/applications/peoplesoft/",
        "site_operators": "site:oracle.com/customers OR site:docs.oracle.com/en/applications/peoplesoft",
    },
    "SAP Business One": {
        "blueprints": "https://help.sap.com/docs/SAP_BUSINESS_ONE",
        "case_studies": "https://www.sap.com/about/customer-stories.html",
        "solution_explorer": "https://www.sap.com/products/erp/business-one.html",
        "site_operators": "site:sap.com/products/erp/business-one OR site:sap.com/about/customer-stories",
    },
    "Microsoft Dynamics GP (Great Plains)": {
        "blueprints": "https://learn.microsoft.com/en-us/dynamics-gp/",
        "case_studies": "https://customers.microsoft.com/en-us/search?sq=%22Dynamics+GP%22",
        "solution_explorer": "https://www.microsoft.com/en-us/dynamics-365/products/business-central",
        "site_operators": "site:customers.microsoft.com OR site:learn.microsoft.com/en-us/dynamics-gp",
    },
    "Zoho ERP (Zoho Books / Zoho One)": {
        "blueprints": "https://help.zoho.com/portal/en/kb/zoho-books",
        "case_studies": "https://www.zoho.com/books/case-studies.html",
        "solution_explorer": "https://www.zoho.com/one/",
        "site_operators": "site:zoho.com/books/case-studies OR site:zoho.com/one",
    },
}


def search_erp_blueprints(
    erp_system: str,
    modules: list[str],
    industry: str = "",
    max_results: int = 10,
) -> dict:
    """
    Search vendor blueprint sites, case study pages, and solution explorer docs
    for the specified ERP and modules. Returns a dict with structured results.
    """
    bp_sites = ERP_BLUEPRINT_SITES.get(erp_system, {})
    site_op  = bp_sites.get("site_operators", f"site:{erp_system.split()[0].lower()}.com")
    mod_str  = " OR ".join(modules[:5]) if modules else "implementation"
    ind_str  = f" {industry}" if industry else ""
    queries = [
        f"{erp_system} implementation blueprint {mod_str}{ind_str} {site_op}",
        f"{erp_system} customer case study{ind_str} {site_op}",
        f"{erp_system} solution architecture{ind_str} {site_op}",
        f"{erp_system} project blueprint best practices {mod_str}",
    ]
    all_snippets: list[dict] = []
    for q in queries:
        try:
            hits = _search_tavily(q)
            for h in hits:
                all_snippets.append({"query": q, "text": h, "source": "tavily"})
        except Exception:
            pass
        try:
            hits = _search_exa(q)
            for h in hits:
                all_snippets.append({"query": q, "text": h, "source": "exa"})
        except Exception:
            pass
    return {
        "erp_system":      erp_system,
        "modules":         modules,
        "industry":        industry,
        "blueprint_links": bp_sites,
        "search_snippets": all_snippets[:max_results],
        "search_count":    len(all_snippets),
    }


# ── LAYER 1 — Parallel Search ─────────────────────────────────────────────────

def _search_perplexity(query: str) -> list[str]:
    """Perplexity sonar-pro search."""
    api_key = os.environ.get("PERPLEXITY_API_KEY", "").strip()
    if not api_key:
        return []
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key, base_url="https://api.perplexity.ai")
        resp = client.chat.completions.create(
            model="sonar-pro",
            messages=[{"role": "user", "content": query}],
            max_tokens=800,
        )
        text = (resp.choices[0].message.content or "").strip()
        return [s.strip() for s in text.split("\n") if len(s.strip()) > 40][:8]
    except Exception:
        return []


def _search_tavily(query: str) -> list[str]:
    """Tavily structured search for AI agents."""
    api_key = os.environ.get("TAVILY_API_KEY", "").strip()
    if not api_key:
        return []
    try:
        resp = requests.post(
            "https://api.tavily.com/search",
            json={
                "api_key":      api_key,
                "query":        query,
                "search_depth": "advanced",
                "max_results":  5,
            },
            timeout=15,
        )
        results = resp.json().get("results", [])
        texts = [r.get("content", "") for r in results if r.get("content")]
        # Persist rich results (with URLs) to disk
        rich = [{"text": r.get("content", ""), "url": r.get("url", ""), "title": r.get("title", ""), "source": "tavily"}
                for r in results if r.get("content")]
        if rich:
            _save_rich_snippets(query, rich)
        return texts
    except Exception:
        return []


def _search_exa(query: str) -> list[str]:
    """Exa neural search — strong on documentation and filings."""
    api_key = os.environ.get("EXA_API_KEY", "").strip()
    if not api_key:
        return []
    try:
        resp = requests.post(
            "https://api.exa.ai/search",
            headers={"x-api-key": api_key, "Content-Type": "application/json"},
            json={
                "query":          query,
                "num_results":    5,
                "use_autoprompt": True,
                "contents": {"text": {"max_characters": 600}},
            },
            timeout=15,
        )
        results = resp.json().get("results", [])
        texts = [r.get("text", "") for r in results if r.get("text")]
        rich = [{"text": r.get("text", ""), "url": r.get("url", ""), "title": r.get("title", ""), "source": "exa"}
                for r in results if r.get("text")]
        if rich:
            _save_rich_snippets(query, rich)
        return texts
    except Exception:
        return []


def _search_gdelt(query: str) -> list[str]:
    """GDELT — always active, no key required."""
    try:
        encoded = requests.utils.quote(query)
        gdelt_url = f"https://api.gdeltproject.org/api/v2/doc/doc?query={encoded}&mode=artlist&maxrecords=5&format=json"
        resp = requests.get(gdelt_url, timeout=12)
        articles = resp.json().get("articles", [])
        texts = [a.get("title", "") + ": " + a.get("seendescription", "")
                 for a in articles if a.get("title")]
        rich = [{"text": a.get("title", "") + ": " + a.get("seendescription", ""),
                 "url": a.get("url", ""), "title": a.get("title", ""), "source": "gdelt"}
                for a in articles if a.get("title")]
        if rich:
            _save_rich_snippets(query, rich)
        return texts
    except Exception:
        return []


def _search_newsdata(query: str) -> list[str]:
    """Newsdata.io — regional news, 180 countries."""
    api_key = os.environ.get("NEWSDATA_API_KEY", "").strip()
    if not api_key:
        return []
    try:
        resp = requests.get(
            "https://newsdata.io/api/1/news",
            params={"apikey": api_key, "q": query, "language": "en", "size": 5},
            timeout=12,
        )
        articles = resp.json().get("results", [])
        return [a.get("title", "") + ". " + (a.get("description") or "")
                for a in articles if a.get("title")]
    except Exception:
        return []


def _deduplicate(items: list[str]) -> list[str]:
    """Deduplicate by first 60 chars lowercased. Cap at 15."""
    seen  = set()
    uniq  = []
    for item in items:
        key = item.lower()[:60].strip()
        if key and key not in seen:
            seen.add(key)
            uniq.append(item)
        if len(uniq) >= 15:
            break
    return uniq


def parallel_search(query: str) -> list[str]:
    """
    LAYER 1 — Fire all search providers simultaneously via ThreadPoolExecutor.
    Returns deduplicated list of up to 15 items.
    """
    searchers = {
        "perplexity": _search_perplexity,
        "tavily":     _search_tavily,
        "exa":        _search_exa,
        "gdelt":      _search_gdelt,
        "newsdata":   _search_newsdata,
    }

    all_results = []
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(fn, query): name for name, fn in searchers.items()}
        for future in as_completed(futures, timeout=20):
            try:
                results = future.result(timeout=1)
                all_results.extend(results)
            except Exception:
                pass

    return _deduplicate(all_results)


# ── LAYER 2 — ERP Router ──────────────────────────────────────────────────────

def get_synthesis_chain(erp_system: str) -> list[str]:
    """Return ordered synthesis provider chain for this ERP."""
    for key, chain in ERP_SYNTHESIS_MAP.items():
        if key.lower() in erp_system.lower() or erp_system.lower() in key.lower():
            return chain
    return _DEFAULT_CHAIN


# ── LAYER 3 — Synthesis with Failover ────────────────────────────────────────

def _synthesise_with_provider(
    provider: str,
    system_prompt: str,
    user_message:  str,
    max_tokens:    int = 4000,
) -> Optional[str]:
    """
    Call a single synthesis provider. Returns text or None on failure.
    Records success/failure in provider health brain.
    """
    try:
        t0 = time.time()
        from tools.providers import call as provider_call, is_available
        if not is_available(provider):
            return None
        result = provider_call(provider, user_message, system=system_prompt, max_tokens=max_tokens)
        latency = (time.time() - t0) * 1000
        if result and len(result) > 50:
            record_success(provider, latency_ms=latency)
            return result
        else:
            record_failure(provider, "empty_response", "Response too short")
            return None
    except Exception as e:
        fc = classify_error(e)
        record_failure(provider, fc, str(e)[:100])
        return None


def synthesise(
    erp_system:    str,
    system_prompt: str,
    user_message:  str,
    max_tokens:    int = 4000,
) -> tuple[str, str]:
    """
    LAYER 3 — Route to best healthy provider for this ERP.
    Falls back through the full chain until one succeeds.
    Returns (text, provider_name_used).
    """
    chain   = get_synthesis_chain(erp_system)
    healthy = get_healthy_providers(chain)

    # Try healthy providers in priority order
    for provider in healthy:
        result = _synthesise_with_provider(provider, system_prompt, user_message, max_tokens)
        if result:
            return result, provider

    # If all healthy providers failed, try remaining (skip-window may be stale)
    skipped = [p for p in chain if p not in healthy]
    for provider in skipped:
        result = _synthesise_with_provider(provider, system_prompt, user_message, max_tokens)
        if result:
            return result, provider

    raise RuntimeError(
        f"All synthesis providers exhausted for ERP '{erp_system}'. "
        "Add provider API keys to .env."
    )


# ── Main Caucus Entry Point ───────────────────────────────────────────────────

def caucus_generate(
    erp_system:    str,
    modules:       list[str],
    topic:         str,
    industry:      str,
    company_name:  str,
    oob_context:   str = "",
    case_studies:  str = "",
    max_tokens:    int = 4000,
    use_cache:     bool = True,
) -> dict:
    """
    Full Data Caucus v4 pipeline for ERP implementation intelligence.

    Returns:
      {
        "content":          str,
        "provider_used":    str,
        "search_hits":      int,
        "search_snippets":  list[str],
        "cached":           bool,
        "erp_system":       str,
      }
    """
    cache_key = _cache_key(erp_system, topic, modules)
    if use_cache:
        cached = _get_cached(cache_key)
        if cached:
            return {**cached, "cached": True}

    # Build enriched search queries (OOB + case studies + add-ons + partners + country top-20)
    modules_str = ", ".join(modules[:5]) if modules else "all modules"
    try:
        from tools.case_studies import build_caucus_search_queries
        queries = build_caucus_search_queries(
            erp_system   = erp_system,
            modules      = modules,
            industry     = industry,
            company_name = company_name,
            country      = "",
        )
    except Exception:
        queries = [
            f"{erp_system} {modules_str} {topic} out-of-box implementation {industry} best practices",
            f"{erp_system} {modules_str} setup configuration guide {industry}",
            f"{erp_system} {industry} implementation case study transformation",
            f"{erp_system} {modules_str} ISV add-on extension partner",
            f"{erp_system} {modules_str} go-live checklist {industry}",
        ]

    # LAYER 1 — Fire all queries in parallel search; merge and deduplicate
    all_snippets: list[str] = []
    with ThreadPoolExecutor(max_workers=len(queries)) as ex:
        futs = [ex.submit(parallel_search, q) for q in queries[:6]]  # cap at 6 concurrent batches
        for fut in as_completed(futs, timeout=25):
            try:
                all_snippets.extend(fut.result(timeout=2))
            except Exception:
                pass
    search_snippets = _deduplicate(all_snippets)

    # Augment with stored daily refresh snippets (URL-sourced, deduped)
    try:
        from tools.caucus_refresh import load_stored_snippets
        stored = load_stored_snippets(erp_system, max_snippets=8)
        for item in stored:
            snippet_text = item.get("snippet", "")
            url = item.get("url", "")
            if snippet_text:
                entry = snippet_text
                if url:
                    entry += f" [Source: {url}]"
                if entry.lower()[:60] not in {s.lower()[:60] for s in search_snippets}:
                    search_snippets.append(entry)
    except Exception:
        pass

    # Build synthesis context
    search_block = ""
    if search_snippets:
        search_block = "\n\nLIVE INTELLIGENCE (from web search + daily refresh):\n" + "\n---\n".join(
            f"• {s}" for s in search_snippets[:12]
        )

    # Auto-fetch case studies and add-ons if not provided
    if not case_studies:
        try:
            from tools.case_studies import find_case_studies, format_case_studies_for_prompt
            cs_list = find_case_studies(erp_system=erp_system, industry=industry, max_results=3)
            case_studies = format_case_studies_for_prompt(cs_list)
        except Exception:
            pass

    # Auto-fetch add-ons context
    addons_block = ""
    try:
        from tools.case_studies import get_addons_for_erp, get_partners_for_erp
        addons = get_addons_for_erp(erp_system)[:8]
        partners = get_partners_for_erp(erp_system, tier="gold")[:6]
        if addons:
            addon_lines = [f"  • {a['name']} ({a['category']}): {a['description']}" for a in addons]
            addons_block = "\n\nCOMMON ADD-ONS & ISV EXTENSIONS:\n" + "\n".join(addon_lines)
        if partners:
            addons_block += f"\n\nGOLD IMPLEMENTATION PARTNERS: {', '.join(partners)}"
    except Exception:
        pass

    oob_block = f"\n\nOUT-OF-BOX CONFIGURATION KNOWLEDGE:\n{oob_context}" if oob_context else ""
    cs_block  = f"\n\nRELEVANT CASE STUDIES:\n{case_studies}" if case_studies else ""

    # 3rd party integration context block (top 10 apps for this ERP)
    integration_block = ""
    try:
        from tools.third_party_integrations import get_integration_context_block
        integration_block = "\n\n" + get_integration_context_block(erp_system, modules)
    except Exception:
        pass

    system_prompt = (
        f"You are a senior {erp_system} implementation consultant with deep expertise in "
        f"{modules_str} for the {industry} sector. "
        "You write precise, actionable implementation documentation grounded in OOB configurations, "
        "real case studies, and current best practices. "
        "Never invent features that don't exist in the product. "
        "Always reference out-of-the-box capabilities before recommending customisation. "
        "For every module, describe the standard 3rd party application integrations typically "
        "implemented alongside this ERP — their setup, configuration, and testing."
    )

    user_message = (
        f"Client: {company_name}\n"
        f"ERP: {erp_system}\n"
        f"Modules: {modules_str}\n"
        f"Industry: {industry}\n"
        f"Task: {topic}\n"
        f"{search_block}{oob_block}{cs_block}{addons_block}{integration_block}\n\n"
        "Using the above intelligence, produce detailed implementation guidance. "
        "Structure with clear headings. Reference OOB features specifically. "
        "Include relevant case study insights where applicable. "
        "For each module, include a '3rd Party Integrations' subsection covering setup, "
        "configuration steps, and common patterns for the integrations listed above."
    )

    # LAYER 2 + 3 — ERP-routed synthesis with failover
    content, provider_used = synthesise(
        erp_system    = erp_system,
        system_prompt = system_prompt,
        user_message  = user_message,
        max_tokens    = max_tokens,
    )

    result = {
        "content":         content,
        "provider_used":   provider_used,
        "search_hits":     len(search_snippets),
        "search_snippets": search_snippets,
        "cached":          False,
        "erp_system":      erp_system,
    }

    if use_cache:
        _set_cached(cache_key, result)

    return result


# ── ERP Software Update Summary ───────────────────────────────────────────────

def generate_erp_updates_summary(
    erp_system: str,
    modules: list[str],
    industry: str = "",
    max_tokens: int = 4000,
) -> dict:
    """
    Searches for and synthesises the latest software update summaries for each
    module of the given ERP system.

    Returns:
      {
        "erp_system":  str,
        "modules":     list,
        "updates":     [{"module": str, "version": str, "release_date": str,
                         "key_changes": [str], "breaking_changes": [str],
                         "deprecations": [str], "implementation_impact": str}],
        "search_hits": int,
        "provider_used": str,
      }
    """
    modules_str = ", ".join(modules[:8]) if modules else "all modules"

    # Build update-specific search queries targeting OFFICIAL vendor sites
    current_year = "2026"
    site_filter = ERP_OFFICIAL_SITES.get(erp_system, "")
    # Queries scoped to official docs/blogs/community sites
    queries = [
        f"{erp_system} release notes {current_year} new features {site_filter}",
        f"{erp_system} {modules_str} update what's new {current_year} {site_filter}",
        f"{erp_system} wave release {current_year} enhancements {site_filter}",
        f"{erp_system} deprecated features breaking changes {current_year} {site_filter}",
        f"{erp_system} roadmap new functionality {current_year} {site_filter}",
    ]
    if industry:
        queries.append(f"{erp_system} {industry} new features {current_year} {site_filter}")

    # Parallel search
    all_snippets: list[str] = []
    with ThreadPoolExecutor(max_workers=len(queries)) as ex:
        futs = [ex.submit(parallel_search, q) for q in queries]
        for fut in as_completed(futs, timeout=25):
            try:
                all_snippets.extend(fut.result(timeout=2))
            except Exception:
                pass

    # Deduplicate
    seen = set()
    search_snippets: list[str] = []
    for s in all_snippets:
        key = s[:60].lower()
        if key not in seen:
            seen.add(key)
            search_snippets.append(s)
    search_snippets = search_snippets[:30]

    search_block = ""
    if search_snippets:
        search_block = "\n\n## LIVE SEARCH RESULTS (Latest ERP Update Intelligence):\n"
        search_block += "\n".join(f"- {s}" for s in search_snippets[:20])

    system_prompt = (
        f"You are a senior {erp_system} product specialist with expertise in tracking "
        f"software release cycles, feature announcements, and version changes. "
        "Summarise the latest software updates clearly and accurately. "
        "Focus on what has CHANGED, not just what exists. "
        "Be specific about version numbers, wave/release names, and dates where known. "
        "Flag breaking changes and deprecations prominently."
    )

    user_message = (
        f"ERP System: {erp_system}\n"
        f"Modules in scope: {modules_str}\n"
        f"Industry: {industry or 'General'}\n\n"
        f"{search_block}\n\n"
        "Using the above live search intelligence, produce a JSON-structured update summary.\n\n"
        "Return a JSON object with this structure:\n"
        "{\n"
        '  "erp_version_summary": "One paragraph overview of latest release cycle",\n'
        '  "latest_release": {"name": "...", "date": "...", "type": "Wave/Hotfix/Major"},\n'
        '  "modules": [\n'
        "    {\n"
        '      "module": "module name",\n'
        '      "last_updated": "approximate date or release name",\n'
        '      "key_changes": ["change 1", "change 2", "change 3"],\n'
        '      "new_features": ["feature 1", "feature 2"],\n'
        '      "breaking_changes": ["breaking change if any"],\n'
        '      "deprecations": ["deprecated feature if any"],\n'
        '      "implementation_impact": "Impact on current/upcoming implementations",\n'
        '      "action_required": "What consultants/admins need to do now"\n'
        "    }\n"
        "  ],\n"
        '  "upcoming_roadmap": ["announced future feature 1", "announced future feature 2"],\n'
        '  "migration_notes": "Any cross-version migration guidance",\n'
        '  "source_confidence": "High/Medium/Low based on search quality"\n'
        "}"
    )

    content, provider_used = synthesise(
        erp_system=erp_system,
        system_prompt=system_prompt,
        user_message=user_message,
        max_tokens=max_tokens,
    )

    # Try to parse the JSON from the response
    parsed = None
    try:
        import json
        import re
        json_match = re.search(r'\{[\s\S]*\}', content)
        if json_match:
            parsed = json.loads(json_match.group())
    except Exception:
        parsed = None

    return {
        "erp_system":    erp_system,
        "modules":       modules,
        "raw_content":   content,
        "structured":    parsed,
        "search_hits":   len(search_snippets),
        "provider_used": provider_used,
    }


# ── Utility ───────────────────────────────────────────────────────────────────

def clear_cache():
    with _cache_lock:
        _CAUCUS_CACHE.clear()


def cache_stats() -> dict:
    with _cache_lock:
        return {
            "entries": len(_CAUCUS_CACHE),
            "keys":    list(_CAUCUS_CACHE.keys()),
        }
