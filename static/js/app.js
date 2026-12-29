/* ============================================================
   ERP Implementation Specialist App — Frontend JavaScript
   Handles multi-step form, API calls, and document generation UI
   ============================================================ */

// ─── ERP Platform Intelligence Data ──────────────────────────────────────────
const ERP_INTEL_APP = {
  "Microsoft Dynamics 365 F&O": {
    framework: "Six Pillars of the Intelligent Platform", color: "#00A4EF",
    pillars: [
      { name: "Finance & Operations", desc: "GL, AP, AR, Fixed Assets, Budgeting, Cost Management, Cash & Bank, Subscription Billing, Direct Debit & Collections" },
      { name: "Procurement and Sourcing", desc: "Strategic sourcing, vendor management, purchase orders, contracts" },
      { name: "Supply Chain Intelligence", desc: "Inventory, warehouse, transportation, demand planning, IoT signals" },
      { name: "Manufacturing", desc: "Production control, MRP/MPS, quality management, shop floor" },
      { name: "Field Service & Asset Management", desc: "Work orders, predictive maintenance, IoT-connected assets" },
      { name: "People & Commerce", desc: "HR, payroll, retail, D2C/B2B commerce, Power Platform" }
    ],
    ai: { brand: "🤖 Microsoft Copilot", caps: ["Natural language queries across Finance, Sales & Supply Chain","Draft emails & proposals contextually within D365","Predict demand, flag anomalies & suggest reorder points","Autonomous agents via Copilot Studio","Meeting summaries via Teams integration","AI reconciliation suggestions in Finance","Supply chain disruption prediction & mitigation"] }
  },
  "Microsoft Dynamics 365 Business Central": {
    framework: "Unified Business Management Platform", color: "#00A4EF",
    pillars: [
      { name: "Financial Management", desc: "GL, AP/AR, cash management, bank reconciliation, cost accounting" },
      { name: "Purchasing & Procurement", desc: "Purchase orders, vendor invoices, requisitions, approval workflows" },
      { name: "Sales & Order Management", desc: "Quotes, orders, shipping, customer management" },
      { name: "Inventory & Warehouse", desc: "Stock control, bin management, item tracking, cycle counting" },
      { name: "Manufacturing", desc: "BOM, routing, production orders, capacity planning, MRP" },
      { name: "Projects & Service", desc: "Job costing, resource management, service orders, fixed assets" }
    ],
    ai: { brand: "🤖 Microsoft Copilot for Business Central", caps: ["Copilot-generated sales order lines from email/file","AI marketing text for item descriptions","Bank reconciliation suggestions","Inventory forecasting and demand signals","Cash flow forecasting with AI predictions","Document summarisation and smart search"] }
  },
  "Microsoft Dynamics 365 CRM (Customer Engagement)": {
    framework: "Customer Engagement Platform — Five Pillars", color: "#00A4EF",
    pillars: [
      { name: "Sales", desc: "Pipeline, opportunities, CPQ, AI lead scoring, Sales Copilot" },
      { name: "Customer Service", desc: "Case management, omnichannel, Copilot Agent Assist, knowledge base" },
      { name: "Customer Insights (CDP)", desc: "Unified customer profiles, real-time segments, predictive analytics" },
      { name: "Marketing / Customer Journeys", desc: "Journey orchestration, email, SMS, event management" },
      { name: "Field Service", desc: "Work orders, scheduling, IoT alerts, mobile technician app" }
    ],
    ai: { brand: "🤖 Microsoft Copilot for Sales & Service", caps: ["AI-generated account summaries in Sales","Copilot Agent Assist for real-time service suggestions","Autonomous AI agents (Copilot Studio)","Einstein-style opportunity scoring","AI email drafts from CRM context","Customer sentiment & churn prediction"] }
  },
  "Microsoft Dynamics 365 Contact Centre (CCaaS)": {
    framework: "AI-First Contact Centre Platform", color: "#00A4EF",
    pillars: [
      { name: "Omnichannel Routing", desc: "Voice, chat, email, social — unified AI-driven routing" },
      { name: "AI Agent Assist", desc: "Real-time Copilot suggestions for agents during live interactions" },
      { name: "Autonomous Bots", desc: "Self-service AI agents handling end-to-end without human involvement" },
      { name: "Quality & Compliance", desc: "Call recording, transcription, QA scoring, regulatory compliance" },
      { name: "Supervisor Analytics", desc: "Real-time dashboards, sentiment, adherence, CSAT analytics" }
    ],
    ai: { brand: "🤖 Copilot for Contact Centre", caps: ["Real-time agent guidance during calls","Autonomous customer self-service agents","Sentiment analysis & escalation triggers","AI-generated post-call summaries","Intelligent IVR with NLU","Quality scoring automation"] }
  },
  "Oracle Fusion Cloud ERP": {
    framework: "Oracle Fusion Cloud — Six Pillars", color: "#C74634",
    pillars: [
      { name: "Financials", desc: "GL, AP/AR, cash management, fixed assets, revenue management" },
      { name: "Procurement", desc: "Strategic sourcing, supplier qualification, operational purchasing" },
      { name: "Project Management", desc: "Project costing, billing, revenue recognition, resource management" },
      { name: "Risk Management", desc: "Controls monitoring, financial compliance, audit, access governance" },
      { name: "Supply Chain Management", desc: "Inventory, order management, manufacturing, planning, logistics" },
      { name: "HCM", desc: "Core HR, payroll, talent, workforce management, learning" }
    ],
    ai: { brand: "🤖 Oracle AI & Autonomous Cloud", caps: ["Autonomous Finance — self-tuning, self-securing database","AI-suggested journal entries & automated period-close","Fraud detection & anomaly identification","Intelligent document recognition for AP","Predictive workforce analytics","AI-assisted sourcing & supplier risk scoring","Digital assistant across all Fusion modules"] }
  },
  "Workday": {
    framework: "Power of One Architecture — Three Pillars", color: "#F5A623",
    pillars: [
      { name: "Finance", desc: "Financial management, accounting, expenses, revenue, planning & analysis" },
      { name: "Human Resources", desc: "Core HCM, payroll, benefits, talent acquisition, learning, compensation" },
      { name: "Planning", desc: "Workday Adaptive Planning — financial, workforce, operational & scenario modelling" }
    ],
    ai: { brand: "🤖 Workday AI & ML", caps: ["Workforce planning predictions & headcount modelling","Skills Cloud — AI-driven talent matching","Payroll anomaly detection & compliance monitoring","AI-assisted candidate matching in Recruiting","Workday Assistant — conversational AI queries","Predictive attrition & retention analytics","GenAI for job descriptions & performance reviews"] }
  },
  "Oracle NetSuite": {
    framework: "Unified Business Platform — Four Pillars", color: "#7B6FAA",
    pillars: [
      { name: "Financials", desc: "Accounting, AP/AR, fixed assets, multi-currency, revenue recognition, consolidation" },
      { name: "Operations", desc: "Inventory, supply chain, procurement, warehouse, manufacturing (SuiteSuccess)" },
      { name: "Commerce", desc: "SuiteCommerce — unified B2B/B2C, POS, order management" },
      { name: "Human Resources", desc: "SuitePeople — HR, payroll, performance management, workforce analytics" }
    ],
    ai: { brand: "🤖 NetSuite AI", caps: ["Intelligent bill & receipt capture automation","Anomaly detection flagging unusual spend patterns","Text Enhance — AI-generated item descriptions","Cash flow forecasting with ML predictions","Intelligent AR collections recommendations","AI-powered demand planning for inventory"] }
  },
  "Infor CloudSuite": {
    framework: "Industry-Specific Suites (varies by vertical)", color: "#008542",
    pillars: [
      { name: "Industrial Manufacturing", desc: "CloudSuite Industrial — discrete & process manufacturers; Infor LN" },
      { name: "Healthcare", desc: "Financial management, supply chain, HR for health systems" },
      { name: "Distribution", desc: "Inventory, warehouse, transportation, 3PL management" },
      { name: "Food & Beverage", desc: "Recipe management, compliance, lot traceability, quality" },
      { name: "Fashion & Retail", desc: "PLM, demand planning, omnichannel, supplier collaboration" }
    ],
    ai: { brand: "🤖 Infor Coleman AI", caps: ["Embedded intelligence across all CloudSuite apps","Predictive maintenance for industrial assets","AI-driven demand forecasting for manufacturing","Automated AP processing & invoice matching","Natural language querying via Coleman NLP","AI-powered quality control in F&B & manufacturing"] }
  },
  "Epicor ERP": {
    framework: "Manufacturing Excellence — Five Pillars", color: "#E8792A",
    pillars: [
      { name: "Finance", desc: "Financial management, multi-company accounting, cash management, project accounting" },
      { name: "Manufacturing", desc: "MES, job costing, production management, MRP/MPS, shop floor control" },
      { name: "Supply Chain", desc: "Procurement, inventory, supplier management, demand planning, WMS" },
      { name: "Human Resources", desc: "HR, payroll, time & attendance, expense management" },
      { name: "Analytics", desc: "Epicor Data Analytics — embedded BI, operational dashboards, KPIs" }
    ],
    ai: { brand: "🤖 Epicor AI & Automation", caps: ["Kinetic AI for production scheduling & planning","AI-assisted purchase order recommendations","Automated invoice processing & 3-way matching","Predictive maintenance from machine sensor data","Demand sensing & AI-driven inventory replenishment","Smart natural-language search across ERP data"] }
  },
  "Sage Intacct / Sage X3": {
    framework: "Cloud Financials + X3 ERP Platform", color: "#00C851",
    pillars: [
      { name: "Financial Management", desc: "Multi-entity accounting, AP/AR, contract & revenue management" },
      { name: "Project Accounting", desc: "Project costing, timesheets, billing, grant management" },
      { name: "Manufacturing (X3)", desc: "BOM, routing, production planning, quality, batch tracking" },
      { name: "Supply Chain (X3)", desc: "Procurement, inventory, WMS, sales, purchasing" },
      { name: "HR & Payroll", desc: "Core HR, payroll, time & expense management" }
    ],
    ai: { brand: "🤖 Sage AI & Autopilot", caps: ["Autopilot — AI-driven financial close automation","Intelligent AP invoice capture & coding","Cash flow forecasting with predictive analytics","AI anomaly detection in financial transactions","Smart expense management with auto-coding","Sage Copilot — natural language financial insights"] }
  },
  "IFS Cloud": {
    framework: "Asset & Service-Centric ERP — Six Pillars", color: "#0073CF",
    pillars: [
      { name: "Finance & Accounting", desc: "Financial management, AP/AR, treasury, cost accounting, consolidation" },
      { name: "Enterprise Asset Management", desc: "Asset lifecycle, preventive & predictive maintenance, IoT integration" },
      { name: "Field Service Management", desc: "Work orders, scheduling, mobile technicians, service contracts" },
      { name: "Manufacturing", desc: "Discrete, process & ETO/MTO manufacturing; quality management" },
      { name: "Supply Chain", desc: "Procurement, inventory, demand planning, order management, WMS/TMS" },
      { name: "Human Capital Management", desc: "HR, payroll, time & attendance, project resource management" }
    ],
    ai: { brand: "🤖 IFS.ai", caps: ["IFS.ai — embedded AI across EAM, FSM & manufacturing","Predictive maintenance from IoT & sensor data","AI-powered field service scheduling optimisation","Intelligent demand forecasting for supply chain","Document understanding & automated data extraction","AI-driven quality inspection & anomaly detection"] }
  },

  /* ── Additional ERP platforms ─────────────────────────────────────────── */

  "SAP S/4HANA": {
    framework: "RISE with SAP / Clean Core Methodology", color: "#1A3C5A",
    pillars: [
      { name: "Finance", desc: "Financial accounting (FI), controlling (CO), treasury, group reporting, revenue recognition, GRC" },
      { name: "Procurement & Sourcing", desc: "Strategic sourcing, operational procurement, supplier management, Ariba integration" },
      { name: "Supply Chain Management", desc: "Materials management, extended warehouse, transportation, demand planning (IBP)" },
      { name: "Manufacturing & Quality", desc: "Production planning, MRP, discrete & process manufacturing, plant maintenance, QM" },
      { name: "Human Resources", desc: "Core HR, payroll, talent management via SAP SuccessFactors integration" }
    ],
    ai: { brand: "🤖 SAP Joule", caps: ["SAP Joule — generative AI copilot across S/4HANA and SuccessFactors","Natural language queries via SAP Business Technology Platform (BTP)","Predictive analytics on HANA in-memory engine","Intelligent document processing & OCR for invoices","AI-driven cash flow forecasting & payment prediction","Process automation via SAP Build Process Automation","Skills-based talent matching in SuccessFactors","Anomaly detection for procurement & financial transactions"] }
  },

  "Unit4 ERP": {
    framework: "People-Centric ERP — Four Pillars", color: "#7B3FBE",
    pillars: [
      { name: "Financial Management", desc: "Multi-entity accounting, AP/AR, cash management, revenue recognition, grant accounting" },
      { name: "Human Capital Management", desc: "Core HR, payroll, benefits, time & attendance, expense management" },
      { name: "Project Management", desc: "Project costing, resourcing, billing, earned value management (ideal for professional services)" },
      { name: "Planning & Budgeting", desc: "Collaborative budgeting, forecasting, scenario modelling, workforce planning" }
    ],
    ai: { brand: "🤖 Unit4 AI-Powered ERP (Mike)", caps: ["Mike — Unit4's AI digital assistant for HR & Finance queries","Automated data entry and form population across modules","Intelligent expense scanning and coding","AI-driven workload forecasting for resource planning","Predictive financial analytics and period-close assistance","Smart self-service HR for leave requests, payslips, timesheets"] }
  },

  "Acumatica": {
    framework: "Cloud ERP Platform — Six Pillars", color: "#0066CC",
    pillars: [
      { name: "Financial Management", desc: "GL, AP/AR, cash management, fixed assets, payroll, multi-currency" },
      { name: "Distribution", desc: "Inventory, order management, purchasing, warehouse, demand forecasting" },
      { name: "Manufacturing", desc: "BOM, MRP, production orders, job costing, engineering change control" },
      { name: "Construction", desc: "Job cost accounting, project management, subcontracts, compliance, payroll" },
      { name: "Retail Commerce", desc: "Omnichannel order management, B2B/B2C e-commerce, POS, returns" },
      { name: "Field Service", desc: "Work orders, service contracts, dispatch, mobile technicians, inventory" }
    ],
    ai: { brand: "🤖 Acumatica AI & Machine Learning", caps: ["AI-powered AP automation with OCR invoice capture","Machine learning anomaly detection in financial transactions","Intelligent demand forecasting for distribution and retail","AI-assisted project budget variance detection","Smart document recognition across purchasing and sales","Acumatica Marketplace connectors with AI-enhanced integrations"] }
  },

  "SYSPRO": {
    framework: "Manufacturing-Focused ERP — Four Pillars", color: "#E8792A",
    pillars: [
      { name: "Finance & Accounting", desc: "GL, AP/AR, cash management, multi-currency, project accounting, cost accounting" },
      { name: "Manufacturing Operations", desc: "BOM, WIP, MRP/demand forecasting, factory scheduling, quality control, lot traceability" },
      { name: "Supply Chain & Distribution", desc: "Inventory, purchase orders, sales orders, returns, warehouse management" },
      { name: "Analytics & Reporting", desc: "SYSPRO Avanti dashboards, embedded BI, operational KPIs, SYSPRO Analytics connector" }
    ],
    ai: { brand: "🤖 SYSPRO AI & Analytics", caps: ["AI-driven demand forecasting and replenishment recommendations","Machine learning for predictive quality control in manufacturing","SYSPRO Espresso — mobile AI-assisted shop floor access","Intelligent supplier scoring and procurement analytics","Anomaly detection for production variance and scrap","Automated lot traceability and regulatory compliance monitoring"] }
  },

  "Odoo": {
    framework: "Modular Open-Source ERP — Six Pillars", color: "#714B67",
    pillars: [
      { name: "Accounting & Finance", desc: "Invoicing, AP/AR, bank reconciliation, expenses, revenue recognition, multi-currency" },
      { name: "Sales & CRM", desc: "Leads, pipeline, CPQ, subscriptions, customer portal, e-signatures" },
      { name: "Inventory & Logistics", desc: "Multi-warehouse, lot/serial tracking, barcode scanning, routes, shipping integrations" },
      { name: "Manufacturing", desc: "BOM, work orders, MRP, maintenance, quality checks, batch production" },
      { name: "Human Resources", desc: "Recruitment, timesheets, leave, payroll, appraisals, expenses" },
      { name: "Marketing & Website", desc: "Email campaigns, website builder, e-commerce, SEO, marketing automation" }
    ],
    ai: { brand: "🤖 Odoo AI (Zia + ML Models)", caps: ["AI email assistant for auto-drafting communications","Barcode recognition and intelligent product matching","ML-powered lead scoring and next-best-action in CRM","AI-driven inventory forecasting and reorder automation","Invoice digitisation with OCR recognition","Smart chatbot for customer self-service on website & portal"] }
  },

  "Oracle JD Edwards EnterpriseOne": {
    framework: "Oracle JDE EnterpriseOne — Six Pillars", color: "#C74634",
    pillars: [
      { name: "Financial Management", desc: "General accounting, AP/AR, fixed assets, cost accounting, job costing, cash management" },
      { name: "Manufacturing & Engineering", desc: "Discrete & repetitive manufacturing, BOM, routing, MRP, engineering change management" },
      { name: "Supply Chain & Logistics", desc: "Inventory, procurement, sales order management, transportation, warehouse management" },
      { name: "Plant & Equipment", desc: "Plant maintenance, Enterprise Asset Management (EAM), capital asset management" },
      { name: "Human Capital Management", desc: "HR, payroll, time & labour, benefits, talent management" },
      { name: "Real Estate & Construction", desc: "Property management, construction management, lease administration" }
    ],
    ai: { brand: "🤖 Oracle AI & IoT for JDE", caps: ["Oracle AI-driven demand sensing and supply chain optimization","IoT integration for real-time shop floor and asset monitoring","Predictive maintenance from equipment sensor data","AI-assisted financial analytics via Oracle Analytics Cloud","Machine learning anomaly detection for procurement fraud","Intelligent reporting via Oracle Business Intelligence (OBI)"] }
  },

  "Oracle PeopleSoft": {
    framework: "Oracle PeopleSoft — Five Pillars", color: "#C74634",
    pillars: [
      { name: "Financial Management", desc: "GL, AP/AR, asset management, cash & treasury, grants management, project costing" },
      { name: "HR & Talent", desc: "Core HCM, payroll, benefits, talent acquisition, learning management, workforce planning" },
      { name: "Campus Solutions", desc: "Student records, admissions, financial aid, academic advising (Higher Education)" },
      { name: "Procurement", desc: "eProcurement, strategic sourcing, supplier contracts, services procurement" },
      { name: "Analytics & Intelligence", desc: "PeopleSoft Analytics, Kibana dashboards, Elasticsearch, delivered BI metrics" }
    ],
    ai: { brand: "🤖 Oracle AI for PeopleSoft", caps: ["AI-powered skills intelligence and talent marketplace","Machine learning for workforce attrition prediction","Intelligent skills-to-job matching in talent acquisition","AI-assisted payroll anomaly detection and compliance","Smart chatbot via PeopleSoft Fluid UX self-service","Oracle Analytics Cloud integration for ML-powered HR insights"] }
  },

  "SAP Business One": {
    framework: "SAP Business One — Four Pillars", color: "#1A3C5A",
    pillars: [
      { name: "Finance & Banking", desc: "Accounting, AP/AR, cash flow, bank reconciliation, multi-currency, fixed assets" },
      { name: "Sales & Customer Management", desc: "Opportunities, quotes, orders, invoices, CRM, service calls, customer portal" },
      { name: "Purchasing & Operations", desc: "Purchase orders, AP invoices, goods receipts, vendor management, MRP" },
      { name: "Inventory & Production", desc: "Warehouses, serial/batch tracking, BOM, production orders, pick/pack/ship" }
    ],
    ai: { brand: "🤖 SAP Business One AI & Analytics", caps: ["SAP HANA in-memory analytics for real-time business insights","Intelligent AR collections recommendations and prioritisation","AI-powered demand forecasting via SAP Analytics Cloud","Cash flow prediction using machine learning models","Automated document matching for invoices and purchase orders","SAP copilot capabilities via Business Technology Platform (BTP)"] }
  },

  "Microsoft Dynamics GP (Great Plains)": {
    framework: "Microsoft Dynamics GP — Four Pillars", color: "#737373",
    pillars: [
      { name: "Financial Management", desc: "GL, AP/AR, cash management, fixed assets, payroll, multi-company accounting" },
      { name: "Operations & Distribution", desc: "Purchase orders, sales orders, inventory management, bill of materials" },
      { name: "Manufacturing", desc: "Job costing, standard costing, MRP, bill of materials, production scheduling" },
      { name: "Human Resources", desc: "HR, payroll, benefits, attendance, expense management" }
    ],
    ai: { brand: "🤖 Power BI & Limited AI", caps: ["Power BI integration for financial dashboards and KPI reporting","Limited ML via Excel integration for financial modelling","Microsoft 365 Copilot accessible for GP users (email/docs only)","Note: Dynamics GP reaches End of Life in 2026 — migration to Business Central is recommended","SmartList Builder for custom reporting and data exports","ISV add-ons available from Microsoft AppSource for enhanced analytics"] }
  },

  "Zoho ERP (Zoho Books / Zoho One)": {
    framework: "Zoho One Platform — Six Pillars", color: "#E42527",
    pillars: [
      { name: "Finance & Accounting", desc: "Zoho Books — multi-currency accounting, AP/AR, bank reconciliation, revenue recognition" },
      { name: "Sales & CRM", desc: "Zoho CRM — pipeline, leads, CPQ, subscriptions, customer portal, revenue intelligence" },
      { name: "Inventory & Commerce", desc: "Zoho Inventory — multi-warehouse, order management, serial tracking, e-commerce" },
      { name: "Human Resources", desc: "Zoho People — HR, Zoho Payroll, timesheets, leave, performance management" },
      { name: "Projects & Service", desc: "Zoho Projects — task management, timesheets, Zoho Desk for customer support" },
      { name: "Marketing & Analytics", desc: "Zoho Marketing Automation, Zoho Analytics (BI), Zoho Flow (integration)" }
    ],
    ai: { brand: "🤖 Zia — Zoho AI", caps: ["Zia — Zoho's AI assistant across all Zoho apps","AI-powered sales predictions and anomaly alerts in Zoho CRM","Intelligent data preparation and ML models in Zoho Analytics","Zia for finance — anomaly detection and cash flow predictions in Zoho Books","AI-generated reports and smart visualisations","Workflow automation via Zoho Flow with AI-suggested triggers","Smart inventory forecasting and reorder recommendations"] }
  }
};

function showErpInfoPanel(erpName) {
  const d = ERP_INTEL_APP[erpName];
  const panel = document.getElementById('erp-info-panel');
  const backdrop = document.getElementById('erp-info-backdrop');
  const content = document.getElementById('erp-info-panel-content');
  if (!panel || !content) return;

  // Find the logo src from the sidebar item
  const sidebarImg = document.querySelector(`.erp-sidebar-item[data-erp="${CSS.escape(erpName)}"] img`);
  const logoHtml = sidebarImg
    ? `<img src="${sidebarImg.src}" class="eip-panel-logo" alt="${erpName}" />`
    : `<div style="width:60px;height:60px;border-radius:14px;background:rgba(255,255,255,.08);display:flex;align-items:center;justify-content:center;font-size:28px;flex-shrink:0;">🔵</div>`;

  if (!d) {
    content.innerHTML = `
      <div style="text-align:center;padding:40px 20px;">
        ${logoHtml}
        <div style="color:#fff;font-size:18px;font-weight:800;margin:16px 0 8px;">${erpName}</div>
        <div style="color:rgba(255,255,255,.45);font-size:13px;">Platform intelligence coming soon.</div>
      </div>`;
    panel.classList.add('open');
    backdrop.classList.add('open');
    return;
  }

  const pillarsHtml = d.pillars.map((p, i) => `
    <div class="eip-panel-pillar">
      <div class="eip-panel-pillar-num">${i+1}</div>
      <div>
        <div class="eip-panel-pillar-name">${p.name}</div>
        <div class="eip-panel-pillar-desc">${p.desc}</div>
      </div>
    </div>`).join('');

  const capsHtml = d.ai.caps.map(c => `<div class="eip-panel-ai-cap">${c}</div>`).join('');

  content.innerHTML = `
    <div class="eip-panel-header">
      ${logoHtml}
      <div>
        <div class="eip-panel-name">${erpName}</div>
        <div class="eip-panel-framework" style="color:${d.color};">${d.framework}</div>
      </div>
    </div>
    <div class="eip-modal-grid">
      <div>
        <div class="eip-panel-section-title">Core Business Pillars</div>
        <div class="eip-pillars-list">${pillarsHtml}</div>
      </div>
      <div>
        <div class="eip-panel-section-title">AI Capabilities</div>
        <div class="eip-panel-ai-box">
          <div class="eip-panel-ai-brand" style="color:${d.color};">${d.ai.brand}</div>
          ${capsHtml}
        </div>
      </div>
    </div>`;

  panel.classList.add('open');
  backdrop.classList.add('open');
}

function closeErpPanel() {
  const panel = document.getElementById('erp-info-panel');
  const backdrop = document.getElementById('erp-info-backdrop');
  if (panel) panel.classList.remove('open');
  if (backdrop) backdrop.classList.remove('open');
}

// Close modal on Escape key
document.addEventListener('keydown', e => { if (e.key === 'Escape') closeErpPanel(); });

// ─── App State ────────────────────────────────────────────────────────────────
const state = {
  currentStep: 1,
  selectedErp: null,
  selectedModules: [],
  selectedDocTypes: [],
  jobId: null,
  pollInterval: null,
  generatedFiles: [],
};

// ─── ERP Data (from Jinja2 template, available globally) ─────────────────────
// erp_systems and document_types are rendered into the HTML

// ─── Step Navigation ──────────────────────────────────────────────────────────

function goToStep(step) {
  if (!validateStep(state.currentStep)) return;

  // Hide current
  document.getElementById(`step-${state.currentStep}`).classList.remove('active');
  document.getElementById(`step-indicator-${state.currentStep}`).classList.remove('active');
  document.getElementById(`step-indicator-${state.currentStep}`).classList.add('completed');

  // Show new step
  state.currentStep = step;
  document.getElementById(`step-${step}`).classList.add('active');

  // Update step indicators
  for (let i = 1; i <= 5; i++) {
    const indicator = document.getElementById(`step-indicator-${i}`);
    indicator.classList.remove('active', 'completed');
    if (i < step) indicator.classList.add('completed');
    else if (i === step) indicator.classList.add('active');
  }

  if (step === 5) buildReviewSummary();
  if (step === 3) checkStep3();

  // Scroll to top
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function validateStep(step) {
  if (step === 1 && !state.selectedErp) {
    alert('Please select an ERP system to continue.');
    return false;
  }
  if (step === 2 && state.selectedModules.length === 0) {
    alert('Please select at least one module to continue.');
    return false;
  }
  if (step === 3) {
    const company = document.getElementById('company-name').value.trim();
    const size    = document.getElementById('company-size').value;
    const industry= document.getElementById('industry').value;
    const process = document.getElementById('business-process').value.trim();
    if (!company || !size || !industry || !process) {
      alert('Please fill in all required fields to continue.');
      return false;
    }
  }
  if (step === 4 && state.selectedDocTypes.length === 0) {
    alert('Please select at least one document type to continue.');
    return false;
  }
  return true;
}

// ─── ERP Selection ────────────────────────────────────────────────────────────

function selectErp(erpName) {
  const otherInput = document.getElementById('other-erp-input');
  const otherField = document.getElementById('other-erp-name');

  if (erpName === 'Other') {
    // Show the free-text box; don't enable Next until they type a name
    otherInput.style.display = 'block';
    otherField.focus();
    document.querySelectorAll('.erp-card').forEach(card => {
      card.classList.toggle('selected', card.dataset.erp === 'Other');
    });
    document.querySelectorAll('.erp-sidebar-item').forEach(item => {
      item.classList.remove('active');
    });
    // Don't set selectedErp yet — wait for confirmOtherErp
    state.selectedErp = null;
    document.getElementById('step1-next').disabled = true;
    return;
  }

  // Hide the Other input if a standard ERP is picked
  otherInput.style.display = 'none';
  otherField.value = '';

  state.selectedErp = erpName;
  state.selectedModules = [];

  // Update grid cards
  document.querySelectorAll('.erp-card').forEach(card => {
    card.classList.toggle('selected', card.dataset.erp === erpName);
  });

  // Update sidebar
  document.querySelectorAll('.erp-sidebar-item').forEach(item => {
    item.classList.toggle('active', item.dataset.erp === erpName);
  });

  // Enable step 1 next button + unlock Matrix nav box
  document.getElementById('step1-next').disabled = false;
  const wrapper = document.getElementById('step1-next-wrapper');
  if (wrapper) { wrapper.classList.add('unlocked'); wrapper.style.opacity='1'; wrapper.style.pointerEvents='auto'; }
  const sub = wrapper ? wrapper.querySelector('.matrix-sub') : null;
  if (sub) sub.textContent = `> ${erpName} SELECTED — CLICK TO CHOOSE MODULES →`;

  // Load modules for this ERP
  loadModulesForErp(erpName);

  // Update step 2 label
  document.getElementById('step2-erp-label').textContent =
    `Select which ${erpName} modules are in scope for your implementation`;
}

function confirmOtherErp(value) {
  const name = value.trim();
  if (!name) {
    state.selectedErp = null;
    document.getElementById('step1-next').disabled = true;
    return;
  }
  state.selectedErp = name;
  state.selectedModules = [];
  document.getElementById('step1-next').disabled = false;
  const wrapper2 = document.getElementById('step1-next-wrapper');
  if (wrapper2) { wrapper2.classList.add('unlocked'); wrapper2.style.opacity='1'; wrapper2.style.pointerEvents='auto'; }
  const sub2 = wrapper2 ? wrapper2.querySelector('.matrix-sub') : null;
  if (sub2) sub2.textContent = `> ${name} SELECTED — CLICK TO CHOOSE MODULES →`;
  loadModulesForErp('Other');
  document.getElementById('step2-erp-label').textContent =
    `Select which ${name} modules are in scope for your implementation`;
}

function selectErpFromSidebar(erpName) {
  selectErp(erpName);
  if (state.currentStep > 1) goToStep(1);
}

const GENERIC_MODULES = [
  'Financial Management', 'Accounts Payable', 'Accounts Receivable',
  'General Ledger', 'Fixed Assets', 'Cash & Banking',
  'Procurement', 'Inventory Management', 'Supply Chain',
  'Sales & Order Management', 'Human Resources', 'Payroll',
  'Project Management', 'Manufacturing', 'Reporting & Analytics',
  'System Administration', 'Integrations', 'Compliance & Audit',
];

function loadModulesForErp(erpName) {
  const moduleGrid = document.getElementById('module-grid');
  moduleGrid.innerHTML = '<div style="color:#6B7280;padding:16px;text-align:center;grid-column:1/-1;">Loading modules…</div>';

  const renderModules = (modules) => {
    moduleGrid.innerHTML = '';
    const list = modules.length ? modules : GENERIC_MODULES;
    list.forEach(mod => {
      const card = document.createElement('div');
      card.className = 'module-card';
      card.dataset.module = mod;
      card.innerHTML = `<div class="module-checkbox">✓</div><span>${mod}</span>`;
      card.addEventListener('click', () => toggleModule(mod, card));
      moduleGrid.appendChild(card);
    });
    updateModuleCount();
  };

  if (erpName === 'Other') {
    renderModules(GENERIC_MODULES);
    return;
  }

  fetch(`/api/modules/${encodeURIComponent(erpName)}`)
    .then(r => { if (!r.ok) throw new Error(`${r.status}`); return r.json(); })
    .then(data => renderModules(data.modules || []))
    .catch(() => renderModules(GENERIC_MODULES));
}

function toggleModule(modName, card) {
  if (state.selectedModules.includes(modName)) {
    state.selectedModules = state.selectedModules.filter(m => m !== modName);
    card.classList.remove('selected');
  } else {
    state.selectedModules.push(modName);
    card.classList.add('selected');
  }
  updateModuleCount();
}

function selectAllModules() {
  document.querySelectorAll('.module-card').forEach(card => {
    const mod = card.dataset.module;
    if (!state.selectedModules.includes(mod)) {
      state.selectedModules.push(mod);
    }
    card.classList.add('selected');
  });
  updateModuleCount();
}

function clearAllModules() {
  state.selectedModules = [];
  document.querySelectorAll('.module-card').forEach(c => c.classList.remove('selected'));
  updateModuleCount();
}

function updateModuleCount() {
  const count = state.selectedModules.length;
  document.getElementById('module-count').textContent = `${count} module${count !== 1 ? 's' : ''} selected`;
  document.getElementById('step2-next').disabled = count === 0;
}

// ─── Form Validation (Step 3) ─────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', () => {
  const requiredFields = ['company-name', 'company-size', 'industry', 'business-process'];
  requiredFields.forEach(id => {
    document.getElementById(id).addEventListener('input', checkStep3);
    document.getElementById(id).addEventListener('change', checkStep3);
  });
  checkStep3(); // initialise button state on page load

  document.getElementById('business-process').addEventListener('input', function() {
    const len = this.value.length;
    const el  = document.getElementById('char-count');
    el.textContent = len < 50 ? `${len} / 50 characters minimum` : `${len} characters ✓`;
    el.style.color  = len < 50 ? '#EF4444' : '#059669';
  });

  // Prevent native label→input double-toggle on compliance chips
  // (label wrapping a display:none checkbox fires onclick AND native toggle — results in cb.checked always flipping back)
  document.querySelectorAll('#compliance-checkboxes .compliance-chip input[type="checkbox"]').forEach(cb => {
    cb.addEventListener('click', e => e.preventDefault());
  });
});

function checkStep3() {
  const company  = document.getElementById('company-name').value.trim();
  const size     = document.getElementById('company-size').value;
  const industry = document.getElementById('industry').value;
  const process  = document.getElementById('business-process').value.trim();
  document.getElementById('step3-next').disabled = !(company && size && industry && process.length >= 50);
}

// ─── Document Type Selection ──────────────────────────────────────────────────

function toggleDocType(docKey) {
  const card = document.querySelector(`.doc-type-card[data-doc="${docKey}"]`);
  if (!card) return;

  if (state.selectedDocTypes.includes(docKey)) {
    state.selectedDocTypes = state.selectedDocTypes.filter(d => d !== docKey);
    card.classList.remove('selected');
  } else {
    state.selectedDocTypes.push(docKey);
    card.classList.add('selected');
  }
  updateDocCount();
}

function selectDocGroup(groupKey) {
  // Match by data-pillar (new pillar grouping) or data-format (legacy / excel)
  document.querySelectorAll('.doc-type-card').forEach(card => {
    if (card.dataset.pillar === groupKey || card.dataset.format === groupKey) {
      const key = card.dataset.doc;
      if (!state.selectedDocTypes.includes(key)) {
        state.selectedDocTypes.push(key);
      }
      card.classList.add('selected');
    }
  });
  updateDocCount();
}

function updateDocCount() {
  const count = state.selectedDocTypes.length;
  document.getElementById('selected-docs-count').textContent =
    `${count} document${count !== 1 ? 's' : ''} selected`;
  document.getElementById('step4-next').disabled = count === 0;
}

// ─── Review Summary ───────────────────────────────────────────────────────────

function buildReviewSummary() {
  const company  = document.getElementById('company-name').value.trim();
  const project  = document.getElementById('project-name').value.trim() || `${company} ${state.selectedErp} Implementation`;
  const size     = document.getElementById('company-size').value;
  const industry = document.getElementById('industry').value;
  const process  = document.getElementById('business-process').value.trim();

  const cards = [
    { label: 'ERP System', value: state.selectedErp, sub: '' },
    { label: 'Company', value: company, sub: size },
    { label: 'Industry', value: industry, sub: '' },
    { label: 'Project Name', value: project, sub: '' },
    { label: 'Modules in Scope', value: `${state.selectedModules.length} modules`, sub: state.selectedModules.slice(0, 3).join(', ') + (state.selectedModules.length > 3 ? ` +${state.selectedModules.length - 3} more` : '') },
    { label: 'Documents to Generate', value: `${state.selectedDocTypes.length} documents`, sub: '' },
  ];

  const grid = document.getElementById('review-grid');
  grid.innerHTML = cards.map(c => `
    <div class="review-card">
      <div class="review-card-label">${c.label}</div>
      <div class="review-card-value">${c.value}</div>
      ${c.sub ? `<div class="review-card-sub">${c.sub}</div>` : ''}
    </div>
  `).join('');

  // Show doc types as tags
  const docTagsHtml = state.selectedDocTypes.map(key => {
    const dt = getDocTypeName(key);
    return `<span class="review-tag">${dt}</span>`;
  }).join('');
  grid.innerHTML += `
    <div class="review-card" style="grid-column: 1/-1">
      <div class="review-card-label">Selected Documents</div>
      <div style="margin-top:8px">${docTagsHtml}</div>
    </div>
  `;

  // Estimate time (roughly 45s per AI document, 5s for Excel-only)
  const wordDocs   = state.selectedDocTypes.filter(d => !['project_plan','data_migration','gap_analysis_xl','uat_scripts','config_workbook'].includes(d)).length;
  const excelDocs  = state.selectedDocTypes.length - wordDocs;
  const estimateMins = Math.ceil((wordDocs * 45 + excelDocs * 5) / 60);
  document.getElementById('estimate-time').textContent = `~${estimateMins}-${estimateMins + 5} minutes`;
}

function getDocTypeName(key) {
  const names = {
    frd: 'FRD', fdd: 'FDD', technical_spec: 'Tech Spec',
    training_manual_user: 'Training (User)', training_manual_admin: 'Training (Admin)',
    config_guide: 'Config Guide', project_charter: 'Project Charter',
    gap_analysis: 'Gap Analysis', change_management: 'Change Mgmt Plan',
    golive_checklist: 'Go-Live Checklist', project_plan: 'Project Plan',
    data_migration: 'Data Migration', gap_analysis_xl: 'Gap Analysis (XL)',
    uat_scripts: 'UAT Scripts', config_workbook: 'Config Workbook',
  };
  return names[key] || key;
}

// ─── Document Generation ──────────────────────────────────────────────────────

function updateFileList(files) {
  const grid = document.getElementById('files-grid');
  grid.innerHTML = files.map((f, i) => {
    const ext = f.filename.split('.').pop().toUpperCase();
    const icon = ext === 'DOCX' ? '📄' : '📊';
    const pdfBtn = (ext === 'DOCX' && f.pdf_filename)
      ? `<button class="btn-pdf" onclick="event.stopPropagation();downloadPdf('${f.pdf_filename}')">⬇ PDF</button>`
      : '';
    return `
      <div class="file-card" onclick="selectDocPreview(${i})" style="cursor:pointer;">
        <div class="file-icon">${icon}</div>
        <div class="file-info">
          <div class="file-name" title="${f.filename}">${f.doc_name || f.filename}</div>
          <div class="file-meta">
            <span class="file-size">${f.size || ''}</span>
            <span class="file-format-badge ${ext.toLowerCase()}">${ext}</span>
          </div>
        </div>
        <div style="display:flex;gap:6px;flex-shrink:0;">
          <button class="btn-download" onclick="event.stopPropagation();downloadFile('${f.filename}')">⬇ DOCX</button>
          ${pdfBtn}
        </div>
      </div>
    `;
  }).join('');
}

function downloadPdf(filename) {
  const a = document.createElement('a');
  a.href = `/api/download-pdf/${encodeURIComponent(filename)}`;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
}

let _currentPreviewIndex = 0;

function selectDocPreview(index) {
  _currentPreviewIndex = index;
  const sel = document.getElementById('preview-doc-select');
  if (sel) sel.value = index;
  loadDocPreview(index);
}

function populatePreviewSelect(files) {
  const sel = document.getElementById('preview-doc-select');
  if (!sel) return;
  sel.innerHTML = files.map((f, i) =>
    `<option value="${i}">${f.doc_name || f.filename}</option>`
  ).join('');
}

async function loadDocPreview(index) {
  if (!state.jobId) return;
  _currentPreviewIndex = index;
  const panel   = document.getElementById('doc-preview-panel');
  const content = document.getElementById('doc-preview-content');
  if (!panel || !content) return;
  panel.style.display = 'block';
  content.innerHTML = '<div style="text-align:center;padding:40px;color:#6B7280;">Loading preview...</div>';

  const wordBtn = document.getElementById('preview-word-btn');
  const pdfBtn  = document.getElementById('preview-pdf-btn');
  if (wordBtn) wordBtn.style.display = 'none';
  if (pdfBtn)  pdfBtn.style.display  = 'none';

  try {
    const res  = await fetch(`/api/preview/${state.jobId}/${index}`);
    const data = await res.json();
    if (data.html) {
      content.innerHTML = data.html;
      const f = state.generatedFiles[index];
      if (f && wordBtn) {
        wordBtn.style.display = 'inline-flex';
        wordBtn.onclick = () => downloadFile(f.filename);
      }
      if (f && f.pdf_filename && pdfBtn) {
        pdfBtn.style.display = 'inline-flex';
        pdfBtn.onclick = () => downloadPdf(f.pdf_filename);
      }
    } else {
      content.innerHTML = '<div style="color:#DC2626;padding:20px;">Preview unavailable — download the Word file to view this document.</div>';
    }
  } catch (e) {
    content.innerHTML = '<div style="color:#DC2626;padding:20px;">Preview unavailable — download the Word file to view this document.</div>';
  }
}

function downloadCurrentDocWord() {
  const f = state.generatedFiles[_currentPreviewIndex];
  if (f) downloadFile(f.filename);
}

function downloadCurrentDocPdf() {
  const f = state.generatedFiles[_currentPreviewIndex];
  if (f && f.pdf_filename) downloadPdf(f.pdf_filename);
}

function downloadFile(filename) {
  const a = document.createElement('a');
  a.href = `/api/download/${encodeURIComponent(filename)}`;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
}

function downloadAll() {
  if (!state.jobId) return;
  const a = document.createElement('a');
  a.href = `/api/download-all/${state.jobId}`;
  a.download = `ERP_Implementation_Docs.zip`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
}

function showGenerationError(message) {
  const genBtn = document.getElementById('generate-btn');
  genBtn.disabled = false;
  genBtn.innerHTML = '⚡ Generate All Documents';

  const errorLog = document.getElementById('error-log');
  const errorList = document.getElementById('error-list');
  errorLog.style.display = 'block';
  errorList.innerHTML = `<div class="error-item">${message}</div>`;
}

function resetForm() {
  _pollFailCount    = 0;
  _pollSuccessCount = 0;

  // Reset state
  state.currentStep = 1;
  state.selectedErp = null;
  state.selectedModules = [];
  state.selectedDocTypes = [];
  state.jobId = null;
  state.generatedFiles = [];

  if (state.pollInterval) {
    clearInterval(state.pollInterval);
    state.pollInterval = null;
  }

  // Reset UI
  document.querySelectorAll('.erp-card').forEach(c => c.classList.remove('selected'));
  document.querySelectorAll('.erp-sidebar-item').forEach(c => c.classList.remove('active'));
  document.querySelectorAll('.module-card').forEach(c => c.classList.remove('selected'));
  document.querySelectorAll('.doc-type-card').forEach(c => c.classList.remove('selected'));

  document.getElementById('company-name').value = '';
  document.getElementById('project-name').value = '';
  document.getElementById('company-size').value = '';
  document.getElementById('industry').value = '';
  document.getElementById('business-process').value = '';
  document.getElementById('char-count').textContent = '0 characters';
  document.getElementById('module-count').textContent = '0 modules selected';
  document.getElementById('selected-docs-count').textContent = '0 documents selected';

  document.getElementById('progress-section').style.display = 'none';
  const previewPanel = document.getElementById('doc-preview-panel');
  if (previewPanel) previewPanel.style.display = 'none';
  _currentPreviewIndex = 0;
  document.getElementById('generate-btn').disabled = false;
  document.getElementById('generate-btn').innerHTML = '<span class="btn-icon">⚡</span> Generate All Documents';
  document.getElementById('generate-btn').style.background = '';
  document.getElementById('reset-btn').style.display = 'none';
  document.getElementById('back-to-4').style.display = '';

  // Go to step 1
  document.querySelectorAll('.form-section').forEach(s => s.classList.remove('active'));
  document.getElementById('step-1').classList.add('active');
  for (let i = 1; i <= 5; i++) {
    const ind = document.getElementById(`step-indicator-${i}`);
    ind.classList.remove('active', 'completed');
    if (i === 1) ind.classList.add('active');
  }

  window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ─── Compliance Panel ─────────────────────────────────────────────────────────

function toggleCompliance() {
  const panel = document.getElementById('compliance-panel');
  const icon  = document.getElementById('compliance-toggle-icon');
  if (!panel) return;
  const isOpen = panel.style.display !== 'none';
  panel.style.display = isOpen ? 'none' : 'block';
  if (icon) icon.style.transform = isOpen ? '' : 'rotate(180deg)';
}

function updateComplianceChip(label) {
  const cb = label.querySelector('input[type="checkbox"]');
  if (!cb) return;
  cb.checked = label.classList.contains('selected');
  label.style.borderColor = cb.checked ? '#1A56DB' : '';
  label.style.background  = cb.checked ? '#EFF6FF' : '';
}


// ─── Keyboard Shortcuts ────────────────────────────────────────────────────────
document.addEventListener('keydown', e => {
  if (e.key === 'ArrowRight' && e.altKey) {
    const nextBtn = document.querySelector(`#step-${state.currentStep} .btn-primary`);
    if (nextBtn && !nextBtn.disabled) nextBtn.click();
  }
  if (e.key === 'ArrowLeft' && e.altKey) {
    const backBtn = document.querySelector(`#step-${state.currentStep} .btn-outline`);
    if (backBtn) backBtn.click();
  }
});

/* ═══════════════════════════════════════════════════════════
   WOW EFFECTS
   ═══════════════════════════════════════════════════════════ */

// ─── 2. ERP BRAND COLORS ─────────────────────────────────────
const ERP_BRAND = {
  'SAP S/4HANA':                             '#0F7CC0',
  'Microsoft Dynamics 365 F&O':              '#0078D4',
  'Microsoft Dynamics 365 Business Central': '#0078D4',
  'Oracle Fusion Cloud ERP':                 '#C74634',
  'Oracle NetSuite':                         '#35B757',
  'Workday':                                 '#F5A623',
  'Infor CloudSuite':                        '#6B3FA0',
  'Epicor ERP':                              '#E05A1C',
  'Sage Intacct':                            '#00B050',
  'IFS Cloud':                               '#0071CE',
};

document.addEventListener('DOMContentLoaded', () => {
  // Apply brand glow + 3D tilt to ERP cards
  document.querySelectorAll('.erp-card').forEach(card => {
    const color = ERP_BRAND[card.dataset.erp] || '#1A56DB';
    card.style.setProperty('--erp-glow', color);

    card.addEventListener('mousemove', e => {
      const r = card.getBoundingClientRect();
      const x = (e.clientX - r.left) / r.width  - 0.5;
      const y = (e.clientY - r.top)  / r.height - 0.5;
      card.style.transform = `translateY(-6px) perspective(600px) rotateY(${x * 10}deg) rotateX(${-y * 8}deg)`;
      card.classList.add('brand-glow');
    });
    card.addEventListener('mouseleave', () => {
      card.style.transform = '';
      card.classList.remove('brand-glow');
    });
  });

  // Dark mode persistence
  if (localStorage.getItem('erp-dark') === '1') {
    document.body.classList.add('dark-mode');
    const btn = document.getElementById('dark-mode-btn');
    if (btn) btn.textContent = '☀️ Light';
  }
  updateBgVideos();

  // Initial stagger on ERP cards
  staggerCards('#erp-grid .erp-card');
});

// ─── 3. STAGGER ──────────────────────────────────────────────
function staggerCards(selector, delay = 0) {
  document.querySelectorAll(selector).forEach((el, i) => {
    el.classList.remove('stagger-child');
    void el.offsetWidth;
    el.classList.add('stagger-child');
    el.style.animationDelay = `${delay + i * 45}ms`;
  });
}

// ─── 7. SLIDE TRANSITIONS (override goToStep) ─────────────────
function goToStep(step) {
  if (!validateStep(state.currentStep)) return;

  const dir = step > state.currentStep ? 1 : -1;
  const oldEl = document.getElementById(`step-${state.currentStep}`);

  // Slide out
  Object.assign(oldEl.style, {
    transition: 'opacity .18s ease, transform .18s ease',
    opacity: '0',
    transform: `translateX(${dir * -24}px)`,
  });

  setTimeout(() => {
    oldEl.classList.remove('active');
    Object.assign(oldEl.style, { transition:'', opacity:'', transform:'' });

    // Update indicators
    document.getElementById(`step-indicator-${state.currentStep}`).classList.remove('active');
    document.getElementById(`step-indicator-${state.currentStep}`).classList.add('completed');
    state.currentStep = step;

    for (let i = 1; i <= 5; i++) {
      const ind = document.getElementById(`step-indicator-${i}`);
      ind.classList.remove('active', 'completed');
      if (i < step) ind.classList.add('completed');
      else if (i === step) ind.classList.add('active');
    }

    // Slide in
    const newEl = document.getElementById(`step-${step}`);
    newEl.style.opacity = '0';
    newEl.style.transform = `translateX(${dir * 24}px)`;
    newEl.classList.add('active');

    requestAnimationFrame(() => {
      Object.assign(newEl.style, { transition:'opacity .28s ease, transform .28s cubic-bezier(.34,1.1,.64,1)', opacity:'1', transform:'translateX(0)' });
      setTimeout(() => Object.assign(newEl.style, { transition:'', transform:'', opacity:'' }), 320);
    });

    if (step === 5) buildReviewSummary();
    if (step === 3) checkStep3(); // re-evaluate Next button when navigating back to step 3

    // Stagger cards on relevant steps
    if (step === 1) staggerCards('#erp-grid .erp-card');
    if (step === 2) setTimeout(() => staggerCards('#module-grid .module-card'), 50);
    if (step === 4) staggerCards('.doc-type-card', 0);

    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, 190);
}

// ─── 4. GENERATION OVERLAY ───────────────────────────────────
function showGenOverlay() {
  document.getElementById('gen-overlay').classList.add('active');
}
function hideGenOverlay() {
  document.getElementById('gen-overlay').classList.remove('active');
}
function updateGenOverlay(current, total, task, pct) {
  const pctEl = document.getElementById('gen-pct');
  if (pctEl) pctEl.textContent = Math.round(pct);
  const fill = document.getElementById('gen-bar-fill');
  if (fill) fill.style.width = `${pct}%`;
  const ctr = document.getElementById('gen-counter');
  if (ctr) ctr.textContent = current;
  const tot = document.getElementById('gen-total');
  if (tot) tot.textContent = ` / ${total}`;
  const tsk = document.getElementById('gen-task');
  if (tsk) tsk.textContent = task || '';
}

// ─── 5. CONFETTI ─────────────────────────────────────────────
function fireConfetti() {
  if (typeof confetti === 'undefined') return;
  const shoot = (o) => confetti({ particleCount: 70, spread: 65, origin: o, colors: ['#1A56DB','#06B6D4','#059669','#F59E0B'] });
  shoot({ y: 0.6 });
  setTimeout(() => shoot({ x: 0.15, y: 0.5 }), 280);
  setTimeout(() => shoot({ x: 0.85, y: 0.5 }), 560);
}

// ─── 9. NEURAL CANVAS ────────────────────────────────────────
let _neuralRaf = null;

function startNeuralCanvas() {
  const canvas = document.getElementById('neural-canvas');
  if (!canvas) return;
  const section = document.getElementById('progress-section');
  canvas.width  = section.offsetWidth;
  canvas.height = section.offsetHeight;
  const ctx = canvas.getContext('2d');

  const nodes = Array.from({ length: 55 }, () => ({
    x: Math.random() * canvas.width,
    y: Math.random() * canvas.height,
    vx: (Math.random() - .5) * .9,
    vy: (Math.random() - .5) * .9,
    r:  Math.random() * 2.2 + 1,
  }));

  function frame() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    nodes.forEach(n => {
      n.x += n.vx; n.y += n.vy;
      if (n.x < 0 || n.x > canvas.width)  n.vx *= -1;
      if (n.y < 0 || n.y > canvas.height) n.vy *= -1;
    });
    for (let i = 0; i < nodes.length; i++) {
      for (let j = i + 1; j < nodes.length; j++) {
        const dx = nodes[i].x - nodes[j].x, dy = nodes[i].y - nodes[j].y;
        const d  = Math.sqrt(dx*dx + dy*dy);
        if (d < 110) {
          ctx.beginPath();
          ctx.moveTo(nodes[i].x, nodes[i].y);
          ctx.lineTo(nodes[j].x, nodes[j].y);
          ctx.strokeStyle = `rgba(26,86,219,${.45 * (1 - d / 110)})`;
          ctx.lineWidth = .7;
          ctx.stroke();
        }
      }
      ctx.beginPath();
      ctx.arc(nodes[i].x, nodes[i].y, nodes[i].r, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(6,182,212,.65)';
      ctx.fill();
    }
    _neuralRaf = requestAnimationFrame(frame);
  }
  frame();
}

function stopNeuralCanvas() {
  if (_neuralRaf) { cancelAnimationFrame(_neuralRaf); _neuralRaf = null; }
}

// ─── startGeneration ──────────────────────────────────────────
async function startGeneration() {
  _pollFailCount    = 0;
  _pollSuccessCount = 0;

  const company  = document.getElementById('company-name').value.trim();
  const project  = document.getElementById('project-name').value.trim() || `${company} ${state.selectedErp} Implementation`;
  const size     = document.getElementById('company-size').value;
  const industry = document.getElementById('industry').value;
  const biz      = document.getElementById('business-process').value.trim();

  if (!state.selectedErp || !state.selectedModules.length || !state.selectedDocTypes.length ||
      !company || !size || !industry || !biz) {
    showGenerationError('Please complete all required steps before generating documents.');
    return;
  }

  const complianceChecked = [...document.querySelectorAll('input[name="compliance"]:checked')].map(c => c.value);

  const payload = {
    erp_system: state.selectedErp, modules: state.selectedModules,
    document_types: state.selectedDocTypes, company_name: company,
    project_name: project, company_size: size, industry,
    business_process: biz,
    compliance_requirements: complianceChecked,
    data_residency:    document.getElementById('data-residency')?.value || '',
    audit_log_retention: document.getElementById('audit-retention')?.value || '',
    compliance_notes:  document.getElementById('compliance-notes')?.value.trim() || '',
  };

  const genBtn = document.getElementById('generate-btn');
  genBtn.disabled = true;
  genBtn.innerHTML = '<span class="spinner"></span> Generating...';
  document.getElementById('back-to-4').style.display = 'none';
  document.getElementById('progress-section').style.display = 'block';
  document.getElementById('generated-files').style.display = 'none';
  document.getElementById('error-log').style.display = 'none';

  showGenOverlay();
  startNeuralCanvas();

  try {
    const res  = await fetch('/api/generate', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify(payload) });
    const data = await res.json();
    if (!res.ok) { hideGenOverlay(); stopNeuralCanvas(); showGenerationError(data.error || 'Failed'); return; }
    state.jobId = data.job_id;
    state.pollInterval = setInterval(pollJobStatus, 3000);
  } catch (err) {
    hideGenOverlay(); stopNeuralCanvas(); showGenerationError('Network error: ' + err.message);
  }
}

// ─── VIDEO BACKGROUNDS + CARD HOVER ──────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Start background videos
  ['bg-dark', 'bg-light'].forEach(id => {
    const v = document.getElementById(id);
    if (v) v.play().catch(() => {});
  });

  // Shared card-hover video
  const cardVid = document.getElementById('card-video');
  if (cardVid) {
    // Pre-load
    cardVid.load();

    function attachCardVideo(card) {
      card.addEventListener('mouseenter', () => {
        const r = card.getBoundingClientRect();
        // Size to card exactly — CSS mask creates the border ring
        Object.assign(cardVid.style, {
          left:   r.left + 'px',
          top:    r.top  + 'px',
          width:  r.width  + 'px',
          height: r.height + 'px',
          opacity: '1',
        });
        cardVid.play().catch(() => {});
      });

      card.addEventListener('mouseleave', () => {
        if (!card.classList.contains('selected')) {
          cardVid.style.opacity = '0';
        }
      });

      card.addEventListener('click', () => {
        setTimeout(() => {
          if (card.classList.contains('selected')) {
            const r = card.getBoundingClientRect();
            Object.assign(cardVid.style, {
              left:   r.left + 'px',
              top:    r.top  + 'px',
              width:  r.width  + 'px',
              height: r.height + 'px',
              opacity: '1',
            });
            cardVid.play().catch(() => {});
          } else {
            cardVid.style.opacity = '0';
          }
        }, 50);
      });
    }

    document.querySelectorAll('.erp-card').forEach(attachCardVideo);

    // Hide card video on scroll (re-position would be needed)
    window.addEventListener('scroll', () => { cardVid.style.opacity = '0'; }, { passive: true });
  }
});

// Update background videos when dark mode changes
function updateBgVideos() {
  const dark = document.body.classList.contains('dark-mode');
  // Legacy fullscreen videos (z-index -2, behind floating layer)
  const bgD = document.getElementById('bg-dark');
  const bgL = document.getElementById('bg-light');
  if (bgD) bgD.style.opacity = dark ? '0.28' : '0';
  if (bgL) bgL.style.opacity = dark ? '0'    : '0.45';
  // Floating foreground video + overlay — this is what's actually visible
  const floatVid = document.getElementById('bg-floating-video');
  const overlay  = document.getElementById('bg-floating-overlay');
  if (floatVid) floatVid.style.opacity = dark ? '0.38' : '0.20';
  if (overlay)  overlay.style.background = dark
    ? 'rgba(10,15,30,0.72)'
    : 'rgba(240,248,255,0.55)';
}

// ─── 6. DARK MODE ────────────────────────────────────────────
function toggleDarkMode() {
  const on = document.body.classList.toggle('dark-mode');
  localStorage.setItem('erp-dark', on ? '1' : '0');
  const btn = document.getElementById('dark-mode-btn');
  if (btn) btn.textContent = on ? '☀️ Light' : '🌙 Dark';
  updateBgVideos();
}

// ─── pollJobStatus ────────────────────────────────────────────
let _pollFailCount   = 0;
let _pollSuccessCount = 0;

function retryConnection() {
  if (!state.jobId) return;
  _pollFailCount = 0;
  const errLog = document.getElementById('error-log');
  if (errLog) errLog.style.display = 'none';
  document.getElementById('progress-task').textContent = 'Reconnecting...';
  if (!state.pollInterval) {
    state.pollInterval = setInterval(pollJobStatus, 3000);
  }
}

async function pollJobStatus() {
  if (!state.jobId) return;

  const controller = new AbortController();
  const reqTimeout = setTimeout(() => controller.abort(), 20000);

  try {
    const res = await fetch(`/api/status/${state.jobId}`, { signal: controller.signal });
    clearTimeout(reqTimeout);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const job = await res.json();
    _pollFailCount = 0;
    _pollSuccessCount++;
    const pct = job.percentage || 0;

    document.getElementById('progress-bar').style.width   = `${pct}%`;
    document.getElementById('progress-current').textContent = job.progress || 0;
    document.getElementById('progress-total').textContent   = job.total    || 0;
    document.getElementById('progress-task').textContent    = job.current_task || '';

    updateGenOverlay(job.progress || 0, job.total || 0, job.current_task || '', pct);

    if (job.files?.length) {
      state.generatedFiles = job.files;
      updateFileList(job.files);
      document.getElementById('generated-files').style.display = 'block';
    }

    if (job.errors?.length) {
      const isTpl = e => e.includes('switching to Template Mode') || e.includes('[TEMPLATE');
      const realErrors = job.errors.filter(e => !isTpl(e));
      const hasTpl = job.errors.some(isTpl);
      let html = '';
      if (hasTpl)
        html += `<div class="error-item" style="background:rgba(245,158,11,.1);color:#92400E;"><strong>📋 Template Mode</strong> — The AI service is unavailable (no API credit), so documents were generated as professional templates. Add a valid API key for AI-personalised content. Your documents still downloaded.</div>`;
      html += realErrors.map(e => `<div class="error-item">${e}</div>`).join('');
      if (html) {
        // Only call it an "error" when there are real errors; Template Mode alone is a notice.
        const titleEl = document.getElementById('error-log-title');
        if (titleEl) titleEl.textContent = realErrors.length
          ? '⚠️ Errors During Generation'
          : 'ℹ️ Generation Notice';
        document.getElementById('error-log').style.display='block';
        document.getElementById('error-list').innerHTML=html;
      }
    }

    if (job.status === 'completed' || job.status === 'failed') {
      clearInterval(state.pollInterval); state.pollInterval = null;
      hideGenOverlay(); stopNeuralCanvas();

      if (job.status === 'completed') {
        document.getElementById('progress-bar').style.width = '100%';
        const tplMode = job.errors?.some(e => e.includes('switching to Template Mode'));
        if (tplMode) {
          document.getElementById('progress-task').textContent = '📋 Generated as Templates';
          document.getElementById('generate-btn').innerHTML    = '📋 Generated as Templates';
          document.getElementById('generate-btn').style.background = '#B45309';
          document.getElementById('api-warning').style.display = 'flex';
        } else {
          document.getElementById('progress-task').textContent = '✅ Generation complete!';
          document.getElementById('generate-btn').innerHTML    = '✅ Generation Complete';
          document.getElementById('generate-btn').style.background = '#059669';
          fireConfetti();
        }
        if (job.files?.length > 1) document.getElementById('download-all-btn').style.display = 'inline-flex';
        document.getElementById('reset-btn').style.display = 'inline-flex';

        // Populate preview select and auto-load first document
        if (job.files?.length) {
          populatePreviewSelect(job.files);
          loadDocPreview(0);
        }
      } else {
        document.getElementById('progress-task').textContent = '❌ Generation failed.';
        document.getElementById('generate-btn').disabled = false;
        document.getElementById('generate-btn').innerHTML = '⚡ Retry Generation';
      }
    }
  } catch (err) {
    clearTimeout(reqTimeout);
    _pollFailCount++;
    console.warn(`Poll error #${_pollFailCount}:`, err.message || err);

    // Higher threshold before first success (server may still be warming up)
    const threshold = _pollSuccessCount > 0 ? 10 : 20;

    if (_pollFailCount >= threshold) {
      clearInterval(state.pollInterval); state.pollInterval = null;
      hideGenOverlay(); stopNeuralCanvas();
      _showConnectionLostError();
    }
  }
}

function _showConnectionLostError() {
  const genBtn = document.getElementById('generate-btn');
  if (genBtn) { genBtn.disabled = false; genBtn.innerHTML = '⚡ Generate All Documents'; }
  const errLog  = document.getElementById('error-log');
  const errList = document.getElementById('error-list');
  if (errLog && errList) {
    errLog.style.display = 'block';
    errList.innerHTML = `
      <div class="error-item" style="display:flex;flex-direction:column;gap:10px;">
        <span>⚠️ Lost connection to the server after multiple retries. Your documents may still be generating in the background.</span>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button onclick="retryConnection()" style="padding:6px 14px;background:#2563EB;color:#fff;border:none;border-radius:6px;cursor:pointer;font-size:13px;">🔄 Retry Connection</button>
          <button onclick="location.reload()" style="padding:6px 14px;background:#6B7280;color:#fff;border:none;border-radius:6px;cursor:pointer;font-size:13px;">↺ Refresh Page</button>
        </div>
      </div>`;
  }
}
