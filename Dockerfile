# ── ERP Implementation Specialist — Production Dockerfile ────────────────────
# Flask AI document generator — 24 doc types, 12 ERP systems, 9 AI providers
# Build: docker build -t erp-specialist .
# Run:   docker run -p 5000:5000 --env-file .env erp-specialist
#
# v20261220a — LABEL, PYTHONDONTWRITEBYTECODE, OUTPUT_DIR, /health probe fix

FROM python:3.11-slim

LABEL version="v20261220a"
LABEL build-date="2026-12-20"
LABEL description="ERP Implementation Specialist — AI-powered document generator"

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc \
        libffi-dev \
        libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Install gunicorn separately (keeps requirements.txt dev-friendly)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir "gunicorn==21.2.0"

# Copy application source (venv/ excluded via .dockerignore)
COPY . .

# Output directory for generated documents
RUN mkdir -p .tmp

# Non-root user for security hardening
RUN useradd -m -u 1001 erp \
    && chown -R erp:erp /app
USER erp

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=5000
ENV DEBUG=false
ENV OUTPUT_DIR=.tmp

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

CMD ["gunicorn", "app:app", \
     "--bind", "0.0.0.0:5000", \
     "--workers", "2", \
     "--threads", "4", \
     "--timeout", "120", \
     "--access-logfile", "-"]
