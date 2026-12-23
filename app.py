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
from flask import Flask, render_template, request, jsonify, send_file, abort, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

from tools.document_builder import (
    ERP_SYSTEMS, DOCUMENT_TYPES, COMPANY_SIZES, INDUSTRIES,
    build_documents_async, get_job, create_job,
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
_RATE_STORE: dict[str, list[float]] = defaultdict(list)
_RATE_WINDOW = 60
_RATE_LIMIT  = 40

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

    ip  = request.remote_addr or "unknown"
    now = time.monotonic()
    _RATE_STORE[ip] = [t for t in _RATE_STORE[ip] if now - t < _RATE_WINDOW]
    if len(_RATE_STORE[ip]) >= _RATE_LIMIT:
        return jsonify({"error": "Too Many Requests"}), 429
    _RATE_STORE[ip].append(now)


@app.after_request
def _add_security_headers(response):
    for k, v in _SEC_HEADERS.items():
        response.headers[k] = v
    return response


OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", ".tmp"))
OUTPUT_DIR.mkdir(exist_ok=True)


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def landing():
    """Marketing / landing page."""
    return render_template("landing.html")


@app.route("/app")
def index():
    """Main document generation app."""
    return render_template("index.html",
                           erp_systems=ERP_SYSTEMS,
                           document_types=DOCUMENT_TYPES,
                           company_sizes=COMPANY_SIZES,
                           industries=INDUSTRIES)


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
