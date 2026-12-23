"""
Generate FRD and FDD Word documents for the ERP Implementation Software Specialist App.
Run: python tools/generate_app_docs.py
"""

from datetime import datetime
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

OUTPUT_DIR = Path(__file__).parent.parent / ".tmp"
OUTPUT_DIR.mkdir(exist_ok=True)

DATE = datetime.now().strftime("%B %d, %Y")
VERSION = "1.0"

# RGBColor for text runs
NAVY   = RGBColor(0x0F, 0x1F, 0x3D)
BLUE   = RGBColor(0x1A, 0x56, 0xDB)
CYAN   = RGBColor(0x06, 0xB6, 0xD4)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
GREEN  = RGBColor(0x05, 0x96, 0x69)
ORANGE = RGBColor(0xF5, 0x9E, 0x0B)
RED    = RGBColor(0xDC, 0x26, 0x26)
TEXT   = RGBColor(0x37, 0x41, 0x51)

# Hex strings for XML cell shading
NAVY_HEX  = "0F1F3D"
BLUE_HEX  = "1A56DB"
GREY_HEX  = "F1F5F9"
WHITE_HEX = "FFFFFF"


# ── Helpers ────────────────────────────────────────────────────────────────────

def set_cell_bg(cell, hex_color: str):
    """hex_color is a 6-char hex string like '0F1F3D'."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def set_cell_borders(cell, color="E2E8F0"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        border = OxmlElement(f"w:{side}")
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), "4")
        border.set(qn("w:color"), color)
        tcBorders.append(border)
    tcPr.append(tcBorders)


def add_run(para, text, bold=False, italic=False, size=10, color=None, font="Calibri"):
    run = para.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.name = font
    run.font.size = Pt(size)
    if color:
        run.font.color.rgb = color
    return run


def cover_page(doc, title, subtitle, doc_id, version, date):
    """Generate a branded cover page."""
    doc.add_section()
    # Dark header strip
    hdr_table = doc.add_table(rows=1, cols=1)
    hdr_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr_cell = hdr_table.cell(0, 0)
    set_cell_bg(hdr_cell, NAVY_HEX)
    hdr_cell.width = Cm(21)
    p = hdr_cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(28)
    p.paragraph_format.space_after = Pt(6)
    add_run(p, "ERP IMPLEMENTATION SOFTWARE SPECIALIST", bold=True, size=11, color=CYAN)

    p2 = hdr_cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(28)
    add_run(p2, "AI-Powered Documentation Platform", size=10, color=RGBColor(0xBF, 0xDB, 0xFE))

    doc.add_paragraph()

    # Title
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.paragraph_format.space_before = Pt(36)
    add_run(t, title, bold=True, size=28, color=NAVY, font="Calibri")

    # Subtitle
    s = doc.add_paragraph()
    s.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_run(s, subtitle, size=14, color=BLUE)

    doc.add_paragraph()
    doc.add_paragraph()

    # Metadata table
    meta = doc.add_table(rows=4, cols=2)
    meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    meta.style = "Table Grid"
    rows_data = [
        ("Document ID", doc_id),
        ("Version", version),
        ("Date", date),
        ("Classification", "Internal — Confidential"),
    ]
    for i, (label, value) in enumerate(rows_data):
        lc, vc = meta.cell(i, 0), meta.cell(i, 1)
        set_cell_bg(lc, GREY_HEX)
        set_cell_borders(lc)
        set_cell_borders(vc)
        lp = lc.paragraphs[0]
        vp = vc.paragraphs[0]
        lp.paragraph_format.space_before = Pt(4)
        lp.paragraph_format.space_after  = Pt(4)
        vp.paragraph_format.space_before = Pt(4)
        vp.paragraph_format.space_after  = Pt(4)
        add_run(lp, label, bold=True, size=10, color=NAVY)
        add_run(vp, value, size=10, color=TEXT)

    doc.add_page_break()


def section_heading(doc, text, level=1):
    """Add a styled section heading."""
    if level == 1:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after  = Pt(6)
        # Underline via bottom border
        pPr = p._p.get_or_add_pPr()
        pBdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:color"), BLUE_HEX)
        pBdr.append(bottom)
        pPr.append(pBdr)
        add_run(p, text, bold=True, size=14, color=NAVY)
    elif level == 2:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after  = Pt(4)
        add_run(p, text, bold=True, size=12, color=BLUE)
    else:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after  = Pt(2)
        add_run(p, text, bold=True, size=11, color=TEXT)
    return p


def body_para(doc, text, indent=False):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.space_after = Pt(4)
    add_run(p, text, size=10, color=TEXT)
    return p


def bullet(doc, text, level=0):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Cm(0.5 + level * 0.5)
    p.paragraph_format.space_after = Pt(2)
    add_run(p, text, size=10, color=TEXT)
    return p


def req_table(doc, headers, rows, col_widths=None):
    """Add a styled requirements table."""
    tbl = doc.add_table(rows=1+len(rows), cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Header row
    hdr = tbl.rows[0]
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        set_cell_bg(cell, NAVY_HEX)
        set_cell_borders(cell, "1A56DB")
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after  = Pt(4)
        add_run(p, h, bold=True, size=9, color=WHITE)

    # Data rows
    for ri, row_data in enumerate(rows):
        row = tbl.rows[ri + 1]
        bg = GREY_HEX if ri % 2 == 0 else WHITE_HEX
        for ci, val in enumerate(row_data):
            cell = row.cells[ci]
            set_cell_bg(cell, bg)
            set_cell_borders(cell)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after  = Pt(3)
            bold = (ci == 0)
            color = BLUE if ci == 0 else TEXT
            add_run(p, str(val), bold=bold, size=9, color=color)

    if col_widths:
        for ri in range(len(tbl.rows)):
            for ci, w in enumerate(col_widths):
                tbl.rows[ri].cells[ci].width = Cm(w)

    doc.add_paragraph()
    return tbl


def info_box(doc, label, text, bg=None):
    """Shaded info / note box."""
    bg = bg or GREY_HEX
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.LEFT
    cell = tbl.cell(0, 0)
    set_cell_bg(cell, bg)
    set_cell_borders(cell, "CBD5E1")
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after  = Pt(6)
    p.paragraph_format.left_indent  = Cm(0.3)
    add_run(p, label + "  ", bold=True, size=10, color=NAVY)
    add_run(p, text, size=10, color=TEXT)
    doc.add_paragraph()


# ══════════════════════════════════════════════════════════════════════════════
#  FRD
# ══════════════════════════════════════════════════════════════════════════════

def generate_frd():
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin    = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin   = Cm(2.5)
        section.right_margin  = Cm(2.0)

    cover_page(
        doc,
        title    = "Functional Requirements Document",
        subtitle = "ERP Implementation Software Specialist App",
        doc_id   = "ERPS-FRD-001",
        version  = VERSION,
        date     = DATE,
    )

    # ── 1. Executive Summary ────────────────────────────────────────────────
    section_heading(doc, "1. Executive Summary")
    body_para(doc,
        "The ERP Implementation Software Specialist App is an AI-powered web application that "
        "transforms natural-language business process descriptions into comprehensive, "
        "professional-grade ERP implementation documentation. It serves ERP consultants, "
        "implementation specialists, and project managers across 11 supported ERP platforms."
    )
    body_para(doc,
        "The platform generates 15 document types in Word (.docx) and Excel (.xlsx) format — "
        "including Functional Requirements Documents, Functional Design Documents, Training "
        "Manuals, UAT Test Scripts, Data Migration Templates, and Project Plans — all grounded "
        "in each ERP vendor's out-of-box (OOB) standard configuration baseline."
    )

    info_box(doc, "Business Objective:",
        "Reduce ERP implementation document preparation time from days/weeks to under 5 minutes "
        "per document set, while maintaining consultant-grade quality, OOB-first methodology, "
        "and full ISO/regulatory compliance alignment.")

    # ── 2. Scope ────────────────────────────────────────────────────────────
    section_heading(doc, "2. Scope")
    section_heading(doc, "2.1 In Scope", level=2)
    for item in [
        "Document generation for 11 ERP systems (SAP S/4HANA, D365 F&O, D365 Business Central, Oracle Fusion Cloud ERP, Workday, Oracle NetSuite, Infor CloudSuite, Epicor ERP, Sage Intacct/Sage X3, IFS Cloud, Other/Custom)",
        "15 document types: 10 Word documents + 5 Excel workbooks",
        "AI content generation via Anthropic Claude API (claude-sonnet-4-6)",
        "OOB-first mandate — all documents start from vendor's out-of-box baseline",
        "ISO & regulatory compliance embedding (ISO 9001/14001/27001/45001, SOX, GDPR, IFRS, HIPAA)",
        "Solution Recommender — algorithmic ERP ranking + AI recommendation blueprint",
        "Integration Advisor — cross-ERP integration architecture with middleware matrix",
        "Error Reference Library — 500+ error codes across all 10 ERP systems with AI fallback",
        "Document Upload — parse Word, PDF, Excel files to enrich business process context",
        "Marketing landing page at / and application at /app",
        "REST API for all features (document generation, recommendations, errors, integrations)",
    ]:
        bullet(doc, item)

    section_heading(doc, "2.2 Out of Scope", level=2)
    for item in [
        "Direct integration with ERP systems (no live ERP connection)",
        "User authentication and multi-tenancy (single-user local deployment)",
        "Document storage beyond local .tmp/ directory",
        "Real-time collaboration or document versioning",
        "Mobile native applications",
    ]:
        bullet(doc, item)

    # ── 3. Stakeholders ─────────────────────────────────────────────────────
    section_heading(doc, "3. Stakeholders & Users")
    req_table(doc,
        headers=["Role", "Description", "Primary Use Case"],
        rows=[
            ("ERP Implementation Consultant", "Senior consultant leading client ERP projects", "Generate FRD, FDD, Tech Specs for client deliverables"),
            ("Project Manager", "Manages ERP implementation timeline and scope", "Generate Project Plans, Charters, Change Management Plans"),
            ("Business Analyst", "Gathers and documents business requirements", "Generate FRDs, Gap Analysis Reports, UAT Scripts"),
            ("Technical Architect", "Designs ERP solution architecture", "Generate Technical Specs, Config Guides, Integration designs"),
            ("Training Lead", "Designs and delivers ERP user training", "Generate Training Manuals (End User + Administrator)"),
            ("Pre-Sales / Solution Engineer", "Demonstrates ERP value to prospective clients", "Use Solution Recommender and ERP Comparison Matrix"),
        ],
        col_widths=[4.5, 5.5, 7.0],
    )

    # ── 4. Functional Requirements ───────────────────────────────────────────
    section_heading(doc, "4. Functional Requirements")

    # 4.1 ERP Selection
    section_heading(doc, "4.1 ERP Platform Selection", level=2)
    req_table(doc,
        headers=["ID", "Requirement", "Priority", "Acceptance Criteria"],
        rows=[
            ("FR-001", "The system shall display all 11 supported ERP platforms as selectable cards in Step 1", "Must Have", "All 11 ERP cards visible and clickable"),
            ("FR-002", "Selecting an ERP card shall highlight the selection and enable the Next button", "Must Have", "Visual selected state; Next button enabled"),
            ("FR-003", "The 'Other / Custom' option shall reveal a free-text input field for any ERP platform name", "Must Have", "Input visible; typed name used in all generated documents"),
            ("FR-004", "Clicking an ERP in the sidebar shall navigate the user to Step 1 with that ERP pre-selected", "Must Have", "Sidebar click selects ERP and scrolls to Step 1"),
            ("FR-005", "The system shall display ERP category, module count, and implementation methodology for each card", "Should Have", "Metadata visible on each card"),
        ],
        col_widths=[1.8, 6.5, 2.5, 6.2],
    )

    # 4.2 Module Selection
    section_heading(doc, "4.2 Module Selection", level=2)
    req_table(doc,
        headers=["ID", "Requirement", "Priority", "Acceptance Criteria"],
        rows=[
            ("FR-010", "Modules for the selected ERP shall be fetched from /api/modules and rendered as toggleable cards", "Must Have", "Module cards appear after ERP selection"),
            ("FR-011", "User shall be able to select multiple modules simultaneously", "Must Have", "Multiple modules selectable; count displayed"),
            ("FR-012", "Select All and Clear All controls shall be provided", "Must Have", "All modules selected/deselected in one click"),
            ("FR-013", "For 'Other / Custom' ERP, 18 generic modules shall be presented (Finance, GL, AP, AR, etc.)", "Must Have", "Generic modules render without API call"),
            ("FR-014", "Next button for Step 2 shall remain disabled until at least one module is selected", "Must Have", "Validation prevents empty module selection"),
        ],
        col_widths=[1.8, 6.5, 2.5, 6.2],
    )

    # 4.3 Project Details
    section_heading(doc, "4.3 Project Details", level=2)
    req_table(doc,
        headers=["ID", "Requirement", "Priority", "Acceptance Criteria"],
        rows=[
            ("FR-020", "User shall enter: Company Name, Project Name, Company Size, Industry, Business Process Description", "Must Have", "All fields required before proceeding"),
            ("FR-021", "Company Size shall be a dropdown: SMB / Mid-Market / Enterprise / Government & Public Sector", "Must Have", "Correct options available"),
            ("FR-022", "Industry shall be a dropdown with 12+ industry options", "Must Have", "Industry list covers major sectors"),
            ("FR-023", "Business Process Description shall be a textarea with live character count", "Must Have", "Character count updates on input"),
            ("FR-024", "User shall be able to upload a Word, PDF, Excel, CSV, or TXT file (max 20 MB) to enrich the description", "Must Have", "File parsed; text appended to textarea with source label"),
            ("FR-025", "Uploaded file text shall be extracted and appended to the Business Process Description field", "Must Have", "Extracted text visible in textarea after upload"),
        ],
        col_widths=[1.8, 6.5, 2.5, 6.2],
    )

    # 4.4 Document Generation
    section_heading(doc, "4.4 Document Generation", level=2)
    req_table(doc,
        headers=["ID", "Requirement", "Priority", "Acceptance Criteria"],
        rows=[
            ("FR-030", "User shall select from 15 document types (10 Word + 5 Excel) in Step 4", "Must Have", "All 15 document types visible and selectable"),
            ("FR-031", "Select All Word, Select All Excel, and Select All 15 shortcuts shall be provided", "Must Have", "One-click selection of document groups"),
            ("FR-032", "The system shall display an estimated generation time before generation starts", "Should Have", "Time estimate shown based on document count"),
            ("FR-033", "Generation shall run asynchronously; user shall see real-time progress (current doc / total)", "Must Have", "Progress bar and task label update every 3 seconds"),
            ("FR-034", "Each generated file shall be individually downloadable as it completes", "Must Have", "Download button appears per file as it generates"),
            ("FR-035", "All generated files shall be downloadable as a single ZIP archive", "Must Have", "Download All as ZIP button appears on completion"),
            ("FR-036", "Generation errors shall be displayed per document with the error message", "Must Have", "Error log section visible with per-doc errors"),
            ("FR-037", "All Word documents shall include branded cover page, table of contents, headers/footers", "Must Have", "Consistent formatting across all Word docs"),
            ("FR-038", "All Excel workbooks shall include data validation, colour-coded tables, and summary sheets", "Must Have", "Correct Excel formatting on all workbooks"),
        ],
        col_widths=[1.8, 6.5, 2.5, 6.2],
    )

    # 4.5 OOB-First Mandate
    section_heading(doc, "4.5 OOB-First Documentation Mandate", level=2)
    body_para(doc,
        "All generated documents must follow the OOB-First mandate: content begins from the ERP "
        "vendor's out-of-box standard configuration, then classifies each requirement as one of:"
    )
    for item in [
        "Standard Config — achievable through OOB configuration with no development",
        "Extension / Custom — requires configuration outside standard but within vendor framework",
        "Gap — not achievable OOB; requires custom development or third-party solution",
    ]:
        bullet(doc, item)
    req_table(doc,
        headers=["ID", "Requirement", "Priority", "Acceptance Criteria"],
        rows=[
            ("FR-040", "FRD shall classify each requirement as Standard Config / Extension / Gap", "Must Have", "Classification field present in every FRD requirement row"),
            ("FR-041", "FRD shall include oob_mapping field referencing specific OOB transaction codes or menu paths", "Must Have", "OOB mapping populated for Standard Config items"),
            ("FR-042", "System prompt shall embed OOB knowledge for the selected ERP from local knowledge base", "Must Have", "Generated content references ERP-specific OOB baseline"),
        ],
        col_widths=[1.8, 6.5, 2.5, 6.2],
    )

    # 4.6 Solution Recommender
    section_heading(doc, "4.6 Solution Recommender", level=2)
    req_table(doc,
        headers=["ID", "Requirement", "Priority", "Acceptance Criteria"],
        rows=[
            ("FR-050", "The Solution Recommender shall rank all 10 ERP systems using weighted scoring (OOB Fit 35%, TCO 20%, Industry Fit 15%, Speed 15%, Scalability 10%, Integration 5%)", "Must Have", "Ranked list returned with scores and tiers"),
            ("FR-051", "The Recommender shall accept: company size, industry, selected modules, business process", "Must Have", "All inputs used in scoring and AI recommendation"),
            ("FR-052", "AI Recommendation mode shall generate a full solution blueprint (functional design, tech architecture, roadmap, cost-benefit)", "Must Have", "Blueprint JSON returned and displayed"),
            ("FR-053", "ERP Comparison Matrix mode shall generate a full 10-ERP comparison for the client profile", "Should Have", "Matrix returned as structured JSON"),
        ],
        col_widths=[1.8, 6.5, 2.5, 6.2],
    )

    # 4.7 Integration Advisor
    section_heading(doc, "4.7 Integration Advisor", level=2)
    req_table(doc,
        headers=["ID", "Requirement", "Priority", "Acceptance Criteria"],
        rows=[
            ("FR-060", "User shall select 2–5 ERP systems from a grid to design a cross-ERP integration landscape", "Must Have", "2–5 ERP selection enforced"),
            ("FR-061", "Quick Info mode shall return instant (non-AI) middleware recommendations and typical data objects for each ERP pair", "Must Have", "Response within 1 second, no API call required"),
            ("FR-062", "Full AI Architecture mode shall return a complete integration design: system of record mapping, integration flows, middleware selection, MDM strategy, effort estimates", "Must Have", "Full JSON design returned from Claude API"),
            ("FR-063", "Middleware Matrix shall cover MuleSoft, Azure Integration Services, Oracle OIC, SAP Integration Suite, Dell Boomi, Celigo, Workato, and Informatica IICS", "Must Have", "All middleware options represented"),
        ],
        col_widths=[1.8, 6.5, 2.5, 6.2],
    )

    # 4.8 Error Reference
    section_heading(doc, "4.8 Error Reference Library", level=2)
    req_table(doc,
        headers=["ID", "Requirement", "Priority", "Acceptance Criteria"],
        rows=[
            ("FR-070", "Error search shall search across all 10 ERP error knowledge bases simultaneously", "Must Have", "Cross-ERP results returned with ERP label"),
            ("FR-071", "Each error result shall display: error code, plain-English meaning, step-by-step solution, module, and ERP system", "Must Have", "All fields present in result cards"),
            ("FR-072", "Browse mode shall present errors grouped by module with collapsible sections per ERP", "Must Have", "Module grouping visible in browse view"),
            ("FR-073", "AI Lookup shall use Claude to explain error codes not found in local knowledge base", "Must Have", "AI response returned for unknown codes"),
            ("FR-074", "Search scoring shall prioritise exact code matches (score +20), partial code (+10), message (+5), plain English (+3), solution (+2)", "Should Have", "Most relevant results appear first"),
        ],
        col_widths=[1.8, 6.5, 2.5, 6.2],
    )

    # 4.9 ISO / Compliance
    section_heading(doc, "4.9 ISO & Regulatory Compliance Integration", level=2)
    req_table(doc,
        headers=["ID", "Requirement", "Priority", "Acceptance Criteria"],
        rows=[
            ("FR-080", "The system prompt shall embed ISO/regulatory compliance knowledge for all generated documents", "Must Have", "Compliance context included in all AI prompts"),
            ("FR-081", "Supported frameworks: ISO 9001/14001/27001/45001, SOX ITGC controls, GDPR, IFRS 15/16, HIPAA, FDA 21 CFR Part 11, NERC CIP", "Must Have", "All frameworks referenced in compliance KB"),
            ("FR-082", "FRD and FDD documents shall include a Segregation of Duties (SoD) conflict matrix", "Should Have", "SoD matrix present in compliance section"),
            ("FR-083", "Documents shall include a pre-go-live compliance readiness checklist", "Should Have", "Checklist present with 15+ items"),
        ],
        col_widths=[1.8, 6.5, 2.5, 6.2],
    )

    # ── 5. Non-Functional Requirements ──────────────────────────────────────
    section_heading(doc, "5. Non-Functional Requirements")
    req_table(doc,
        headers=["ID", "Category", "Requirement", "Target"],
        rows=[
            ("NFR-001", "Performance", "Document generation response time (single Word doc)", "< 90 seconds"),
            ("NFR-002", "Performance", "Excel workbook generation time", "< 10 seconds"),
            ("NFR-003", "Performance", "Error search response time (local KB)", "< 500 ms"),
            ("NFR-004", "Performance", "Integration Quick Info response time", "< 1 second"),
            ("NFR-005", "Availability", "App uptime (local deployment)", "Continuous while Flask process running"),
            ("NFR-006", "Security", "API key stored only in .env file; never exposed in UI or logs", "No key in client-side code"),
            ("NFR-007", "Security", "Path traversal prevention on file downloads", "Only .tmp/ directory served"),
            ("NFR-008", "Scalability", "Concurrent document generation jobs", "Threaded; multiple jobs supported"),
            ("NFR-009", "Usability", "All steps completable without external documentation", "Self-explanatory UI with help text"),
            ("NFR-010", "Compatibility", "Browser support", "Chrome, Firefox, Edge, Safari (modern)"),
            ("NFR-011", "File size", "Maximum uploaded document size", "20 MB"),
            ("NFR-012", "Data retention", "Generated files retained in .tmp/", "Indefinite; manual cleanup required"),
        ],
        col_widths=[1.8, 3.0, 7.5, 4.7],
    )

    # ── 6. System Constraints ────────────────────────────────────────────────
    section_heading(doc, "6. System Constraints & Dependencies")
    req_table(doc,
        headers=["Constraint", "Detail"],
        rows=[
            ("Anthropic API Key", "Valid ANTHROPIC_API_KEY required in .env for all AI-generated documents"),
            ("Python Version", "Python 3.10+ required (tested on Python 3.14.3)"),
            ("Operating System", "Windows 10/11 (primary); Linux/macOS compatible"),
            ("Network", "Internet connection required for Anthropic API calls and optional web knowledge fetching"),
            ("Storage", "Sufficient disk space for generated documents in .tmp/"),
            ("Port", "Default port 5000 must be available; configurable via PORT env variable"),
            ("Model", "claude-sonnet-4-6 used for generation; configurable via CLAUDE_MODEL env variable"),
        ],
        col_widths=[5.0, 12.0],
    )

    # ── 7. Assumptions ───────────────────────────────────────────────────────
    section_heading(doc, "7. Assumptions")
    for a in [
        "Users have a valid Anthropic API key with sufficient credit balance",
        "The application runs locally (not exposed to the public internet without additional security)",
        "Users are ERP implementation professionals with domain knowledge to validate AI-generated content",
        "Generated documents serve as a starting-point draft requiring consultant review before client delivery",
        "The OOB knowledge base files are maintained and updated as ERP vendors release new versions",
    ]:
        bullet(doc, a)

    # ── 8. Document Register ─────────────────────────────────────────────────
    section_heading(doc, "8. Document Types Register")
    req_table(doc,
        headers=["Document", "Format", "AI Generated", "Description"],
        rows=[
            ("Functional Requirements Document (FRD)", "Word", "Yes", "MoSCoW-prioritised requirements with OOB fit classification"),
            ("Functional Design Document (FDD)", "Word", "Yes", "Business process design, workflow config, RICEFW specs"),
            ("Technical Specification Document", "Word", "Yes", "Architecture, API specs, data migration tech design"),
            ("End User Training Manual", "Word", "Yes", "Step-by-step modules with exercises and quick reference"),
            ("Administrator Training Manual", "Word", "Yes", "System admin procedures, config management, security admin"),
            ("System Configuration Guide", "Word", "Yes", "Menu paths, field values, posting groups, workflow setup"),
            ("Project Charter", "Word", "Yes", "Scope, objectives, budget, team structure, governance"),
            ("Change Management Plan", "Word", "Yes", "Stakeholder analysis, communication plan, training plan"),
            ("Gap Analysis Report", "Word", "Yes", "OOB vs requirement fit analysis with resolution options"),
            ("Go-Live Readiness Checklist", "Word", "Yes", "Pre-go-live, cutover, go-live, and hypercare checklists"),
            ("Project Plan", "Excel", "Partial", "6-phase Gantt, RACI matrix, milestones tracker"),
            ("Data Migration Templates", "Excel", "Partial", "COA, customers, vendors, items, open balances"),
            ("GAP Analysis Workbook", "Excel", "Yes", "Gap register with fit% charts and MoSCoW classification"),
            ("UAT Test Scripts", "Excel", "Yes", "Test scripts, defect log, sign-off tracker"),
            ("Configuration Workbook", "Excel", "Yes", "Module-by-module config decisions and approval tracking"),
        ],
        col_widths=[5.5, 2.0, 2.5, 7.0],
    )

    # Save
    filename = f"FRD_ERP_Implementation_Specialist_App_v{VERSION}.docx"
    path = OUTPUT_DIR / filename
    doc.save(str(path))
    print(f"  Saved: {path}")
    return path


# ══════════════════════════════════════════════════════════════════════════════
#  FDD
# ══════════════════════════════════════════════════════════════════════════════

def generate_fdd():
    doc = Document()

    for section in doc.sections:
        section.top_margin    = Cm(2.0)
        section.bottom_margin = Cm(2.0)
        section.left_margin   = Cm(2.5)
        section.right_margin  = Cm(2.0)

    cover_page(
        doc,
        title    = "Functional Design Document",
        subtitle = "ERP Implementation Software Specialist App",
        doc_id   = "ERPS-FDD-001",
        version  = VERSION,
        date     = DATE,
    )

    # ── 1. Overview ─────────────────────────────────────────────────────────
    section_heading(doc, "1. System Overview")
    body_para(doc,
        "The ERP Implementation Software Specialist App is built on the WAT framework "
        "(Workflows · Agents · Tools), a three-layer architecture that separates probabilistic "
        "AI reasoning (Agents) from deterministic execution (Tools) using Markdown SOPs (Workflows). "
        "This separation achieves high reliability — each layer can be independently tested, "
        "updated, and improved."
    )

    info_box(doc,
        "WAT Framework:",
        "Workflows (markdown SOPs) → Agents (Flask + Claude AI) → Tools (Python scripts). "
        "AI handles reasoning and orchestration; deterministic scripts handle execution."
    )

    section_heading(doc, "1.1 Technology Stack", level=2)
    req_table(doc,
        headers=["Layer", "Technology", "Version", "Purpose"],
        rows=[
            ("Web Framework", "Flask", "3.x", "HTTP routing, template rendering, REST API"),
            ("AI Engine", "Anthropic Claude API", "claude-sonnet-4-6", "Document content generation"),
            ("Python SDK", "anthropic", "0.116.0", "Claude API client"),
            ("Word Generation", "python-docx", "Latest", "Generate .docx Word documents"),
            ("Excel Generation", "openpyxl", "3.1.5", "Generate .xlsx Excel workbooks"),
            ("PDF Parsing", "pdfplumber + pypdf", "Latest", "Extract text from uploaded PDFs"),
            ("Frontend", "HTML5 + Vanilla JS", "ES2020+", "5-step wizard UI, overlay panels"),
            ("Styling", "Custom CSS (Inter font)", "—", "Professional dark-sidebar layout"),
            ("CORS", "flask-cors", "Latest", "Cross-origin resource sharing"),
            ("Environment", "python-dotenv", "Latest", "Load .env API key and config"),
            ("HTTP (web fetch)", "requests", "Latest", "Fetch live ERP documentation"),
            ("Async jobs", "threading.Thread", "stdlib", "Non-blocking document generation"),
        ],
        col_widths=[3.5, 4.0, 3.0, 7.0],
    )

    # ── 2. Architecture ──────────────────────────────────────────────────────
    section_heading(doc, "2. System Architecture")
    section_heading(doc, "2.1 High-Level Architecture", level=2)
    body_para(doc,
        "The system follows a client-server architecture with a Flask backend serving both a "
        "marketing landing page (/) and the application (/app). All heavy computation occurs "
        "server-side; the browser receives pre-rendered HTML and makes AJAX calls to REST endpoints."
    )

    info_box(doc, "Request Flow:",
        "Browser → Flask Route → Tool Layer (ai_generator / word_generator / excel_generator) "
        "→ Anthropic API → Generated File → Flask Route → Browser Download")

    section_heading(doc, "2.2 Directory Structure", level=2)
    req_table(doc,
        headers=["Path", "Purpose"],
        rows=[
            ("app.py", "Flask entry point; all routes defined here"),
            ("tools/ai_generator.py", "AI prompt building, knowledge loading, Claude API calls"),
            ("tools/document_builder.py", "ERP_SYSTEMS registry; async job management; orchestrates generation"),
            ("tools/word_generator.py", "Renders AI JSON content into formatted .docx files"),
            ("tools/excel_generator.py", "Generates all 5 Excel workbooks using openpyxl"),
            ("tools/solution_recommender.py", "Algorithmic ERP scoring + AI recommendation generation"),
            ("tools/integration_advisor.py", "Middleware matrix + AI cross-ERP integration design"),
            ("tools/error_lookup.py", "Error KB parsing, search scoring, AI fallback lookup"),
            ("tools/document_parser.py", "Upload file parsing (Word, PDF, Excel, CSV, TXT)"),
            ("tools/web_knowledge.py", "Live ERP documentation fetcher with 24h cache"),
            ("templates/landing.html", "Marketing website (/)"),
            ("templates/index.html", "Main application UI (/app) — 5-step wizard"),
            ("static/css/styles.css", "Application stylesheet"),
            ("static/js/app.js", "Application JavaScript — state management, API calls, UI logic"),
            ("knowledge_base/erp_systems/", "General ERP knowledge markdown files (one per ERP)"),
            ("knowledge_base/erp_oob/", "OOB-specific knowledge files (one per ERP)"),
            ("knowledge_base/compliance/iso_regulations.md", "ISO, SOX, GDPR, IFRS compliance knowledge"),
            ("knowledge_base/integrations/cross_erp_integrations.md", "Cross-ERP integration patterns and middleware"),
            ("knowledge_base/errors/", "Error code markdown files (one per ERP group)"),
            (".env", "API key and environment configuration"),
            (".tmp/", "Generated document output directory; web knowledge cache"),
        ],
        col_widths=[6.5, 10.5],
    )

    # ── 3. Module Design ─────────────────────────────────────────────────────
    section_heading(doc, "3. Module Design")

    section_heading(doc, "3.1 AI Generator (tools/ai_generator.py)", level=2)
    body_para(doc,
        "Central AI orchestration module. Builds system prompts from knowledge base files and "
        "calls the Claude API to generate structured JSON content for each document type."
    )
    req_table(doc,
        headers=["Function", "Inputs", "Output", "Description"],
        rows=[
            ("load_knowledge(erp)", "ERP name", "str", "Reads erp_systems/ + erp_oob/ KB files, concatenates with OOB separator"),
            ("load_compliance_knowledge()", "—", "str", "Reads first 4000 chars of iso_regulations.md"),
            ("build_system_prompt(erp, modules, size, fetch_web)", "ERP, modules, company size", "str", "Assembles full system prompt with OOB mandate + compliance + web knowledge"),
            ("generate_document(doc_type, erp, modules, ...)", "All project inputs", "dict", "Calls Claude API; returns parsed JSON document content"),
            ("build_web_knowledge_prompt_addition(erp, modules)", "ERP, modules", "str", "Fetches live ERP docs from vendor sites (SAP, Microsoft Learn)"),
        ],
        col_widths=[4.5, 3.5, 2.0, 7.0],
    )

    info_box(doc, "OOB-First Mandate in System Prompt:",
        "The system prompt explicitly instructs Claude to: (1) start every document from the vendor OOB baseline, "
        "(2) reference exact transaction codes / menu paths, (3) classify requirements as Standard Config / Extension / Gap.")

    section_heading(doc, "3.2 Document Builder (tools/document_builder.py)", level=2)
    body_para(doc,
        "Manages the ERP_SYSTEMS registry (10 ERP definitions with modules, methodology, icon, category), "
        "DOCUMENT_TYPES registry (15 document definitions), and the async job system."
    )
    req_table(doc,
        headers=["Component", "Description"],
        rows=[
            ("ERP_SYSTEMS dict", "10 ERP entries; each with modules list, methodology, icon, category, default company size"),
            ("DOCUMENT_TYPES dict", "15 document entries; each with name, description, format ('word'/'excel'), icon, generator function reference"),
            ("Job Registry (dict)", "In-memory dict keyed by UUID job_id; stores status, progress, files list, errors list"),
            ("create_job(job_id)", "Initialises job entry with status='pending'"),
            ("build_documents_async(job_id, data)", "Spawns background Thread; calls generate each document in sequence"),
            ("get_job(job_id)", "Returns current job state for polling"),
        ],
        col_widths=[4.5, 12.5],
    )

    section_heading(doc, "3.3 Word Generator (tools/word_generator.py)", level=2)
    body_para(doc,
        "Receives structured JSON from ai_generator.py and renders it into a professionally "
        "formatted .docx file using python-docx. Each document type has its own renderer function."
    )
    req_table(doc,
        headers=["Document", "Key Design Elements"],
        rows=[
            ("FRD", "Requirements table (MoSCoW × OOB Classification); process flow; risk register"),
            ("FDD", "Business process design; workflow tables; RICEFW log; cutover plan"),
            ("Technical Spec", "Architecture diagram (text); API endpoint table; security matrix"),
            ("Training Manuals (×2)", "Chapter-per-module structure; exercises; quick reference cards"),
            ("Config Guide", "Menu path table; field-value register; number series config"),
            ("Project Charter", "RACI; budget table; governance structure; risk/issue register"),
            ("Change Management Plan", "Stakeholder matrix; communication plan; training calendar"),
            ("Gap Analysis Report", "Gap register with fit%; OOB resolution options table"),
            ("Go-Live Checklist", "Pre-go-live; cutover; go-live day; hypercare checklists"),
        ],
        col_widths=[4.5, 12.5],
    )

    section_heading(doc, "3.4 Excel Generator (tools/excel_generator.py)", level=2)
    body_para(doc,
        "Generates all 5 Excel workbooks using openpyxl. Each workbook uses colour-coded "
        "header rows (navy #0F1F3D), alternating row shading, data validation dropdowns, "
        "and multiple named sheets."
    )
    req_table(doc,
        headers=["Workbook", "Sheets", "Key Features"],
        rows=[
            ("Project Plan", "Gantt, RACI, Milestones", "Phase header rows, date calculations, Status/Priority data validation"),
            ("Data Migration Templates", "Registry + one sheet per object", "COA, Customers, Vendors, Items, Open Balances; required field colouring"),
            ("GAP Analysis Workbook", "Gap Register, Summary", "Gap register with fit% formula; summary dashboard with module stats"),
            ("UAT Test Scripts", "Test Scripts, Defect Log, Sign-Off", "Scenario-based test steps; defect severity dropdown; sign-off tracker"),
            ("Configuration Workbook", "Cover, one sheet per module", "Config decision register; settings matrix; approval status dropdown"),
        ],
        col_widths=[4.0, 4.5, 8.5],
    )

    section_heading(doc, "3.5 Solution Recommender (tools/solution_recommender.py)", level=2)
    body_para(doc, "Implements a weighted multi-criteria scoring model to rank all 10 ERP systems.")
    req_table(doc,
        headers=["Scoring Dimension", "Weight", "Source"],
        rows=[
            ("OOB Fit", "35%", "COMPANY_SIZE_SCORES lookup table (4 size tiers × 10 ERPs)"),
            ("Total Cost of Ownership (TCO)", "20%", "COMPANY_SIZE_SCORES lookup table"),
            ("Industry Fit", "15%", "INDUSTRY_FIT lookup table (10 industries × 10 ERPs)"),
            ("Implementation Speed", "15%", "COMPANY_SIZE_SCORES lookup table"),
            ("Scalability", "10%", "COMPANY_SIZE_SCORES lookup table"),
            ("Integration Ecosystem", "5%", "INTEGRATION_ECOSYSTEM single-score dict"),
        ],
        col_widths=[5.5, 2.0, 9.5],
    )

    section_heading(doc, "3.6 Integration Advisor (tools/integration_advisor.py)", level=2)
    req_table(doc,
        headers=["Component", "Description"],
        rows=[
            ("MIDDLEWARE_MATRIX dict", "Order-independent ERP pair → list of recommended middleware (MuleSoft, Azure, OIC, Boomi, etc.)"),
            ("INTEGRATION_OBJECTS dict", "Standard data objects per integration domain (HR↔Finance, Finance↔Manufacturing, etc.)"),
            ("get_quick_integration_info(a, b)", "Instant lookup (no API call); returns middleware + data objects + complexity + effort days"),
            ("recommend_integration_architecture(...)", "Full AI-generated architecture: system of record mapping, flows, MDM, compliance, roadmap, risk register"),
            ("load_integration_kb()", "Reads cross_erp_integrations.md knowledge base for prompt context"),
        ],
        col_widths=[5.0, 12.0],
    )

    section_heading(doc, "3.7 Error Lookup (tools/error_lookup.py)", level=2)
    req_table(doc,
        headers=["Component", "Description"],
        rows=[
            ("ERP_ERROR_FILES dict", "Maps 10 ERP names to their markdown error files in knowledge_base/errors/"),
            ("_load_errors_from_md(file)", "Parses markdown table rows into structured dicts (code, message, plain_english, solution, section, module)"),
            ("_error_cache dict", "In-memory cache; errors loaded once per ERP per process lifetime"),
            ("search_errors(query, erp, limit)", "Relevance-scored search: exact code +20, partial code +10, message +5, plain English +3, solution +2"),
            ("get_errors_by_module(erp, module)", "Returns errors grouped by module; optionally filtered to one module"),
            ("ai_lookup_error(code, erp, context)", "Claude API fallback; returns plain_english + root_causes + solution_steps + prevention"),
        ],
        col_widths=[5.0, 12.0],
    )

    # ── 4. API Design ────────────────────────────────────────────────────────
    section_heading(doc, "4. REST API Design")
    req_table(doc,
        headers=["Method", "Endpoint", "Description", "Returns"],
        rows=[
            ("GET",  "/",                          "Marketing landing page",                    "HTML"),
            ("GET",  "/app",                       "Main application UI",                       "HTML"),
            ("GET",  "/api/health",                "Health check + API key status",             "JSON"),
            ("GET",  "/api/erps",                  "List all ERP systems",                      "JSON"),
            ("GET",  "/api/modules/<erp>",         "List modules for an ERP",                   "JSON"),
            ("GET",  "/api/document-types",        "List all 15 document types",                "JSON"),
            ("POST", "/api/generate",              "Start async document generation job",       "{ job_id }"),
            ("GET",  "/api/status/<job_id>",       "Poll job status and progress",              "JSON"),
            ("GET",  "/api/download/<filename>",   "Download a generated file",                 "File"),
            ("GET",  "/api/download-all/<job_id>", "Download all files as ZIP",                 "ZIP"),
            ("POST", "/api/recommend",             "AI solution recommendation",                "JSON"),
            ("POST", "/api/rank-erps",             "Algorithmic ERP ranking (no AI)",           "JSON"),
            ("POST", "/api/compare-erps",          "Full 10-ERP AI comparison matrix",          "JSON"),
            ("POST", "/api/upload-document",       "Parse uploaded file; return text",          "JSON"),
            ("POST", "/api/integrations/advice",   "AI cross-ERP integration design",           "JSON"),
            ("POST", "/api/integrations/quick-info","Instant middleware + data objects lookup", "JSON"),
            ("GET",  "/api/errors/search",         "Search error KB (q, erp params)",           "JSON"),
            ("GET",  "/api/errors/<erp>",          "Browse errors for ERP by module",           "JSON"),
            ("GET",  "/api/errors/<erp>/modules",  "List modules with errors for ERP",          "JSON"),
            ("POST", "/api/errors/ai-lookup",      "AI error explanation + solution",           "JSON"),
        ],
        col_widths=[1.8, 5.5, 6.5, 3.2],
    )

    # ── 5. UI / UX Design ───────────────────────────────────────────────────
    section_heading(doc, "5. UI / UX Design")

    section_heading(doc, "5.1 Application Layout", level=2)
    body_para(doc,
        "The application uses a fixed dark sidebar (268px wide) on the left and a main content "
        "area on the right. The sidebar contains: branded logo linking to /, ERP platform list "
        "(scrollable), AI tools buttons (Solution Recommender, Integrations Advisor, Error Reference), "
        "and a footer with ERP and document counts."
    )

    section_heading(doc, "5.2 5-Step Wizard Flow", level=2)
    req_table(doc,
        headers=["Step", "Title", "Key Elements", "Validation"],
        rows=[
            ("1", "Select ERP System", "ERP card grid (11 cards); Other free-text input", "ERP must be selected"),
            ("2", "Select Modules", "Module card grid; Select All / Clear All controls; count badge", "≥ 1 module required"),
            ("3", "Project Details", "Company name, project name, size, industry, business process textarea, file upload", "All required fields + process description"),
            ("4", "Select Documents", "Word group + Excel group; Select All 15 shortcut; selected count badge", "≥ 1 document type required"),
            ("5", "Review & Generate", "Review summary cards; time estimate; Generate button; real-time progress; file download list", "Generation completes or errors shown"),
        ],
        col_widths=[1.0, 4.0, 7.0, 5.0],
    )

    section_heading(doc, "5.3 Overlay Panels", level=2)
    req_table(doc,
        headers=["Panel", "Trigger", "Design"],
        rows=[
            ("Solution Recommender", "Sidebar button (blue gradient)", "Fixed overlay; dark navy header; ranking table + AI JSON output"),
            ("Integrations Advisor", "Sidebar button (green gradient) + NEW badge", "Fixed overlay; green header; ERP grid selection + AI architecture output"),
            ("Error Reference", "Sidebar button (red gradient) + NEW badge", "Fixed overlay; red header; search bar + ERP filter + browse by ERP dropdown"),
        ],
        col_widths=[3.5, 4.5, 9.0],
    )

    section_heading(doc, "5.4 Frontend State Management", level=2)
    body_para(doc,
        "Application state is managed via a plain JavaScript object (state) in static/js/app.js:"
    )
    req_table(doc,
        headers=["State Key", "Type", "Description"],
        rows=[
            ("state.currentStep", "int (1–5)", "Active step number"),
            ("state.selectedErp", "string|null", "Name of selected ERP (or custom-typed name for Other)"),
            ("state.selectedModules", "string[]", "Array of selected module names"),
            ("state.selectedDocTypes", "string[]", "Array of selected document type keys"),
            ("state.jobId", "string|null", "UUID of active generation job for polling"),
            ("state.pollInterval", "int|null", "setInterval handle for status polling (3-second interval)"),
            ("state.generatedFiles", "object[]", "Array of generated file metadata from job status API"),
            ("selectedIntERPs", "string[]", "ERP names selected in Integrations Advisor panel"),
        ],
        col_widths=[4.0, 3.0, 10.0],
    )

    # ── 6. Data Flow ─────────────────────────────────────────────────────────
    section_heading(doc, "6. Key Data Flows")

    section_heading(doc, "6.1 Document Generation Flow", level=2)
    for step in [
        "1. User completes Steps 1–4 and clicks Generate All Documents",
        "2. Browser POSTs to /api/generate with ERP, modules, document types, project details, business process",
        "3. Flask creates a UUID job_id, initialises job registry entry, spawns background Thread",
        "4. Background thread iterates document_types; calls generate_document() for each",
        "5. generate_document() calls build_system_prompt() → Claude API → parse JSON response",
        "6. JSON content routed to word_generator or excel_generator based on format",
        "7. Generated file saved to .tmp/ directory; job progress incremented",
        "8. Browser polls /api/status/<job_id> every 3 seconds; renders new files as they appear",
        "9. On completion, Download All as ZIP button appears",
    ]:
        bullet(doc, step)

    section_heading(doc, "6.2 Document Upload Flow", level=2)
    for step in [
        "1. User selects a file in the Step 3 upload area",
        "2. Browser POSTs multipart/form-data to /api/upload-document",
        "3. Flask reads file bytes; calls parse_uploaded_file(filename, bytes)",
        "4. Parser routes to _parse_docx / _parse_pdf / _parse_xlsx / _parse_csv based on extension",
        "5. Extracted text trimmed to 8,000 characters; returned as JSON",
        "6. Browser appends '--- EXTRACTED FROM: filename ---' + text to the business process textarea",
    ]:
        bullet(doc, step)

    # ── 7. Knowledge Base Design ─────────────────────────────────────────────
    section_heading(doc, "7. Knowledge Base Design")
    req_table(doc,
        headers=["Knowledge Base", "Location", "Format", "Used By"],
        rows=[
            ("ERP General KB", "knowledge_base/erp_systems/", "Markdown (one file per ERP)", "ai_generator.load_knowledge()"),
            ("ERP OOB KB", "knowledge_base/erp_oob/", "Markdown (one file per ERP)", "ai_generator.load_knowledge() — appended after OOB separator"),
            ("ISO / Compliance KB", "knowledge_base/compliance/iso_regulations.md", "Markdown", "ai_generator.load_compliance_knowledge()"),
            ("Cross-ERP Integrations KB", "knowledge_base/integrations/cross_erp_integrations.md", "Markdown", "integration_advisor.load_integration_kb()"),
            ("Error Code KBs", "knowledge_base/errors/*.md", "Markdown (pipe-delimited tables)", "error_lookup._load_errors_from_md()"),
            ("Web Knowledge Cache", ".tmp/web_cache/", "JSON (24h TTL)", "web_knowledge._safe_get()"),
        ],
        col_widths=[4.0, 5.5, 3.0, 4.5],
    )

    # ── 8. Error Handling ────────────────────────────────────────────────────
    section_heading(doc, "8. Error Handling Strategy")
    req_table(doc,
        headers=["Scenario", "Handling"],
        rows=[
            ("Missing API key", "Health check returns api_key_configured: false; warning banner shown in UI"),
            ("Invalid/expired API key", "401 error caught; error logged to job errors list; displayed in Error Log section"),
            ("Claude API timeout", "Exception caught; document generation fails gracefully; other documents continue"),
            ("Invalid JSON from Claude", "JSON parsing with fallback; raw text returned if JSON cannot be parsed"),
            ("Upload file too large (>20MB)", "Rejected at parse_uploaded_file(); error returned to UI"),
            ("Unsupported file type", "Rejected with message listing supported types"),
            ("PDF parsing library missing", "Graceful fallback message returned; pdfplumber tried first, pypdf second"),
            ("ERP not found in knowledge base", "Empty string returned; Claude uses its training knowledge for that ERP"),
            ("Error KB file missing", "Empty list returned; AI fallback available via /api/errors/ai-lookup"),
            ("Port 5000 in use", "Flask fails to start; user must kill conflicting process or set PORT env variable"),
        ],
        col_widths=[5.5, 11.5],
    )

    # ── 9. Security Design ───────────────────────────────────────────────────
    section_heading(doc, "9. Security Design")
    req_table(doc,
        headers=["Control", "Implementation"],
        rows=[
            ("API Key Protection", "Stored only in .env; loaded via python-dotenv; never exposed in API responses or client-side code"),
            ("File Download Path Traversal Prevention", "Download route uses Path(filename).name — strips any directory components before looking up in .tmp/"),
            ("File Upload Validation", "Extension whitelist (.docx, .pdf, .xlsx, .xls, .csv, .txt); 20 MB size limit enforced before parsing"),
            ("CORS", "flask-cors enabled for local development; should be restricted to specific origins in production"),
            ("Input Sanitisation", "Business process text passed to Claude API; no direct database queries; no SQL injection risk"),
            ("Generated File Isolation", "All generated files stored in .tmp/; no user-specified file paths accepted"),
        ],
        col_widths=[5.0, 12.0],
    )

    # ── 10. Deployment ────────────────────────────────────────────────────────
    section_heading(doc, "10. Deployment Configuration")
    req_table(doc,
        headers=["Environment Variable", "Default", "Description"],
        rows=[
            ("ANTHROPIC_API_KEY", "(required)", "Anthropic Claude API key; must start with sk-ant-"),
            ("CLAUDE_MODEL", "claude-sonnet-4-6", "Claude model to use for generation"),
            ("PORT", "5000", "Flask server port"),
            ("DEBUG", "false", "Enable Flask debug mode (set true for development)"),
            ("OUTPUT_DIR", ".tmp", "Directory for generated documents"),
            ("FLASK_SECRET_KEY", "erp-specialist-app-secret-2024", "Flask session secret (change in production)"),
        ],
        col_widths=[4.5, 4.5, 8.0],
    )

    section_heading(doc, "10.1 Startup Procedure", level=2)
    for step in [
        "1. Create and activate Python virtual environment: python -m venv venv && venv\\Scripts\\activate",
        "2. Install dependencies: pip install -r requirements.txt",
        "3. Configure .env file: ANTHROPIC_API_KEY=sk-ant-...",
        "4. Start the server: python app.py",
        "5. Open browser to http://localhost:5000 (marketing site) or http://localhost:5000/app (generator)",
    ]:
        bullet(doc, step)

    # Save
    filename = f"FDD_ERP_Implementation_Specialist_App_v{VERSION}.docx"
    path = OUTPUT_DIR / filename
    doc.save(str(path))
    print(f"  Saved: {path}")
    return path


# ── Entry Point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("\nGenerating FRD and FDD for ERP Implementation Software Specialist App...")
    frd_path = generate_frd()
    fdd_path = generate_fdd()
    print(f"\nDone! Files saved to:\n  {frd_path}\n  {fdd_path}\n")
