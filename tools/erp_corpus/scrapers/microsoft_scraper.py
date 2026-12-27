"""
Microsoft D365 Scraper — pulls release notes from Microsoft Learn,
D365 Release Wave docs, and Power Platform blog RSS.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from tools.erp_corpus.scrapers.scraper_base import ERPScraper
from tools.erp_corpus.chunk import ERPCorpusChunk


class MicrosoftD365Scraper(ERPScraper):
    vendor = "Microsoft D365 F&O"

    # D365 F&O release notes (JSON structured)
    _RELEASE_NOTES_API = (
        "https://learn.microsoft.com/api/search?search=dynamics+365+finance+operations+release&"
        "locale=en-us&facet=category&$top=20"
    )

    def scrape(self) -> list[ERPCorpusChunk]:
        chunks: list[ERPCorpusChunk] = []
        chunks.extend(self._scrape_learn_docs("finance", "Finance / General Ledger"))
        chunks.extend(self._scrape_learn_docs("supply-chain", "Supply Chain / Inventory"))
        for c in chunks:
            c.save()
        print(f"  [ms_scraper] Saved {len(chunks)} chunks")
        return chunks

    def _scrape_learn_docs(self, area: str, module: str) -> list[ERPCorpusChunk]:
        chunks = []
        url = (
            f"https://learn.microsoft.com/api/search?search=dynamics+365+{area}+implementation&"
            f"locale=en-us&$top=10&facet=category"
        )
        resp = self._get(url)
        if not resp:
            return chunks
        try:
            data = resp.json()
            for item in (data.get("results") or [])[:8]:
                title = item.get("title") or ""
                description = item.get("description") or ""
                link = item.get("url") or ""
                if not title or len(description) < 50:
                    continue
                chunks.append(self._make_chunk(
                    title=title[:80],
                    text=f"{title}\n\n{description}",
                    module=module,
                    category="Best Practice",
                    doc_type="FRD",
                    rule_ref=f"MS Learn: {title[:60]}",
                    source_url=link,
                    tags=["microsoft", "d365", area, "learn"],
                ))
        except Exception:
            pass
        return chunks


class MicrosoftBCScraper(ERPScraper):
    vendor = "Microsoft D365 BC"

    def scrape(self) -> list[ERPCorpusChunk]:
        chunks: list[ERPCorpusChunk] = []
        url = (
            "https://learn.microsoft.com/api/search?search=business+central+implementation&"
            "locale=en-us&$top=10"
        )
        resp = self._get(url)
        if not resp:
            return chunks
        try:
            data = resp.json()
            for item in (data.get("results") or [])[:8]:
                title = item.get("title") or ""
                description = item.get("description") or ""
                link = item.get("url") or ""
                if not title or len(description) < 50:
                    continue
                chunk = self._make_chunk(
                    title=title[:80],
                    text=f"{title}\n\n{description}",
                    module="Business Central Core",
                    category="Best Practice",
                    doc_type="FRD",
                    rule_ref=f"MS Learn BC: {title[:60]}",
                    source_url=link,
                    tags=["microsoft", "d365", "business_central", "learn"],
                )
                chunk.save()
                chunks.append(chunk)
        except Exception:
            pass
        print(f"  [ms_bc_scraper] Saved {len(chunks)} chunks")
        return chunks
