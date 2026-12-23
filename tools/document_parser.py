"""
Document Parser — extracts text from uploaded Word, PDF, and Excel files
so the content can be used as business process input for document generation.
"""

import io
import os
from pathlib import Path

SUPPORTED_EXTENSIONS = {".docx", ".doc", ".pdf", ".xlsx", ".xls", ".csv", ".txt"}
MAX_FILE_SIZE_MB = 20


def _parse_docx(file_bytes: bytes) -> str:
    """Extract text from a Word .docx file."""
    from docx import Document
    doc = Document(io.BytesIO(file_bytes))
    parts = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            parts.append(text)
    # Also extract text from tables
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
            if row_text:
                parts.append(row_text)
    return "\n".join(parts)


def _parse_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF file using pdfplumber (preferred) or fallback."""
    try:
        import pdfplumber
        text_parts = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text.strip())
        return "\n\n".join(text_parts)
    except ImportError:
        pass

    # Fallback: reportlab can't read PDFs, try pypdf
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(file_bytes))
        parts = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                parts.append(text.strip())
        return "\n\n".join(parts)
    except ImportError:
        pass

    return "[PDF parsing requires pdfplumber or pypdf. Install via: pip install pdfplumber]"


def _parse_xlsx(file_bytes: bytes) -> str:
    """Extract text from an Excel .xlsx file."""
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(file_bytes), read_only=True, data_only=True)
    parts = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        parts.append(f"--- Sheet: {sheet_name} ---")
        for row in ws.iter_rows(values_only=True):
            row_text = " | ".join(str(v) for v in row if v is not None and str(v).strip())
            if row_text:
                parts.append(row_text)
    wb.close()
    return "\n".join(parts)


def _parse_csv(file_bytes: bytes) -> str:
    """Extract text from a CSV file."""
    import csv
    try:
        content = file_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        content = file_bytes.decode("latin-1")
    reader = csv.reader(content.splitlines())
    rows = [" | ".join(cell for cell in row if cell.strip()) for row in reader]
    return "\n".join(r for r in rows if r)


def _parse_txt(file_bytes: bytes) -> str:
    """Extract text from a plain text file."""
    try:
        return file_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        return file_bytes.decode("latin-1")


def parse_uploaded_file(filename: str, file_bytes: bytes) -> dict:
    """
    Parse an uploaded file and return extracted text.

    Args:
        filename:   Original filename (used to detect type)
        file_bytes: Raw file bytes

    Returns:
        dict with keys: success (bool), text (str), word_count (int),
                        filename (str), file_type (str), error (str|None)
    """
    suffix = Path(filename).suffix.lower()

    if len(file_bytes) > MAX_FILE_SIZE_MB * 1024 * 1024:
        return {
            "success": False,
            "text": "",
            "word_count": 0,
            "filename": filename,
            "file_type": suffix,
            "error": f"File exceeds {MAX_FILE_SIZE_MB}MB limit",
        }

    if suffix not in SUPPORTED_EXTENSIONS:
        return {
            "success": False,
            "text": "",
            "word_count": 0,
            "filename": filename,
            "file_type": suffix,
            "error": f"Unsupported file type: {suffix}. Supported: {', '.join(SUPPORTED_EXTENSIONS)}",
        }

    try:
        if suffix in (".docx", ".doc"):
            text = _parse_docx(file_bytes)
        elif suffix == ".pdf":
            text = _parse_pdf(file_bytes)
        elif suffix in (".xlsx", ".xls"):
            text = _parse_xlsx(file_bytes)
        elif suffix == ".csv":
            text = _parse_csv(file_bytes)
        elif suffix == ".txt":
            text = _parse_txt(file_bytes)
        else:
            text = ""

        # Trim to a reasonable size for AI context (first 8000 chars)
        if len(text) > 8000:
            text = text[:8000] + "\n\n[Document truncated at 8,000 characters for AI processing]"

        return {
            "success": True,
            "text": text,
            "word_count": len(text.split()),
            "filename": filename,
            "file_type": suffix,
            "error": None,
        }

    except Exception as exc:
        return {
            "success": False,
            "text": "",
            "word_count": 0,
            "filename": filename,
            "file_type": suffix,
            "error": str(exc),
        }
