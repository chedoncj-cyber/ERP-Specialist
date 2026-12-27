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


def _keyword_search(query: str, vendor: str | None, top_k: int) -> list[dict]:
    """
    Keyword fallback: search ERP_PLATFORM_INTELLIGENCE when Qdrant corpus is empty.
    Always returns results for valid ERP queries — never fails silently.
    """
    try:
        from tools.erp_caucus import ERP_PLATFORM_INTELLIGENCE
    except Exception:
        return []

    q_lower = query.lower()
    keywords = [w for w in q_lower.split() if len(w) > 2]
    if not keywords:
        keywords = [q_lower[:40]]

    results: list[dict] = []

    for erp_name, intel in ERP_PLATFORM_INTELLIGENCE.items():
        # Optional vendor filter
        if vendor:
            vendor_l = vendor.lower()
            if vendor_l not in erp_name.lower() and erp_name.lower() not in vendor_l:
                continue

        base_score = sum(
            3 if kw in erp_name.lower() else
            (3 if kw in intel.get("ai_brand", "").lower() else
             (2 if kw in intel.get("ai_layer", "").lower() else 0))
            for kw in keywords
        )

        # AI capability hits
        for cap in intel.get("ai_capabilities", []):
            cap_score = sum(1 for kw in keywords if kw in cap.lower())
            if cap_score > 0 or base_score >= 3:
                results.append({
                    "vendor":   erp_name,
                    "module":   intel.get("ai_brand", "AI & Automation"),
                    "category": "AI Capabilities",
                    "text":     cap,
                    "tags":     [intel.get("ai_brand", ""), "AI Agent", "Copilot"],
                    "score":    (base_score + cap_score * 2) / max(len(keywords), 1),
                })

        # Pillar hits
        for pillar in intel.get("pillars", []):
            p_text = pillar.get("name", "") + " " + pillar.get("desc", "")
            p_score = sum(1 for kw in keywords if kw in p_text.lower())
            if p_score > 0:
                results.append({
                    "vendor":   erp_name,
                    "module":   pillar.get("name", ""),
                    "category": "Platform Module",
                    "text":     pillar.get("desc", ""),
                    "tags":     [intel.get("framework", ""), erp_name],
                    "score":    (base_score + p_score) / max(len(keywords), 1),
                })

    results.sort(key=lambda x: x.get("score", 0), reverse=True)

    # Deduplicate by text prefix
    seen: set[str] = set()
    unique: list[dict] = []
    for r in results:
        key = r["text"][:60].lower()
        if key not in seen:
            seen.add(key)
            unique.append(r)

    return unique[:top_k]


def rag_search(
    query: str,
    vendor: str | None = None,
    top_k: int = 6,
) -> list[dict]:
    """
    Search the ERP knowledge corpus.
    Tries Qdrant vector search first; falls back to keyword search through
    ERP_PLATFORM_INTELLIGENCE so results are always returned for valid queries.
    """
    # Qdrant path (when corpus has been seeded)
    if collection_count() > 0:
        try:
            query_vector = embed(query)
            vendor_key = _VENDOR_MAP.get(vendor or "", vendor) if vendor else None
            hits = search(query_vector=query_vector, top_k=top_k, vendor=vendor_key)
            if hits:
                return hits
        except Exception:
            pass

    # Keyword fallback — always works, never empty for real ERP queries
    return _keyword_search(query, vendor, top_k)
