"""
Oracle Scraper — pulls Oracle Cloud release readiness docs,
Oracle Support KB public search, and Oracle Community threads.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from tools.erp_corpus.scrapers.scraper_base import ERPScraper
from tools.erp_corpus.chunk import ERPCorpusChunk


class OracleFusionScraper(ERPScraper):
    vendor = "Oracle Fusion Cloud"

    _READINESS_TOPICS = [
        ("Financials", "Financials / General Ledger"),
        ("Supply Chain Management", "Supply Chain / Inventory"),
        ("Human Capital Management", "Human Capital Management"),
        ("Procurement", "Procurement"),
    ]

    def scrape(self) -> list[ERPCorpusChunk]:
        chunks: list[ERPCorpusChunk] = []

        # Oracle Cloud Readiness pages (public JSON summaries)
        base = "https://www.oracle.com/a/ocom/docs/oracle-cloud-erp-implementation-guide.pdf"
        for topic, module in self._READINESS_TOPICS:
            url = (
                f"https://cloudreadiness.oracle.com/api/whats-new/"
                f"?application=ERP&topic={topic.replace(' ', '+')}&format=json"
            )
            resp = self._get(url)
            if not resp:
                continue
            try:
                data = resp.json()
                items = data.get("items") or data.get("features") or []
                for item in items[:6]:
                    title = item.get("name") or item.get("title") or ""
                    text = item.get("description") or item.get("content") or title
                    if not title or len(text) < 60:
                        continue
                    chunk = self._make_chunk(
                        title=title[:80],
                        text=text[:600],
                        module=module,
                        category="Configuration",
                        doc_type="FRD",
                        rule_ref=f"Oracle Cloud Readiness: {title[:60]}",
                        source_url="https://cloudreadiness.oracle.com",
                        tags=["oracle", "fusion", topic.lower().replace(" ", "_"), "release_notes"],
                    )
                    chunk.save()
                    chunks.append(chunk)
            except Exception:
                continue

        print(f"  [oracle_scraper] Saved {len(chunks)} chunks")
        return chunks
