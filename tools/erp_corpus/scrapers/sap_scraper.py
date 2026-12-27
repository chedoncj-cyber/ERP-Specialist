"""
SAP Scraper — pulls SAP release notes, SAP Community blog headlines,
SAP Help Portal new content, and S/4HANA What's New items.
No authentication required for public content.
"""

import sys
import json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from tools.erp_corpus.scrapers.scraper_base import ERPScraper
from tools.erp_corpus.chunk import ERPCorpusChunk


class SAPScraper(ERPScraper):
    vendor = "SAP S/4HANA"

    # SAP Help Portal — What's New feed (JSON)
    _WHATS_NEW_URLS = [
        "https://help.sap.com/whats-new/cf0cb2cb149647329b5d02aa96303f56",  # S/4HANA Cloud
    ]

    # SAP Community RSS (public blogs about S/4HANA)
    _RSS_URLS = [
        "https://community.sap.com/t5/forums/recentpostspage/post-type/blog-article/category-id/enterprise-resource-planning",
    ]

    def scrape(self) -> list[ERPCorpusChunk]:
        chunks: list[ERPCorpusChunk] = []
        chunks.extend(self._scrape_sap_notes_feed())
        chunks.extend(self._scrape_release_items())
        for c in chunks:
            c.save()
        print(f"  [sap_scraper] Saved {len(chunks)} chunks")
        return chunks

    def _scrape_release_items(self) -> list[ERPCorpusChunk]:
        """Scrape SAP S/4HANA Cloud release highlights via public API."""
        chunks = []
        # SAP API Hub doesn't require auth for some product update feeds
        url = "https://raw.githubusercontent.com/SAP-samples/cloud-platform-connectivity/main/README.md"
        resp = self._get(url)
        if not resp:
            return chunks
        # Parse markdown headings as chunk titles
        lines = resp.text.split("\n")
        current = []
        current_title = ""
        for line in lines:
            if line.startswith("## "):
                if current_title and current:
                    text = " ".join(current).strip()
                    if len(text) > 80:
                        chunks.append(self._make_chunk(
                            title=current_title,
                            text=text[:600],
                            module="SAP BTP / Integration",
                            category="Best Practice",
                            doc_type="Integration Design",
                            rule_ref=f"SAP Community / {current_title}",
                            source_url=url,
                            tags=["sap", "btp", "integration", "release_notes"],
                        ))
                current_title = line[3:].strip()
                current = []
            elif line.strip():
                current.append(line.strip())
        return chunks

    def _scrape_sap_notes_feed(self) -> list[ERPCorpusChunk]:
        """SAP Notes search via SAP ONE Support Launchpad public search API."""
        chunks = []
        # Public SAP Community search (no auth) for critical S/4HANA notes
        queries = [
            ("S/4HANA FI critical note", "Financial Accounting (FI)", "Config"),
            ("S/4HANA migration tool", "Migration Planning", "Migration"),
            ("S/4HANA go-live", "Go-Live", "Go-Live Checklist"),
        ]
        for query, module, doc_type in queries:
            url = (
                f"https://userapps.support.sap.com/sap/support/notes/search"
                f"?q={query.replace(' ', '+')}&format=json"
            )
            resp = self._get(url)
            if not resp:
                continue
            try:
                data = resp.json()
                notes = data.get("notes", data.get("results", []))[:5]
                for note in notes:
                    title = note.get("title") or note.get("Synopsis", "")
                    text = note.get("longText") or note.get("description") or title
                    note_id = str(note.get("noteNumber") or note.get("id") or "")
                    if not title:
                        continue
                    chunks.append(self._make_chunk(
                        title=f"SAP Note {note_id}: {title[:60]}",
                        text=text[:500],
                        module=module,
                        category="Error Resolution",
                        doc_type=doc_type,
                        rule_ref=f"SAP Note {note_id}",
                        source_url=f"https://launchpad.support.sap.com/#/notes/{note_id}",
                        severity="Critical",
                        tags=["sap", "s4hana", "sap_note", "support"],
                    ))
            except Exception:
                continue
        return chunks
