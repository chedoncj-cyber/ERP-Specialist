"""
ERP Vendor Seeder — Abstract Base
Mirrors Govisk's CorpusScraper / RegionalHandbookSeeder pattern.

Each vendor seeder:
  1. Defines a list of (rule_ref, query, category, doc_types, module, tags) tuples
  2. Calls the ERP Specialist AI provider chain to generate 200-300 word knowledge summaries
  3. Saves each response as an ERPCorpusChunk to .corpus/erp/{vendor}/{module}/

Seeders use AI because ERP implementation knowledge is stable in LLM training data —
no live scraping required. Same approach as Govisk's RegionalHandbookSeeder.
"""

import asyncio
import sys
from abc import ABC, abstractmethod
from pathlib import Path
from typing import AsyncIterator

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from tools.erp_corpus.chunk import ERPCorpusChunk
from tools.providers import call, is_available, _FALLBACK_CHAIN

# Preferred provider chain for seeding — fast + free, no paid credits consumed
_SEED_PROVIDERS = ["groq", "cerebras", "llm7", "openrouter", "mistral"] + _FALLBACK_CHAIN

_SEED_SYSTEM = (
    "You are a senior ERP implementation consultant with 20+ years of hands-on experience "
    "implementing enterprise ERP systems globally. When asked about a specific ERP implementation "
    "topic, provide a precise, technical knowledge summary covering: what it is, the exact "
    "configuration steps or best practices, common pitfalls, and key considerations for "
    "implementation consultants. Be specific, factual, and actionable (200-300 words). "
    "No markdown headers, no bullet points — write in flowing technical prose."
)


def _pick_provider() -> str:
    for p in _SEED_PROVIDERS:
        if is_available(p):
            return p
    raise RuntimeError("No AI provider available for seeding. Set at least one API key in .env")


def _ai_generate(query: str) -> str:
    provider = _pick_provider()
    return call(provider, query, system=_SEED_SYSTEM, max_tokens=512)


class ERPVendorSeeder(ABC):
    """
    Abstract base for all ERP vendor seeders.
    Subclasses implement:
        - vendor: str                      — display name e.g. "SAP S/4HANA"
        - region: str                      — "Global" | "EU" | "US" | "APAC" | ...
        - seed_queries property            — list of SeedQuery tuples
    """

    # (rule_ref, ai_query, category, doc_types_csv, module, severity, tags_csv)
    SeedQuery = tuple[str, str, str, str, str, str, str]

    @property
    @abstractmethod
    def vendor(self) -> str: ...

    @property
    def region(self) -> str:
        return "Global"

    @property
    @abstractmethod
    def seed_queries(self) -> list[SeedQuery]: ...

    async def seed(self, delay: float = 0.5) -> AsyncIterator[ERPCorpusChunk]:
        """
        Generate and yield ERPCorpusChunk for each seed query.
        Saves each chunk to disk as it's generated.
        """
        for rule_ref, query, category, doc_types_csv, module, severity, tags_csv in self.seed_queries:
            try:
                await asyncio.sleep(delay)
                text = _ai_generate(query)
                if not text or len(text) < 50:
                    continue
                chunk = ERPCorpusChunk(
                    vendor=self.vendor,
                    version="current",
                    module=module,
                    region=self.region,
                    doc_type=doc_types_csv.split(",")[0].strip(),
                    category=category,
                    rule_ref=rule_ref,
                    title=rule_ref,
                    text=text.strip(),
                    source="AI-generated",
                    severity_signal=severity,
                    tags=[t.strip() for t in tags_csv.split(",") if t.strip()],
                )
                chunk.save()
                yield chunk
            except Exception as exc:
                print(f"  [seeder] SKIP {rule_ref}: {exc}", file=sys.stderr)
                continue

    def seed_sync(self, delay: float = 0.5) -> list[ERPCorpusChunk]:
        """Synchronous wrapper — runs the async seed() to completion."""
        async def _run():
            chunks = []
            async for chunk in self.seed(delay=delay):
                chunks.append(chunk)
            return chunks
        return asyncio.run(_run())
