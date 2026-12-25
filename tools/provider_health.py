"""
Provider Health Brain — ERP Data Caucus v4

Tracks 7 failure classes across all AI providers.
Persists state to JSON so health survives server restarts.
Powers startup banner and /api/providers/health endpoint.

Failure classes:
  1. timeout        — request took > TIMEOUT_SECS
  2. auth_error     — 401/403 invalid key
  3. rate_limit     — 429 quota exceeded
  4. server_error   — 500/502/503/504 from provider
  5. empty_response — provider returned blank content
  6. json_error     — response not parseable
  7. network_error  — connection refused / DNS failure
"""

import json
import time
import threading
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional

# ── Config ────────────────────────────────────────────────────────────────────

HEALTH_FILE   = Path(__file__).parent.parent / ".tmp" / "provider_health.json"
SKIP_WINDOW   = 300   # seconds to skip a provider after failure (5 min)
TIMEOUT_SECS  = 30    # request timeout threshold
MAX_FAILURES  = 3     # failures before entering skip window

# 7 failure classes
FAILURE_CLASSES = [
    "timeout",
    "auth_error",
    "rate_limit",
    "server_error",
    "empty_response",
    "json_error",
    "network_error",
]

_lock  = threading.Lock()
_state: dict = {}   # provider_name → health record


# ── Persistence ───────────────────────────────────────────────────────────────

def _load():
    global _state
    try:
        HEALTH_FILE.parent.mkdir(exist_ok=True)
        if HEALTH_FILE.exists():
            with open(HEALTH_FILE, "r", encoding="utf-8") as f:
                _state = json.load(f)
    except Exception:
        _state = {}


def _save():
    try:
        HEALTH_FILE.parent.mkdir(exist_ok=True)
        with open(HEALTH_FILE, "w", encoding="utf-8") as f:
            json.dump(_state, f, indent=2, default=str)
    except Exception:
        pass


def _default_record(provider: str) -> dict:
    return {
        "provider":        provider,
        "total_calls":     0,
        "total_failures":  0,
        "consecutive":     0,
        "skip_until":      0.0,
        "last_failure_at": None,
        "last_success_at": None,
        "last_error":      None,
        "failure_counts":  {fc: 0 for fc in FAILURE_CLASSES},
        "avg_latency_ms":  0.0,
        "latency_samples": [],
    }


def _get(provider: str) -> dict:
    if provider not in _state:
        _state[provider] = _default_record(provider)
    return _state[provider]


# ── Public API ────────────────────────────────────────────────────────────────

def get_healthy_providers(provider_list: list[str]) -> list[str]:
    """Return providers from list that are not in a skip window."""
    _load()
    now = time.time()
    healthy = []
    for p in provider_list:
        rec = _get(p)
        if rec["skip_until"] <= now:
            healthy.append(p)
    return healthy


def record_success(provider: str, latency_ms: float = 0.0):
    """Record a successful call. Resets consecutive failure counter."""
    with _lock:
        _load()
        rec = _get(provider)
        rec["total_calls"]    += 1
        rec["consecutive"]     = 0
        rec["skip_until"]      = 0.0
        rec["last_success_at"] = datetime.now(timezone.utc).isoformat()
        # Rolling latency average (last 20 samples)
        samples = rec["latency_samples"][-19:] + [latency_ms]
        rec["latency_samples"] = samples
        rec["avg_latency_ms"]  = round(sum(samples) / len(samples), 1)
        _save()


def record_failure(provider: str, failure_class: str, error_msg: str = ""):
    """
    Record a failed call.
    After MAX_FAILURES consecutive failures, enter SKIP_WINDOW.
    """
    if failure_class not in FAILURE_CLASSES:
        failure_class = "network_error"

    with _lock:
        _load()
        rec = _get(provider)
        rec["total_calls"]    += 1
        rec["total_failures"] += 1
        rec["consecutive"]    += 1
        rec["failure_counts"][failure_class] += 1
        rec["last_failure_at"] = datetime.now(timezone.utc).isoformat()
        rec["last_error"]      = f"[{failure_class}] {error_msg}"[:200]

        if rec["consecutive"] >= MAX_FAILURES:
            rec["skip_until"] = time.time() + SKIP_WINDOW

        _save()


def classify_error(exc: Exception) -> str:
    """Map an exception to one of the 7 failure classes."""
    msg = str(exc).lower()
    if "timeout" in msg or "timed out" in msg:
        return "timeout"
    if "401" in msg or "403" in msg or "unauthorized" in msg or "invalid api key" in msg:
        return "auth_error"
    if "429" in msg or "rate limit" in msg or "quota" in msg:
        return "rate_limit"
    if any(c in msg for c in ["500", "502", "503", "504"]):
        return "server_error"
    if "empty" in msg or "no content" in msg:
        return "empty_response"
    if "json" in msg or "parse" in msg or "decode" in msg:
        return "json_error"
    return "network_error"


def reset_provider(provider: str):
    """Manually reset a provider's skip window and consecutive count."""
    with _lock:
        _load()
        rec = _get(provider)
        rec["consecutive"] = 0
        rec["skip_until"]  = 0.0
        _save()


def reset_all():
    """Reset all providers."""
    with _lock:
        _load()
        for p in list(_state.keys()):
            _state[p]["consecutive"] = 0
            _state[p]["skip_until"]  = 0.0
        _save()


def get_all_health() -> list[dict]:
    """Return full health status for all tracked providers."""
    _load()
    now = time.time()
    result = []
    for name, rec in _state.items():
        in_skip = rec["skip_until"] > now
        result.append({
            "provider":        name,
            "status":          "skipped" if in_skip else "healthy",
            "total_calls":     rec["total_calls"],
            "total_failures":  rec["total_failures"],
            "consecutive":     rec["consecutive"],
            "skip_until":      rec["skip_until"],
            "skip_remaining":  max(0, int(rec["skip_until"] - now)) if in_skip else 0,
            "last_failure_at": rec["last_failure_at"],
            "last_success_at": rec["last_success_at"],
            "last_error":      rec["last_error"],
            "failure_counts":  rec["failure_counts"],
            "avg_latency_ms":  rec["avg_latency_ms"],
        })
    return sorted(result, key=lambda x: x["provider"])


def print_startup_banner(active_providers: list[str]):
    """Print provider health banner at app startup."""
    _load()
    now = time.time()
    print("\n" + "━" * 62)
    print("  ERP Data Caucus v4 — Provider Health")
    print("━" * 62)
    for p in active_providers:
        rec = _get(p)
        in_skip = rec["skip_until"] > now
        status  = "⚠  SKIPPED" if in_skip else "✓  healthy"
        calls   = rec["total_calls"]
        fails   = rec["total_failures"]
        lat     = rec["avg_latency_ms"]
        print(f"  {p:<22}  {status:<14}  calls={calls:<5}  fails={fails:<4}  avg={lat:.0f}ms")
    print("━" * 62 + "\n")


# Load on import
_load()
