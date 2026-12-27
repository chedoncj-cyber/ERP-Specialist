"""
ERP RAG Engine — retrieval-augmented context for document generation.
Mirrors Govisk's govisk_rag.py but for ERP implementation knowledge.

At document generation time:
  1. Build a query from (erp_system, modules, doc_type, topic)
  2. Embed the query
  3. Search Qdrant for top-K relevant corpus chunks
  4. Return formatted context block for injection into AI prompts
"""

from __future__ import annotations

from tools.erp_embedder import embed
from tools.erp_qdrant import search, collection_count

# Map ERP Specialist display names → RAG vendor names (must match what seeders used)
_VENDOR_MAP: dict[str, str] = {
    "SAP S/4HANA":                                        "SAP S/4HANA",
    "Microsoft Dynamics 365 F&O":                         "Microsoft D365 F&O",
    "Microsoft Dynamics 365 Business Central":            "Microsoft D365 BC",
    "Microsoft Dynamics 365 CRM (Customer Engagement)":   "Microsoft D365 CRM",
    "Microsoft Dynamics 365 Contact Centre (CCaaS)":      "Microsoft D365 CCaaS",
    "Oracle Fusion Cloud ERP":                            "Oracle Fusion Cloud",
    "Oracle E-Business Suite":                            "Oracle E-Business Suite",
    "Oracle JD Edwards":                                  "Oracle JD Edwards",
    "Workday":                                            "Workday",
    "Oracle NetSuite":                                    "NetSuite",
    "Infor CloudSuite":                                   "Infor CloudSuite",
    "Epicor ERP":                                         "Epicor Kinetic",
    "Sage Intacct / Sage X3":                             "Sage Intacct",
    "IFS Cloud":                                          "IFS Cloud",
}

_DOC_TYPE_MAP: dict[str, str] = {
    "frd":                "FRD",
    "fdd":                "FDD",
    "config":             "Config",
    "migration":          "Migration",
    "uat":                "UAT Script",
    "go-live":            "Go-Live Checklist",
    "integration":        "Integration Design",
    "solution_overview":  "FRD",
    "proposal":           "FRD",
}


def rag_context_for_generation(
    erp_system: str,
    modules: list[str],
    doc_type: str,
    topic: str = "",
    region: str = "Global",
    top_k: int = 10,
) -> str:
    """
    Main entry point: build RAG context block for injection into an AI prompt.
    Returns empty string if corpus is empty (graceful degradation).
    """
    if collection_count() == 0:
        return ""

    vendor = _VENDOR_MAP.get(erp_system, "")
    qdrant_doc_type = _DOC_TYPE_MAP.get(doc_type.lower().replace(" ", "_"), "")

    # Build a rich query covering all requested modules
    module_str = ", ".join(modules)
    query_text = (
        f"{erp_system} {module_str} {doc_type} implementation best practices. "
        f"{topic}"
    ).strip()

    query_vector = embed(query_text)

    hits = search(
        query_vector=query_vector,
        top_k=top_k,
        vendor=vendor or None,
        doc_type=qdrant_doc_type or None,
        region=region if region != "Global" else None,
    )

    if not hits:
        return ""

    lines = [
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
        "ERP KNOWLEDGE BASE — RAG CONTEXT (use this knowledge)",
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
    ]

    for i, hit in enumerate(hits, 1):
        severity = hit.get("severity_signal", "")
        vendor_h = hit.get("vendor", "")
        module_h = hit.get("module", "")
        title    = hit.get("title", "")
        text     = hit.get("text", "")
        score    = hit.get("score", 0.0)
        lines.append(
            f"\n[{i}] {vendor_h} / {module_h} — {title} "
            f"(relevance: {score:.2f}, severity: {severity})\n{text}"
        )

    return "\n".join(lines)


def rag_stats() -> dict:
    """Return basic stats about the loaded corpus."""
    count = collection_count()
    return {"collection": "erp-knowledge", "total_vectors": count}
