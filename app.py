"""
ERP Implementation Software Specialist App
Main Flask application entry point.

WAT Framework: This app is the Agent layer.
It reads workflows, orchestrates AI generation (tools/ai_generator.py),
and produces formatted documents (tools/word_generator.py, tools/excel_generator.py).
"""

import os
import re
import time
import uuid
import json
from collections import defaultdict
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file, abort, send_from_directory, Response
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

from tools.document_builder import (
    ERP_SYSTEMS, DOCUMENT_TYPES, COMPANY_SIZES, INDUSTRIES,
    build_documents_async, build_migration_docs_async, get_job, create_job,
    load_persisted_jobs,
)
from tools.solution_recommender import (
    rank_erp_systems, generate_solution_recommendation, generate_erp_comparison_matrix,
)
from tools.integration_advisor import (
    recommend_integration_architecture, get_quick_integration_info,
)
from tools.error_lookup import (
    search_errors, get_errors_by_module, get_all_modules, ai_lookup_error,
)
from tools.document_parser import parse_uploaded_file, SUPPORTED_EXTENSIONS

# ── ERP Data Caucus v4 — Daily refresh scheduler ─────────────────────────────
try:
    from tools.caucus_refresh import start_daily_refresh
    start_daily_refresh()
except Exception:
    pass

# ── Web-shell / script extension probe blocker ───────────────────────────────
_BLOCKED_EXTS_RE = re.compile(
    r"\.(php\d*|phtml|phar|asp|aspx|ashx|asmx|jsp|jspx|cfm|cgi|pl|sh|bash"
    r"|exe|dll|bat|cmd|htaccess|htpasswd|shtml)\b",
    re.IGNORECASE,
)

# ── Path traversal / injection patterns ──────────────────────────────────────
_SUSPICIOUS_PATH_RE = re.compile(
    r"(\.\.[/\\]|%2e%2e|%252e|/etc/passwd|/proc/self"
    r"|cmd\.exe|base64_decode|eval\s*\(|system\s*\(|passthru\s*\("
    r"|shell_exec\s*\(|phpinfo\s*\()",
    re.IGNORECASE,
)

# ── Known scanner / exploit-framework user-agent fragments ───────────────────
_BLOCKED_UA_RE = re.compile(
    r"(sqlmap|nikto|nmap|masscan|zgrab|nuclei|dirsearch|gobuster|ffuf|wfuzz"
    r"|acunetix|nessus|openvas|burp|havij|hydra|metasploit)",
    re.IGNORECASE,
)

# ── In-memory rate limiter (per IP, 60 s window) ─────────────────────────────
# IMPORTANT: Only abuse-prone endpoints are rate limited. Static assets and the
# app's own read/polling endpoints are EXEMPT — a single page load legitimately
# fires 20+ logo requests plus videos/CSS/JS, and document generation polls
# /api/status every 3 s. Counting those against the limit caused /api/status to
# return 429 mid-generation, which the browser surfaced as "Connection lost".
_RATE_STORE: dict[str, list[float]] = defaultdict(list)
_RATE_WINDOW = 60
_RATE_LIMIT  = 90  # per IP per window, applied ONLY to non-exempt paths

# Paths that must never be throttled (served in bursts during normal use).
_RATE_EXEMPT_PREFIXES = (
    "/static/",
    "/api/status/",
    "/api/health",
    "/api/erp-logo/",
    "/api/preview/",
    "/api/download",
    "/favicon",
)

# Trusted local clients bypass the limiter entirely (dev + same-host browser).
_RATE_TRUSTED_IPS = {"127.0.0.1", "::1", "localhost"}


def _is_rate_exempt(path: str, ip: str) -> bool:
    """True when a request should bypass the rate limiter."""
    if ip in _RATE_TRUSTED_IPS:
        return True
    return path.startswith(_RATE_EXEMPT_PREFIXES)

# ── Security headers ──────────────────────────────────────────────────────────
_SEC_HEADERS = {
    "X-Frame-Options":        "DENY",
    "X-Content-Type-Options": "nosniff",
    "X-XSS-Protection":       "1; mode=block",
    "Referrer-Policy":        "strict-origin-when-cross-origin",
    "Permissions-Policy":     "geolocation=(), microphone=(), camera=()",
    "Content-Security-Policy": (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src https://fonts.gstatic.com; "
        "connect-src 'self'; "
        "img-src 'self' data:; "
        "frame-ancestors 'none';"
    ),
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
}

app = Flask(__name__)
# Use a random key at startup if FLASK_SECRET_KEY not set — never falls back to a hardcoded string.
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or os.urandom(32)
app.config["MAX_CONTENT_LENGTH"] = 22 * 1024 * 1024  # 22 MB (just above document_parser's 20 MB limit)

# Tighten CORS — read allowed origins from env (comma-separated).
# Default: localhost dev only. Override ALLOWED_ORIGINS in .env for production.
_ALLOWED_ORIGINS = [
    o.strip()
    for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:5000").split(",")
    if o.strip()
]
CORS(app, origins=_ALLOWED_ORIGINS, methods=["GET", "POST"])


@app.before_request
def _security_filter():
    """Block web-shell probes, path traversal, scanner UAs; enforce rate limit."""
    path = request.path
    raw  = request.url
    ua   = request.headers.get("User-Agent", "")

    if _BLOCKED_EXTS_RE.search(path):
        return jsonify({"error": "Forbidden"}), 403
    if _SUSPICIOUS_PATH_RE.search(raw):
        return jsonify({"error": "Forbidden"}), 403
    if _BLOCKED_UA_RE.search(ua):
        return jsonify({"error": "Forbidden"}), 403

    ip = request.remote_addr or "unknown"

    # Static assets + the app's own polling/read endpoints bypass the limiter.
    # Only abuse-prone paths (generation, AI lookups, page loads from remote IPs)
    # are counted, so normal use can never throttle /api/status mid-generation.
    if _is_rate_exempt(path, ip):
        return

    now = time.monotonic()
    _RATE_STORE[ip] = [t for t in _RATE_STORE[ip] if now - t < _RATE_WINDOW]
    if len(_RATE_STORE[ip]) >= _RATE_LIMIT:
        resp = jsonify({"error": "Too Many Requests"})
        resp.headers["Retry-After"] = str(_RATE_WINDOW)
        return resp, 429
    _RATE_STORE[ip].append(now)


@app.after_request
def _add_security_headers(response):
    for k, v in _SEC_HEADERS.items():
        response.headers[k] = v
    return response


# Windows local → Downloads/ERP_Documents; Azure/Linux → .tmp or env var
_OUTPUT_DEFAULT = (
    str(Path.home() / "Downloads" / "ERP_Documents")
    if os.name == "nt" and not os.environ.get("OUTPUT_DIR")
    else ".tmp"
)
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", _OUTPUT_DEFAULT))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load completed/failed jobs from disk so they survive server restarts
load_persisted_jobs()

# Seed the Data Caucus brain with durable Solution-Blueprint knowledge for every
# ERP (Azure container storage is ephemeral, so re-seed on each startup). This
# guarantees the Intelligence/Caucus screens always have solution-design content.
try:
    from tools.solution_blueprint_seed import seed_all as _seed_solution_knowledge
    _seeded = _seed_solution_knowledge()
    print(f"  [caucus] Seeded solution-blueprint knowledge for {len(_seeded)} ERPs")
except Exception as _e:
    print(f"  [caucus] solution knowledge seed skipped: {_e}")

try:
    from tools.implementation_caucus_seed import seed_all as _seed_impl_knowledge
    _impl = _seed_impl_knowledge()
    print(f"  [caucus] Seeded OOB implementation knowledge for {len(_impl)} ERPs")
except Exception as _e:
    print(f"  [caucus] implementation knowledge seed skipped: {_e}")

try:
    from tools.compliance_caucus_seed import seed_all as _seed_compliance
    _comp = _seed_compliance()
    print(f"  [caucus] Seeded compliance knowledge: global + {_comp['regions']} regions")
except Exception as _e:
    print(f"  [caucus] compliance knowledge seed skipped: {_e}")

# Global solution-blueprint matrix: all vendors + 3rd-party resellers/SIs +
# industries + 23 regions + integration/dev patterns → Data Caucus, to feed
# Solution Roadmap / FDD / FRD generation. Idempotent (content-hash dedup).
try:
    from tools.global_solution_blueprints_seed import seed_into_caucus as _seed_blueprints, build_caucus_items as _bp_items
    _bp = _seed_blueprints()
    print(f"  [caucus] Seeded {len(_bp_items())} solution blueprints (vendors/partners/industries/regions/integration); {_bp} new rows")
except Exception as _e:
    print(f"  [caucus] solution-blueprint matrix seed skipped: {_e}")

# Load all seeded knowledge into the searchable Data Caucus DB (SQLite + FTS5)
# so solution-blueprint, implementation and compliance knowledge is queryable
# and available for document-generation RAG — mirrors the Govisk caucus brain.
try:
    import tools.caucus_db as _caucus_db
    from tools.solution_blueprint_seed import ALL_ERPS as _SB_ERPS, load_solution_knowledge
    from tools.implementation_caucus_seed import load_implementation_knowledge
    from tools.compliance_caucus_seed import load_compliance_knowledge, all_regions
    _n = 0
    for _erp in _SB_ERPS:
        _n += _caucus_db.save_items(load_solution_knowledge(_erp), "solution", _erp)
        _n += _caucus_db.save_items(load_implementation_knowledge(_erp), "implementation", _erp)
    _n += _caucus_db.save_items(load_compliance_knowledge(), "compliance", "global")
    for _region in all_regions():
        _n += _caucus_db.save_items(load_compliance_knowledge(_region), "compliance", _region)
    print(f"  [caucus] Caucus DB loaded: +{_n} knowledge entries ({_caucus_db.stats().get('total')} total)")
except Exception as _e:
    print(f"  [caucus] caucus DB seed skipped: {_e}")

# Validate and auto-generate any missing ERP logos at startup
try:
    from tools.logo_generator import validate_and_fix_logos
    from pathlib import Path as _Path
    _logo_warnings = validate_and_fix_logos(
        ERP_SYSTEMS,
        _Path(__file__).parent / "static" / "images" / "erp-logos"
    )
    for _w in _logo_warnings:
        print(f"  [logos] {_w}")
except Exception as _e:
    print(f"  [logos] validator error: {_e}")


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def landing():
    """Marketing / landing page."""
    return render_template("landing.html")


def _asset_version() -> str:
    """Return a cache-busting token based on the newest mtime of app.js/styles.css.
    Guarantees browsers re-fetch JS/CSS after a deploy instead of running stale code."""
    try:
        base = Path(__file__).parent / "static"
        mtimes = [
            (base / "js" / "app.js").stat().st_mtime,
            (base / "css" / "styles.css").stat().st_mtime,
        ]
        return str(int(max(mtimes)))
    except Exception:
        return str(int(time.time()))


@app.route("/app")
def index():
    """Main document generation app."""
    return render_template("index.html",
                           erp_systems=ERP_SYSTEMS,
                           document_types=DOCUMENT_TYPES,
                           company_sizes=COMPANY_SIZES,
                           industries=INDUSTRIES,
                           asset_v=_asset_version())


@app.route("/intelligence")
def intelligence():
    """ERP Intelligence Hub — search, OOB knowledge, case studies, provider health."""
    try:
        from tools.erp_caucus import ERP_BLUEPRINT_SITES, ERP_SUPPORT_LINKS
        blueprint_sites = ERP_BLUEPRINT_SITES
        support_links = ERP_SUPPORT_LINKS
    except Exception as e:
        app.logger.error(f"Intelligence Hub import error: {e}", exc_info=True)
        blueprint_sites = {}
        support_links = {}
    return render_template("intelligence.html", erp_systems=ERP_SYSTEMS,
                           blueprint_sites=blueprint_sites,
                           support_links=support_links)


@app.route("/api/correctness")
def api_correctness():
    """Rolling measured document-correctness baseline (mean + per-dimension +
    per-ERP breakdown + daily trend) from passively-scored generated docs."""
    try:
        from tools.correctness_monitor import summary
        days = int(request.args.get("days", 30))
        return jsonify(summary(days=days, group_key="erp_system"))
    except Exception as e:
        app.logger.error(f"correctness summary error: {e}", exc_info=True)
        return jsonify({"count": 0, "mean_overall": None, "error": "unavailable"}), 200


@app.route("/access")
def access():
    """ERP Security Access Reports — SOD, user access review, PAM, compliance evidence."""
    return render_template("access.html", erp_systems=ERP_SYSTEMS)


@app.route("/api/access/report", methods=["POST"])
def access_report():
    """
    Generate an ERP security access report using Claude AI + ERP Data Caucus security corpus.
    POST body: { report_type, erp_system, company_name, company_size, ... }
    """
    data         = request.get_json() or {}
    report_type  = data.get("report_type", "").strip()
    erp_system   = data.get("erp_system", "").strip()
    company_name = data.get("company_name", "Your Organisation").strip()
    company_size = data.get("company_size", "Mid-Market (500 - 5000 employees)").strip()

    if not report_type:
        return jsonify({"error": "report_type is required"}), 400
    if not erp_system:
        return jsonify({"error": "erp_system is required"}), 400

    _REPORT_PROMPTS = {
        "sod": (
            "You are a Principal ERP Security Architect. Generate a comprehensive Segregation of Duties (SOD) "
            "analysis report for {erp} at {company} ({size}). Scope: {scope}. "
            "Cover: (1) Platform-specific SOD ruleset overview (name the actual rule names, transaction codes "
            "or domain/permission names specific to {erp}); (2) Top 10 critical SOD conflict rules with "
            "specific role/transaction details; (3) How to run the SOD analysis natively in {erp} "
            "(exact menu path, transaction code, or report name); (4) Remediation approach for detected "
            "conflicts (role split, compensating control, mitigating control); (5) Evidence required for "
            "SOX CC6.1 audit. Format as a professional audit report. 400-500 words."
        ),
        "access_review": (
            "You are a Principal ERP Security Architect. Generate a {review_type} user access review programme "
            "for {erp} at {company} ({size}). Compliance standard: {compliance}. "
            "Cover: (1) Review scope and objectives; (2) Platform-specific access certification procedure "
            "(exact steps in {erp} — reports to run, fields to export, approval workflow); (3) Joiner/Mover/"
            "Leaver procedure with 24-hour revocation SLA; (4) Access review evidence requirements for the "
            "compliance standard; (5) Responsible parties (IT, HR, Business Owner, Security); "
            "(6) Recommended review frequency and schedule. 400-500 words."
        ),
        "privileged_access": (
            "You are a Principal ERP Security Architect. Generate a privileged access management (PAM) "
            "{pam_type} for {erp} at {company} ({size}). "
            "Cover the specific PAM mechanism for {erp}: SAP → EAM Firefighter (GRAC_EAM) with session "
            "logging and 24-hour review; D365 → Azure PIM JIT activation with approval workflow; "
            "Workday → Named-only Tenant Admin with separate admin accounts; Oracle → IDCS time-limited "
            "admin role activation; NetSuite → Administrator role with 2FA + IP restriction. "
            "Include: setup steps, monitoring procedure, session logging, SOX CC6.1 evidence extraction, "
            "quarterly review process. 400-500 words."
        ),
        "compliance_evidence": (
            "You are a Principal ERP Security Architect. Generate a {compliance_report} compliance evidence "
            "pack for {erp} at {company} ({size}) for audit period: {audit_period}. "
            "For each control, specify: (a) the exact evidence item; (b) how to extract it from {erp} "
            "(report name, transaction code, menu path, API); (c) format required (screenshot, export, log); "
            "(d) frequency of collection; (e) responsible party. Be precise and platform-specific. "
            "If compliance_report is 'full_pack', cover SOX CC6.1, CC8.1, GDPR, and ISO 27001 A.9. "
            "400-600 words."
        ),
    }

    prompt_template = _REPORT_PROMPTS.get(report_type)
    if not prompt_template:
        return jsonify({"error": f"Unknown report_type: {report_type}"}), 400

    prompt = prompt_template.format(
        erp=erp_system,
        company=company_name,
        size=company_size,
        scope=data.get("scope", "full SOD ruleset"),
        review_type=data.get("review_type", "quarterly access certification"),
        compliance=data.get("compliance", "SOX CC6.1"),
        pam_type=data.get("pam_type", "full PAM programme"),
        compliance_report=data.get("compliance_report", "SOX CC6.1"),
        audit_period=data.get("audit_period", "current fiscal year"),
    )

    try:
        from tools.ai_generator import _call_claude
        report_text = _call_claude(
            f"You are an ERP security architect generating precise, actionable security access reports "
            f"for {erp_system}. Your output must be a professional, structured report — no markdown "
            f"headers, no bullets, plain prose paragraphs with clear section breaks.",
            prompt,
            max_tokens=2048,
        )
        if isinstance(report_text, dict) and "error" in report_text:
            return jsonify({"error": report_text["error"]}), 500
        return jsonify({"report": report_text if isinstance(report_text, str) else str(report_text)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/access/corpus-search", methods=["POST"])
def access_corpus_search():
    """
    Search the ERP security corpus (Qdrant erp-knowledge collection) for security intelligence.
    POST body: { query, platform, category }
    """
    data     = request.get_json() or {}
    query    = data.get("query", "").strip()
    platform = data.get("platform", "").strip()
    category = data.get("category", "").strip()

    if not query:
        return jsonify({"error": "query is required"}), 400

    try:
        from tools.erp_rag import rag_search
        vendor_filter = platform if platform else None
        results = rag_search(query, vendor=vendor_filter, top_k=8)
        if category:
            results = [r for r in results if category.lower() in (r.get("category") or "").lower()
                       or category.lower() in " ".join(r.get("tags") or []).lower()]
        return jsonify({"results": results[:6]})
    except Exception as e:
        return jsonify({"error": f"Corpus search unavailable: {str(e)} — run corpus seeder first"}), 500


@app.route("/erp-ai-agents")
def erp_ai_agents():
    """ERP AI Agents Hub — all ERP platforms' AI agents, powered by Data Caucus."""
    return render_template("erp_ai_agents.html", erp_systems=ERP_SYSTEMS)


@app.route("/api/erp-ai-agents/search", methods=["POST"])
def erp_ai_agents_search():
    """
    Search the ERP Data Caucus for AI agent knowledge across all platforms.
    POST body: { query, vendor, top_k }
    """
    data   = request.get_json() or {}
    query  = data.get("query", "").strip()
    vendor = data.get("vendor", "").strip()
    top_k  = min(int(data.get("top_k", 6)), 10)

    if not query:
        return jsonify({"error": "query is required"}), 400

    try:
        from tools.erp_rag import rag_search
        results = rag_search(query, vendor=vendor or None, top_k=top_k)
        return jsonify({"results": results})
    except Exception as e:
        return jsonify({"error": f"Data Caucus search unavailable: {str(e)}"}), 500


@app.route("/api/email/document", methods=["POST"])
def email_document():
    """
    Email a generated document or access report to a recipient.
    POST body: { to_email, subject, body_html, company_name, erp_system, report_type, report_content }
    """
    data         = request.get_json() or {}
    to_email     = data.get("to_email", "").strip()
    subject      = data.get("subject", "").strip()
    body_html    = data.get("body_html", "").strip()
    report_type  = data.get("report_type", "").strip()
    report_content = data.get("report_content", "").strip()
    company_name = data.get("company_name", "Your Organisation").strip()
    erp_system   = data.get("erp_system", "").strip()

    if not to_email:
        return jsonify({"error": "to_email is required"}), 400

    try:
        from tools.email_delivery import send_documents, send_access_report, is_configured
        if not is_configured():
            return jsonify({"error": "RESEND_API_KEY not configured — add it to .env to enable email delivery"}), 400

        if report_type and report_content:
            result = send_access_report(
                to_email=to_email,
                company_name=company_name,
                erp_system=erp_system,
                report_type=report_type,
                report_content=report_content,
            )
        else:
            result = send_documents(
                to_email=to_email,
                subject=subject or f"ERP Report — {company_name}",
                body_html=body_html or f"<p>Report for {company_name}</p>",
            )

        if result["success"]:
            return jsonify({"success": True, "id": result["id"]})
        return jsonify({"success": False, "error": result["error"]}), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/migration")
def migration():
    """ERP-to-ERP Migration document generator."""
    from tools.migration_generators import MIGRATION_DOCUMENT_TYPES, ALL_ERP_MODULES
    return render_template("migration.html",
                           erp_systems=ERP_SYSTEMS,
                           migration_doc_types=MIGRATION_DOCUMENT_TYPES,
                           all_modules=ALL_ERP_MODULES,
                           company_sizes=COMPANY_SIZES,
                           industries=INDUSTRIES)


@app.route("/api/generate-migration", methods=["POST"])
def generate_migration():
    """
    Start ERP-to-ERP migration document generation job.
    POST body (JSON):
      - from_erp: str
      - to_erp: str
      - modules: list[str]
      - document_types: list[str]
      - company_name: str
      - company_size: str
      - industry: str
      - business_process: str (optional)
      - project_name: str (optional)
    Returns job_id for polling (same /api/status/<job_id> endpoint).
    """
    data = request.get_json()
    required = ["from_erp", "to_erp", "modules", "document_types",
                "company_name", "company_size", "industry"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"Missing required field: {field}"}), 400

    if data["from_erp"] == data["to_erp"]:
        return jsonify({"error": "Source and target ERP must be different"}), 400

    if not data["document_types"]:
        return jsonify({"error": "Select at least one migration document type"}), 400

    if not data["modules"]:
        return jsonify({"error": "Select at least one module"}), 400

    job_id = str(uuid.uuid4())
    create_job(job_id)

    if not data.get("project_name"):
        data["project_name"] = (f"{data['company_name']} ERP Migration: "
                                f"{data['from_erp']} → {data['to_erp']}")

    build_migration_docs_async(job_id, data)

    return jsonify({"job_id": job_id, "message": "Migration document generation started"})


@app.route("/api/migration/erps")
def migration_erps():
    """Return the 12 ERPs supported for migration with their module lists."""
    from tools.migration_generators import ERP_MIGRATION_DATA, ALL_ERP_MODULES
    erps = [{"name": name, **{k: v for k, v in info.items() if k != "key_objects"}}
            for name, info in ERP_MIGRATION_DATA.items()]
    return jsonify({"erps": erps, "all_modules": ALL_ERP_MODULES})


@app.route("/api/erps")
def get_erps():
    """Return list of supported ERP systems."""
    erps = []
    for name, info in ERP_SYSTEMS.items():
        erps.append({
            "name": name,
            "modules": info["modules"],
            "methodology": info["methodology"],
            "icon": info.get("icon", "🔵"),
            "logo": info.get("logo", ""),
            "category": info.get("category", "Enterprise"),
        })
    return jsonify({"erps": erps})


@app.route("/api/modules/<path:erp_name>")
def get_modules(erp_name: str):
    """Return modules for a given ERP system."""
    erp_info = ERP_SYSTEMS.get(erp_name)
    if not erp_info:
        return jsonify({"error": "ERP system not found"}), 404
    return jsonify({"modules": erp_info["modules"], "methodology": erp_info["methodology"]})


@app.route("/api/document-types")
def get_document_types():
    """Return available document types."""
    return jsonify({"document_types": DOCUMENT_TYPES})


@app.route("/api/generate", methods=["POST"])
def generate_documents():
    """
    Start document generation job.
    POST body (JSON):
      - erp_system: str
      - modules: list[str]
      - document_types: list[str]
      - business_process: str
      - company_name: str
      - company_size: str
      - industry: str
      - project_name: str (optional)
    Returns job_id for polling.
    """
    data = request.get_json()

    # Validate required fields
    required = ["erp_system", "modules", "document_types", "business_process",
                "company_name", "company_size", "industry"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"Missing required field: {field}"}), 400

    if not data["document_types"]:
        return jsonify({"error": "Select at least one document type"}), 400

    # Create job
    job_id = str(uuid.uuid4())
    create_job(job_id)

    # Set project name default
    if not data.get("project_name"):
        data["project_name"] = f"{data['company_name']} {data['erp_system']} Implementation"

    # Start async generation
    build_documents_async(job_id, data)

    return jsonify({"job_id": job_id, "message": "Document generation started"})


@app.route("/api/generate-solution-docs", methods=["POST"])
def generate_solution_docs():
    """Generate FRD, FDD and Monetisation Playbook for the ERP Specialist platform itself."""
    job_id = str(uuid.uuid4())
    create_job(job_id)

    data = {
        "erp_system": "ERP Specialist Platform (SaaS)",
        "modules": [
            "AI Document Generation Engine",
            "ERP Error & Diagnostic Lookup (682 Errors)",
            "Solution Recommender (AI-Ranked ERP Selection)",
            "ERP Intelligence Hub (Live Data Caucus)",
            "Knowledge Base & Workflow Library",
            "Azure Container Apps Deployment",
        ],
        "document_types": ["frd", "fdd", "monetisation_playbook"],
        "company_name": "ERP Implementation Software Specialist",
        "company_size": "Scale-up / SME SaaS",
        "industry": "Professional Services / SaaS",
        "business_process": (
            "AI-powered ERP implementation document generation platform for ERP consultants, "
            "system integrators, and in-house implementation teams. Automates creation of FRDs, FDDs, "
            "training manuals, project plans, UAT scripts, and 24+ document types using Claude AI. "
            "Supports 12 ERP systems including SAP S/4HANA, Dynamics 365, Oracle Fusion, Workday, "
            "NetSuite, Epicor, Infor CloudSuite, Sage Intacct, IFS Cloud and more. Includes live error "
            "lookup across 682 known ERP errors, AI-powered solution recommender, and real-time ERP "
            "intelligence hub. SaaS platform deployed on Azure Container Apps with GitHub Actions CI/CD."
        ),
        "project_name": "ERP Specialist Platform — Solution Documentation v1.0",
    }

    build_documents_async(job_id, data)
    return jsonify({"job_id": job_id, "message": "Solution document generation started"})


@app.route("/api/status/<job_id>")
def job_status(job_id: str):
    """Poll job status."""
    job = get_job(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404

    total = job.get("total", 0)
    progress = job.get("progress", 0)
    pct = int((progress / total * 100) if total > 0 else 0)

    return jsonify({
        "job_id": job_id,
        "status": job.get("status", "unknown"),
        "progress": progress,
        "total": total,
        "percentage": pct,
        "current_task": job.get("current_task", ""),
        "files": job.get("files", []),
        "errors": job.get("errors", []),
        "started_at": job.get("started_at"),
        "completed_at": job.get("completed_at"),
    })


@app.route("/api/download/<path:filename>")
def download_file(filename: str):
    """Download a generated document."""
    # Security: only allow files from output dir, no path traversal
    filepath = OUTPUT_DIR / Path(filename).name
    if not filepath.exists():
        abort(404)

    suffix = filepath.suffix.lower()
    if suffix == ".docx":
        mimetype = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    elif suffix == ".xlsx":
        mimetype = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    else:
        mimetype = "application/octet-stream"

    return send_file(
        str(filepath),
        mimetype=mimetype,
        as_attachment=True,
        download_name=filepath.name,
    )


@app.route("/api/download-all/<job_id>")
def download_all(job_id: str):
    """Download all generated files as a ZIP archive."""
    import zipfile
    import io

    job = get_job(job_id)
    if not job:
        abort(404)

    files = job.get("files", [])
    if not files:
        return jsonify({"error": "No files generated yet"}), 400

    # Create ZIP in memory
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_info in files:
            filepath = OUTPUT_DIR / file_info["filename"]
            if filepath.exists():
                zf.write(str(filepath), file_info["filename"])

    zip_buffer.seek(0)
    company = job.get("company_name", "Client")
    zip_name = f"ERP_Implementation_Docs_{job_id[:8]}.zip"

    return send_file(
        zip_buffer,
        mimetype="application/zip",
        as_attachment=True,
        download_name=zip_name,
    )


def _content_to_html(value, depth=0) -> str:
    """Recursively convert a content dict/list/str to HTML for in-page preview."""
    if isinstance(value, str):
        escaped = value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        return f'<p style="margin:0 0 10px;color:#374151;font-size:14px;line-height:1.7;">{escaped}</p>'
    elif isinstance(value, list):
        parts = []
        for item in value:
            if isinstance(item, dict):
                parts.append(_content_to_html(item, depth))
            elif isinstance(item, str):
                escaped = item.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                parts.append(f'<li style="margin-bottom:4px;color:#374151;font-size:14px;">{escaped}</li>')
            else:
                parts.append(f'<li style="margin-bottom:4px;color:#374151;font-size:14px;">{item}</li>')
        inner = "".join(parts)
        # Wrap plain li items in a ul
        if any(p.startswith("<li") for p in parts):
            inner = f'<ul style="margin:0 0 12px;padding-left:20px;">{inner}</ul>'
        return inner
    elif isinstance(value, dict):
        parts = []
        for k, v in value.items():
            label = k.replace("_", " ").title()
            if depth == 0:
                parts.append(
                    f'<h2 style="color:#00467F;font-size:15px;font-weight:700;margin:20px 0 6px;">{label}</h2>'
                )
            elif depth == 1:
                parts.append(
                    f'<h3 style="color:#0070C0;font-size:13px;font-weight:700;margin:14px 0 4px;">{label}</h3>'
                )
            else:
                parts.append(
                    f'<strong style="font-size:13px;color:#374151;">{label}: </strong>'
                )
            parts.append(_content_to_html(v, depth + 1))
        return "".join(parts)
    return f'<p style="font-size:14px;color:#374151;">{value}</p>'


@app.route("/api/preview/<job_id>/<int:file_index>")
def preview_document(job_id: str, file_index: int):
    """Return HTML preview of a generated document's content."""
    job = get_job(job_id)
    if not job:
        return jsonify({"error": "Job not found"}), 404

    files = job.get("files", [])
    if file_index < 0 or file_index >= len(files):
        return jsonify({"error": "File index out of range"}), 404

    file_info = files[file_index]
    filename = file_info.get("filename", "")
    stem = filename.rsplit(".", 1)[0] if "." in filename else filename
    content_path = OUTPUT_DIR / f"{stem}.content.json"

    if not content_path.exists():
        return jsonify({"error": "Preview not available for this document"}), 404

    try:
        with open(str(content_path), "r", encoding="utf-8") as fh:
            content = json.load(fh)
    except Exception as e:
        return jsonify({"error": f"Failed to load content: {e}"}), 500

    doc_name = file_info.get("doc_name", filename)
    # Build HTML
    title_html = (
        f'<h1 style="color:#00467F;font-size:18px;font-weight:800;margin:0 0 16px;'
        f'padding-bottom:12px;border-bottom:2px solid #EBF3FB;">{doc_name}</h1>'
    )
    body_html = _content_to_html(content)
    return jsonify({"html": title_html + body_html, "doc_name": doc_name})


@app.route("/api/download-pdf/<path:filename>")
def download_pdf(filename: str):
    """Download a generated PDF document."""
    filepath = OUTPUT_DIR / Path(filename).name
    if not filepath.exists():
        abort(404)
    if filepath.suffix.lower() != ".pdf":
        abort(403)
    return send_file(
        str(filepath),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=filepath.name,
    )


@app.route("/api/erp-logo/<path:filename>")
def serve_erp_logo(filename: str):
    """Serve ERP logo, generating a placeholder if the static file is missing."""
    safe_name = Path(filename).name  # prevent path traversal
    if not safe_name.endswith('.svg'):
        abort(404)

    static_path = Path(__file__).parent / "static" / "images" / "erp-logos" / safe_name
    if static_path.exists():
        return send_file(str(static_path), mimetype="image/svg+xml")

    # Generate placeholder from ERP metadata
    erp_key = safe_name.replace('.svg', '')
    for name, info in ERP_SYSTEMS.items():
        if info.get('logo', '').endswith(safe_name):
            from tools.logo_generator import generate_placeholder_svg
            svg = generate_placeholder_svg(
                name,
                info.get('logo_abbr', erp_key[:3].upper()),
                info.get('logo_color1', '#1A3C5A'),
                info.get('logo_color2', '#003366')
            )
            return Response(svg, mimetype="image/svg+xml")

    abort(404)


@app.route("/api/recommend", methods=["POST"])
def recommend_solution():
    """
    Solution Recommender — ranks all 10 ERP systems and generates
    a detailed functional + technical solution recommendation.

    POST body (JSON):
      - erp_system: str (selected ERP to get deep recommendation for)
      - modules: list[str]
      - business_process: str
      - company_name: str
      - company_size: str
      - industry: str
    """
    data = request.get_json()
    required = ["erp_system", "business_process", "company_name", "company_size", "industry"]
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"Missing required field: {field}"}), 400
    if data.get("modules") is None:
        return jsonify({"error": "Missing required field: modules"}), 400

    if not os.environ.get("ANTHROPIC_API_KEY"):
        return jsonify({"error": "ANTHROPIC_API_KEY not configured"}), 500

    try:
        ranking = rank_erp_systems(data["company_size"], data["industry"], data["modules"])
        recommendation = generate_solution_recommendation(
            business_process=data["business_process"],
            erp_system=data["erp_system"],
            modules=data["modules"],
            company_name=data["company_name"],
            company_size=data["company_size"],
            industry=data["industry"],
            all_erps_ranking=ranking,
        )
        return jsonify({"ranking": ranking, "recommendation": recommendation})
    except Exception as e:
        error_msg = str(e)
        if "credit balance" in error_msg.lower():
            return jsonify({"error": "Anthropic API credit balance too low. Please top up at console.anthropic.com."}), 402
        return jsonify({"error": f"AI generation failed: {error_msg}"}), 500


@app.route("/api/rank-erps", methods=["POST"])
def rank_erps():
    """
    Quick ERP ranking (no AI call — pure algorithmic scoring).
    POST body: { company_size, industry, modules }
    """
    data = request.get_json()
    ranking = rank_erp_systems(
        company_size=data.get("company_size", "SMB (50 - 500 employees)"),
        industry=data.get("industry", "Manufacturing"),
        selected_modules=data.get("modules", []),
    )
    return jsonify({"ranking": ranking})


@app.route("/api/compare-erps", methods=["POST"])
def compare_erps():
    """
    Generate a full ERP comparison matrix for all 10 systems (uses AI).
    POST body: { company_name, company_size, industry, modules, business_process }
    """
    data = request.get_json()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return jsonify({"error": "ANTHROPIC_API_KEY not configured"}), 500

    try:
        matrix = generate_erp_comparison_matrix(
            company_size=data.get("company_size", "SMB (50 - 500 employees)"),
            industry=data.get("industry", "Manufacturing"),
            modules=data.get("modules", []),
            company_name=data.get("company_name", "Client"),
            business_process=data.get("business_process", ""),
        )
        return jsonify({"comparison_matrix": matrix})
    except Exception as e:
        error_msg = str(e)
        if "credit balance" in error_msg.lower():
            return jsonify({"error": "Anthropic API credit balance too low. Please top up at console.anthropic.com."}), 402
        return jsonify({"error": f"AI generation failed: {error_msg}"}), 500


# ─── Document Upload ─────────────────────────────────────────────────────────

@app.route("/api/upload-document", methods=["POST"])
def upload_document():
    """
    Parse an uploaded Word/PDF/Excel file and extract its text content.
    Returns the extracted text to be prepended to the business process description.
    """
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "No filename"}), 400

    file_bytes = file.read()
    result = parse_uploaded_file(file.filename, file_bytes)

    if not result["success"]:
        return jsonify({"error": result["error"]}), 400

    return jsonify({
        "success": True,
        "filename":   result["filename"],
        "file_type":  result["file_type"],
        "word_count": result["word_count"],
        "text":       result["text"],
    })


# ─── Integration Advisor ──────────────────────────────────────────────────────

@app.route("/api/integrations/advice", methods=["POST"])
def integration_advice():
    """
    Generate cross-ERP integration architecture recommendation.
    POST body: { erp_systems: [], use_case, company_name, company_size, industry, business_context }
    """
    data = request.get_json()
    erp_systems = data.get("erp_systems", [])
    if len(erp_systems) < 2:
        return jsonify({"error": "At least 2 ERP systems required for integration advice"}), 400

    if not os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_API_KEY") == "your_api_key_here":
        # Return quick (non-AI) info for each pair
        pairs = []
        for i, a in enumerate(erp_systems):
            for b in erp_systems[i+1:]:
                pairs.append(get_quick_integration_info(a, b))
        return jsonify({"mode": "quick", "pairs": pairs})

    result = recommend_integration_architecture(
        erp_systems=erp_systems,
        use_case=data.get("use_case", ""),
        company_name=data.get("company_name", "Client"),
        company_size=data.get("company_size", "Mid-Market (500 - 5000 employees)"),
        industry=data.get("industry", "Manufacturing"),
        business_context=data.get("business_context", ""),
    )
    return jsonify({"mode": "ai", "integration_design": result})


@app.route("/api/integrations/quick-info", methods=["POST"])
def integration_quick_info():
    """
    Instant (no AI) middleware and data-object info for an ERP pair.
    POST body: { erp_a, erp_b }
    """
    data  = request.get_json()
    erp_a = data.get("erp_a", "")
    erp_b = data.get("erp_b", "")
    if not erp_a or not erp_b:
        return jsonify({"error": "erp_a and erp_b required"}), 400
    return jsonify(get_quick_integration_info(erp_a, erp_b))


# ─── Error Lookup ─────────────────────────────────────────────────────────────

@app.route("/api/errors/search")
def error_search():
    """
    Search error codes across all ERPs.
    Query params: q (required), erp (optional)
    """
    q   = request.args.get("q", "").strip()
    erp = request.args.get("erp", "").strip()
    if not q:
        return jsonify({"error": "Search query 'q' is required"}), 400
    result = search_errors(q, erp_system=erp, limit=30)
    return jsonify(result)


@app.route("/api/errors/<path:erp_name>")
def errors_for_erp(erp_name: str):
    """
    Return all errors for a given ERP, optionally filtered by module.
    Query params: module (optional)
    """
    module = request.args.get("module", "").strip()
    result = get_errors_by_module(erp_name, module=module)
    return jsonify(result)


@app.route("/api/errors/<path:erp_name>/modules")
def error_modules(erp_name: str):
    """List all modules that have error entries for this ERP."""
    modules = get_all_modules(erp_name)
    return jsonify({"erp_system": erp_name, "modules": modules})


@app.route("/api/errors/ai-lookup", methods=["POST"])
def ai_error_lookup():
    """
    Use Claude AI to explain an error not found in the local knowledge base.
    POST body: { error_code, erp_system, context }
    """
    data = request.get_json()
    code = data.get("error_code", "").strip()
    erp  = data.get("erp_system", "").strip()
    ctx  = data.get("context", "")
    if not code or not erp:
        return jsonify({"error": "error_code and erp_system are required"}), 400
    return jsonify(ai_lookup_error(code, erp, ctx))


@app.route("/api/health")
def health():
    """Health check endpoint."""
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    api_key_set = bool(key) and key != "your_api_key_here"
    return jsonify({
        "status": "ok",
        "api_key_configured": api_key_set,
        "output_dir": str(OUTPUT_DIR),
        "erp_systems_loaded": len(ERP_SYSTEMS),
        "document_types_supported": len(DOCUMENT_TYPES),
    })


@app.route("/api/providers")
def providers_status():
    """Return the availability status of all AI providers."""
    try:
        from tools.providers import get_status, available_count
        status = get_status()
        return jsonify({
            "providers": status,
            "available_count": available_count(),
            "total_count": len(status),
        })
    except ImportError as e:
        return jsonify({"error": f"providers module unavailable: {e}"}), 500


@app.route("/api/providers/health")
def providers_health():
    """Return full provider health brain state (skip windows, failure counts, latency)."""
    try:
        from tools.provider_health import get_all_health
        return jsonify({"health": get_all_health()})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/providers/reset", methods=["POST"])
def providers_reset():
    """Reset provider health state (clear skip windows)."""
    try:
        data = request.get_json() or {}
        provider = data.get("provider", "").strip()
        from tools.provider_health import reset_provider, reset_all
        if provider:
            reset_provider(provider)
            return jsonify({"success": True, "message": f"Reset {provider}"})
        else:
            reset_all()
            return jsonify({"success": True, "message": "All providers reset"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/search", methods=["POST"])
def intelligence_search():
    """
    Run a live ERP Data Caucus v4 search and synthesis.
    POST body: { erp_system, modules, topic, industry, company_name }
    """
    data = request.get_json() or {}
    erp_system   = data.get("erp_system", "").strip()
    modules      = data.get("modules", [])
    topic        = data.get("topic", "implementation best practices").strip()
    industry     = data.get("industry", "").strip()
    company_name = data.get("company_name", "Client").strip()
    if not erp_system:
        return jsonify({"error": "erp_system is required"}), 400
    try:
        from tools.erp_caucus import caucus_generate
        result = caucus_generate(
            erp_system=erp_system, modules=modules, topic=topic,
            industry=industry, company_name=company_name, max_tokens=3000, use_cache=True,
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/oob", methods=["POST"])
def intelligence_oob():
    """Return structured OOB knowledge for an ERP + modules combination."""
    data = request.get_json() or {}
    erp_system = data.get("erp_system", "").strip()
    modules    = data.get("modules", [])
    industry   = data.get("industry", "").strip()
    if not erp_system:
        return jsonify({"error": "erp_system is required"}), 400
    try:
        from tools.erp_oob_knowledge import get_oob_context
        content = get_oob_context(erp_system, modules, industry)
        return jsonify({"erp_system": erp_system, "modules": modules, "oob_content": content})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/vendor-sites/<path:erp_name>")
def intelligence_vendor_sites(erp_name: str):
    """Return official vendor documentation + community URLs for an ERP."""
    try:
        from tools.erp_sites import get_vendor_sites, get_reseller_sites, ERP_GENERAL_SOURCES
        return jsonify({
            "erp_system":    erp_name,
            "vendor_sites":  get_vendor_sites(erp_name),
            "reseller_sites": get_reseller_sites(erp_name),
            "general_sources": ERP_GENERAL_SOURCES,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/all-erps-sites")
def intelligence_all_erps_sites():
    """Return vendor + reseller sites for ALL registered ERP systems."""
    try:
        from tools.erp_sites import ERP_VENDOR_SITES, ERP_RESELLER_SITES, ERP_GENERAL_SOURCES
        from tools.document_builder import ERP_SYSTEMS
        result = {}
        for erp_name in ERP_SYSTEMS:
            from tools.erp_sites import get_vendor_sites, get_reseller_sites
            result[erp_name] = {
                "vendor_sites":   get_vendor_sites(erp_name),
                "reseller_count": len(get_reseller_sites(erp_name)),
                "top_resellers":  [r["name"] for r in get_reseller_sites(erp_name)[:5]],
            }
        return jsonify({
            "erp_systems": result,
            "general_sources": ERP_GENERAL_SOURCES,
            "total_erps": len(result),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/refresh-status")
def intelligence_refresh_status():
    """Return status of the daily ERP intelligence refresh runs."""
    try:
        from tools.caucus_refresh import get_latest_summary
        return jsonify(get_latest_summary())
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/refresh", methods=["POST"])
def intelligence_refresh_trigger():
    """Manually trigger an ERP intelligence refresh (runs in background thread)."""
    data = request.get_json() or {}
    erp_list = data.get("erp_systems", None)
    try:
        from tools.caucus_refresh import refresh_all_erps
        import threading
        t = threading.Thread(
            target=refresh_all_erps,
            kwargs={"erp_list": erp_list},
            daemon=True,
            name="caucus-manual-refresh",
        )
        t.start()
        return jsonify({"success": True, "message": "Refresh started in background", "erp_systems": erp_list})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/snippets/<path:erp_name>")
def intelligence_snippets(erp_name: str):
    """Return stored daily-refresh snippets for an ERP (with URLs and sources).
    If no stored snippets exist yet, fires a background single-ERP refresh and
    returns live GDELT results so the UI is never empty on fresh deployments.
    """
    try:
        from tools.caucus_refresh import load_stored_snippets, refresh_erp
        snippets = load_stored_snippets(erp_name, max_snippets=50)

        if not snippets:
            # Fetch live GDELT results FIRST (free, no key) — do this before the
            # background refresh so the two don't collide on GDELT's 1-req/5s limit.
            from tools.caucus_refresh import _search_gdelt_with_url
            gdelt = _search_gdelt_with_url(erp_name)[:20]

            # Then kick off a full background refresh so the next call has
            # richer, persisted data from all configured providers.
            import threading
            threading.Thread(target=refresh_erp, args=(erp_name,), daemon=True,
                             name=f"snippet-refresh-{erp_name[:20]}").start()

            if gdelt:
                return jsonify({
                    "erp_system": erp_name,
                    "snippets":   gdelt,
                    "count":      len(gdelt),
                    "source":     "live_gdelt",
                    "note":       "Live results — full refresh running in background",
                })

        return jsonify({"erp_system": erp_name, "snippets": snippets, "count": len(snippets)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/saved-snippets")
def intelligence_saved_snippets():
    """Return all persisted search snippets (text + URL) from the caucus snippet store."""
    erp_name = request.args.get("erp", "").strip()
    limit    = min(int(request.args.get("limit", 200)), 500)
    try:
        from tools.erp_caucus import load_stored_snippets_rich
        snippets = load_stored_snippets_rich(erp_system=erp_name, max_results=limit)
        return jsonify({
            "erp_system": erp_name or "all",
            "snippets":   snippets,
            "count":      len(snippets),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ── Data Caucus (persistent SQLite + FTS5 brain) — mirrors Govisk ─────────────
@app.route("/api/caucus/stats")
def caucus_stats():
    """Caucus brain stats — totals, URLs stored, coverage, persistence."""
    try:
        import tools.caucus_db as caucus_db
        return jsonify(caucus_db.stats())
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/caucus/search")
def caucus_search():
    """Full-text search across the accumulated Data Caucus intelligence."""
    q      = request.args.get("q", "").strip()
    region = request.args.get("region", "").strip()
    source = request.args.get("source", "").strip()
    limit  = min(int(request.args.get("limit", 25)), 200)
    try:
        import tools.caucus_db as caucus_db
        results = caucus_db.search(query=q, region=region, source=source, limit=limit)
        return jsonify({"results": results, "total": len(results), "query": q})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/updates", methods=["POST"])
def intelligence_updates():
    """
    Return AI-synthesised ERP software update summary for all modules.
    POST body: { erp_system, modules, industry }
    """
    data = request.get_json() or {}
    erp_system = data.get("erp_system", "").strip()
    modules    = data.get("modules", [])
    industry   = data.get("industry", "").strip()
    if not erp_system:
        return jsonify({"error": "erp_system is required"}), 400
    try:
        from tools.erp_caucus import generate_erp_updates_summary
        result = generate_erp_updates_summary(
            erp_system=erp_system, modules=modules, industry=industry,
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/support-links")
def intelligence_support_links():
    """Return official support ticket portal URLs for one ERP or all ERPs."""
    erp_name = request.args.get("erp", "").strip()
    try:
        from tools.erp_caucus import get_erp_support_links
        return jsonify(get_erp_support_links(erp_name))
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/blueprints", methods=["POST"])
def intelligence_blueprints():
    """
    Search vendor blueprint/case-study/solution sites for an ERP.
    POST body: { erp_system, modules, industry }
    """
    data = request.get_json() or {}
    erp_system = data.get("erp_system", "").strip()
    modules    = data.get("modules", [])
    industry   = data.get("industry", "").strip()
    if not erp_system:
        return jsonify({"error": "erp_system is required"}), 400
    try:
        from tools.erp_caucus import search_erp_blueprints
        result = search_erp_blueprints(
            erp_system=erp_system, modules=modules, industry=industry,
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/case-studies", methods=["POST"])
def intelligence_case_studies():
    """Return relevant case studies for an ERP and industry."""
    data = request.get_json() or {}
    erp_system = data.get("erp_system", "").strip()
    industry   = data.get("industry", "").strip()
    if not erp_system:
        return jsonify({"error": "erp_system is required"}), 400
    try:
        from tools.case_studies import find_case_studies, format_case_studies_for_prompt, get_addons_for_erp, get_partners_for_erp
        cs = find_case_studies(erp_system=erp_system, industry=industry, max_results=5)
        addons   = get_addons_for_erp(erp_system)[:10]
        partners = {"gold": get_partners_for_erp(erp_system, "gold"), "silver": get_partners_for_erp(erp_system, "silver")}
        return jsonify({
            "erp_system":    erp_system,
            "case_studies":  cs,
            "formatted_text": format_case_studies_for_prompt(cs),
            "addons":        addons,
            "partners":      partners,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/integrations/<path:erp_name>")
def intelligence_integrations(erp_name: str):
    """Return top 3rd party integrations + queries for a given ERP."""
    try:
        from tools.third_party_integrations import (
            get_top_integrations_for_erp, build_integration_queries,
            get_integration_context_block, THIRD_PARTY_APPS,
        )
        modules = request.args.getlist("module") or []
        industry = request.args.get("industry", "")
        apps = get_top_integrations_for_erp(erp_name, limit=10)
        return jsonify({
            "erp_system":         erp_name,
            "top_integrations":   apps,
            "integration_queries": build_integration_queries(erp_name, modules, industry)[:20],
            "context_block":      get_integration_context_block(erp_name, modules),
            "total_apps_in_registry": len(THIRD_PARTY_APPS),
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/intelligence/integrations-all")
def intelligence_integrations_all():
    """Return full 3rd party app registry with categories and docs domains."""
    try:
        from tools.third_party_integrations import THIRD_PARTY_APPS, ERP_INTEGRATION_AFFINITY
        return jsonify({
            "total_apps":         len(THIRD_PARTY_APPS),
            "apps":               THIRD_PARTY_APPS,
            "erp_affinity_map":   ERP_INTEGRATION_AFFINITY,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/corpus/status")
def corpus_status():
    """ERP Knowledge Corpus — stats (disk chunks + Qdrant vectors)."""
    try:
        from tools.erp_corpus.chunk import corpus_stats
        from tools.erp_qdrant import collection_count
        disk = corpus_stats()
        return jsonify({"disk_chunks": disk, "qdrant_vectors": collection_count()})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/corpus/search", methods=["POST"])
def corpus_search():
    """ERP Knowledge RAG search — returns top-K relevant chunks for a query."""
    data = request.get_json() or {}
    query   = (data.get("query") or "").strip()
    vendor  = data.get("vendor")
    module  = data.get("module")
    top_k   = int(data.get("top_k") or 8)
    if not query:
        return jsonify({"error": "query is required"}), 400
    try:
        from tools.erp_embedder import embed
        from tools.erp_qdrant import search as qdrant_search
        vec = embed(query)
        hits = qdrant_search(vec, top_k=top_k, vendor=vendor, module=module)
        return jsonify({"results": hits, "count": len(hits)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/corpus/build", methods=["POST"])
def corpus_build():
    """Trigger corpus build (OOB convert + reindex). Long-running — runs in thread."""
    import threading
    def _run():
        try:
            from tools.erp_corpus.oob_converter import convert_all
            convert_all()
            from tools.erp_corpus_builder import _reindex
            _reindex()
        except Exception:
            pass
    t = threading.Thread(target=_run, daemon=True)
    t.start()
    return jsonify({"status": "building", "message": "OOB conversion + Qdrant reindex started in background"})


# ── Audit Intelligence Corpus API ─────────────────────────────────────────────

@app.route("/api/audit/status")
def audit_status():
    """ERP Audit Intelligence Corpus — stats."""
    try:
        from tools.audit_corpus.audit_chunk import audit_stats
        from tools.audit_corpus.audit_qdrant import collection_count
        disk = audit_stats()
        return jsonify({"disk_chunks": disk, "qdrant_vectors": collection_count()})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/audit/search", methods=["POST"])
def audit_search():
    """
    ERP Audit Intelligence search.
    Body: { query, erp_vendor?, region?, audit_firm?, regulator?, category?, top_k? }
    Answers: "KPMG FRC grade 2024?", "SAP implementations EMEA 2025?", etc.
    """
    data = request.get_json() or {}
    query = (data.get("query") or "").strip()
    if not query:
        return jsonify({"error": "query is required"}), 400
    try:
        from tools.audit_corpus.audit_rag import audit_search_api
        results = audit_search_api(
            query=query,
            filters={
                "erp_vendor":  data.get("erp_vendor"),
                "region":      data.get("region"),
                "audit_firm":  data.get("audit_firm"),
                "regulator":   data.get("regulator"),
                "category":    data.get("category"),
            },
            top_k=int(data.get("top_k") or 10),
        )
        return jsonify({"results": results, "count": len(results)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/audit/build", methods=["POST"])
def audit_build():
    """Seed the Audit Intelligence Corpus (runs in background thread)."""
    import threading
    source = (request.get_json() or {}).get("source", "seed-all")
    def _run():
        try:
            from tools.audit_corpus.audit_builder import _load_seeders, _reindex
            for seeder in _load_seeders(source):
                seeder.seed_sync(delay=0.3)
            _reindex()
        except Exception:
            pass
    threading.Thread(target=_run, daemon=True).start()
    return jsonify({"status": "building", "source": source,
                    "message": f"Audit Intelligence seeding ({source}) started in background"})


@app.route("/api/configure-key", methods=["POST"])
def configure_key():
    """Save the Anthropic API key to .env and reload it into the process environment."""
    data = request.get_json() or {}
    key = (data.get("api_key") or "").strip()
    if not key:
        return jsonify({"error": "api_key is required"}), 400
    if not key.startswith("sk-ant-"):
        return jsonify({"error": "Invalid key format — Anthropic keys start with sk-ant-"}), 400

    env_path = Path(__file__).parent / ".env"
    try:
        if env_path.exists():
            text = env_path.read_text(encoding="utf-8")
            import re
            if re.search(r"^ANTHROPIC_API_KEY\s*=", text, re.MULTILINE):
                text = re.sub(
                    r"^(ANTHROPIC_API_KEY\s*=).*$",
                    f"ANTHROPIC_API_KEY={key}",
                    text, flags=re.MULTILINE,
                )
            else:
                text += f"\nANTHROPIC_API_KEY={key}\n"
        else:
            text = f"ANTHROPIC_API_KEY={key}\n"
        env_path.write_text(text, encoding="utf-8")
    except Exception as e:
        return jsonify({"error": f"Could not write .env: {e}"}), 500

    # Apply immediately to the running process
    os.environ["ANTHROPIC_API_KEY"] = key
    load_dotenv(override=True)

    return jsonify({"success": True, "message": "API key saved and applied"})


# ─── Legal pages ─────────────────────────────────────────────────────────────

@app.route('/privacy-policy')
def privacy_policy():
    return render_template('privacy-policy.html')


@app.route('/terms')
def terms():
    return render_template('terms.html')


@app.route('/cookie-policy')
def cookie_policy():
    return render_template('cookie-policy.html')


@app.route('/refund-policy')
def refund_policy():
    return render_template('refund-policy.html')


# ─── SEO / Crawl files ───────────────────────────────────────────────────────

@app.route('/sw.js')
def service_worker():
    return send_from_directory(app.static_folder, 'sw.js',
                               mimetype='application/javascript')


@app.route('/robots.txt')
def robots():
    return send_from_directory(app.static_folder, 'robots.txt')


@app.route('/sitemap.xml')
def sitemap():
    return send_from_directory(app.static_folder, 'sitemap.xml', mimetype='application/xml')


# ─── Error handlers ──────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


# ─── Run ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("DEBUG", "false").lower() == "true"
    print(f"\n{'='*60}")
    print(f"  ERP Implementation Software Specialist App")
    print(f"  Running at: http://localhost:{port}")
    api_status = "OK - Configured" if os.environ.get("ANTHROPIC_API_KEY") else "MISSING - add to .env"
    print(f"  Claude API Key: {api_status}")
    print(f"  ERP Systems:    {len(ERP_SYSTEMS)} loaded")
    print(f"  Document Types: {len(DOCUMENT_TYPES)} supported")
    print(f"  Generation Mode: Parallel (up to 5 concurrent AI calls)")
    try:
        from tools.providers import get_status
        prov_status = get_status()
        active = [p["label"] for p in prov_status if p["available"]]
        inactive = [p["label"] for p in prov_status if not p["available"]]
        print(f"  AI Providers ({len(active)}/{len(prov_status)} active):")
        if active:
            print(f"    Active:   {', '.join(active)}")
        if inactive:
            print(f"    Inactive: {', '.join(inactive)} (add keys to .env)")
    except Exception:
        pass
    print(f"{'='*60}\n")
    app.run(host="0.0.0.0", port=port, debug=debug, threaded=True)
