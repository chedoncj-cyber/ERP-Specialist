"""
ERP Qdrant Manager — manages the `erp-knowledge` Qdrant collection.
Mirrors Govisk's qdrant_manager.py but for ERP implementation knowledge.
Uses embedded Qdrant (no server required) stored in .qdrant/erp/.
"""

from __future__ import annotations
import os
import threading
from pathlib import Path
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct,
    Filter, FieldCondition, MatchValue, MatchAny,
)

from tools.erp_embedder import EMBED_DIM

_DATA_DIR = os.getenv("DATA_DIR")
if _DATA_DIR:
    QDRANT_PATH = str(Path(_DATA_DIR) / ".qdrant" / "erp")
else:
    QDRANT_PATH = str(Path(__file__).parent.parent / ".qdrant" / "erp")

COLLECTION = "erp-knowledge"

_client: QdrantClient | None = None
_client_lock = threading.Lock()


def get_client() -> QdrantClient:
    """Return the process-wide embedded Qdrant client (thread-safe singleton).

    Embedded Qdrant locks its storage folder, so only ONE client object may open
    a given path per process. Flask runs threaded, so concurrent requests could
    otherwise each construct a client and the second would fail with
    "Storage folder ... is already accessed by another instance of Qdrant client".
    Double-checked locking guarantees exactly one client is ever created.
    """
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
    """Upsert a single embedded chunk into Qdrant."""
    client = get_client()
    client.upsert(
        collection_name=COLLECTION,
        points=[PointStruct(id=_id_to_int(chunk_id), vector=vector, payload=payload)],
    )


def upsert_batch(points: list[tuple[str, list[float], dict]]) -> None:
    """Upsert a batch of (chunk_id, vector, payload) tuples."""
    client = get_client()
    structs = [
        PointStruct(id=_id_to_int(cid), vector=vec, payload=pl)
        for cid, vec, pl in points
    ]
    if structs:
        client.upsert(collection_name=COLLECTION, points=structs)


def search(
    query_vector: list[float],
    top_k: int = 8,
    vendor: str | None = None,
    module: str | None = None,
    category: str | None = None,
    region: str | None = None,
    doc_type: str | None = None,
) -> list[dict]:
    """
    Vector similarity search with optional payload filters.
    Returns list of payload dicts (without vector) with added `score` key.
    """
    client = get_client()

    must: list[FieldCondition] = []
    if vendor:
        must.append(FieldCondition(key="vendor", match=MatchValue(value=vendor)))
    if module:
        must.append(FieldCondition(key="module", match=MatchValue(value=module)))
    if category:
        must.append(FieldCondition(key="category", match=MatchValue(value=category)))
    if region:
        must.append(FieldCondition(key="region", match=MatchAny(any=[region, "Global"])))
    if doc_type:
        must.append(FieldCondition(key="doc_type", match=MatchValue(value=doc_type)))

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
    """Return total number of vectors in the collection."""
    client = get_client()
    info = client.get_collection(collection_name=COLLECTION)
    return info.points_count or 0


def delete_by_vendor(vendor: str) -> int:
    """Delete all vectors for a given vendor (for re-seeding)."""
    client = get_client()
    client.delete(
        collection_name=COLLECTION,
        points_selector=Filter(
            must=[FieldCondition(key="vendor", match=MatchValue(value=vendor))]
        ),
    )
    return 0  # Qdrant embedded doesn't return delete count directly


def _id_to_int(chunk_id: str) -> int:
    """Convert hex chunk ID to uint64 for Qdrant point ID."""
    return int(chunk_id[:16], 16) & 0x7FFFFFFFFFFFFFFF
