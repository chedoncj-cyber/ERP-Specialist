"""
PDF Generator — creates professional PDF documents from content dicts using reportlab.
Used alongside Word generation to offer dual-format downloads.
"""

import os
from datetime import datetime
from pathlib import Path

# ─── Output directory (mirrors word_generator / document_builder logic) ──────
_OUTPUT_DEFAULT = (
    str(Path.home() / "Downloads" / "ERP_Documents")
    if os.name == "nt" and not os.environ.get("OUTPUT_DIR")
    else ".tmp"
)
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", _OUTPUT_DEFAULT))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ─── Colour palette ───────────────────────────────────────────────────────────
NAVY    = (0, 70, 127)       # #00467F — headings H1
MID_BLUE = (0, 112, 192)     # #0070C0 — headings H2
GREY    = (100, 100, 100)    # footer, meta
LIGHT_BG = (235, 243, 251)   # #EBF3FB — cover accent strip
WHITE   = (255, 255, 255)
BLACK   = (30, 30, 30)


def _rgb(t):
    """Convert (R, G, B) 0-255 tuple to reportlab 0-1 float tuple."""
    return tuple(c / 255 for c in t)


def create_pdf_document(
    content: dict,
    doc_type: str,
    erp_system: str,
    company_name: str,
    project_name: str,
) -> str:
    """
    Generate a PDF from a content dict.
    Returns the filename (saved to OUTPUT_DIR).
    Raises on failure so caller can catch and skip gracefully.
    """
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, PageBreak,
        HRFlowable, ListFlowable, ListItem,
    )
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.lib.colors import HexColor, Color
    from reportlab.lib.enums import TA_LEFT, TA_CENTER

    # ── Filename ──────────────────────────────────────────────────────────────
    safe_co   = company_name.replace(" ", "_")[:30]
    safe_erp  = erp_system.replace(" ", "_").replace("/", "_")[:25]
    safe_type = doc_type.replace(" ", "_")[:30]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename  = f"{safe_type}_{safe_co}_{safe_erp}_{timestamp}.pdf"
    filepath  = OUTPUT_DIR / filename

    # ── Styles ────────────────────────────────────────────────────────────────
    navy_hex     = HexColor("#00467F")
    mid_blue_hex = HexColor("#0070C0")
    grey_hex     = HexColor("#6B7280")
    body_hex     = HexColor("#1E293B")

    styles = getSampleStyleSheet()

    h1_style = ParagraphStyle(
        "H1ERP", parent=styles["Normal"],
        fontSize=14, fontName="Helvetica-Bold",
        textColor=navy_hex, spaceBefore=18, spaceAfter=6,
        leading=20,
    )
    h2_style = ParagraphStyle(
        "H2ERP", parent=styles["Normal"],
        fontSize=12, fontName="Helvetica-Bold",
        textColor=mid_blue_hex, spaceBefore=12, spaceAfter=4,
        leading=16,
    )
    h3_style = ParagraphStyle(
        "H3ERP", parent=styles["Normal"],
        fontSize=10, fontName="Helvetica-Bold",
        textColor=grey_hex, spaceBefore=8, spaceAfter=2,
        leading=14,
    )
    body_style = ParagraphStyle(
        "BodyERP", parent=styles["Normal"],
        fontSize=10, fontName="Helvetica",
        textColor=body_hex, spaceBefore=0, spaceAfter=6,
        leading=15,
    )
    cover_title_style = ParagraphStyle(
        "CoverTitle", parent=styles["Normal"],
        fontSize=22, fontName="Helvetica-Bold",
        textColor=navy_hex, alignment=TA_CENTER,
        spaceBefore=0, spaceAfter=10,
    )
    cover_sub_style = ParagraphStyle(
        "CoverSub", parent=styles["Normal"],
        fontSize=14, fontName="Helvetica",
        textColor=mid_blue_hex, alignment=TA_CENTER,
        spaceBefore=0, spaceAfter=6,
    )
    cover_meta_style = ParagraphStyle(
        "CoverMeta", parent=styles["Normal"],
        fontSize=10, fontName="Helvetica",
        textColor=grey_hex, alignment=TA_CENTER,
        spaceBefore=2, spaceAfter=2,
    )

    # ── Document ──────────────────────────────────────────────────────────────
    doc_title = content.get("document_title", doc_type.replace("_", " ").title())

    def _footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(grey_hex)
        footer_text = (
            f"{company_name}  |  {doc_title}  v1.0  |  "
            f"Page {doc.page}"
        )
        canvas.drawCentredString(A4[0] / 2, 1.5 * cm, footer_text)
        canvas.restoreState()

    pdf = SimpleDocTemplate(
        str(filepath),
        pagesize=A4,
        leftMargin=3 * cm, rightMargin=3 * cm,
        topMargin=2.5 * cm, bottomMargin=2.5 * cm,
        title=doc_title,
        author="ERP Specialist",
    )

    story = []

    # ── Cover page ────────────────────────────────────────────────────────────
    story.append(Spacer(1, 2 * cm))
    story.append(Paragraph(company_name.upper(), cover_title_style))
    story.append(Spacer(1, 0.3 * cm))
    story.append(Paragraph(doc_title, cover_sub_style))
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(erp_system, cover_meta_style))
    story.append(Spacer(1, 0.6 * cm))
    story.append(HRFlowable(width="100%", thickness=1, color=mid_blue_hex, spaceAfter=12))
    story.append(Spacer(1, 0.3 * cm))

    meta_lines = [
        f"<b>Version:</b> 1.0",
        f"<b>Date:</b> {datetime.now().strftime('%d %B %Y')}",
        f"<b>Author:</b> ERP Specialist",
        f"<b>Status:</b> Draft for Review",
        f"<b>Project:</b> {project_name}",
    ]
    for line in meta_lines:
        story.append(Paragraph(line, cover_meta_style))

    story.append(PageBreak())

    # ── Content ───────────────────────────────────────────────────────────────
    skip_keys = {"document_title", "doc_type", "document_purpose"}

    def render_value(val, depth=0):
        if isinstance(val, str):
            if val.strip():
                # Escape HTML entities
                safe = val.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                story.append(Paragraph(safe, body_style))
        elif isinstance(val, list):
            list_items = []
            for item in val:
                if isinstance(item, dict):
                    render_value(item, depth)
                elif isinstance(item, str) and item.strip():
                    safe = item.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    list_items.append(ListItem(Paragraph(safe, body_style), bulletColor=mid_blue_hex))
                else:
                    list_items.append(ListItem(Paragraph(str(item), body_style), bulletColor=mid_blue_hex))
            if list_items:
                story.append(ListFlowable(list_items, bulletType="bullet", leftIndent=15, bulletFontSize=8))
                story.append(Spacer(1, 4))
        elif isinstance(val, dict):
            render_dict(val, depth)

    def render_dict(d: dict, depth=0):
        for key, val in d.items():
            if key in skip_keys:
                continue
            label = key.replace("_", " ").title()
            if depth == 0:
                story.append(Paragraph(label, h2_style))
            elif depth == 1:
                story.append(Paragraph(label, h3_style))
            else:
                story.append(Paragraph(f"<b>{label}:</b>", body_style))
            render_value(val, depth + 1)

    section_num = 1
    for key, val in content.items():
        if key in skip_keys:
            continue
        label = key.replace("_", " ").title()
        story.append(Paragraph(f"{section_num}. {label}", h1_style))
        story.append(HRFlowable(width="40%", thickness=0.5, color=mid_blue_hex, spaceAfter=4))
        render_value(val)
        section_num += 1

    # ── Build ─────────────────────────────────────────────────────────────────
    pdf.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return filename
