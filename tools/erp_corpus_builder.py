"""
ERP Corpus Builder — CLI orchestrator (Govisk-pattern).

AI Seeding (primary — fast, free, no scraping needed):
  python tools/erp_corpus_builder.py --source seed             # OOB + all AI seeders
  python tools/erp_corpus_builder.py --source seed-sap         # SAP S/4HANA + ECC
  python tools/erp_corpus_builder.py --source seed-microsoft   # D365 F&O/BC/CRM/CCaaS
  python tools/erp_corpus_builder.py --source seed-oracle      # Oracle Fusion/EBS/JDE
  python tools/erp_corpus_builder.py --source seed-workday     # Workday
  python tools/erp_corpus_builder.py --source seed-cloud       # NetSuite/Acumatica/Odoo/Intacct
  python tools/erp_corpus_builder.py --source seed-mfg         # Infor/Epicor/Sage X3/IFS
  python tools/erp_corpus_builder.py --source seed-global      # Global best practices
  python tools/erp_corpus_builder.py --source seed-security    # Security Architecture (all platforms)
  python tools/erp_corpus_builder.py --source seed-all         # All AI seeders

Live Scrapers (supplementary — vendor release notes + ERP news):
  python tools/erp_corpus_builder.py --source scrape-sap       # SAP Notes + SAP Community
  python tools/erp_corpus_builder.py --source scrape-ms        # Microsoft Learn D365
  python tools/erp_corpus_builder.py --source scrape-oracle    # Oracle Cloud Readiness
  python tools/erp_corpus_builder.py --source scrape-global    # ERP news + analyst feeds
  python tools/erp_corpus_builder.py --source scrape-all       # All scrapers

Combined:
  python tools/erp_corpus_builder.py --all --index     # Seed + scrape + reindex everything
  python tools/erp_corpus_builder.py --reindex         # Re-embed existing chunks into Qdrant
  python tools/erp_corpus_builder.py --source oob      # OOB knowledge only (zero AI cost)
  python tools/erp_corpus_builder.py --status          # Show corpus statistics
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from tools.erp_corpus.chunk import load_corpus_chunks, corpus_stats
from tools.erp_embedder import embed_batch
from tools.erp_qdrant import upsert_batch, collection_count


# ══════════════════════════════════════════════════════════════════════════════
# SEEDER DISPATCH
# ══════════════════════════════════════════════════════════════════════════════

def _load_seeders(source: str):
    seeders = []

    if source in ("seed-sap", "seed-all"):
        from tools.erp_corpus.seeders.sap import SAPSeeder, SAPECCSeeder
        seeders += [SAPSeeder(), SAPECCSeeder()]

    if source in ("seed-microsoft", "seed-all"):
        from tools.erp_corpus.seeders.microsoft import (
            D365FOSeeder, D365BCSeeder, D365CRMSeeder, D365CCaaSSeeder
        )
        seeders += [D365FOSeeder(), D365BCSeeder(), D365CRMSeeder(), D365CCaaSSeeder()]

    if source in ("seed-oracle", "seed-all"):
        from tools.erp_corpus.seeders.oracle import (
            OracleFusionSeeder, OracleEBSSeeder, OracleJDEdwardsSeeder
        )
        seeders += [OracleFusionSeeder(), OracleEBSSeeder(), OracleJDEdwardsSeeder()]

    if source in ("seed-workday", "seed-all"):
        from tools.erp_corpus.seeders.workday import WorkdaySeeder
        seeders += [WorkdaySeeder()]

    if source in ("seed-cloud", "seed-all"):
        from tools.erp_corpus.seeders.cloud_erp import (
            NetSuiteSeeder, AcumaticaSeeder, OdooSeeder, SageIntacctSeeder
        )
        seeders += [NetSuiteSeeder(), AcumaticaSeeder(), OdooSeeder(), SageIntacctSeeder()]

    if source in ("seed-mfg", "seed-all"):
        from tools.erp_corpus.seeders.manufacturing_erp import (
            InforCloudSuiteSeeder, EpicorKineticSeeder, SageX3Seeder, IFSCloudSeeder
        )
        seeders += [InforCloudSuiteSeeder(), EpicorKineticSeeder(), SageX3Seeder(), IFSCloudSeeder()]

    if source in ("seed-global", "seed-all"):
        from tools.erp_corpus.seeders.global_best_practices import GlobalBestPracticesSeeder
        seeders += [GlobalBestPracticesSeeder()]

    if source in ("seed-security", "seed-all"):
        from tools.erp_corpus.seeders.erp_security import (
            ERPZeroTrustSeeder,
            SAPSecuritySeeder,
            OracleSecuritySeeder,
            D365SecuritySeeder,
            WorkdaySecuritySeeder,
            NetSuiteSecuritySeeder,
            ManufacturingERPSecuritySeeder,
            ERPSecurityTestingSeeder,
            ERPComplianceSecuritySeeder,
            ERPIncidentResponseSeeder,
        )
        seeders += [
            ERPZeroTrustSeeder(),
            SAPSecuritySeeder(),
            OracleSecuritySeeder(),
            D365SecuritySeeder(),
            WorkdaySecuritySeeder(),
            NetSuiteSecuritySeeder(),
            ManufacturingERPSecuritySeeder(),
            ERPSecurityTestingSeeder(),
            ERPComplianceSecuritySeeder(),
            ERPIncidentResponseSeeder(),
        ]

    return seeders


# ══════════════════════════════════════════════════════════════════════════════
# SCRAPER DISPATCH
# ══════════════════════════════════════════════════════════════════════════════

def _load_scrapers(source: str):
    scrapers = []

    if source in ("scrape-sap", "scrape-all"):
        from tools.erp_corpus.scrapers.sap_scraper import SAPScraper
        scrapers += [SAPScraper()]

    if source in ("scrape-ms", "scrape-all"):
        from tools.erp_corpus.scrapers.microsoft_scraper import (
            MicrosoftD365Scraper, MicrosoftBCScraper
        )
        scrapers += [MicrosoftD365Scraper(), MicrosoftBCScraper()]

    if source in ("scrape-oracle", "scrape-all"):
        from tools.erp_corpus.scrapers.oracle_scraper import OracleFusionScraper
        scrapers += [OracleFusionScraper()]

    if source in ("scrape-global", "scrape-all"):
        from tools.erp_corpus.scrapers.global_erp_scraper import GlobalERPScraper
        scrapers += [GlobalERPScraper()]

    return scrapers


# ══════════════════════════════════════════════════════════════════════════════
# OOB CONVERTER
# ══════════════════════════════════════════════════════════════════════════════

def _run_oob():
    print("Converting OOB knowledge to corpus chunks (zero AI cost)...")
    from tools.erp_corpus.oob_converter import convert_all
    chunks = convert_all()
    print(f"  Generated {len(chunks)} OOB chunks")
    return chunks


# ══════════════════════════════════════════════════════════════════════════════
# REINDEX (JSON → Qdrant)
# ══════════════════════════════════════════════════════════════════════════════

def _reindex(vendor_filter=None):
    print("Re-indexing corpus chunks into Qdrant (erp-knowledge)...")
    chunks = load_corpus_chunks(vendor=vendor_filter)
    if not chunks:
        print("  No chunks found. Run --source oob or --source seed first.")
        return 0

    batch_size = 50
    total = 0
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        texts = [c.text for c in batch]
        vectors = embed_batch(texts)
        points = [(c.id, vectors[j], c.to_dict()) for j, c in enumerate(batch)]
        upsert_batch(points)
        total += len(batch)
        print(f"  Indexed {total}/{len(chunks)} chunks...", end="\r")

    print(f"\n  Indexed {total} chunks → Qdrant `erp-knowledge`")
    return total


# ══════════════════════════════════════════════════════════════════════════════
# STATUS
# ══════════════════════════════════════════════════════════════════════════════

def _status():
    disk = corpus_stats()
    qdrant_count = collection_count()
    print("\nERP Corpus Status")
    print("─" * 50)
    print(f"{'Vendor':<42} {'Chunks':>6}")
    print("─" * 50)
    total = disk.pop("_total", 0)
    for vendor, count in sorted(disk.items()):
        print(f"  {vendor:<40} {count:>6}")
    print("─" * 50)
    print(f"  {'TOTAL (disk)':<40} {total:>6}")
    print(f"  {'TOTAL (Qdrant indexed)':<40} {qdrant_count:>6}")
    print()


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════

_SEED_SOURCES = {
    "seed", "seed-sap", "seed-microsoft", "seed-oracle",
    "seed-workday", "seed-cloud", "seed-mfg", "seed-global", "seed-security", "seed-all",
}
_SCRAPE_SOURCES = {"scrape-sap", "scrape-ms", "scrape-oracle", "scrape-global", "scrape-all"}


def main():
    parser = argparse.ArgumentParser(
        description="ERP Corpus Builder",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("--all", action="store_true", help="Seed + scrape + reindex everything")
    parser.add_argument("--index", action="store_true", help="Reindex after --all (alias for --reindex)")
    parser.add_argument(
        "--source",
        help="Seeder/scraper source to run (see --help for full list)",
    )
    parser.add_argument("--reindex", action="store_true", help="Re-embed existing chunks into Qdrant")
    parser.add_argument("--status", action="store_true", help="Show corpus statistics")
    args = parser.parse_args()

    if not any([args.all, args.source, args.reindex, args.index, args.status]):
        parser.print_help()
        return

    if args.status:
        _status()
        return

    # ── OOB (always first if running --all or explicit oob) ───────────────────
    if args.all or args.source == "oob":
        _run_oob()

    # ── AI Seeders ────────────────────────────────────────────────────────────
    if args.all:
        seed_target = "seed-all"
    elif args.source and args.source in _SEED_SOURCES:
        seed_target = "seed-all" if args.source == "seed" else args.source
    else:
        seed_target = None

    if seed_target:
        seeders = _load_seeders(seed_target)
        for seeder in seeders:
            print(f"\nSeeding {seeder.vendor}...")
            chunks = seeder.seed_sync(delay=0.3)
            print(f"  Generated {len(chunks)} chunks for {seeder.vendor}")

    # ── Live Scrapers ─────────────────────────────────────────────────────────
    if args.all:
        scrape_target = "scrape-all"
    elif args.source and args.source in _SCRAPE_SOURCES:
        scrape_target = args.source
    else:
        scrape_target = None

    if scrape_target:
        scrapers = _load_scrapers(scrape_target)
        for scraper in scrapers:
            print(f"\nScraping {scraper.vendor}...")
            scraper.scrape()

    # ── Reindex ───────────────────────────────────────────────────────────────
    if args.all or args.reindex or args.index:
        _reindex()

    _status()


if __name__ == "__main__":
    main()
