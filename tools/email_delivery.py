"""
Email Delivery — ERP Specialist
Sends generated documents to a recipient email using Resend.

Usage:
    from tools.email_delivery import send_documents, send_single_document, is_configured

Requirements:
    pip install resend
    Set RESEND_API_KEY and RESEND_FROM_EMAIL in .env
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

_RESEND_KEY  = lambda: os.getenv("RESEND_API_KEY", "").strip()
_FROM_EMAIL  = lambda: os.getenv("RESEND_FROM_EMAIL", "documents@erp-specialist.app").strip()
_REPLY_TO    = lambda: os.getenv("RESEND_REPLY_TO", "").strip()


def is_configured() -> bool:
    return bool(_RESEND_KEY())


def send_documents(
    to_email: str,
    subject: str,
    body_html: str,
    attachments: list[dict] | None = None,
    reply_to: str | None = None,
) -> dict:
    """
    Send an email with optional file attachments via Resend.

    attachments: list of {"filename": str, "path": str} dicts
                 or {"filename": str, "content": bytes} dicts

    Returns {"success": True, "id": "...", "error": None}
          or {"success": False, "id": None, "error": "..."}
    """
    key = _RESEND_KEY()
    if not key:
        return {
            "success": False, "id": None,
            "error": "RESEND_API_KEY not set in .env — add it to enable email delivery",
        }

    try:
        import resend
        resend.api_key = key

        attachments_payload = []
        if attachments:
            for att in attachments:
                if "path" in att:
                    p = Path(att["path"])
                    if p.exists():
                        attachments_payload.append({
                            "filename": att.get("filename", p.name),
                            "content":  list(p.read_bytes()),
                        })
                elif "content" in att:
                    attachments_payload.append({
                        "filename": att["filename"],
                        "content":  list(att["content"]) if isinstance(att["content"], bytes) else att["content"],
                    })

        params: dict = {
            "from":    _FROM_EMAIL(),
            "to":      [to_email],
            "subject": subject,
            "html":    body_html,
        }
        if reply_to or _REPLY_TO():
            params["reply_to"] = reply_to or _REPLY_TO()
        if attachments_payload:
            params["attachments"] = attachments_payload

        result = resend.Emails.send(params)
        email_id = result.get("id", "") if isinstance(result, dict) else getattr(result, "id", "")
        return {"success": True, "id": email_id, "error": None}

    except Exception as e:
        return {"success": False, "id": None, "error": str(e)}


def send_generation_complete(
    to_email: str,
    company_name: str,
    erp_system: str,
    document_names: list[str],
    download_url: str | None = None,
    attachment_paths: list[str] | None = None,
) -> dict:
    """
    Send a 'documents ready' notification email after ERP document generation.
    Optionally attaches Word/Excel files directly.
    """
    doc_list_html = "".join(
        f'<li style="padding:4px 0;color:#374151;">📄 {d}</li>'
        for d in document_names
    )
    download_section = ""
    if download_url:
        download_section = f"""
        <div style="margin:24px 0;">
          <a href="{download_url}" style="background:#1A56DB;color:#fff;padding:12px 28px;
             border-radius:8px;text-decoration:none;font-weight:700;font-size:15px;">
            📦 Download All Documents (ZIP)
          </a>
        </div>"""

    body_html = f"""
    <!DOCTYPE html><html><body style="font-family:Inter,sans-serif;background:#F8FAFC;margin:0;padding:24px;">
      <div style="max-width:600px;margin:0 auto;background:#fff;border-radius:16px;
                  overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,.08);">

        <!-- Header -->
        <div style="background:linear-gradient(135deg,#0F1F3D,#1A3A72);padding:28px 32px;">
          <div style="color:#60A5FA;font-size:11px;font-weight:700;letter-spacing:1.5px;
                      text-transform:uppercase;margin-bottom:6px;">ERP Implementation Specialist</div>
          <h1 style="color:#fff;font-size:22px;font-weight:800;margin:0;">
            Your Documents Are Ready
          </h1>
          <p style="color:rgba(255,255,255,.65);font-size:14px;margin:6px 0 0;">
            {len(document_names)} document{'s' if len(document_names)!=1 else ''} generated for {company_name}
          </p>
        </div>

        <!-- Body -->
        <div style="padding:28px 32px;">
          <p style="font-size:14px;color:#374151;margin:0 0 16px;">
            Your <strong>{erp_system}</strong> implementation documents for
            <strong>{company_name}</strong> have been generated successfully.
          </p>

          <div style="background:#F1F5F9;border-radius:10px;padding:16px 20px;margin-bottom:20px;">
            <div style="font-size:11px;font-weight:700;color:#64748B;text-transform:uppercase;
                        letter-spacing:.7px;margin-bottom:10px;">Generated Documents</div>
            <ul style="margin:0;padding-left:18px;list-style:none;">
              {doc_list_html}
            </ul>
          </div>

          {download_section}

          <p style="font-size:12px;color:#94A3B8;margin-top:24px;border-top:1px solid #E2E8F0;
                     padding-top:16px;">
            Generated by ERP Implementation Specialist · AI-powered document engine ·
            <a href="https://erp-specialist.app" style="color:#1A56DB;text-decoration:none;">
              erp-specialist.app
            </a>
          </p>
        </div>
      </div>
    </body></html>"""

    attachments = None
    if attachment_paths:
        attachments = [{"filename": Path(p).name, "path": p} for p in attachment_paths if Path(p).exists()]

    return send_documents(
        to_email=to_email,
        subject=f"ERP Documents Ready — {company_name} ({erp_system})",
        body_html=body_html,
        attachments=attachments,
    )


def send_access_report(
    to_email: str,
    company_name: str,
    erp_system: str,
    report_type: str,
    report_content: str,
) -> dict:
    """Send an ERP security access report by email."""
    _REPORT_LABELS = {
        "sod":                "SOD (Segregation of Duties) Analysis",
        "access_review":      "User Access Review",
        "privileged_access":  "Privileged Access Management Audit",
        "compliance_evidence": "Compliance Evidence Pack",
    }
    label = _REPORT_LABELS.get(report_type, report_type.replace("_", " ").title())

    body_html = f"""
    <!DOCTYPE html><html><body style="font-family:Inter,sans-serif;background:#F8FAFC;
                                       margin:0;padding:24px;">
      <div style="max-width:640px;margin:0 auto;background:#fff;border-radius:16px;
                  overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,.08);">
        <div style="background:linear-gradient(135deg,#0F766E,#14B8A6);padding:28px 32px;">
          <div style="color:rgba(255,255,255,.7);font-size:11px;font-weight:700;
                      letter-spacing:1.5px;text-transform:uppercase;margin-bottom:6px;">
            ERP Security Access Report
          </div>
          <h1 style="color:#fff;font-size:20px;font-weight:800;margin:0;">{label}</h1>
          <p style="color:rgba(255,255,255,.7);font-size:13px;margin:5px 0 0;">
            {company_name} · {erp_system}
          </p>
        </div>
        <div style="padding:28px 32px;">
          <pre style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;
                      padding:18px;font-size:12px;line-height:1.65;white-space:pre-wrap;
                      overflow-x:auto;color:#1E293B;">{report_content}</pre>
          <p style="font-size:11px;color:#94A3B8;margin-top:20px;border-top:1px solid #E2E8F0;
                     padding-top:14px;">
            Generated by ERP Specialist Access Reports · Powered by Claude AI
          </p>
        </div>
      </div>
    </body></html>"""

    return send_documents(
        to_email=to_email,
        subject=f"ERP Security Report: {label} — {company_name}",
        body_html=body_html,
    )
