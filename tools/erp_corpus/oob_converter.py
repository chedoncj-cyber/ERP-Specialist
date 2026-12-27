"""
OOB Knowledge Converter
Converts the static erp_oob_knowledge.py entries to ERPCorpusChunks.
No AI calls — the knowledge is already there. This is the fastest seeding path.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from tools.erp_corpus.chunk import ERPCorpusChunk
from tools.erp_oob_knowledge import ERP_OOB

# Map OOB vendor keys → standardised display names
VENDOR_MAP = {
    "SAP S/4HANA":              "SAP S/4HANA",
    "Microsoft D365 F&O":       "Microsoft D365 F&O",
    "Microsoft D365 BC":        "Microsoft D365 BC",
    "Oracle Fusion Cloud":      "Oracle Fusion Cloud",
    "Workday":                  "Workday",
    "NetSuite":                 "NetSuite",
    "Infor CloudSuite":         "Infor CloudSuite",
    "Epicor Kinetic":           "Epicor Kinetic",
    "Sage Intacct":             "Sage Intacct",
    "IFS Cloud":                "IFS Cloud",
    "Microsoft D365 CRM":       "Microsoft D365 CRM",
    "Microsoft D365 CCaaS":     "Microsoft D365 CCaaS",
}


def _chunk_from_list(
    vendor: str,
    module: str,
    items: list[str],
    category: str,
    doc_type: str,
    severity: str,
    tags: list[str],
) -> ERPCorpusChunk | None:
    if not items:
        return None
    text = f"{vendor} — {module} — {category}:\n\n" + "\n".join(f"• {item}" for item in items)
    rule_ref = f"{vendor} OOB / {module} / {category}"
    return ERPCorpusChunk(
        vendor=vendor,
        module=module,
        region="Global",
        doc_type=doc_type,
        category=category,
        rule_ref=rule_ref,
        title=f"{module} {category}",
        text=text,
        source="OOB Knowledge",
        severity_signal=severity,
        tags=tags,
    )


def convert_all() -> list[ERPCorpusChunk]:
    """
    Walk ERP_OOB and produce one ERPCorpusChunk per category per module per vendor.
    Returns the full list of generated chunks (also saves them to disk).
    """
    all_chunks: list[ERPCorpusChunk] = []

    for vendor_key, modules in ERP_OOB.items():
        vendor = VENDOR_MAP.get(vendor_key, vendor_key)

        for module_name, data in modules.items():
            vendor_tags = [vendor.lower().replace(" ", "_").split("/")[0].strip()]

            # Setup steps → Configuration chunks
            if data.get("setup_steps"):
                chunk = _chunk_from_list(
                    vendor, module_name, data["setup_steps"],
                    "Configuration", "Config",
                    "Critical",
                    vendor_tags + ["configuration", "setup", module_name.lower().replace(" ", "_")],
                )
                if chunk:
                    chunk.save(); all_chunks.append(chunk)

            # OOB features → Best Practice chunks
            if data.get("oob_features"):
                chunk = _chunk_from_list(
                    vendor, module_name, data["oob_features"],
                    "Best Practice", "FRD",
                    "Important",
                    vendor_tags + ["oob", "features", module_name.lower().replace(" ", "_")],
                )
                if chunk:
                    chunk.save(); all_chunks.append(chunk)

            # Limitations → Best Practice (know what requires customisation)
            if data.get("limitations"):
                chunk = _chunk_from_list(
                    vendor, module_name, data["limitations"],
                    "Limitation / Customisation", "FDD",
                    "Important",
                    vendor_tags + ["customisation", "limitation", module_name.lower().replace(" ", "_")],
                )
                if chunk:
                    chunk.save(); all_chunks.append(chunk)

            # Go-Live items → Go-Live chunks
            if data.get("golive_items"):
                chunk = _chunk_from_list(
                    vendor, module_name, data["golive_items"],
                    "Go-Live", "Go-Live Checklist",
                    "Critical",
                    vendor_tags + ["go-live", "cutover", module_name.lower().replace(" ", "_")],
                )
                if chunk:
                    chunk.save(); all_chunks.append(chunk)

            # Integrations → Integration chunks
            if data.get("integrations"):
                chunk = _chunk_from_list(
                    vendor, module_name, data["integrations"],
                    "Integration", "Integration Design",
                    "Important",
                    vendor_tags + ["integration", module_name.lower().replace(" ", "_")],
                )
                if chunk:
                    chunk.save(); all_chunks.append(chunk)

            # Industry-specific → Best Practice chunks (one per industry)
            for industry, text in (data.get("industries") or {}).items():
                if isinstance(text, str) and text:
                    rule_ref = f"{vendor} OOB / {module_name} / {industry}"
                    chunk = ERPCorpusChunk(
                        vendor=vendor,
                        module=module_name,
                        region="Global",
                        doc_type="FRD",
                        category="Industry Best Practice",
                        rule_ref=rule_ref,
                        title=f"{module_name} — {industry}",
                        text=f"{vendor} {module_name} in {industry}:\n\n{text}",
                        source="OOB Knowledge",
                        severity_signal="Advisory",
                        tags=vendor_tags + ["industry", industry.lower(), module_name.lower().replace(" ", "_")],
                    )
                    chunk.save(); all_chunks.append(chunk)

    return all_chunks


if __name__ == "__main__":
    print("Converting OOB knowledge to corpus chunks...")
    chunks = convert_all()
    print(f"Generated {len(chunks)} chunks from OOB knowledge base.")
