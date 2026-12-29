"""
Word document generator using python-docx.
Creates professional, formatted Word documents for all ERP implementation document types.
"""

import os
from datetime import datetime
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import json


# ─── Color Palette — Govisk ExecCom FDD v1.0 exact ───────────────────────────
COLORS = {
    "dark_blue":    RGBColor(0x00, 0x46, 0x7F),   # #00467F — H1, table headers, cover title
    "mid_blue":     RGBColor(0x00, 0x70, 0xC0),   # #0070C0 — H2, cover subtitle
    "light_blue":   RGBColor(0xEB, 0xF3, 0xFB),   # #EBF3FB — alternating table row (odd)
    "orange":       RGBColor(0xFF, 0x92, 0x00),   # #FF9200 — accent (warnings, highlights)
    "green":        RGBColor(0x37, 0x86, 0x3D),   # #37863D
    "light_green":  RGBColor(0xE2, 0xEF, 0xDA),   # #E2EFDA
    "red":          RGBColor(0xC0, 0x00, 0x00),   # #C00000
    "light_red":    RGBColor(0xFF, 0xC7, 0xCE),   # #FFC7CE
    "grey":         RGBColor(0x80, 0x80, 0x80),   # #808080 — footer, body metadata
    "light_grey":   RGBColor(0xEB, 0xF3, 0xFB),   # #EBF3FB — same as light_blue for tables
    "white":        RGBColor(0xFF, 0xFF, 0xFF),
}

# Windows local → Downloads/ERP_Documents; Azure/Linux → .tmp or env var
_OUTPUT_DEFAULT = (
    str(Path.home() / "Downloads" / "ERP_Documents")
    if os.name == "nt" and not os.environ.get("OUTPUT_DIR")
    else ".tmp"
)
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", _OUTPUT_DEFAULT))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ─── Helper Functions ─────────────────────────────────────────────────────────

def _set_cell_bg(cell, color):
    """Set background color of a table cell.

    Accepts RGBColor (which is an int subclass) or a 6-char hex string.
    """
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    if isinstance(color, int):          # RGBColor is int — value encodes 0xRRGGBB
        hex_color = f"{color:06X}"
    else:
        hex_color = str(color).lstrip('#').upper()
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)


def _add_header_footer(doc: Document, project_name: str, doc_type: str, company: str):
    """Add Govisk-style footer (empty header, single-line footer with page number)."""
    section = doc.sections[0]

    # Header — empty (matches Govisk FDD which has no header content)
    header = section.header
    header.is_linked_to_previous = False

    # Footer — "{company} {doc_type} v1.0  |  Page X of Y" in 9pt gray
    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.clear()

    # "{company} {doc_type} v1.0  |  Page "
    prefix_text = f"{company} {doc_type} v1.0  |  Page "
    r1 = fp.add_run(prefix_text)
    r1.font.size = Pt(9)
    r1.font.color.rgb = COLORS["grey"]

    # PAGE field
    fld = OxmlElement('w:fldChar')
    fld.set(qn('w:fldCharType'), 'begin')
    fp.runs[-1]._r.append(fld)
    instr = OxmlElement('w:instrText')
    instr.text = 'PAGE'
    fp.runs[-1]._r.append(instr)
    fld2 = OxmlElement('w:fldChar')
    fld2.set(qn('w:fldCharType'), 'end')
    fp.runs[-1]._r.append(fld2)

    # " of "
    r2 = fp.add_run(" of ")
    r2.font.size = Pt(9)
    r2.font.color.rgb = COLORS["grey"]

    # NUMPAGES field
    fld3 = OxmlElement('w:fldChar')
    fld3.set(qn('w:fldCharType'), 'begin')
    fp.runs[-1]._r.append(fld3)
    instr2 = OxmlElement('w:instrText')
    instr2.text = 'NUMPAGES'
    fp.runs[-1]._r.append(instr2)
    fld4 = OxmlElement('w:fldChar')
    fld4.set(qn('w:fldCharType'), 'end')
    fp.runs[-1]._r.append(fld4)


def _add_cover_page(doc: Document, title: str, subtitle: str, company: str,
                     erp_system: str, version: str = "1.0"):
    """Add cover page matching Govisk ExecCom FDD v1.0 layout exactly."""
    # Company name — 24pt Bold #00467F (centered)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(72)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(company.upper())
    run.font.size = Pt(24)
    run.font.bold = True
    run.font.color.rgb = COLORS["dark_blue"]

    # Document type — 18pt Bold #0070C0 (centered)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(6)
    r2 = p2.add_run(title)
    r2.font.size = Pt(18)
    r2.font.bold = True
    r2.font.color.rgb = COLORS["mid_blue"]

    # ERP system + subtitle — 12pt normal
    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.space_after = Pt(24)
    r3 = p3.add_run(subtitle)
    r3.font.size = Pt(12)
    r3.font.color.rgb = COLORS["grey"]

    # Metadata block — Bold label: Normal value (matches FDD cover)
    meta_data = [
        ("Version: ",        version),
        ("Date: ",           datetime.now().strftime("%d %B %Y")),
        ("Author: ",         "ERP Specialist"),
        ("Status: ",         "Draft for Review"),
        ("Platform: ",       "Azure Container Apps (UK South)"),
        ("Live URL: ",       "https://erp-specialist.mangosand-530f04fe.uksouth.azurecontainerapps.io/app"),
    ]
    for label, value in meta_data:
        pm = doc.add_paragraph()
        pm.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pm.paragraph_format.space_before = Pt(0)
        pm.paragraph_format.space_after = Pt(2)
        rl = pm.add_run(label)
        rl.font.bold = True
        rl.font.size = Pt(11)
        rv = pm.add_run(value)
        rv.font.size = Pt(11)

    doc.add_page_break()


def _h1(doc: Document, text: str):
    """Heading 1 — 14pt Bold #00467F (Govisk FDD standard)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.font.size = Pt(14)
    run.font.bold = True
    run.font.color.rgb = COLORS["dark_blue"]
    return p


def _h2(doc: Document, text: str):
    """Heading 2 — 12pt Bold #0070C0 (Govisk FDD standard)."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.color.rgb = COLORS["mid_blue"]
    return p


def _h3(doc: Document, text: str):
    """Heading 3 — 11pt Bold gray."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    run.font.size = Pt(11)
    run.font.bold = True
    run.font.color.rgb = COLORS["grey"]
    return p


def _body(doc: Document, text: str):
    p = doc.add_paragraph(text)
    p.paragraph_format.space_after = Pt(6)
    run = p.runs[0] if p.runs else None
    if run:
        run.font.size = Pt(10)
    return p


def _bullet(doc: Document, text: str, level: int = 0):
    p = doc.add_paragraph(style='List Bullet')
    run = p.add_run(text)
    run.font.size = Pt(10)
    p.paragraph_format.left_indent = Inches(0.25 * (level + 1))
    return p


# ─── Auto-filled Table of Contents ────────────────────────────────────────────
_TOC_MARKER = "[[__TOC__]]"


def _add_toc(doc: Document):
    """Add a 'Table of Contents' heading + a findable marker paragraph.
    Call _fill_toc(doc) at the END of the build to populate it from the headings."""
    _h1(doc, "Table of Contents")
    p = doc.add_paragraph()
    r = p.add_run(_TOC_MARKER)
    r.font.size = Pt(1)          # effectively invisible until replaced
    r.font.color.rgb = COLORS["white"]
    return p


def _fill_toc(doc: Document):
    """Populate the TOC marker with every heading/sub-heading that follows it.

    Headings are detected by the font size set in _h1/_h2/_h3 (14/12/11pt bold),
    so this works for ALL document builders without needing Word to update a field.
    Body paragraphs (10pt) and table-cell text are ignored.
    """
    paras = list(doc.paragraphs)
    toc_idx = None
    for i, p in enumerate(paras):
        if _TOC_MARKER in p.text or "Update Field to generate" in p.text:
            toc_idx = i
            break
    if toc_idx is None or toc_idx + 1 >= len(paras):
        return

    entries = []
    for p in paras[toc_idx + 1:]:
        if not p.runs:
            continue
        r = p.runs[0]
        if not (r.font.bold and r.font.size):
            continue
        pt = int(r.font.size.pt)
        level = 1 if pt >= 14 else 2 if pt >= 12 else 3 if pt >= 11 else 0
        if level == 0:
            continue
        text = p.text.strip()
        if text and text != _TOC_MARKER:
            entries.append((level, text))

    # Clear the marker placeholder text.
    marker = paras[toc_idx]
    for r in list(marker.runs):
        r.text = ""

    if not entries:
        marker.add_run("(No headings found)").font.size = Pt(9)
        return

    # Insert TOC entries (in order) immediately before the first content paragraph.
    ref = paras[toc_idx + 1]
    for level, text in entries:
        newp = ref.insert_paragraph_before()
        newp.paragraph_format.left_indent = Inches(0.25 * (level - 1))
        newp.paragraph_format.space_after = Pt(2)
        run = newp.add_run(text)
        run.font.size = Pt(10 if level == 1 else 9)
        run.font.bold = (level == 1)
        run.font.color.rgb = COLORS["dark_blue"] if level == 1 else COLORS["grey"]


def _add_revision_table(doc: Document):
    """Add a standard revision history table."""
    _h2(doc, "Revision History")
    table = doc.add_table(rows=4, cols=4)
    table.style = 'Table Grid'
    table.autofit = False
    headers = ["Version", "Date", "Author", "Description of Changes"]
    header_row = table.rows[0]
    for i, h in enumerate(headers):
        cell = header_row.cells[i]
        _set_cell_bg(cell, COLORS["dark_blue"])
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.font.color.rgb = COLORS["white"]
        run.font.bold = True
        run.font.size = Pt(9)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    data = [
        ["1.0", datetime.now().strftime("%Y-%m-%d"), "Implementation Team", "Initial Draft"],
        ["", "", "", ""],
        ["", "", "", ""],
    ]
    for i, row_data in enumerate(data):
        row = table.rows[i + 1]
        for j, val in enumerate(row_data):
            p = row.cells[j].paragraphs[0]
            p.add_run(val).font.size = Pt(9)

    doc.add_paragraph()


def _add_info_box(doc: Document, title: str, content: str, color: str = "light_blue"):
    """Add a highlighted info box."""
    table = doc.add_table(1, 1)
    table.style = 'Table Grid'
    cell = table.rows[0].cells[0]
    _set_cell_bg(cell, COLORS.get(color, COLORS["light_blue"]))
    p = cell.paragraphs[0]
    if title:
        r = p.add_run(f"{title}: ")
        r.font.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = COLORS["dark_blue"]
    r2 = p.add_run(content)
    r2.font.size = Pt(10)
    doc.add_paragraph()


def _is_nav_path(text: str) -> bool:
    """Return True when text looks like a system navigation path (e.g. 'Module > Sub > Page')."""
    if " > " not in text:
        return False
    segs = [s.strip() for s in text.split(" > ")]
    # At least 2 segments, no segment blank, total text short enough to be a path
    return (
        len(segs) >= 2
        and all(segs)
        and len(text) < 350
        and not text.rstrip().endswith(".")
    )


def _screenshot_placeholder(doc: Document, context: str = ""):
    """Add a bordered screenshot placeholder box below a navigation path."""
    tbl = doc.add_table(1, 1)
    tbl.style = "Table Grid"
    cell = tbl.rows[0].cells[0]

    # Light steel-blue background
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "EBF3FB")
    tcPr.append(shd)

    # Minimum row height so the box has visible presence
    trPr = cell._tc.getparent().get_or_add_trPr()
    trH = OxmlElement("w:trHeight")
    trH.set(qn("w:val"), "1440")   # 1 inch in twentieths-of-a-point
    trH.set(qn("w:hRule"), "atLeast")
    trPr.append(trH)

    p1 = cell.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(16)
    icon = p1.add_run("\U0001f4f8  ")
    icon.font.size = Pt(16)
    cap_text = f"Screenshot — {context}" if context else "Screenshot"
    cap = p1.add_run(cap_text)
    cap.font.bold = True
    cap.font.size = Pt(9)
    cap.font.color.rgb = COLORS["dark_blue"]

    p2 = cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(16)
    note = p2.add_run("[ Navigate to this location, capture the screen and paste here ]")
    note.font.size = Pt(8)
    note.font.italic = True
    note.font.color.rgb = COLORS["grey"]

    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def _nav_path(doc: Document, text: str):
    """Render a system navigation path in bold breadcrumb style + screenshot placeholder."""
    segments = [s.strip() for s in text.split(" > ")]

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Inches(0.25)

    lbl = p.add_run("\U0001f4cd  Navigate:  ")
    lbl.font.bold = True
    lbl.font.size = Pt(10)
    lbl.font.color.rgb = COLORS["dark_blue"]

    for i, seg in enumerate(segments):
        r = p.add_run(seg)
        r.font.bold = True
        r.font.size = Pt(10)
        r.font.color.rgb = COLORS["dark_blue"]
        if i < len(segments) - 1:
            arr = p.add_run("  ›  ")
            arr.font.bold = False
            arr.font.size = Pt(11)
            arr.font.color.rgb = COLORS["grey"]

    _screenshot_placeholder(doc, segments[-1] if segments else "")


def _req_table(doc: Document, requirements: list):
    """Add a requirements table."""
    if not requirements:
        return
    headers = ["Req ID", "Title", "Description", "Priority", "Type", "Acceptance Criteria"]
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Table Grid'
    table.autofit = True

    hrow = table.rows[0]
    for i, h in enumerate(headers):
        c = hrow.cells[i]
        _set_cell_bg(c, COLORS["dark_blue"])
        p = c.paragraphs[0]
        r = p.add_run(h)
        r.font.color.rgb = COLORS["white"]
        r.font.bold = True
        r.font.size = Pt(8)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for idx, req in enumerate(requirements):
        row = table.add_row()
        bg = COLORS["light_grey"] if idx % 2 == 0 else COLORS["white"]
        vals = [
            req.get("requirement_id", f"FR-{idx+1:03d}"),
            req.get("title", ""),
            req.get("description", ""),
            req.get("priority", "Must Have"),
            req.get("type", "Standard"),
            req.get("acceptance_criteria", ""),
        ]
        for j, val in enumerate(vals):
            c = row.cells[j]
            _set_cell_bg(c, bg)
            p = c.paragraphs[0]
            r = p.add_run(str(val))
            r.font.size = Pt(8)
            # Color priority
            if j == 3:
                if val == "Must Have":
                    r.font.color.rgb = COLORS["red"]
                elif val == "Should Have":
                    r.font.color.rgb = COLORS["orange"]

    doc.add_paragraph()


# ─── Document Generators ──────────────────────────────────────────────────────

def create_frd_document(content: dict, erp_system: str, company_name: str,
                         project_name: str) -> str:
    """Create a Word FRD document from generated content."""
    doc = Document()

    # Page setup
    section = doc.sections[0]
    section.page_width = Cm(21.59)
    section.page_height = Cm(27.94)
    section.left_margin = Cm(3.05)
    section.right_margin = Cm(3.05)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)

    sections = content.get("sections", {})
    doc_title = content.get("document_title", "Functional Requirements Document")

    _add_cover_page(doc, doc_title, erp_system + " Implementation",
                    company_name, erp_system)
    _add_header_footer(doc, project_name, doc_title, company_name)
    _add_revision_table(doc)

    # Table of Contents (auto-filled from the headings via _fill_toc at the end)
    _add_toc(doc)
    doc.add_page_break()

    # 1. Executive Summary
    _h1(doc, "1. Executive Summary")
    es = sections.get("executive_summary", {})
    _body(doc, es.get("content", ""))
    kp = es.get("key_points", [])
    if kp:
        _h3(doc, "Key Points")
        for point in kp:
            _bullet(doc, point)

    # 2. Project Background
    _h1(doc, "2. Project Background and Objectives")
    pb = sections.get("project_background", {})
    _h2(doc, "2.1 Current State")
    _body(doc, pb.get("current_state", ""))
    _h2(doc, "2.2 Business Objectives")
    for obj in pb.get("business_objectives", []):
        _bullet(doc, obj)
    _h2(doc, "2.3 Success Criteria")
    for sc in pb.get("success_criteria", []):
        _bullet(doc, sc)
    _h2(doc, "2.4 Out of Scope")
    for oos in pb.get("out_of_scope", []):
        _bullet(doc, oos)

    # 3. Stakeholders
    _h1(doc, "3. Stakeholders and User Roles")
    stakeholders = sections.get("stakeholders", [])
    if stakeholders:
        sh_table = doc.add_table(rows=1, cols=3)
        sh_table.style = 'Table Grid'
        for i, h in enumerate(["Role", "Department", "Responsibility"]):
            c = sh_table.rows[0].cells[i]
            _set_cell_bg(c, COLORS["dark_blue"])
            p = c.paragraphs[0]
            r = p.add_run(h)
            r.font.color.rgb = COLORS["white"]
            r.font.bold = True
            r.font.size = Pt(10)
        for idx, s in enumerate(stakeholders):
            row = sh_table.add_row()
            bg = COLORS["light_blue"] if idx % 2 == 0 else COLORS["white"]
            for j, key in enumerate(["role", "department", "responsibility"]):
                c = row.cells[j]
                _set_cell_bg(c, bg)
                p = c.paragraphs[0]
                p.add_run(s.get(key, "")).font.size = Pt(10)
        doc.add_paragraph()

    # 4. Functional Requirements
    _h1(doc, "4. Functional Requirements")
    requirements = sections.get("functional_requirements", [])
    # Group by module
    modules_seen = {}
    for req in requirements:
        mod = req.get("module", "General")
        modules_seen.setdefault(mod, []).append(req)

    for mod_idx, (module, reqs) in enumerate(modules_seen.items()):
        _h2(doc, f"4.{mod_idx+1} {module}")
        _req_table(doc, reqs)

    # 5. Reporting Requirements
    _h1(doc, "5. Reporting Requirements")
    reports = sections.get("reporting_requirements", [])
    if reports:
        rt = doc.add_table(rows=1, cols=5)
        rt.style = 'Table Grid'
        for i, h in enumerate(["Report Name", "Module", "Description", "Frequency", "Type"]):
            c = rt.rows[0].cells[i]
            _set_cell_bg(c, COLORS["dark_blue"])
            p = c.paragraphs[0]
            p.add_run(h).font.color.rgb = COLORS["white"]
            p.runs[0].font.bold = True
            p.runs[0].font.size = Pt(9)
        for idx, rpt in enumerate(reports):
            row = rt.add_row()
            bg = COLORS["light_blue"] if idx % 2 == 0 else COLORS["white"]
            for j, key in enumerate(["report_name", "module", "description", "frequency", "type"]):
                c = row.cells[j]
                _set_cell_bg(c, bg)
                p = c.paragraphs[0]
                p.add_run(rpt.get(key, "")).font.size = Pt(9)
        doc.add_paragraph()

    # 6. Integration Requirements
    _h1(doc, "6. Integration Requirements")
    integrations = sections.get("integration_requirements", [])
    if integrations:
        headers = ["Integration", "Source", "Target", "Data Exchanged", "OOB Mechanism", "Frequency"]
        keys = ["integration_name", "source_system", "target_system", "data_exchanged", "oob_mechanism", "frequency"]
        it = doc.add_table(rows=1, cols=len(headers))
        it.style = 'Table Grid'
        for i, h in enumerate(headers):
            c = it.rows[0].cells[i]
            _set_cell_bg(c, COLORS["dark_blue"])
            p = c.paragraphs[0]
            p.add_run(h).font.color.rgb = COLORS["white"]
            p.runs[0].font.bold = True
            p.runs[0].font.size = Pt(8)
        for idx, intg in enumerate(integrations):
            row = it.add_row()
            bg = COLORS["light_blue"] if idx % 2 == 0 else COLORS["white"]
            for j, key in enumerate(keys):
                c = row.cells[j]
                _set_cell_bg(c, bg)
                p = c.paragraphs[0]
                p.add_run(str(intg.get(key, ""))).font.size = Pt(8)
        doc.add_paragraph()

    # 7. Data Migration Requirements
    _h1(doc, "7. Data Migration Requirements")
    dm = sections.get("data_migration_requirements", [])
    if dm:
        dmt = doc.add_table(rows=1, cols=4)
        dmt.style = 'Table Grid'
        for i, h in enumerate(["Data Object", "Source System", "Volume Estimate", "Notes"]):
            c = dmt.rows[0].cells[i]
            _set_cell_bg(c, COLORS["dark_blue"])
            p = c.paragraphs[0]
            p.add_run(h).font.color.rgb = COLORS["white"]
            p.runs[0].font.bold = True
            p.runs[0].font.size = Pt(9)
        for idx, d in enumerate(dm):
            row = dmt.add_row()
            bg = COLORS["light_blue"] if idx % 2 == 0 else COLORS["white"]
            for j, key in enumerate(["object", "source", "volume_estimate", "notes"]):
                c = row.cells[j]
                _set_cell_bg(c, bg)
                p = c.paragraphs[0]
                p.add_run(d.get(key, "")).font.size = Pt(9)
        doc.add_paragraph()

    # 8. Non-Functional Requirements
    _h1(doc, "8. Non-Functional Requirements")
    nfr = sections.get("non_functional_requirements", {})
    for area, text in nfr.items():
        _h2(doc, area.replace("_", " ").title())
        _body(doc, text)

    # 9. Constraints and Assumptions
    _h1(doc, "9. Constraints and Assumptions")
    ca = sections.get("constraints_assumptions", {})
    _h2(doc, "9.1 Constraints")
    for c in ca.get("constraints", []):
        _bullet(doc, c)
    _h2(doc, "9.2 Assumptions")
    for a in ca.get("assumptions", []):
        _bullet(doc, a)

    # 10. Open Issues
    _h1(doc, "10. Open Issues and Risks")
    issues = sections.get("open_issues", [])
    if issues:
        ot = doc.add_table(rows=1, cols=4)
        ot.style = 'Table Grid'
        for i, h in enumerate(["Issue ID", "Description", "Owner", "Priority"]):
            c = ot.rows[0].cells[i]
            _set_cell_bg(c, COLORS["dark_blue"])
            p = c.paragraphs[0]
            p.add_run(h).font.color.rgb = COLORS["white"]
            p.runs[0].font.bold = True
            p.runs[0].font.size = Pt(9)
        for idx, issue in enumerate(issues):
            row = ot.add_row()
            bg = COLORS["light_red"] if issue.get("priority") == "High" else COLORS["light_grey"]
            for j, key in enumerate(["id", "description", "owner", "priority"]):
                c = row.cells[j]
                _set_cell_bg(c, bg)
                p = c.paragraphs[0]
                p.add_run(issue.get(key, "")).font.size = Pt(9)

    # Save
    _fill_toc(doc)
    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"FRD_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    filepath = OUTPUT_DIR / filename
    doc.save(str(filepath))
    return filename


def create_fdd_document(content: dict, erp_system: str, company_name: str,
                         project_name: str) -> str:
    """Create a Word FDD document."""
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.59)
    section.page_height = Cm(27.94)
    section.left_margin = Cm(3.05)
    section.right_margin = Cm(3.05)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)

    sections = content.get("sections", {})
    doc_title = content.get("document_title", "Functional Design Document")

    _add_cover_page(doc, doc_title, erp_system + " Implementation", company_name, erp_system)
    _add_header_footer(doc, project_name, doc_title, company_name)
    _add_revision_table(doc)

    _add_toc(doc)
    doc.add_page_break()

    # Solution Overview
    _h1(doc, "1. Solution Overview")
    sol = sections.get("solution_overview", {})
    _body(doc, sol.get("description", ""))
    _h2(doc, "Key Design Decisions")
    for d in sol.get("key_design_decisions", []):
        _bullet(doc, d)
    _h2(doc, "Architecture")
    _body(doc, sol.get("architecture_description", ""))

    # Business Process Design
    _h1(doc, "2. Business Process Design")
    processes = sections.get("business_process_design", [])
    for proc in processes:
        _h2(doc, f"{proc.get('process_id','')} — {proc.get('process_name','')}")
        pt = doc.add_table(rows=5, cols=2)
        pt.style = 'Table Grid'
        fields = [("Module", "module"), ("Trigger", "trigger"),
                  ("Process Owner", "process_owner"), ("Expected Outcome", "expected_outcome")]
        for i, (lbl, key) in enumerate(fields):
            lc, vc = pt.rows[i].cells
            _set_cell_bg(lc, COLORS["light_blue"])
            lc.paragraphs[0].add_run(lbl).font.bold = True
            vc.paragraphs[0].add_run(proc.get(key, ""))
        # Merge row for steps
        step_row = pt.rows[4]
        step_row.cells[0].merge(step_row.cells[1])
        _set_cell_bg(step_row.cells[0], COLORS["light_grey"])
        sp = step_row.cells[0].paragraphs[0]
        sp.add_run("Process Steps:").font.bold = True
        for step in proc.get("steps", []):
            step_row.cells[0].add_paragraph(step)
        doc.add_paragraph()

    # Configuration Design
    _h1(doc, "3. Configuration Design")
    configs = sections.get("configuration_design", [])
    if configs:
        ct = doc.add_table(rows=1, cols=4)
        ct.style = 'Table Grid'
        for i, h in enumerate(["Module", "Area", "Setting", "Value / Justification"]):
            c = ct.rows[0].cells[i]
            _set_cell_bg(c, COLORS["dark_blue"])
            p = c.paragraphs[0]
            p.add_run(h).font.color.rgb = COLORS["white"]
            p.runs[0].font.bold = True
            p.runs[0].font.size = Pt(9)
        for idx, cfg in enumerate(configs):
            row = ct.add_row()
            bg = COLORS["light_blue"] if idx % 2 == 0 else COLORS["white"]
            for j, key in enumerate(["module", "area", "setting", "value"]):
                c = row.cells[j]
                _set_cell_bg(c, bg)
                p = c.paragraphs[0]
                p.add_run(cfg.get(key, "") + (f" | {cfg.get('justification','')}" if key == "value" else "")).font.size = Pt(9)
        doc.add_paragraph()

    # Workflow Design
    _h1(doc, "4. Workflow and Approval Design")
    workflows = sections.get("workflow_design", [])
    for wf in workflows:
        _h2(doc, wf.get("workflow_name", ""))
        _h3(doc, f"Module: {wf.get('module','')} | Trigger: {wf.get('trigger','')}")
        steps = wf.get("steps", [])
        if steps:
            wt = doc.add_table(rows=1, cols=4)
            wt.style = 'Table Grid'
            for i, h in enumerate(["Step", "Action", "Role", "Condition"]):
                c = wt.rows[0].cells[i]
                _set_cell_bg(c, COLORS["mid_blue"])
                p = c.paragraphs[0]
                p.add_run(h).font.color.rgb = COLORS["white"]
                p.runs[0].font.bold = True
                p.runs[0].font.size = Pt(9)
            for s in steps:
                row = wt.add_row()
                if isinstance(s, dict):
                    vals = [str(s.get("step","")), s.get("action",""), s.get("role",""), s.get("condition","")]
                else:
                    vals = [str(s), "", "", ""]
                for j, val in enumerate(vals):
                    p = row.cells[j].paragraphs[0]
                    p.add_run(val).font.size = Pt(9)
        doc.add_paragraph()

    # Custom Developments
    _h1(doc, "5. Custom Development Requirements")
    devs = sections.get("custom_developments", [])
    for dev in devs:
        _h2(doc, f"{dev.get('id','')} — {dev.get('name','')}")
        dt = doc.add_table(rows=7, cols=2)
        dt.style = 'Table Grid'
        dev_fields = [
            ("Type", dev.get("type","")),
            ("Purpose", dev.get("purpose","")),
            ("FRD Reference", dev.get("frd_reference","")),
            ("Technical Approach", dev.get("technical_approach","")),
            ("Input", dev.get("input","")),
            ("Output", dev.get("output","")),
            ("Estimated Effort", f"{dev.get('estimated_effort_days',0)} days"),
        ]
        for i, (lbl, val) in enumerate(dev_fields):
            if i < len(dt.rows):
                lc, vc = dt.rows[i].cells
                _set_cell_bg(lc, COLORS["light_blue"])
                lc.paragraphs[0].add_run(lbl).font.bold = True
                vc.paragraphs[0].add_run(str(val))
        doc.add_paragraph()

    # Integration Design
    _h1(doc, "6. Integration Design")
    integrations = sections.get("integration_design", [])
    for intg in integrations:
        _h2(doc, f"{intg.get('interface_id','')} — {intg.get('interface_name','')}")
        _body(doc, f"Source: {intg.get('source_system','')} → Target: {intg.get('target_system','')} | {intg.get('direction','')} | {intg.get('frequency','')} | Tech: {intg.get('technology','')}")
        mappings = intg.get("data_mapping", [])
        if mappings:
            _h3(doc, "Data Mapping")
            mt = doc.add_table(rows=1, cols=3)
            mt.style = 'Table Grid'
            for i, h in enumerate(["Source Field", "Target Field", "Transformation"]):
                c = mt.rows[0].cells[i]
                _set_cell_bg(c, COLORS["mid_blue"])
                p = c.paragraphs[0]
                p.add_run(h).font.color.rgb = COLORS["white"]
                p.runs[0].font.bold = True
                p.runs[0].font.size = Pt(9)
            for m in mappings:
                row = mt.add_row()
                for j, key in enumerate(["source_field", "target_field", "transformation"]):
                    p = row.cells[j].paragraphs[0]
                    p.add_run(m.get(key,"")).font.size = Pt(9)
            doc.add_paragraph()

    # Security Design
    _h1(doc, "7. Security Design")
    sec = sections.get("security_design", {})
    _body(doc, sec.get("overview",""))
    roles = sec.get("roles", [])
    if roles:
        rt = doc.add_table(rows=1, cols=4)
        rt.style = 'Table Grid'
        for i, h in enumerate(["Role Name", "Description", "Modules", "Access Level"]):
            c = rt.rows[0].cells[i]
            _set_cell_bg(c, COLORS["dark_blue"])
            p = c.paragraphs[0]
            p.add_run(h).font.color.rgb = COLORS["white"]
            p.runs[0].font.bold = True
            p.runs[0].font.size = Pt(9)
        for idx, role in enumerate(roles):
            row = rt.add_row()
            bg = COLORS["light_blue"] if idx % 2 == 0 else COLORS["white"]
            mods = role.get("modules", [])
            if isinstance(mods, list):
                mods_str = ", ".join(mods)
            else:
                mods_str = str(mods)
            for j, (key, val) in enumerate([("role_name", role.get("role_name","")),
                                            ("description", role.get("description","")),
                                            ("modules", mods_str),
                                            ("access_level", role.get("access_level",""))]):
                c = row.cells[j]
                _set_cell_bg(c, bg)
                p = c.paragraphs[0]
                p.add_run(val).font.size = Pt(9)
        doc.add_paragraph()

    # Cutover Design
    _h1(doc, "8. Cutover Design")
    co = sections.get("cutover_design", {})
    _h2(doc, "8.1 Strategy")
    _body(doc, co.get("strategy",""))
    _h2(doc, "8.2 Cutover Sequence")
    for step in co.get("sequence", []):
        _bullet(doc, step)
    _h2(doc, "8.3 Go/No-Go Criteria")
    for criterion in co.get("go_no_go_criteria", []):
        _bullet(doc, criterion)
    _h2(doc, "8.4 Rollback Plan")
    _body(doc, co.get("rollback_plan",""))

    _fill_toc(doc)
    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"FDD_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    filepath = OUTPUT_DIR / filename
    doc.save(str(filepath))
    return filename


def create_training_manual(content: dict, erp_system: str, company_name: str,
                            project_name: str, audience: str = "End User") -> str:
    """Create a Word Training Manual."""
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.59)
    section.page_height = Cm(27.94)
    section.left_margin = Cm(3.05)
    section.right_margin = Cm(3.05)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)

    doc_title = content.get("document_title", f"{audience} Training Manual")
    _add_cover_page(doc, doc_title, erp_system + " Training", company_name, erp_system)
    _add_header_footer(doc, project_name, doc_title, company_name)

    _add_toc(doc)
    doc.add_page_break()

    _h1(doc, "Training Manual Introduction")
    _add_info_box(doc, "Purpose",
                  f"This training manual provides step-by-step guidance for {audience}s on using {erp_system}. "
                  f"Complete each module in order, practice the exercises, and refer to the Quick Reference Guide for daily use.")

    modules = content.get("training_modules", [])
    for mod in modules:
        doc.add_page_break()
        _h1(doc, f"Module {mod.get('module_number','')}: {mod.get('module_title','')}")

        # Module header table
        mt = doc.add_table(rows=3, cols=2)
        mt.style = 'Table Grid'
        for i, (lbl, key) in enumerate([("ERP Module", "erp_module"),
                                          ("Duration", "duration_hours"),
                                          ("Prerequisites", "prerequisites")]):
            lc, vc = mt.rows[i].cells
            _set_cell_bg(lc, COLORS["dark_blue"])
            lc.paragraphs[0].add_run(lbl).font.color.rgb = COLORS["white"]
            lc.paragraphs[0].runs[0].font.bold = True
            val = mod.get(key, "")
            if isinstance(val, list):
                val = ", ".join(val)
            elif key == "duration_hours":
                val = f"{val} hour(s)"
            vc.paragraphs[0].add_run(str(val))
        doc.add_paragraph()

        _h2(doc, "Learning Objectives")
        for obj in mod.get("learning_objectives", []):
            _bullet(doc, obj)

        for sec in mod.get("sections", []):
            _h2(doc, f"{sec.get('section_number','')} {sec.get('title','')}")
            _body(doc, sec.get("content",""))

            if sec.get("key_concepts"):
                _h3(doc, "Key Concepts")
                for kc in sec.get("key_concepts", []):
                    _bullet(doc, kc)

            steps = sec.get("step_by_step", [])
            if steps:
                _h3(doc, "Step-by-Step Instructions")
                for step in steps:
                    if isinstance(step, str) and _is_nav_path(step):
                        _nav_path(doc, step)
                    else:
                        _bullet(doc, str(step))

            tips = sec.get("tips_and_notes", [])
            if tips:
                _add_info_box(doc, "Tips & Notes", " | ".join(tips), "light_green")

            errors = sec.get("common_errors", [])
            if errors:
                _add_info_box(doc, "Common Errors", " | ".join(errors), "light_red")

        exercises = mod.get("practice_exercises", [])
        if exercises:
            _h2(doc, "Practice Exercises")
            for ex in exercises:
                _h3(doc, f"Exercise {ex.get('exercise_number','')}: {ex.get('title','')}")
                _add_info_box(doc, "Scenario", ex.get("scenario",""), "light_blue")
                for step in ex.get("steps", []):
                    _bullet(doc, step)
                _body(doc, f"Expected Result: {ex.get('expected_result','')}")

        checks = mod.get("knowledge_check", [])
        if checks:
            _h2(doc, "Knowledge Check")
            for i, q in enumerate(checks):
                _h3(doc, f"Q{i+1}: {q.get('question','')}")
                _body(doc, f"Answer: {q.get('answer','')}")

    # Quick Reference Guide
    doc.add_page_break()
    _h1(doc, "Quick Reference Guide")
    qrg = content.get("quick_reference_guide", [])
    if qrg:
        qt = doc.add_table(rows=1, cols=4)
        qt.style = 'Table Grid'
        for i, h in enumerate(["Task", "Menu Path", "Shortcut", "Notes"]):
            c = qt.rows[0].cells[i]
            _set_cell_bg(c, COLORS["dark_blue"])
            p = c.paragraphs[0]
            p.add_run(h).font.color.rgb = COLORS["white"]
            p.runs[0].font.bold = True
            p.runs[0].font.size = Pt(9)
        for idx, item in enumerate(qrg):
            row = qt.add_row()
            bg = COLORS["light_blue"] if idx % 2 == 0 else COLORS["white"]
            for j, key in enumerate(["task", "menu_path", "shortcut", "notes"]):
                c = row.cells[j]
                _set_cell_bg(c, bg)
                p = c.paragraphs[0]
                p.add_run(item.get(key,"")).font.size = Pt(9)
        doc.add_paragraph()

    # Glossary
    doc.add_page_break()
    _h1(doc, "Glossary")
    glossary = content.get("glossary", [])
    for g in glossary:
        p = doc.add_paragraph()
        run = p.add_run(g.get("term","") + ": ")
        run.font.bold = True
        run.font.size = Pt(10)
        run.font.color.rgb = COLORS["dark_blue"]
        p.add_run(g.get("definition","")).font.size = Pt(10)

    _fill_toc(doc)
    OUTPUT_DIR.mkdir(exist_ok=True)
    aud_short = audience.replace(" ","_")
    filename = f"Training_Manual_{aud_short}_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    filepath = OUTPUT_DIR / filename
    doc.save(str(filepath))
    return filename


def create_project_charter(content: dict, erp_system: str, company_name: str,
                            project_name: str) -> str:
    """Create a Word Project Charter document."""
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.59)
    section.page_height = Cm(27.94)
    section.left_margin = Cm(3.05)
    section.right_margin = Cm(3.05)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)

    doc_title = content.get("document_title", "Project Charter")
    _add_cover_page(doc, doc_title, erp_system + " Implementation", company_name, erp_system)
    _add_header_footer(doc, project_name, doc_title, company_name)

    _add_toc(doc)
    doc.add_page_break()

    sections = content.get("sections", {})

    _h1(doc, "1. Project Overview")
    po = sections.get("project_overview", {})
    _body(doc, po.get("description",""))
    _h2(doc, "1.1 Business Case")
    _body(doc, po.get("business_case",""))
    _h2(doc, "1.2 Strategic Alignment")
    _body(doc, po.get("strategic_alignment",""))

    _h1(doc, "2. Project Scope")
    ps = sections.get("project_scope", {})
    _h2(doc, "2.1 In Scope")
    for item in ps.get("in_scope", []):
        _bullet(doc, item)
    _h2(doc, "2.2 Out of Scope")
    for item in ps.get("out_of_scope", []):
        _bullet(doc, item)
    _h2(doc, "2.3 Key Deliverables")
    for item in ps.get("deliverables", []):
        _bullet(doc, item)

    _h1(doc, "3. Project Objectives and Success Criteria")
    for obj in sections.get("project_objectives", []):
        _bullet(doc, obj)
    _h2(doc, "Success Criteria")
    for sc in sections.get("success_criteria", []):
        _bullet(doc, sc)

    _h1(doc, "4. Project Timeline")
    timeline = sections.get("project_timeline", {})
    _add_info_box(doc, "Target Go-Live", timeline.get("go_live_date","TBD"), "light_green")
    phases = timeline.get("phases", [])
    if phases:
        pt = doc.add_table(rows=1, cols=3)
        pt.style = 'Table Grid'
        for i, h in enumerate(["Phase", "Duration (Weeks)", "Key Milestones"]):
            c = pt.rows[0].cells[i]
            _set_cell_bg(c, COLORS["dark_blue"])
            p = c.paragraphs[0]
            p.add_run(h).font.color.rgb = COLORS["white"]
            p.runs[0].font.bold = True
        for idx, ph in enumerate(phases):
            row = pt.add_row()
            bg = COLORS["light_blue"] if idx % 2 == 0 else COLORS["white"]
            ms = ph.get("key_milestones",[])
            ms_str = "\n".join(ms) if isinstance(ms, list) else str(ms)
            for j, (key, val) in enumerate([("phase", ph.get("phase","")),
                                             ("duration", str(ph.get("duration_weeks",""))),
                                             ("milestones", ms_str)]):
                c = row.cells[j]
                _set_cell_bg(c, bg)
                p = c.paragraphs[0]
                p.add_run(val).font.size = Pt(9)
        doc.add_paragraph()

    _h1(doc, "5. Project Team")
    team = sections.get("project_team", [])
    if team:
        tt = doc.add_table(rows=1, cols=4)
        tt.style = 'Table Grid'
        for i, h in enumerate(["Role", "Name", "Responsibility", "Time Commitment"]):
            c = tt.rows[0].cells[i]
            _set_cell_bg(c, COLORS["dark_blue"])
            p = c.paragraphs[0]
            p.add_run(h).font.color.rgb = COLORS["white"]
            p.runs[0].font.bold = True
        for idx, member in enumerate(team):
            row = tt.add_row()
            bg = COLORS["light_blue"] if idx % 2 == 0 else COLORS["white"]
            for j, key in enumerate(["role","name","responsibility","time_commitment"]):
                c = row.cells[j]
                _set_cell_bg(c, bg)
                p = c.paragraphs[0]
                p.add_run(member.get(key,"")).font.size = Pt(9)
        doc.add_paragraph()

    _h1(doc, "6. Risks")
    risks = sections.get("risks", [])
    if risks:
        rt = doc.add_table(rows=1, cols=5)
        rt.style = 'Table Grid'
        for i, h in enumerate(["ID", "Risk", "Probability", "Impact", "Mitigation"]):
            c = rt.rows[0].cells[i]
            _set_cell_bg(c, COLORS["dark_blue"])
            p = c.paragraphs[0]
            p.add_run(h).font.color.rgb = COLORS["white"]
            p.runs[0].font.bold = True
        for idx, risk in enumerate(risks):
            row = rt.add_row()
            bg = COLORS["light_red"] if risk.get("impact") == "High" else COLORS["light_grey"]
            for j, key in enumerate(["id","risk","probability","impact","mitigation"]):
                c = row.cells[j]
                _set_cell_bg(c, bg)
                p = c.paragraphs[0]
                p.add_run(risk.get(key,"")).font.size = Pt(9)
        doc.add_paragraph()

    _h1(doc, "7. Assumptions and Constraints")
    _h2(doc, "7.1 Assumptions")
    for a in sections.get("assumptions", []):
        _bullet(doc, a)
    _h2(doc, "7.2 Constraints")
    for c in sections.get("constraints", []):
        _bullet(doc, c)

    _h1(doc, "8. Approvals")
    approvals = sections.get("approvals", [])
    if approvals:
        at = doc.add_table(rows=1, cols=4)
        at.style = 'Table Grid'
        for i, h in enumerate(["Role", "Name", "Signature", "Date"]):
            c = at.rows[0].cells[i]
            _set_cell_bg(c, COLORS["dark_blue"])
            p = c.paragraphs[0]
            p.add_run(h).font.color.rgb = COLORS["white"]
            p.runs[0].font.bold = True
        for appr in approvals:
            row = at.add_row()
            for j, key in enumerate(["role","name","signature","date"]):
                p = row.cells[j].paragraphs[0]
                p.add_run(appr.get(key,"")).font.size = Pt(10)

    _fill_toc(doc)
    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"Project_Charter_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    filepath = OUTPUT_DIR / filename
    doc.save(str(filepath))
    return filename


def create_migration_document(content: dict, doc_type: str, from_erp: str, to_erp: str,
                               modules: list, company_name: str, project_name: str) -> str:
    """Create a branded Word document for an ERP-to-ERP migration document type."""
    from tools.migration_generators import MIGRATION_DOCUMENT_TYPES
    doc_meta = MIGRATION_DOCUMENT_TYPES.get(doc_type, {})
    doc_title = doc_meta.get("name", doc_type.replace("_", " ").title())

    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.59)
    section.page_height = Cm(27.94)
    section.left_margin = Cm(3.05)
    section.right_margin = Cm(3.05)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)

    # Migration-specific cover page
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(60)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(company_name.upper())
    run.font.size = Pt(24)
    run.font.bold = True
    run.font.color.rgb = COLORS["dark_blue"]

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(6)
    r2 = p2.add_run(doc_title)
    r2.font.size = Pt(18)
    r2.font.bold = True
    r2.font.color.rgb = COLORS["mid_blue"]

    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.space_after = Pt(6)
    r3 = p3.add_run(f"ERP Migration: {from_erp}  →  {to_erp}")
    r3.font.size = Pt(13)
    r3.font.bold = True
    r3.font.color.rgb = COLORS["orange"]

    p4 = doc.add_paragraph()
    p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p4.paragraph_format.space_after = Pt(20)
    r4 = p4.add_run(f"Modules in Scope: {', '.join(modules[:6])}{'...' if len(modules) > 6 else ''}")
    r4.font.size = Pt(10)
    r4.font.color.rgb = COLORS["grey"]

    meta_data = [
        ("Version: ",       "1.0"),
        ("Date: ",          datetime.now().strftime("%d %B %Y")),
        ("Author: ",        "ERP Specialist"),
        ("Status: ",        "Draft for Review"),
        ("Migration Path: ", f"{from_erp} → {to_erp}"),
        ("Modules: ",       f"{len(modules)} in scope"),
    ]
    for label, value in meta_data:
        pm = doc.add_paragraph()
        pm.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pm.paragraph_format.space_before = Pt(0)
        pm.paragraph_format.space_after = Pt(2)
        rl = pm.add_run(label)
        rl.font.bold = True
        rl.font.size = Pt(11)
        rv = pm.add_run(value)
        rv.font.size = Pt(11)

    doc.add_page_break()
    _add_header_footer(doc, project_name, doc_title, company_name)
    _add_revision_table(doc)

    _add_toc(doc)
    doc.add_page_break()

    def render_value(val, depth=0):
        if isinstance(val, str):
            if _is_nav_path(val):
                _nav_path(doc, val)
            else:
                _body(doc, val)
        elif isinstance(val, list):
            for item in val:
                if isinstance(item, dict):
                    render_dict(item, depth + 1)
                elif isinstance(item, str) and _is_nav_path(item):
                    _nav_path(doc, item)
                else:
                    _bullet(doc, str(item), depth)
        elif isinstance(val, dict):
            render_dict(val, depth)

    def render_dict(d: dict, depth=0):
        for key, val in d.items():
            label = key.replace("_", " ").title()
            if depth == 0:
                _h2(doc, label)
            elif depth == 1:
                _h3(doc, label)
            else:
                p = doc.add_paragraph()
                run = p.add_run(label + ": ")
                run.font.bold = True
                run.font.size = Pt(10)
            render_value(val, depth)

    skip_keys = {"document_title", "doc_type", "document_purpose"}
    for i, (key, val) in enumerate(content.items()):
        if key in skip_keys:
            if key == "document_purpose" and isinstance(val, str):
                _body(doc, val)
            continue
        label = key.replace("_", " ").title()
        _h1(doc, f"{i+1}. {label}")
        render_value(val)

    _fill_toc(doc)
    OUTPUT_DIR.mkdir(exist_ok=True)
    safe_from = from_erp.replace(" ", "_").replace("/", "_").replace(".", "")[:20]
    safe_to = to_erp.replace(" ", "_").replace("/", "_").replace(".", "")[:20]
    safe_co = company_name.replace(" ", "_")[:20]
    filename = (f"Migration_{doc_type}_{safe_from}_to_{safe_to}_{safe_co}_"
                f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx")
    filepath = OUTPUT_DIR / filename
    doc.save(str(filepath))
    return filename


# ─── Generic table helpers (SIBYLLINE-style section mapping) ──────────────────

def _g_is_scalar(v) -> bool:
    return isinstance(v, (str, int, float, bool)) or v is None


def _g_is_scalar_list(v) -> bool:
    return isinstance(v, list) and all(_g_is_scalar(i) for i in v)


def _g_cell_fill(cell, val, size: int = 8):
    """Write a value into a table cell; lists become bulleted multi-line cells."""
    p = cell.paragraphs[0]
    if isinstance(val, list):
        items = [str(x) for x in val if str(x).strip()]
    elif isinstance(val, dict):
        items = [f"{k.replace('_',' ').title()}: {v}" for k, v in val.items()]
    else:
        items = [("" if val is None else str(val))]
    if not items:
        items = [""]
    for i, it in enumerate(items):
        if i > 0:
            p.add_run().add_break()
        prefix = "• " if len(items) > 1 else ""
        r = p.add_run(prefix + it)
        r.font.size = Pt(size)


def _g_kv_table(doc: Document, data: dict):
    """2-column Item | Detail table for a flat dict (SIBYLLINE Document-Control style)."""
    rows = [(k, v) for k, v in data.items() if v not in (None, "", [], {})]
    if not rows:
        return
    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    table.autofit = True
    hdr = table.rows[0]
    for i, h in enumerate(["Item", "Detail"]):
        c = hdr.cells[i]
        _set_cell_bg(c, COLORS["dark_blue"])
        r = c.paragraphs[0].add_run(h)
        r.font.color.rgb = COLORS["white"]; r.font.bold = True; r.font.size = Pt(8)
    for idx, (k, v) in enumerate(rows):
        tr = table.add_row()
        bg = COLORS["light_grey"] if idx % 2 == 0 else COLORS["white"]
        _set_cell_bg(tr.cells[0], bg); _set_cell_bg(tr.cells[1], bg)
        kr = tr.cells[0].paragraphs[0].add_run(k.replace("_", " ").title())
        kr.font.bold = True; kr.font.size = Pt(8)
        _g_cell_fill(tr.cells[1], v)
    doc.add_paragraph()


def _g_auto_table(doc: Document, records: list):
    """Multi-column table from a list of flat dicts (register style)."""
    keys = []
    for rec in records:
        for k in rec:
            if k not in keys:
                keys.append(k)
    keys = keys[:6]
    if not keys:
        return
    table = doc.add_table(rows=1, cols=len(keys))
    table.style = "Table Grid"
    table.autofit = True
    hdr = table.rows[0]
    for i, k in enumerate(keys):
        c = hdr.cells[i]
        _set_cell_bg(c, COLORS["dark_blue"])
        r = c.paragraphs[0].add_run(k.replace("_", " ").title())
        r.font.color.rgb = COLORS["white"]; r.font.bold = True; r.font.size = Pt(8)
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for idx, rec in enumerate(records):
        tr = table.add_row()
        bg = COLORS["light_grey"] if idx % 2 == 0 else COLORS["white"]
        for j, k in enumerate(keys):
            _set_cell_bg(tr.cells[j], bg)
            _g_cell_fill(tr.cells[j], rec.get(k, ""))
    doc.add_paragraph()


def _g_record_label(rec: dict, idx: int) -> str:
    """Pick a readable heading for a record in a list of dicts."""
    for k in ("process_name", "name", "title", "report_name", "interface_name",
              "requirement_id", "interface_id", "report_id", "id", "risk", "phase",
              "module", "role_name", "automation"):
        if rec.get(k):
            return str(rec[k])
    return f"Item {idx + 1}"


def create_generic_document(content: dict, doc_type: str, erp_system: str,
                             company_name: str, project_name: str) -> str:
    """Generic Word document creator for Config Guide, Tech Spec, Gap Analysis, UAT Scripts, etc."""
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.59)
    section.page_height = Cm(27.94)
    section.left_margin = Cm(3.05)
    section.right_margin = Cm(3.05)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)

    doc_title = content.get("document_title", doc_type)
    _add_cover_page(doc, doc_title, erp_system + " Implementation", company_name, erp_system)
    _add_header_footer(doc, project_name, doc_title, company_name)
    _add_revision_table(doc)

    # Table of Contents (auto-filled from the section headings by _fill_toc below)
    _add_toc(doc)
    doc.add_page_break()

    def render_value(val, depth=0, number_prefix=""):
        # Scalars → body paragraph (or navigation path)
        if _g_is_scalar(val):
            text = "" if val is None else str(val)
            if not text.strip():
                return
            if _is_nav_path(text):
                _nav_path(doc, text)
            else:
                _body(doc, text)
            return

        # Lists
        if isinstance(val, list):
            if not val:
                return
            dict_items = [i for i in val if isinstance(i, dict)]
            if dict_items and len(dict_items) == len(val):
                # List of records. Narrow + flat → one table; otherwise a
                # numbered sub-block (heading + Item/Detail table) per record.
                flat = all(
                    all(_g_is_scalar(v) or _g_is_scalar_list(v) for v in rec.values())
                    for rec in val
                )
                max_keys = max(len(rec) for rec in val)
                if flat and max_keys <= 5:
                    _g_auto_table(doc, val)
                else:
                    for idx, rec in enumerate(val):
                        sub = f"{number_prefix}{idx + 1}" if number_prefix else str(idx + 1)
                        _h3(doc, f"{sub}. {_g_record_label(rec, idx)}")
                        # fields that are scalar/scalar-list → kv-table; rich fields recurse
                        flat_fields = {k: v for k, v in rec.items()
                                       if _g_is_scalar(v) or _g_is_scalar_list(v)}
                        rich_fields = {k: v for k, v in rec.items()
                                       if not (_g_is_scalar(v) or _g_is_scalar_list(v))}
                        if flat_fields:
                            _g_kv_table(doc, flat_fields)
                        for rk, rv in rich_fields.items():
                            _h3(doc, rk.replace("_", " ").title())
                            render_value(rv, depth + 1)
            else:
                for item in val:
                    if isinstance(item, dict):
                        render_value([item], depth)
                    elif isinstance(item, str) and _is_nav_path(item):
                        _nav_path(doc, item)
                    else:
                        _bullet(doc, str(item), depth)
            return

        # Dicts
        if isinstance(val, dict):
            # Flat dict of scalars/scalar-lists → Item/Detail table (SIBYLLINE style)
            if val and all(_g_is_scalar(v) or _g_is_scalar_list(v) for v in val.values()):
                _g_kv_table(doc, val)
                return
            # Mixed dict → heading per key, then recurse
            sub_i = 0
            for key, v in val.items():
                sub_i += 1
                label = key.replace("_", " ").title()
                if depth == 0:
                    _h2(doc, f"{number_prefix}{sub_i} {label}" if number_prefix else label)
                else:
                    _h3(doc, label)
                render_value(v, depth + 1,
                             number_prefix=f"{number_prefix}{sub_i}." if number_prefix else "")

    sections = content.get("sections", content)
    if isinstance(sections, dict):
        for i, (key, val) in enumerate(sections.items()):
            label = key.replace("_", " ").title()
            _h1(doc, f"{i+1}. {label}")
            render_value(val, depth=0, number_prefix=f"{i+1}.")

    _fill_toc(doc)
    OUTPUT_DIR.mkdir(exist_ok=True)
    safe_type = doc_type.replace(" ", "_").replace("/", "_")
    filename = f"{safe_type}_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
    filepath = OUTPUT_DIR / filename
    doc.save(str(filepath))
    return filename
