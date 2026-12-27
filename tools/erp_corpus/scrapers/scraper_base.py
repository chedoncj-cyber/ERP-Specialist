"""
ERP Corpus Scraper — Abstract Base
Mirrors Govisk's live scraper pattern for FCA/EU/APAC enforcement actions.
ERP scrapers pull release notes, SAP Notes, Microsoft KB articles, Oracle Docs updates.
"""

from __future__ import annotations
import hashlib
import sys
from abc import ABC, abstractmethod
from pathlib import Path
import requests

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from tools.erp_corpus.chunk import ERPCorpusChunk

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}
_TIMEOUT = 20


class ERPScraper(ABC):
    """
    Abstract base for ERP vendor website scrapers.
    Subclasses implement:
        vendor: str
        scrape() → list[ERPCorpusChunk]
    """

    @property
    @abstractmethod
    def vendor(self) -> str: ...

    @property
    def region(self) -> str:
        return "Global"

    @abstractmethod
    def scrape(self) -> list[ERPCorpusChunk]: ...

    def _get(self, url: str, **kwargs) -> requests.Response | None:
        try:
            r = requests.get(url, headers=_HEADERS, timeout=_TIMEOUT, **kwargs)
            r.raise_for_status()
            return r
        except Exception as exc:
            print(f"  [scraper] SKIP {url}: {exc}", file=sys.stderr)
            return None

    def _make_chunk(
        self,
        title: str,
        text: str,
        module: str,
        category: str,
        doc_type: str,
        rule_ref: str,
        source_url: str = "",
        severity: str = "Important",
        tags: list[str] | None = None,
    ) -> ERPCorpusChunk:
        return ERPCorpusChunk(
            vendor=self.vendor,
            module=module,
            region=self.region,
            doc_type=doc_type,
            category=category,
            rule_ref=rule_ref,
            title=title[:80],
            text=text,
            source=source_url or "web-scrape",
            severity_signal=severity,
            tags=tags or [],
        )
