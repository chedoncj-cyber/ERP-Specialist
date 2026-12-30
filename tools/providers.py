"""
Multi-provider AI router for the ERP Implementation Specialist App.

Ten providers augment Claude for specialised tasks:
  Perplexity   — live web search, real-time ERP documentation
  Groq         — ultra-fast inference, error lookups
  Cerebras     — world's fastest LLM, rapid analysis
  Mistral      — alternative generation, EU data residency / GDPR
  OpenRouter   — 100+ model routing with automatic failover
  Gemini       — 1M-token context, integration mapping
  LLM7.io      — free model access, development fallback
  Cohere       — RAG-optimised, knowledge base augmentation
  Azure OpenAI — Microsoft Copilot backbone, D365-native AI connection
  Colab GPU    — Local GPU inference via ngrok tunnel (custom/fine-tuned models)

Task routing table:
  erp_research       → Perplexity
  error_lookup       → Groq
  quick_analysis     → Cerebras
  integration        → Gemini
  alternative_gen    → Mistral
  solution_routing   → OpenRouter
  knowledge_search   → Cohere
  copilot_d365       → Azure OpenAI
  fallback           → LLM7.io
  gpu_inference      → Colab GPU  (custom models, fine-tuned ERP docs, Data Caucus)

To activate Colab GPU:
  1. Start the vLLM server in your Colab notebook (see tools/colab_gpu_server.ipynb)
  2. Copy the ngrok URL printed by the notebook
  3. Add to .env:  COLAB_GPU_URL=https://xxxx.ngrok-free.app
  4. The provider becomes live immediately — no restart needed
"""

import os
from typing import Optional

try:
    from openai import OpenAI as _OpenAI, AzureOpenAI as _AzureOpenAI
    _SDK_OK = True
except ImportError:
    _SDK_OK = False

# ── Provider registry ─────────────────────────────────────────────────────────

PROVIDERS: dict[str, dict] = {
    "perplexity": {
        "base_url": "https://api.perplexity.ai",
        "env_key":  "PERPLEXITY_API_KEY",
        "model":    "perplexity/sonar",   # Agent API web-search model (via /v1/responses)
        "label":    "Perplexity",
        "task":     "Live web search — real-time ERP documentation & release notes",
        "max_tokens": 4096,
    },
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "env_key":  "GROQ_API_KEY",
        "model":    "llama-3.3-70b-versatile",
        "label":    "Groq",
        "task":     "Ultra-fast inference — error lookups & quick queries",
        "max_tokens": 8192,
    },
    "cerebras": {
        "base_url": "https://api.cerebras.ai/v1",
        "env_key":  "CEREBRAS_API_KEY",
        "model":    "llama-3.3-70b",
        "label":    "Cerebras",
        "task":     "World's fastest LLM inference — rapid analysis",
        "max_tokens": 8192,
    },
    "mistral": {
        "base_url": "https://api.mistral.ai/v1",
        "env_key":  "MISTRAL_API_KEY",
        "model":    "mistral-large-latest",
        "label":    "Mistral",
        "task":     "Alternative document generation — EU data residency & GDPR compliance",
        "max_tokens": 8192,
    },
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        "env_key":  "OPENROUTER_API_KEY",
        "model":    "meta-llama/llama-3.3-70b-instruct",
        "label":    "OpenRouter",
        "task":     "Multi-model routing with automatic failover across 100+ models",
        "max_tokens": 8192,
        "extra_headers": {
            "HTTP-Referer": "https://erp-specialist.app",
            "X-Title":      "ERP Implementation Specialist",
        },
    },
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "env_key":  "GEMINI_API_KEY",
        "model":    "gemini-2.0-flash",
        "label":    "Gemini",
        "task":     "1M-token context window — large document analysis & integration mapping",
        "max_tokens": 8192,
    },
    "llm7": {
        "base_url":         "https://api.llm7.io/v1",
        "env_key":          "LLM7_API_KEY",
        "model":            "gpt-4.1",
        "label":            "LLM7.io",
        "task":             "Free model access — development testing & cost-free fallback",
        "max_tokens":       4096,
        "api_key_default":  "sk-no-key-required",
    },
    "cohere": {
        "base_url": "https://api.cohere.com/compatibility/v1",
        "env_key":  "COHERE_API_KEY",
        "model":    "command-r-plus",
        "label":    "Cohere",
        "task":     "RAG-optimised — knowledge base augmentation & semantic retrieval",
        "max_tokens": 4096,
    },
    "azure_openai": {
        "base_url": None,  # set from AZURE_OPENAI_ENDPOINT env var at runtime
        "env_key":  "AZURE_OPENAI_API_KEY",
        "model":    "gpt-4o",  # override with AZURE_OPENAI_DEPLOYMENT env var
        "label":    "Azure OpenAI (Copilot)",
        "task":     "Microsoft Copilot backbone — D365-native AI, enterprise-grade Azure AI connection",
        "max_tokens": 8192,
        "azure": True,
    },
    # ── Synthesis fallbacks (ERP Data Caucus v4) ─────────────────────────────
    "together": {
        "base_url": "https://api.together.xyz/v1",
        "env_key":  "TOGETHER_API_KEY",
        "model":    "meta-llama/Llama-3.3-70B-Instruct-Turbo",
        "label":    "Together AI",
        "task":     "Free-credit synthesis fallback — multi-model routing across 50+ open models",
        "max_tokens": 8192,
    },
    "github_models": {
        "base_url": "https://models.inference.ai.azure.com",
        "env_key":  "GITHUB_TOKEN",
        "model":    "gpt-4o",
        "label":    "GitHub Models",
        "task":     "Free GPT-4o access via GitHub PAT — 50-150 req/day",
        "max_tokens": 4096,
    },
    "sambanova": {
        "base_url": "https://api.sambanova.ai/v1",
        "env_key":  "SAMBANOVA_API_KEY",
        "model":    "Meta-Llama-3.3-70B-Instruct",
        "label":    "SambaNova",
        "task":     "Wafer-scale chip inference — Llama 405B free tier, ultra-low latency",
        "max_tokens": 8192,
    },
    "xai": {
        "base_url": "https://api.x.ai/v1",
        "env_key":  "XAI_API_KEY",
        "model":    "grok-2-latest",
        "label":    "xAI Grok",
        "task":     "Grok-2 reasoning — 25 RPM free tier, strong on current events",
        "max_tokens": 8192,
    },
    "colab_gpu": {
        # base_url is read dynamically from COLAB_GPU_URL env var at call time
        "base_url": None,
        "env_key":  "COLAB_GPU_URL",          # the ngrok URL printed by the notebook
        "api_key_default": "colab-local",     # vLLM/Ollama don't need a real key
        "model":    "llama-3.1-8b-instruct",  # whatever model is loaded in Colab
        "label":    "Colab GPU",
        "task":     "Local GPU inference — custom/fine-tuned models, free tier, Data Caucus",
        "max_tokens": 4096,
        "colab": True,                        # flag for special call path below
    },
}

TASK_ROUTING: dict[str, str] = {
    "erp_research":     "perplexity",
    "error_lookup":     "groq",
    "quick_analysis":   "cerebras",
    "integration":      "gemini",
    "alternative_gen":  "mistral",
    "solution_routing": "openrouter",
    "knowledge_search": "cohere",
    "copilot_d365":     "azure_openai",
    "fallback":         "llm7",
    "gpu_inference":    "colab_gpu",    # custom/fine-tuned model — ERP docs, Data Caucus
    # Caucus synthesis fallbacks
    "caucus_fallback1": "together",
    "caucus_fallback2": "sambanova",
    "caucus_fallback3": "github_models",
    "caucus_fallback4": "xai",
}

_FALLBACK_CHAIN = [
    "llm7", "groq", "openrouter", "mistral", "cerebras", "cohere", "gemini",
    "together", "sambanova", "github_models", "xai",
]


# ── Key management ────────────────────────────────────────────────────────────

def _get_key(provider: str) -> Optional[str]:
    cfg = PROVIDERS.get(provider, {})
    key = os.environ.get(cfg.get("env_key", ""), "").strip()
    if key:
        return key
    return cfg.get("api_key_default")


def is_available(provider: str) -> bool:
    """Return True if the provider has a usable API key / URL."""
    cfg = PROVIDERS.get(provider, {})
    if cfg.get("colab"):
        return bool(os.environ.get("COLAB_GPU_URL", "").strip())
    return bool(_get_key(provider))


# ── Status ────────────────────────────────────────────────────────────────────

def get_status() -> list[dict]:
    """Return availability and metadata for all providers."""
    return [
        {
            "name":      name,
            "label":     cfg["label"],
            "task":      cfg["task"],
            "model":     cfg["model"],
            "available": is_available(name),
            "env_key":   cfg["env_key"],
        }
        for name, cfg in PROVIDERS.items()
    ]


def available_count() -> int:
    return sum(1 for p in PROVIDERS if is_available(p))


# ── Core call ─────────────────────────────────────────────────────────────────

def _perplexity_web_search(api_key: str, user_message: str, system: str = "",
                           max_tokens: int = 4096) -> str:
    """Perplexity Agent API (/v1/responses) live web search.

    Returns the concatenated text output. Uses model 'perplexity/sonar'
    (the web-grounded model); the legacy /chat/completions + sonar-pro path
    was deprecated and returns 403.
    """
    import requests
    prompt = (f"{system}\n\n{user_message}" if system else user_message)
    resp = requests.post(
        "https://api.perplexity.ai/v1/responses",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": "perplexity/sonar",
            "input": prompt,
            "max_output_tokens": max_tokens,
        },
        timeout=45,
    )
    resp.raise_for_status()
    data = resp.json()
    # Preferred: OpenAI-style convenience field
    text = data.get("output_text")
    if not text:
        parts = []
        for item in data.get("output", []) or []:
            for block in item.get("content", []) or []:
                t = block.get("text")
                if t:
                    parts.append(t)
        text = "\n".join(parts)
    return (text or "").strip()


def call(
    provider: str,
    user_message: str,
    system: str = "",
    max_tokens: int = None,
    extra_params: dict = None,
) -> str:
    """
    Call a provider via its OpenAI-compatible endpoint.
    Returns the text response content.
    Raises RuntimeError if the provider is unavailable or the call fails.
    """
    cfg = PROVIDERS.get(provider)
    if not cfg:
        raise ValueError(f"Unknown provider: {provider!r}")

    api_key = _get_key(provider)
    if not api_key:
        raise RuntimeError(
            f"No API key for {provider}. Set {cfg['env_key']} in .env"
        )

    # Perplexity migrated Sonar to the Agent API (/v1/responses). The old
    # /chat/completions + sonar-pro path now returns 403, which silently killed
    # all live web search. Route Perplexity through the new endpoint.
    if provider == "perplexity":
        return _perplexity_web_search(api_key, user_message, system, max_tokens or cfg["max_tokens"])

    if not _SDK_OK:
        raise RuntimeError(
            "openai package is not installed. Run: pip install openai"
        )

    client_kwargs: dict = {}
    if "extra_headers" in cfg:
        client_kwargs["default_headers"] = cfg["extra_headers"]

    if cfg.get("colab"):
        # Colab GPU: URL is in COLAB_GPU_URL, auth secret in COLAB_GPU_SECRET
        colab_url = os.environ.get("COLAB_GPU_URL", "").strip().rstrip("/")
        colab_secret = os.environ.get("COLAB_GPU_SECRET", "").strip()
        if not colab_url:
            raise RuntimeError(
                "COLAB_GPU_URL not set in .env — start the Colab notebook and paste the ngrok URL"
            )
        client_kwargs["default_headers"] = {
            "Authorization": f"Bearer {colab_secret or api_key}"
        }
        client = _OpenAI(
            api_key=colab_secret or "colab-local",
            base_url=f"{colab_url}/v1",
            **client_kwargs,
        )
        params_model = cfg["model"]
    elif cfg.get("azure"):
        endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT", "").strip()
        api_version = os.environ.get("AZURE_OPENAI_API_VERSION", "2025-01-01-preview").strip()
        if not endpoint:
            raise RuntimeError(
                "AZURE_OPENAI_ENDPOINT not set in .env — required for Azure OpenAI"
            )
        client = _AzureOpenAI(
            api_key=api_key,
            azure_endpoint=endpoint,
            api_version=api_version,
            **client_kwargs,
        )
        deployment = os.environ.get("AZURE_OPENAI_DEPLOYMENT", cfg["model"]).strip()
        params_model = deployment
    else:
        client = _OpenAI(
            api_key=api_key,
            base_url=cfg["base_url"],
            **client_kwargs,
        )
        params_model = cfg["model"]

    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": user_message})

    params: dict = {
        "model":      params_model,
        "max_tokens": max_tokens or cfg["max_tokens"],
        "messages":   messages,
    }
    if provider == "perplexity":
        params.setdefault("search_recency_filter", "month")
    if extra_params:
        params.update(extra_params)

    response = client.chat.completions.create(**params)
    return (response.choices[0].message.content or "").strip()


# ── Task router ───────────────────────────────────────────────────────────────

def call_for_task(
    task_type: str,
    user_message: str,
    system: str = "",
    max_tokens: int = None,
) -> tuple[str, str]:
    """
    Route a task to its designated provider; fall back gracefully on failure.
    Returns (response_text, provider_name_used).
    """
    primary = TASK_ROUTING.get(task_type, "llm7")

    if is_available(primary):
        try:
            return call(primary, user_message, system, max_tokens), primary
        except Exception:
            pass

    for fb in _FALLBACK_CHAIN:
        if fb != primary and is_available(fb):
            try:
                return call(fb, user_message, system, max_tokens), fb
            except Exception:
                continue

    raise RuntimeError(
        f"No providers are available for task '{task_type}'. "
        "Add at least one provider API key to .env."
    )
