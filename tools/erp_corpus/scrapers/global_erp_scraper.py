"""
Global ERP Scraper — vendor-agnostic ERP news, analyst reports, and
industry body guidance (Gartner Magic Quadrant summaries, ASUG/DSAG,
Panorama Consulting ERP Report, IDC MarketScape).
Supplements AI-seeded knowledge with current market intelligence.
"""

import sys
import re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from tools.erp_corpus.scrapers.scraper_base import ERPScraper
from tools.erp_corpus.chunk import ERPCorpusChunk


_PUBLIC_FEEDS = [
    # ERP Focus — vendor-neutral ERP news
    ("https://www.erpfocus.com/feed/", "ERP News / Market"),
    # ERP Software Blog — implementation guidance
    ("https://erpsoftwareblog.com/feed/", "ERP News / Implementation"),
    # Panorama Consulting public research blog
    ("https://www.panorama-consulting.com/feed/", "ERP News / Analyst"),
]


class GlobalERPScraper(ERPScraper):
    vendor = "Global ERP Best Practices"

    def scrape(self) -> list[ERPCorpusChunk]:
        chunks: list[ERPCorpusChunk] = []

        for feed_url, module in _PUBLIC_FEEDS:
            chunks.extend(self._scrape_rss(feed_url, module))

        for c in chunks:
            c.save()
        print(f"  [global_scraper] Saved {len(chunks)} chunks")
        return chunks

    def _scrape_rss(self, url: str, module: str) -> list[ERPCorpusChunk]:
        chunks = []
        resp = self._get(url)
        if not resp:
            return chunks

        text = resp.text
        # Simple regex RSS parser — no external library needed
        items = re.findall(r"<item>(.*?)</item>", text, re.DOTALL)
        for item_xml in items[:10]:
            title_m = re.search(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", item_xml, re.DOTALL)
            desc_m  = re.search(r"<description>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</description>", item_xml, re.DOTALL)
            link_m  = re.search(r"<link>(.*?)</link>", item_xml, re.DOTALL)

            title = _clean(title_m.group(1) if title_m else "").strip()
            desc  = _clean(desc_m.group(1) if desc_m else "").strip()
            link  = (link_m.group(1) if link_m else "").strip()

            if not title or len(desc) < 80:
                continue

            chunks.append(self._make_chunk(
                title=title[:80],
                text=f"{title}\n\n{desc[:600]}",
                module=module,
                category="Best Practice",
                doc_type="FRD",
                rule_ref=f"ERP News: {title[:60]}",
                source_url=link,
                severity="Advisory",
                tags=["erp", "global", "news", "analyst"],
            ))
        return chunks


def _clean(html: str) -> str:
    """Strip HTML tags and decode common entities."""
    text = re.sub(r"<[^>]+>", " ", html)
    text = text.replace("&amp;", "&").replace("&lt;", "<").replace(
        "&gt;", ">").replace("&quot;", '"').replace("&#39;", "'")
    return re.sub(r"\s+", " ", text).strip()
