"""
ERP Audit Intelligence — Qdrant collection manager.
Collection: erp-audit-intelligence (separate from erp-knowledge).
"""

from __future__ import annotations
import os
import threading
from pathlib import Path

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct,
    Filter, FieldCondition, MatchValue, MatchAny,
)

from tools.erp_embedder import EMBED_DIM

_DATA_DIR = os.getenv("DATA_DIR")
QDRANT_PATH = (
    str(Path(_DATA_DIR) / ".qdrant" / "audit")
    if _DATA_DIR
    else str(Path(__file__).parent.parent.parent / ".qdrant" / "audit")
)
COLLECTION = "erp-audit-intelligence"

_client: QdrantClient | None = None
_client_lock = threading.Lock()


def get_client() -> QdrantClient:
    """Thread-safe embedded Qdrant singleton (see erp_qdrant.get_client)."""
    global _client
    if _client is None:
        with _client_lock:
            if _client is None:
                Path(QDRANT_PATH).mkdir(parents=True, exist_ok=True)
                _client = QdrantClient(path=QDRANT_PATH)
                _ensure_collection(_client)
    return _client


def _ensure_collection(client: QdrantClient) -> None:
    existing = {c.name for c in client.get_collections().collections}
    if COLLECTION not in existing:
        client.create_collection(
            collection_name=COLLECTION,
            vectors_config=VectorParams(size=EMBED_DIM, distance=Distance.COSINE),
        )


def upsert_chunk(chunk_id: str, vector: list[float], payload: dict) -> None:
    get_client().upsert(
        collection_name=COLLECTION,
        points=[PointStruct(id=_id_int(chunk_id), vector=vector, payload=payload)],
    )


def upsert_batch(points: list[tuple[str, list[float], dict]]) -> None:
    structs = [
        PointStruct(id=_id_int(cid), vector=vec, payload=pl)
        for cid, vec, pl in points
    ]
    if structs:
        get_client().upsert(collection_name=COLLECTION, points=structs)


def search(
    query_vector: list[float],
    top_k: int = 8,
    erp_vendor: str | None = None,
    region: str | None = None,
    audit_firm: str | None = None,
    regulator: str | None = None,
    year_from: str | None = None,
    year_to: str | None = None,
    category: str | None = None,
) -> list[dict]:
    client = get_client()
    must: list[FieldCondition] = []

    if erp_vendor:
        must.append(FieldCondition(key="erp_vendor", match=MatchValue(value=erp_vendor)))
    if region:
        must.append(FieldCondition(key="region", match=MatchAny(any=[region, "Global"])))
    if audit_firm:
        must.append(FieldCondition(key="audit_firm", match=MatchValue(value=audit_firm)))
    if regulator:
        must.append(FieldCondition(key="regulator", match=MatchValue(value=regulator)))
    if category:
        must.append(FieldCondition(key="category", match=MatchValue(value=category)))

    query_filter = Filter(must=must) if must else None

    results = client.search(
        collection_name=COLLECTION,
        query_vector=query_vector,
        limit=top_k,
        query_filter=query_filter,
        with_payload=True,
    )
    output = []
    for hit in results:
        payload = dict(hit.payload or {})
        payload["score"] = round(hit.score, 4)
        output.append(payload)
    return output


def collection_count() -> int:
    info = get_client().get_collection(collection_name=COLLECTION)
    return info.points_count or 0


def _id_int(chunk_id: str) -> int:
    return int(chunk_id[:16], 16) & 0x7FFFFFFFFFFFFFFF
