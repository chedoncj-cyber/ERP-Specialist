"""
Excel document generator using openpyxl.
Creates professional Excel workbooks for ERP implementation templates:
project plans, data migration templates, gap analysis, UAT scripts, etc.
"""

import os
from datetime import datetime, timedelta
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import (PatternFill, Font, Alignment, Border, Side,
                               GradientFill)
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import ColorScaleRule, DataBarRule, FormatObject
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.chart import BarChart, Reference
import json

OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", ".tmp"))

# ─── Style Helpers ─────────────────────────────────────────────────────────────

DARK_BLUE = "1F3964"
MID_BLUE  = "2E75B6"
LIGHT_BLUE = "DDEBF7"
ORANGE    = "FF9200"
GREEN     = "37863D"
LIGHT_GREEN = "E2EFDA"
RED       = "C00000"
LIGHT_RED = "FFC7CE"
GREY      = "595959"
LIGHT_GREY = "F2F2F2"
WHITE     = "FFFFFF"
YELLOW    = "FFFF00"
AMBER     = "FFD700"


def hdr_fill(color=DARK_BLUE): return PatternFill("solid", fgColor=color)
def subhdr_fill(color=MID_BLUE): return PatternFill("solid", fgColor=color)
def alt_fill(color=LIGHT_GREY): return PatternFill("solid", fgColor=color)
def white_fill(): return PatternFill("solid", fgColor=WHITE)

def hdr_font(sz=10, bold=True, color=WHITE): return Font(name="Calibri", size=sz, bold=bold, color=color)
def body_font(sz=10, bold=False, color="000000", italic=False): return Font(name="Calibri", size=sz, bold=bold, color=color, italic=italic)

def center(): return Alignment(horizontal="center", vertical="center", wrap_text=True)
def left(): return Alignment(horizontal="left", vertical="top", wrap_text=True)
def right_align(): return Alignment(horizontal="right", vertical="center")

def thin_border():
    side = Side(style="thin", color="BFBFBF")
    return Border(left=side, right=side, top=side, bottom=side)

def medium_border():
    side = Side(style="medium", color=DARK_BLUE)
    return Border(left=side, right=side, top=side, bottom=side)


def style_header_row(ws, row: int, cols: list, fill_color=DARK_BLUE, font_color=WHITE,
                      height=22):
    """Apply header styling to a row."""
    ws.row_dimensions[row].height = height
    for col_idx, (col_letter, width) in enumerate(cols, start=1):
        cell = ws.cell(row=row, column=col_idx)
        cell.fill = PatternFill("solid", fgColor=fill_color)
        cell.font = Font(name="Calibri", size=10, bold=True, color=font_color)
        cell.alignment = center()
        cell.border = thin_border()
        if width:
            ws.column_dimensions[get_column_letter(col_idx)].width = width


def style_data_row(ws, row: int, num_cols: int, alt: bool = False):
    """Apply alternating row styling."""
    fill = alt_fill() if alt else white_fill()
    for col in range(1, num_cols + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = fill
        if not cell.font.bold:
            cell.font = body_font()
        cell.alignment = left()
        cell.border = thin_border()


def add_title_row(ws, title: str, subtitle="", num_cols: int = 10,
                  erp_system: str = None, company_name: str = None):
    """Add a merged title row at the top of a worksheet.

    Supports two calling conventions:
      * legacy:  add_title_row(ws, title, subtitle:str, num_cols:int)
      * extended: add_title_row(ws, title, num_cols:int, category:str, erp_system, company_name)

    In the extended form the `subtitle` slot holds an int (num_cols); the
    category/erp/company are joined into the subtitle line. This keeps the RAID
    Log, Risk Register, Access Control, SoD, SIT and Defect Log workbooks working.
    """
    if isinstance(subtitle, int):
        real_num_cols = subtitle
        category = num_cols if isinstance(num_cols, str) else ""
        bits = [b for b in (category, erp_system, company_name) if b]
        subtitle = "  |  ".join(bits)
        num_cols = real_num_cols

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=num_cols)
    title_cell = ws.cell(row=1, column=1)
    title_cell.value = title
    title_cell.fill = PatternFill("solid", fgColor=DARK_BLUE)
    title_cell.font = Font(name="Calibri", size=16, bold=True, color=WHITE)
    title_cell.alignment = center()
    ws.row_dimensions[1].height = 35

    if subtitle:
        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=num_cols)
        sub_cell = ws.cell(row=2, column=1)
        sub_cell.value = subtitle
        sub_cell.fill = PatternFill("solid", fgColor=MID_BLUE)
        sub_cell.font = Font(name="Calibri", size=11, bold=False, color=WHITE, italic=True)
        sub_cell.alignment = center()
        ws.row_dimensions[2].height = 20
        return 3
    return 2


# ─── Project Plan (Gantt-style) ───────────────────────────────────────────────

def create_project_plan(content: dict, erp_system: str, company_name: str,
                         project_name: str) -> str:
    """Create a project plan Excel workbook."""
    wb = Workbook()

    # ── Sheet 1: Project Plan ──────────────────────────────────────────────────
    ws = wb.active
    ws.title = "Project Plan"

    num_cols = 15
    start_row = add_title_row(ws, f"{company_name} — {erp_system} Implementation Project Plan",
                               f"Project: {project_name} | Generated: {datetime.now().strftime('%B %d, %Y')}",
                               num_cols)

    # Column headers
    headers_cols = [
        ("Task ID", 10), ("Phase", 14), ("Task / Activity", 35),
        ("Owner", 18), ("Start Date", 12), ("End Date", 12),
        ("Duration (Days)", 14), ("% Complete", 12), ("Status", 14),
        ("Priority", 10), ("Dependencies", 18), ("Notes", 25),
    ]
    style_header_row(ws, start_row, headers_cols)
    ws.freeze_panes = f"A{start_row + 1}"

    # Sample phases and tasks from content
    phases = []
    if isinstance(content, dict):
        timeline = content.get("sections", {}).get("project_timeline", {})
        phases = timeline.get("phases", [])

    default_phases = [
        {"phase": "Phase 1: Prepare", "duration_weeks": 4,
         "key_milestones": ["Project kickoff", "Team onboarding", "Environment setup", "Standards defined"]},
        {"phase": "Phase 2: Discover / Design", "duration_weeks": 6,
         "key_milestones": ["Requirements workshop", "FRD approved", "FDD approved", "Gap analysis complete"]},
        {"phase": "Phase 3: Realize / Build", "duration_weeks": 12,
         "key_milestones": ["Configuration complete", "Custom development complete",
                             "Integration development complete", "Data migration templates ready"]},
        {"phase": "Phase 4: Test", "duration_weeks": 6,
         "key_milestones": ["Unit testing complete", "SIT complete", "UAT sign-off", "Performance testing complete"]},
        {"phase": "Phase 5: Deploy", "duration_weeks": 4,
         "key_milestones": ["Training complete", "Data cutover", "Go-live", "Hypercare start"]},
        {"phase": "Phase 6: Run / Hypercare", "duration_weeks": 4,
         "key_milestones": ["Hypercare complete", "Knowledge transfer", "Project closure", "Lessons learned"]},
    ]

    if not phases:
        phases = default_phases

    task_id = 1
    current_date = datetime.now()
    row = start_row + 1
    status_options = '"Not Started,In Progress,Completed,On Hold,At Risk"'
    priority_options = '"High,Medium,Low"'

    sv_status = DataValidation(type="list", formula1=status_options, allow_blank=True)
    sv_priority = DataValidation(type="list", formula1=priority_options, allow_blank=True)
    ws.add_data_validation(sv_status)
    ws.add_data_validation(sv_priority)

    for phase in phases:
        # Phase header row
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=num_cols - 3)
        phase_cell = ws.cell(row=row, column=1)
        phase_cell.value = phase.get("phase", "")
        phase_cell.fill = PatternFill("solid", fgColor=MID_BLUE)
        phase_cell.font = Font(name="Calibri", size=11, bold=True, color=WHITE)
        phase_cell.alignment = left()
        duration = phase.get("duration_weeks", 4)

        ws.cell(row=row, column=num_cols - 2).value = f"{duration} weeks"
        ws.cell(row=row, column=num_cols - 2).font = Font(bold=True, color=WHITE)
        ws.cell(row=row, column=num_cols - 2).fill = PatternFill("solid", fgColor=MID_BLUE)
        ws.row_dimensions[row].height = 22
        row += 1

        # Tasks from milestones
        milestones = phase.get("key_milestones", [])
        if not milestones:
            milestones = [f"Task {i+1}" for i in range(4)]

        for milestone in milestones:
            task_row = row
            end_date = current_date + timedelta(weeks=duration)
            ws.cell(task_row, 1).value = f"T-{task_id:03d}"
            ws.cell(task_row, 2).value = phase.get("phase","").split(":")[0].strip() if ":" in phase.get("phase","") else phase.get("phase","")
            ws.cell(task_row, 3).value = milestone
            ws.cell(task_row, 4).value = "TBD"
            ws.cell(task_row, 5).value = current_date.strftime("%Y-%m-%d")
            ws.cell(task_row, 6).value = end_date.strftime("%Y-%m-%d")
            ws.cell(task_row, 7).value = duration * 5
            ws.cell(task_row, 8).value = 0
            ws.cell(task_row, 8).number_format = "0%"
            ws.cell(task_row, 9).value = "Not Started"
            ws.cell(task_row, 10).value = "High" if task_id <= 5 else "Medium"
            ws.cell(task_row, 11).value = ""
            ws.cell(task_row, 12).value = ""

            sv_status.add(ws.cell(task_row, 9))
            sv_priority.add(ws.cell(task_row, 10))

            style_data_row(ws, task_row, num_cols, alt=(task_id % 2 == 0))
            ws.row_dimensions[task_row].height = 18
            task_id += 1
            row += 1

        current_date = end_date

    # Freeze and autofilter
    ws.auto_filter.ref = f"A{start_row}:{get_column_letter(num_cols)}{row - 1}"

    # ── Sheet 2: Milestones ─────────────────────────────────────────────────────
    ms_ws = wb.create_sheet("Milestones")
    add_title_row(ms_ws, "Key Milestones & Deliverables", num_cols=8)
    ms_headers = [("Milestone", 35), ("Phase", 20), ("Target Date", 14),
                   ("Actual Date", 14), ("Owner", 18), ("Status", 14),
                   ("Comments", 30)]
    style_header_row(ms_ws, 3, ms_headers)

    milestone_items = [
        ("Project Kickoff", "Prepare", "", "", "Project Manager", "Not Started", ""),
        ("FRD Sign-off", "Design", "", "", "Business Analyst", "Not Started", ""),
        ("FDD Sign-off", "Design", "", "", "Solution Architect", "Not Started", ""),
        ("Configuration Complete", "Build", "", "", "Functional Consultants", "Not Started", ""),
        ("UAT Sign-off", "Test", "", "", "Business Owner", "Not Started", ""),
        ("Go-Live", "Deploy", "", "", "Project Manager", "Not Started", "CRITICAL"),
        ("Hypercare End", "Run", "", "", "Support Lead", "Not Started", ""),
    ]
    for i, item in enumerate(milestone_items):
        r = i + 4
        for j, val in enumerate(item):
            c = ms_ws.cell(r, j + 1)
            c.value = val
            c.font = body_font()
            c.alignment = left()
            c.border = thin_border()
            c.fill = alt_fill() if i % 2 == 0 else white_fill()

    # ── Sheet 3: RACI Matrix ────────────────────────────────────────────────────
    raci_ws = wb.create_sheet("RACI Matrix")
    add_title_row(raci_ws, "RACI Responsibility Matrix", num_cols=10)
    raci_headers = [
        ("Activity", 35), ("Project Manager", 16), ("Exec Sponsor", 14),
        ("Functional Lead", 16), ("Tech Lead", 14), ("Business Owner", 16),
        ("End Users", 12), ("Vendor", 12), ("Notes", 20)
    ]
    style_header_row(raci_ws, 3, raci_headers)

    raci_data = [
        ("Project Planning and Governance", "R", "A", "C", "C", "I", "I", "C", ""),
        ("Requirements Gathering", "A", "I", "R", "C", "C", "I", "I", ""),
        ("System Configuration", "A", "I", "R", "C", "I", "I", "C", ""),
        ("Custom Development", "A", "I", "C", "R", "I", "I", "C", ""),
        ("Data Migration", "A", "I", "R", "R", "C", "I", "C", ""),
        ("Integration Development", "A", "I", "C", "R", "I", "I", "C", ""),
        ("User Acceptance Testing", "A", "I", "C", "C", "R", "R", "I", ""),
        ("Training Delivery", "A", "I", "R", "C", "C", "R", "C", ""),
        ("Go-Live", "R", "A", "C", "C", "C", "I", "C", ""),
        ("Post Go-Live Support", "R", "I", "C", "C", "A", "I", "R", ""),
    ]
    raci_colors = {"R": "FF4444", "A": "FF9200", "C": "37863D", "I": "2E75B6"}
    for i, row_data in enumerate(raci_data):
        r = i + 4
        for j, val in enumerate(row_data):
            c = raci_ws.cell(r, j + 1)
            c.value = val
            c.alignment = center()
            c.border = thin_border()
            if j == 0:
                c.font = body_font(bold=True)
                c.alignment = left()
                c.fill = alt_fill() if i % 2 == 0 else white_fill()
            elif val in raci_colors:
                c.fill = PatternFill("solid", fgColor=raci_colors[val])
                c.font = Font(name="Calibri", size=10, bold=True, color=WHITE)
            else:
                c.fill = alt_fill() if i % 2 == 0 else white_fill()
                c.font = body_font()

    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"Project_Plan_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(str(OUTPUT_DIR / filename))
    return filename


# ─── Data Migration Template ──────────────────────────────────────────────────

def create_data_migration_template(content: dict, erp_system: str, company_name: str,
                                    project_name: str, modules: list) -> str:
    """Create a comprehensive data migration Excel workbook."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Instructions"

    add_title_row(ws, f"Data Migration Template — {erp_system}", num_cols=8)
    ws.cell(3, 1).value = f"Company: {company_name} | Project: {project_name}"
    ws.cell(3, 1).font = body_font(bold=True)
    ws.cell(4, 1).value = "Instructions: Each tab represents a data object to be migrated. Fill in all required fields (marked RED). Blue fields are optional."
    ws.cell(4, 1).font = body_font(italic=True)
    ws.cell(5, 1).value = f"Generated: {datetime.now().strftime('%B %d, %Y')}"

    # Object registry sheet
    reg_ws = wb.create_sheet("Migration Registry")
    add_title_row(reg_ws, "Data Migration Object Registry", num_cols=9)
    reg_headers = [
        ("Object", 25), ("Source System", 20), ("Target Module", 20),
        ("Volume", 12), ("Sequence", 10), ("Owner", 18),
        ("Status", 14), ("Target Date", 14), ("Notes", 25)
    ]
    style_header_row(reg_ws, 3, reg_headers)

    migration_objects = [
        ("Chart of Accounts", "Legacy ERP / Excel", "Finance - GL", "~500", "1", "Finance Lead", "Not Started", "", "Map account codes"),
        ("Cost Centers", "Legacy ERP / Excel", "Finance - CO", "~100", "2", "Finance Lead", "Not Started", "", ""),
        ("Vendors / Suppliers", "Legacy ERP / CRM", "Accounts Payable", "~2,000", "3", "AP Lead", "Not Started", "", "Validate bank details"),
        ("Customers", "Legacy CRM / ERP", "Accounts Receivable", "~5,000", "4", "AR Lead", "Not Started", "", "Include all bill-to/ship-to"),
        ("Items / Materials", "Legacy ERP", "Inventory / SCM", "~10,000", "5", "SCM Lead", "Not Started", "", "Include UoM, pricing"),
        ("Open AP Invoices", "Legacy ERP", "Accounts Payable", "~500", "6", "AP Lead", "Not Started", "", "Balance as of cutover date"),
        ("Open AR Invoices", "Legacy ERP", "Accounts Receivable", "~1,000", "7", "AR Lead", "Not Started", "", "Balance as of cutover date"),
        ("GL Opening Balances", "Legacy ERP", "Finance - GL", "~200", "8", "Finance Lead", "Not Started", "", "Trial balance as of cutover"),
        ("Fixed Assets", "Fixed Asset Ledger", "Finance - FA", "~300", "9", "Finance Lead", "Not Started", "", "Include accumulated depreciation"),
        ("Inventory Balances", "WMS / Legacy ERP", "Inventory", "~50,000", "10", "Inventory Lead", "Not Started", "", "Physical count verification"),
        ("Open Purchase Orders", "Legacy ERP", "Procurement", "~200", "11", "SCM Lead", "Not Started", "", "Open lines only"),
        ("Open Sales Orders", "Legacy ERP / CRM", "Sales", "~150", "12", "Sales Lead", "Not Started", "", "Open lines only"),
        ("Employees", "HR System", "HR", "~500", "13", "HR Lead", "Not Started", "", "Active employees only"),
        ("Projects", "PM Tool / Legacy", "Project Management", "~50", "14", "PM Lead", "Not Started", "", "Active projects"),
    ]
    for i, obj in enumerate(migration_objects):
        r = i + 4
        for j, val in enumerate(obj):
            c = reg_ws.cell(r, j + 1)
            c.value = val
            c.font = body_font()
            c.alignment = left()
            c.border = thin_border()
            c.fill = alt_fill() if i % 2 == 0 else white_fill()
        # Status dropdown
        dv = DataValidation(type="list",
                             formula1='"Not Started,In Progress,Ready for Load,Loaded,Validated,Complete"')
        reg_ws.add_data_validation(dv)

    # Create individual data sheets
    _create_coa_sheet(wb)
    _create_customer_sheet(wb)
    _create_vendor_sheet(wb)
    _create_item_sheet(wb)
    _create_open_balance_sheet(wb)

    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"Data_Migration_Template_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(str(OUTPUT_DIR / filename))
    return filename


def _create_coa_sheet(wb: Workbook):
    ws = wb.create_sheet("Chart of Accounts")
    add_title_row(ws, "Chart of Accounts Migration Template", num_cols=10)
    headers = [
        ("*Account Number", 18), ("*Account Name", 30), ("*Account Type", 20),
        ("*Account Category", 20), ("Parent Account", 18), ("Normal Balance", 16),
        ("Active (Y/N)", 12), ("Description", 30), ("Source Account Code", 20), ("Notes", 20)
    ]
    style_header_row(ws, 3, headers, fill_color=DARK_BLUE)
    req_note = ws.cell(4, 1)
    req_note.value = "* = Required Field | RED headers = Mandatory"
    req_note.font = Font(color=RED, italic=True, size=9)

    sample_data = [
        ("1000", "Cash and Cash Equivalents", "Asset", "Current Assets", "", "Debit", "Y", "Petty cash and bank accounts", "", ""),
        ("1100", "Accounts Receivable", "Asset", "Current Assets", "1000", "Debit", "Y", "Trade receivables", "", ""),
        ("2000", "Accounts Payable", "Liability", "Current Liabilities", "", "Credit", "Y", "Trade payables", "", ""),
        ("3000", "Share Capital", "Equity", "Equity", "", "Credit", "Y", "Common stock", "", ""),
        ("4000", "Revenue", "Income", "Operating Revenue", "", "Credit", "Y", "Sales revenue", "", ""),
        ("5000", "Cost of Goods Sold", "Expense", "Cost of Sales", "", "Debit", "Y", "Direct product costs", "", ""),
    ]
    for i, row_data in enumerate(sample_data):
        r = i + 5
        for j, val in enumerate(row_data):
            c = ws.cell(r, j + 1)
            c.value = val
            c.font = body_font(color="595959", italic=True)
            c.alignment = left()
            c.border = thin_border()
            c.fill = alt_fill() if i % 2 == 0 else white_fill()

    ws.cell(4, 1).value = "← Enter your data starting from row 5. Rows 5-10 are EXAMPLES — replace them."
    ws.cell(4, 1).font = Font(color=GREEN, italic=True, size=9, bold=True)


def _create_customer_sheet(wb: Workbook):
    ws = wb.create_sheet("Customers")
    add_title_row(ws, "Customer Master Migration Template", num_cols=15)
    headers = [
        ("*Customer Number", 18), ("*Customer Name", 30), ("*Address Line 1", 25),
        ("Address Line 2", 20), ("*City", 16), ("*State/Province", 16),
        ("*Postal Code", 12), ("*Country", 14), ("Phone", 16), ("Email", 25),
        ("*Currency", 10), ("Credit Limit", 14), ("Payment Terms", 18),
        ("Tax ID", 16), ("Notes", 20)
    ]
    style_header_row(ws, 3, headers)

    ws.cell(4, 1).value = "← Required fields marked *. Enter data from row 5."
    ws.cell(4, 1).font = Font(color=GREEN, italic=True, size=9)


def _create_vendor_sheet(wb: Workbook):
    ws = wb.create_sheet("Vendors")
    add_title_row(ws, "Vendor / Supplier Master Migration Template", num_cols=14)
    headers = [
        ("*Vendor Number", 18), ("*Vendor Name", 30), ("*Address Line 1", 25),
        ("Address Line 2", 20), ("*City", 16), ("*State/Province", 16),
        ("*Postal Code", 12), ("*Country", 14), ("Phone", 16), ("Email", 25),
        ("*Currency", 10), ("Payment Terms", 18), ("Bank Account", 20), ("Notes", 20)
    ]
    style_header_row(ws, 3, headers)
    ws.cell(4, 1).value = "← Required fields marked *. Enter data from row 5."
    ws.cell(4, 1).font = Font(color=GREEN, italic=True, size=9)


def _create_item_sheet(wb: Workbook):
    ws = wb.create_sheet("Items - Materials")
    add_title_row(ws, "Item / Material Master Migration Template", num_cols=16)
    headers = [
        ("*Item Number", 18), ("*Item Description", 35), ("*Item Type", 16),
        ("*Unit of Measure", 16), ("*Item Group", 18), ("Standard Cost", 14),
        ("Sales Price", 12), ("Purchase Price", 14), ("Reorder Point", 14),
        ("Max Stock Level", 14), ("Lead Time (Days)", 16), ("Lot Tracked (Y/N)", 16),
        ("Serial Tracked (Y/N)", 16), ("Active (Y/N)", 12), ("GL Account", 16), ("Notes", 20)
    ]
    style_header_row(ws, 3, headers)
    ws.cell(4, 1).value = "← Required fields marked *. Enter data from row 5."
    ws.cell(4, 1).font = Font(color=GREEN, italic=True, size=9)


def _create_open_balance_sheet(wb: Workbook):
    ws = wb.create_sheet("Open Balances")
    add_title_row(ws, "Open Balances Migration Template (AR / AP / GL)", num_cols=12)
    headers = [
        ("*Balance Type", 16), ("*Document Number", 20), ("*Account/Customer/Vendor", 25),
        ("*Document Date", 14), ("*Due Date", 14), ("*Currency", 10),
        ("*Amount (Original)", 16), ("*Amount (USD)", 14), ("Outstanding Amount", 16),
        ("Reference", 18), ("Description", 25), ("Notes", 20)
    ]
    style_header_row(ws, 3, headers)

    dv_type = DataValidation(type="list", formula1='"AR Invoice,AR Credit Memo,AP Invoice,AP Credit Memo,GL Balance"')
    ws.add_data_validation(dv_type)
    ws.cell(4, 1).value = "← Balance Type options: AR Invoice, AR Credit Memo, AP Invoice, AP Credit Memo, GL Balance"
    ws.cell(4, 1).font = Font(color=GREEN, italic=True, size=9)


# ─── Gap Analysis Workbook ─────────────────────────────────────────────────────

def create_gap_analysis_workbook(content: dict, erp_system: str, company_name: str,
                                  project_name: str) -> str:
    """Create a Gap Analysis Excel workbook."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Gap Analysis"

    num_cols = 11
    add_title_row(ws, f"Gap Analysis — {erp_system} | {company_name}",
                   f"Project: {project_name} | Date: {datetime.now().strftime('%B %d, %Y')}",
                   num_cols)

    headers = [
        ("Gap ID", 10), ("Module", 18), ("Requirement", 35), ("FRD Ref", 10),
        ("Gap Description", 40), ("Impact", 10), ("Gap Type", 16),
        ("Recommended Resolution", 35), ("Effort (Days)", 12),
        ("Priority", 10), ("Status", 14)
    ]
    style_header_row(ws, 3, headers)
    ws.freeze_panes = "A4"

    gaps = content.get("gaps", [])
    status_dv = DataValidation(type="list", formula1='"Open,In Analysis,Resolution Agreed,In Progress,Resolved"')
    impact_dv = DataValidation(type="list", formula1='"High,Medium,Low"')
    ws.add_data_validation(status_dv)
    ws.add_data_validation(impact_dv)

    for i, gap in enumerate(gaps):
        r = i + 4
        style_data_row(ws, r, num_cols, alt=(i % 2 == 0))
        ws.cell(r, 1).value = gap.get("gap_id", f"GAP-{i+1:03d}")
        ws.cell(r, 2).value = gap.get("module", "")
        ws.cell(r, 3).value = gap.get("requirement", "")
        ws.cell(r, 4).value = gap.get("frd_reference", "")
        ws.cell(r, 5).value = gap.get("gap_description", "")
        ws.cell(r, 6).value = gap.get("impact", "Medium")
        ws.cell(r, 7).value = gap.get("gap_type", "Functional")

        rec = gap.get("resolution_option_1", {})
        ws.cell(r, 8).value = f"{rec.get('approach','')}: {rec.get('description','')}"
        ws.cell(r, 9).value = rec.get("effort", "")
        ws.cell(r, 10).value = gap.get("impact", "Medium")
        ws.cell(r, 11).value = "Open"

        # Color by impact
        impact = gap.get("impact", "")
        if impact == "High":
            ws.cell(r, 6).fill = PatternFill("solid", fgColor=LIGHT_RED)
            ws.cell(r, 6).font = Font(name="Calibri", size=10, bold=True, color=RED)
        elif impact == "Medium":
            ws.cell(r, 6).fill = PatternFill("solid", fgColor="FFE699")
            ws.cell(r, 6).font = Font(name="Calibri", size=10, bold=True, color="7F6000")

        ws.row_dimensions[r].height = 30

    # Summary sheet
    sum_ws = wb.create_sheet("Summary Dashboard")
    add_title_row(sum_ws, "Gap Analysis Summary", num_cols=6)

    summary = content.get("summary", {})
    sum_data = [
        ("Total Requirements", summary.get("total_requirements", len(gaps))),
        ("Standard Fit", summary.get("standard_fit", 0)),
        ("Configuration Required", summary.get("configuration_required", 0)),
        ("Gaps Identified", summary.get("gaps_identified", len(gaps))),
        ("Overall Fit %", summary.get("fit_percentage", "N/A")),
    ]
    for i, (label, val) in enumerate(sum_data):
        r = i + 3
        lc = sum_ws.cell(r, 1)
        lc.value = label
        lc.fill = PatternFill("solid", fgColor=MID_BLUE)
        lc.font = Font(name="Calibri", size=11, bold=True, color=WHITE)
        lc.border = thin_border()

        vc = sum_ws.cell(r, 2)
        vc.value = val
        vc.font = Font(name="Calibri", size=14, bold=True, color=DARK_BLUE)
        vc.alignment = center()
        vc.border = thin_border()

    # Module fit table
    fit_data = content.get("fit_analysis", [])
    if fit_data:
        r = len(sum_data) + 5
        fit_headers = [("Module", 25), ("Total Reqs", 12), ("Standard Fit", 12),
                        ("Config Required", 16), ("Gaps", 10), ("Fit %", 10)]
        style_header_row(sum_ws, r, fit_headers, fill_color=DARK_BLUE)
        for i, fa in enumerate(fit_data):
            dr = r + i + 1
            style_data_row(sum_ws, dr, 6, alt=(i % 2 == 0))
            for j, key in enumerate(["module","total_requirements","standard_fit",
                                       "config_required","gaps","fit_percentage"]):
                sum_ws.cell(dr, j + 1).value = fa.get(key, "")

    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"Gap_Analysis_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(str(OUTPUT_DIR / filename))
    return filename


# ─── UAT Test Script Workbook ──────────────────────────────────────────────────

def create_uat_workbook(content: dict, erp_system: str, company_name: str,
                         project_name: str) -> str:
    """Create a UAT test script Excel workbook."""
    wb = Workbook()
    ws = wb.active
    ws.title = "UAT Test Scripts"

    num_cols = 12
    add_title_row(ws, f"UAT Test Scripts — {erp_system} | {company_name}",
                   f"Project: {project_name} | Environment: UAT | Date: {datetime.now().strftime('%B %d, %Y')}",
                   num_cols)

    headers = [
        ("Scenario ID", 12), ("Module", 16), ("Scenario Name", 35),
        ("Priority", 10), ("Step #", 8), ("Action / Navigation", 35),
        ("Input Data", 25), ("Expected Result", 35), ("Actual Result", 30),
        ("Pass/Fail", 10), ("Tester", 16), ("Date Tested", 14)
    ]
    style_header_row(ws, 3, headers)
    ws.freeze_panes = "A4"

    pf_dv = DataValidation(type="list", formula1='"Pass,Fail,Blocked,N/A"', allow_blank=True)
    ws.add_data_validation(pf_dv)

    scenarios = content.get("test_scenarios", [])
    row = 4
    for scen in scenarios:
        steps = scen.get("test_steps", [])
        for step in steps:
            style_data_row(ws, row, num_cols, alt=(row % 2 == 0))
            ws.cell(row, 1).value = scen.get("scenario_id", "")
            ws.cell(row, 2).value = scen.get("module", "")
            ws.cell(row, 3).value = scen.get("scenario_name", "")
            ws.cell(row, 4).value = scen.get("priority", "Medium")
            ws.cell(row, 5).value = step.get("step", "")
            ws.cell(row, 6).value = step.get("action", "") + (f" | {step.get('navigation','')}" if step.get("navigation") else "")
            ws.cell(row, 7).value = step.get("input_data", "")
            ws.cell(row, 8).value = step.get("expected_result", "")
            ws.cell(row, 9).value = ""
            ws.cell(row, 10).value = ""
            ws.cell(row, 11).value = ""
            ws.cell(row, 12).value = ""

            pf_dv.add(ws.cell(row, 10))

            # Priority coloring
            p = scen.get("priority", "")
            if p == "High":
                ws.cell(row, 4).fill = PatternFill("solid", fgColor=LIGHT_RED)
                ws.cell(row, 4).font = Font(name="Calibri", size=10, bold=True, color=RED)

            ws.row_dimensions[row].height = 20
            row += 1

        # Separator row
        ws.cell(row, 1).value = ""
        ws.row_dimensions[row].height = 6
        row += 1

    # Defect Log Sheet
    defect_ws = wb.create_sheet("Defect Log")
    add_title_row(defect_ws, "Defect Log", num_cols=12)
    defect_headers = [
        ("Defect ID", 12), ("Test Scenario", 18), ("Step", 8), ("Description", 40),
        ("Severity", 12), ("Priority", 10), ("Reported By", 18), ("Date Reported", 14),
        ("Assigned To", 18), ("Status", 14), ("Resolution", 30), ("Resolved Date", 14)
    ]
    style_header_row(defect_ws, 3, defect_headers)

    sev_dv = DataValidation(type="list", formula1='"Critical,High,Medium,Low"')
    stat_dv = DataValidation(type="list", formula1='"New,In Progress,Fixed,Retesting,Closed,Deferred"')
    defect_ws.add_data_validation(sev_dv)
    defect_ws.add_data_validation(stat_dv)

    for r in range(4, 54):
        style_data_row(defect_ws, r, 12, alt=(r % 2 == 0))
        defect_ws.cell(r, 1).value = f"DEF-{r-3:03d}"

    # Sign-off Sheet
    signoff_ws = wb.create_sheet("UAT Sign-off")
    add_title_row(signoff_ws, "UAT Sign-off Certificate", num_cols=6)

    signoff_data = [
        ("", ""),
        ("Test Summary", ""),
        ("Total Scenarios", ""),
        ("Passed", ""),
        ("Failed", ""),
        ("Blocked", ""),
        ("Pass Rate", ""),
        ("", ""),
        ("Outstanding Defects", ""),
        ("Critical Defects", ""),
        ("High Defects", ""),
        ("", ""),
        ("Go-Live Recommendation", ""),
    ]
    for i, (label, val) in enumerate(signoff_data):
        r = i + 3
        if label:
            c = signoff_ws.cell(r, 1)
            c.value = label
            c.font = Font(name="Calibri", size=11, bold=True)
            signoff_ws.cell(r, 2).value = val

    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"UAT_Scripts_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(str(OUTPUT_DIR / filename))
    return filename


# ─── Config Workbook ───────────────────────────────────────────────────────────

def create_config_workbook(content: dict, erp_system: str, company_name: str,
                            project_name: str) -> str:
    """Create a configuration workbook."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Configuration Tracker"

    num_cols = 9
    add_title_row(ws, f"Configuration Workbook — {erp_system} | {company_name}",
                   f"Project: {project_name} | Date: {datetime.now().strftime('%B %d, %Y')}",
                   num_cols)

    headers = [
        ("Config ID", 10), ("Module", 18), ("Area", 20), ("Configuration Item", 35),
        ("Setting / Value", 30), ("Business Justification", 35), ("Configured By", 16),
        ("Date", 12), ("Status", 14)
    ]
    style_header_row(ws, 3, headers)

    status_dv = DataValidation(type="list", formula1='"Not Started,In Progress,Configured,Tested,Approved"')
    ws.add_data_validation(status_dv)

    config_areas = content.get("configuration_areas", [])
    row = 4
    config_id = 1
    for area in config_areas:
        # Area header
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=num_cols)
        ah = ws.cell(row, 1)
        ah.value = f"{area.get('module','')} — {area.get('area','')}"
        ah.fill = PatternFill("solid", fgColor=MID_BLUE)
        ah.font = Font(name="Calibri", size=11, bold=True, color=WHITE)
        ws.row_dimensions[row].height = 20
        row += 1

        for step in area.get("configuration_steps", []):
            for field in step.get("fields_to_configure", []):
                style_data_row(ws, row, num_cols, alt=(row % 2 == 0))
                ws.cell(row, 1).value = f"CFG-{config_id:03d}"
                ws.cell(row, 2).value = area.get("module","")
                ws.cell(row, 3).value = area.get("area","")
                ws.cell(row, 4).value = f"{step.get('screen_name','')} — {field.get('field_name','')}"
                ws.cell(row, 5).value = field.get("value","")
                ws.cell(row, 6).value = field.get("notes","")
                ws.cell(row, 7).value = ""
                ws.cell(row, 8).value = ""
                ws.cell(row, 9).value = "Not Started"
                ws.row_dimensions[row].height = 18
                status_dv.add(ws.cell(row, 9))
                config_id += 1
                row += 1

    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"Config_Workbook_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(str(OUTPUT_DIR / filename))
    return filename


# ─── RAID Log Workbook ────────────────────────────────────────────────────────

def create_raid_log_workbook(content: dict, erp_system: str, company_name: str,
                              project: str) -> str:
    """RAID Log workbook — Risks, Assumptions, Issues, Dependencies."""
    wb = Workbook()
    wb.remove(wb.active)

    prob_dv = DataValidation(type="list", formula1='"High,Medium,Low"', allow_blank=True, showDropDown=False)
    impact_dv = DataValidation(type="list", formula1='"High,Medium,Low"', allow_blank=True, showDropDown=False)
    status_dv = DataValidation(type="list", formula1='"Open,In Progress,Closed,Deferred"', allow_blank=True, showDropDown=False)

    sheet_defs = {
        "Risks": [
            ("Risk ID", 10), ("Category", 16), ("Description", 40), ("Probability", 14),
            ("Impact", 12), ("Score", 8), ("Owner", 18), ("Mitigation", 35),
            ("Contingency", 30), ("Status", 14), ("Review Date", 14), ("Notes", 25),
        ],
        "Assumptions": [
            ("Assumption ID", 14), ("Assumption", 45), ("Owner", 18),
            ("Validation Method", 30), ("Impact if Wrong", 30), ("Status", 14), ("Date", 12),
        ],
        "Issues": [
            ("Issue ID", 10), ("Raised Date", 14), ("Description", 40), ("Impact", 30),
            ("Owner", 18), ("Resolution Plan", 35), ("Target Date", 14), ("Status", 14), ("Notes", 20),
        ],
        "Dependencies": [
            ("Dep ID", 10), ("Dependency", 40), ("Workstream", 20), ("Owner", 18),
            ("Due Date", 14), ("Risk if Missed", 30), ("Status", 14), ("Notes", 20),
        ],
    }

    for sheet_name, cols in sheet_defs.items():
        ws = wb.create_sheet(sheet_name)
        ws.freeze_panes = "A3"
        add_title_row(ws, f"{project} — {sheet_name}", len(cols), "RAID Log", erp_system, company_name)
        col_headers = [(c[0], c[1]) for c in cols]
        style_header_row(ws, 2, col_headers)
        for ci, (_, w) in enumerate(cols, 1):
            ws.column_dimensions[get_column_letter(ci)].width = w

        for row_no in range(3, 103):
            fill = alt_fill() if row_no % 2 == 0 else white_fill()
            for ci in range(1, len(cols) + 1):
                c = ws.cell(row_no, ci)
                c.fill = fill
                c.font = body_font()
                c.alignment = left()
                c.border = thin_border()
            if sheet_name == "Risks":
                prob_dv.add(ws.cell(row_no, 4))
                impact_dv.add(ws.cell(row_no, 5))
                status_dv.add(ws.cell(row_no, 10))
            elif sheet_name in ("Assumptions", "Issues", "Dependencies"):
                status_dv.add(ws.cell(row_no, len(cols) - (1 if sheet_name == "Assumptions" else 2)))
        ws.add_data_validation(prob_dv)
        ws.add_data_validation(impact_dv)
        ws.add_data_validation(status_dv)

    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"RAID_Log_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(str(OUTPUT_DIR / filename))
    return filename


# ─── Risk Register Workbook ───────────────────────────────────────────────────

def create_risk_register_workbook(content: dict, erp_system: str, company_name: str,
                                   project: str) -> str:
    """Risk Register with 5×5 scoring matrix and heatmap."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Risk Register"
    ws.freeze_panes = "A3"

    cols = [
        ("Risk ID", 10), ("Category", 16), ("Sub-Category", 18), ("Risk Title", 30),
        ("Description", 40), ("Cause", 25), ("Effect", 25),
        ("Probability (1-5)", 18), ("Impact (1-5)", 14), ("Inherent Score", 16), ("Inherent Rating", 16),
        ("Current Controls", 30), ("Treatment", 16), ("Actions", 30),
        ("Residual Prob", 15), ("Residual Impact", 15), ("Residual Score", 15), ("Residual Rating", 15),
        ("Owner", 18), ("Target Date", 14), ("Status", 14), ("Notes", 20),
    ]
    num_cols = len(cols)
    add_title_row(ws, f"{project} — Risk Register", num_cols, "Risk Register", erp_system, company_name)
    style_header_row(ws, 2, cols)
    for ci, (_, w) in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w

    prob_dv = DataValidation(type="list", formula1='"1,2,3,4,5"', showDropDown=False)
    treat_dv = DataValidation(type="list", formula1='"Accept,Avoid,Transfer,Reduce"', showDropDown=False)
    status_dv = DataValidation(type="list", formula1='"Open,Mitigated,Escalated,Closed"', showDropDown=False)
    ws.add_data_validation(prob_dv)
    ws.add_data_validation(treat_dv)
    ws.add_data_validation(status_dv)

    for row in range(3, 53):
        fill = alt_fill(LIGHT_BLUE) if row % 2 == 0 else white_fill()
        for ci in range(1, num_cols + 1):
            c = ws.cell(row, ci)
            c.fill = fill
            c.font = body_font()
            c.alignment = left()
            c.border = thin_border()
        prob_dv.add(ws.cell(row, 8))
        prob_dv.add(ws.cell(row, 9))
        treat_dv.add(ws.cell(row, 13))
        status_dv.add(ws.cell(row, 21))

    # Add scoring matrix sheet
    ws2 = wb.create_sheet("Scoring Matrix")
    ws2["A1"] = "5×5 Risk Scoring Matrix"
    ws2["A1"].font = hdr_font(12)
    ws2["A1"].fill = hdr_fill(DARK_BLUE)
    labels = ["Negligible (1)", "Minor (2)", "Moderate (3)", "Major (4)", "Catastrophic (5)"]
    prob_labels = ["Rare (1)", "Unlikely (2)", "Possible (3)", "Likely (4)", "Almost Certain (5)"]
    colors = {1: "92D050", 2: "FFFF00", 3: "FFC000", 4: "FF0000", 5: "C00000"}
    for ci, lbl in enumerate(labels, 2):
        ws2.cell(3, ci).value = lbl
        ws2.cell(3, ci).font = hdr_font(9)
        ws2.cell(3, ci).fill = hdr_fill(MID_BLUE)
    for ri, lbl in enumerate(prob_labels, 4):
        ws2.cell(ri, 1).value = lbl
        ws2.cell(ri, 1).font = body_font(9, bold=True)
        for ci in range(2, 7):
            score = (ri - 3) * (ci - 1)
            ws2.cell(ri, ci).value = score
            color = colors[1] if score <= 3 else colors[2] if score <= 8 else colors[3] if score <= 12 else colors[4] if score <= 20 else colors[5]
            ws2.cell(ri, ci).fill = PatternFill("solid", fgColor=color)
            ws2.cell(ri, ci).font = body_font(9, bold=True)
            ws2.cell(ri, ci).alignment = center()

    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"Risk_Register_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(str(OUTPUT_DIR / filename))
    return filename


# ─── Access Control Matrix (SoD) ─────────────────────────────────────────────

def create_access_control_matrix(content: dict, erp_system: str, company_name: str,
                                  project: str) -> str:
    """Segregation of Duties (SoD) Access Control Matrix workbook."""
    wb = Workbook()

    # Sheet 1: Role Matrix
    ws = wb.active
    ws.title = "Role Access Matrix"
    ws.freeze_panes = "C3"

    roles = [
        "AP Clerk", "AP Manager", "AR Clerk", "AR Manager", "GL Accountant", "Financial Controller",
        "Finance Director", "Procurement Officer", "Procurement Manager",
        "Warehouse Operative", "Warehouse Manager", "HR Officer", "Payroll Admin",
        "IT Administrator", "System Administrator", "Auditor (Read Only)", "Executive (Read Only)",
    ]
    functions = [
        "Create Vendor", "Approve Vendor", "Create PO", "Approve PO (< £5k)", "Approve PO (> £5k)",
        "Post Goods Receipt", "Process AP Invoice", "Approve AP Invoice", "Post AP Payment",
        "Release Payment Run", "Create Customer", "Post AR Invoice", "Apply Cash",
        "Post Journal Entry", "Approve Journal Entry", "Post GL Period Close",
        "Run Payroll", "Approve Payroll", "Release Payroll Payment",
        "Create User", "Assign Role", "Delete Record", "Export Data",
    ]

    cols = [("Function", 35), ("Risk Category", 18)] + [(r, 14) for r in roles]
    num_cols = len(cols)
    add_title_row(ws, f"{project} — Segregation of Duties Matrix", num_cols, "Access Control", erp_system, company_name)
    style_header_row(ws, 2, cols)
    for ci, (_, w) in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w

    risk_map = {
        "Create Vendor": "Financial", "Approve Vendor": "Financial",
        "Create PO": "Procurement", "Approve PO (< £5k)": "Procurement",
        "Approve PO (> £5k)": "Procurement", "Post Goods Receipt": "Inventory",
        "Process AP Invoice": "Financial", "Approve AP Invoice": "Financial",
        "Post AP Payment": "Financial", "Release Payment Run": "Financial — HIGH RISK",
        "Create Customer": "Financial", "Post AR Invoice": "Financial",
        "Apply Cash": "Financial", "Post Journal Entry": "Accounting",
        "Approve Journal Entry": "Accounting", "Post GL Period Close": "Accounting — Restricted",
        "Run Payroll": "Payroll — Sensitive", "Approve Payroll": "Payroll — Sensitive",
        "Release Payroll Payment": "Payroll — CRITICAL",
        "Create User": "IT — Privileged", "Assign Role": "IT — Privileged",
        "Delete Record": "IT — Privileged", "Export Data": "Data Security",
    }

    for ri, func in enumerate(functions, 3):
        fill = alt_fill() if ri % 2 == 0 else white_fill()
        ws.cell(ri, 1).value = func
        ws.cell(ri, 1).font = body_font(bold=True)
        ws.cell(ri, 2).value = risk_map.get(func, "")
        risk_cat = risk_map.get(func, "")
        risk_fill = PatternFill("solid", fgColor="FFC7CE") if "CRITICAL" in risk_cat or "HIGH RISK" in risk_cat else PatternFill("solid", fgColor="FFEB9C") if "Sensitive" in risk_cat else fill
        ws.cell(ri, 2).fill = risk_fill
        ws.cell(ri, 2).font = body_font(9)
        for ci in range(3, num_cols + 1):
            c = ws.cell(ri, ci)
            c.fill = fill
            c.font = body_font(9)
            c.alignment = center()
            c.border = thin_border()

    # Sheet 2: SoD Conflict Register
    ws2 = wb.create_sheet("SoD Conflict Register")
    sod_cols = [
        ("Conflict ID", 12), ("Function A", 30), ("Function B", 30),
        ("Risk Description", 40), ("Risk Level", 14), ("Mitigating Control", 35),
        ("Compensating Control Owner", 24), ("Status", 14), ("Notes", 20),
    ]
    add_title_row(ws2, f"{project} — SoD Conflict Register", len(sod_cols), "SoD", erp_system, company_name)
    style_header_row(ws2, 2, sod_cols)
    for ci, (_, w) in enumerate(sod_cols, 1):
        ws2.column_dimensions[get_column_letter(ci)].width = w
    for row in range(3, 53):
        fill = alt_fill() if row % 2 == 0 else white_fill()
        for ci in range(1, len(sod_cols) + 1):
            c = ws2.cell(row, ci)
            c.fill = fill
            c.font = body_font()
            c.alignment = left()
            c.border = thin_border()

    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"Access_Control_Matrix_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(str(OUTPUT_DIR / filename))
    return filename


# ─── SIT Test Scripts Workbook ────────────────────────────────────────────────

def create_sit_scripts_workbook(content: dict, erp_system: str, company_name: str,
                                 project: str) -> str:
    """SIT Test Scripts workbook with execution tracker and defect log."""
    wb = Workbook()

    # Sheet 1: Test Scripts
    ws = wb.active
    ws.title = "SIT Test Scripts"
    ws.freeze_panes = "A3"

    cols = [
        ("Test Case ID", 14), ("Scenario Name", 35), ("Module", 16), ("Priority", 10),
        ("Prerequisite", 25), ("Test Steps", 50), ("Expected Result", 35),
        ("Actual Result", 35), ("Status", 14), ("Defect Ref", 14),
        ("Tester", 16), ("Exec Date", 14), ("Notes", 20),
    ]
    num_cols = len(cols)
    add_title_row(ws, f"{project} — SIT Test Scripts", num_cols, "SIT", erp_system, company_name)
    style_header_row(ws, 2, cols)
    for ci, (_, w) in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w

    status_dv = DataValidation(type="list", formula1='"Pass,Fail,Not Run,Blocked,Deferred"', showDropDown=False)
    priority_dv = DataValidation(type="list", formula1='"P1,P2,P3"', showDropDown=False)
    ws.add_data_validation(status_dv)
    ws.add_data_validation(priority_dv)

    for row in range(3, 203):
        fill = alt_fill(LIGHT_BLUE) if row % 2 == 0 else white_fill()
        for ci in range(1, num_cols + 1):
            c = ws.cell(row, ci)
            c.fill = fill
            c.font = body_font(9)
            c.alignment = left()
            c.border = thin_border()
        status_dv.add(ws.cell(row, 9))
        priority_dv.add(ws.cell(row, 4))

    # Sheet 2: Test Execution Summary
    ws2 = wb.create_sheet("Execution Summary")
    summary_cols = [
        ("Module", 25), ("Test Cases Planned", 20), ("Executed", 14),
        ("Pass", 10), ("Fail", 10), ("Blocked", 10), ("Not Run", 10),
        ("Pass Rate %", 14), ("Open Defects", 16), ("Notes", 25),
    ]
    add_title_row(ws2, f"{project} — SIT Execution Summary", len(summary_cols), "SIT", erp_system, company_name)
    style_header_row(ws2, 2, summary_cols)
    for ci, (_, w) in enumerate(summary_cols, 1):
        ws2.column_dimensions[get_column_letter(ci)].width = w
    for row in range(3, 23):
        fill = alt_fill() if row % 2 == 0 else white_fill()
        for ci in range(1, len(summary_cols) + 1):
            c = ws2.cell(row, ci)
            c.fill = fill
            c.font = body_font()
            c.alignment = left()
            c.border = thin_border()

    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"SIT_Test_Scripts_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(str(OUTPUT_DIR / filename))
    return filename


# ─── Defect Log Workbook ──────────────────────────────────────────────────────

def create_defect_log_workbook(content: dict, erp_system: str, company_name: str,
                                project: str) -> str:
    """Defect Log workbook with open/closed tracking and dashboard."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Defect Log"
    ws.freeze_panes = "A3"

    cols = [
        ("Defect ID", 12), ("Raised Date", 14), ("Raised By", 16),
        ("Module", 16), ("Test Phase", 14), ("Test Case Ref", 16),
        ("Severity", 12), ("Priority", 10), ("Title", 35),
        ("Description", 45), ("Steps to Reproduce", 35), ("Expected", 25), ("Actual", 25),
        ("Assigned To", 18), ("Status", 16), ("Root Cause", 25),
        ("Fix Description", 30), ("Fix Date", 14), ("Retest Date", 14),
        ("Retest By", 16), ("Retest Result", 16), ("Closed Date", 14), ("Notes", 20),
    ]
    num_cols = len(cols)
    add_title_row(ws, f"{project} — Defect Log", num_cols, "Defect Mgmt", erp_system, company_name)
    style_header_row(ws, 2, cols)
    for ci, (_, w) in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w

    sev_dv = DataValidation(type="list", formula1='"Critical,Major,Minor,Trivial"', showDropDown=False)
    prio_dv = DataValidation(type="list", formula1='"P1,P2,P3,P4"', showDropDown=False)
    status_dv = DataValidation(type="list", formula1='"New,Open,In Progress,Fixed,Retest,Closed,Deferred,Rejected"', showDropDown=False)
    phase_dv = DataValidation(type="list", formula1='"Unit,SIT,UAT,Performance,Regression,Go-Live"', showDropDown=False)
    ws.add_data_validation(sev_dv)
    ws.add_data_validation(prio_dv)
    ws.add_data_validation(status_dv)
    ws.add_data_validation(phase_dv)

    for row in range(3, 303):
        sev_fill = PatternFill("solid", fgColor="FFC7CE") if row % 10 == 3 else (
            PatternFill("solid", fgColor="FFEB9C") if row % 10 == 4 else
            (alt_fill() if row % 2 == 0 else white_fill()))
        for ci in range(1, num_cols + 1):
            c = ws.cell(row, ci)
            c.fill = alt_fill() if row % 2 == 0 else white_fill()
            c.font = body_font(9)
            c.alignment = left()
            c.border = thin_border()
        sev_dv.add(ws.cell(row, 7))
        prio_dv.add(ws.cell(row, 8))
        status_dv.add(ws.cell(row, 15))
        phase_dv.add(ws.cell(row, 5))

    # Dashboard sheet
    ws2 = wb.create_sheet("Dashboard")
    ws2["A1"] = "Defect Summary Dashboard"
    ws2["A1"].font = hdr_font(14)
    ws2["A1"].fill = hdr_fill(DARK_BLUE)
    ws2.merge_cells("A1:H1")
    ws2.row_dimensions[1].height = 30

    summary_data = [
        ("Metric", "Count"),
        ("Total Defects", "=COUNTA('Defect Log'!A3:A302)"),
        ("Critical", "=COUNTIF('Defect Log'!G3:G302,\"Critical\")"),
        ("Major", "=COUNTIF('Defect Log'!G3:G302,\"Major\")"),
        ("Minor", "=COUNTIF('Defect Log'!G3:G302,\"Minor\")"),
        ("Open", "=COUNTIF('Defect Log'!O3:O302,\"Open\")"),
        ("In Progress", "=COUNTIF('Defect Log'!O3:O302,\"In Progress\")"),
        ("Fixed / Retest", "=COUNTIF('Defect Log'!O3:O302,\"Fixed\")"),
        ("Closed", "=COUNTIF('Defect Log'!O3:O302,\"Closed\")"),
        ("Deferred", "=COUNTIF('Defect Log'!O3:O302,\"Deferred\")"),
    ]
    for ri, (label, formula) in enumerate(summary_data, 3):
        ws2.cell(ri, 1).value = label
        ws2.cell(ri, 1).font = body_font(bold=(ri == 3))
        ws2.cell(ri, 1).fill = hdr_fill(MID_BLUE) if ri == 3 else (alt_fill() if ri % 2 == 0 else white_fill())
        ws2.cell(ri, 2).value = formula
        ws2.cell(ri, 2).font = body_font(bold=(ri == 3))
        ws2.cell(ri, 2).fill = hdr_fill(MID_BLUE) if ri == 3 else (alt_fill() if ri % 2 == 0 else white_fill())
        ws2.cell(ri, 2).alignment = center()
    ws2.column_dimensions["A"].width = 25
    ws2.column_dimensions["B"].width = 12

    OUTPUT_DIR.mkdir(exist_ok=True)
    filename = f"Defect_Log_{company_name.replace(' ','_')}_{erp_system.replace(' ','_').replace('/','_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(str(OUTPUT_DIR / filename))
    return filename
