"""
ERP Embedder — sentence-transformers embedding for Qdrant.
Mirrors Govisk's embedder but adapted for ERP corpus.
Model: all-MiniLM-L6-v2 (384 dims) — small, fast, accurate for English prose.
"""

from __future__ import annotations
import hashlib
from pathlib import Path

_model = None          # lazy-loaded on first use
_CACHE: dict[str, list[float]] = {}   # in-process LRU to avoid re-embedding same text
_CACHE_MAX = 2000
EMBED_DIM = 384


def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def embed(text: str) -> list[float]:
    """Return 384-dim embedding for a single text string."""
    key = hashlib.md5(text.encode()).hexdigest()
    if key in _CACHE:
        return _CACHE[key]
    model = _get_model()
    vec = model.encode(text, normalize_embeddings=True).tolist()
    if len(_CACHE) >= _CACHE_MAX:
        _CACHE.pop(next(iter(_CACHE)))   # evict oldest
    _CACHE[key] = vec
    return vec


def embed_batch(texts: list[str]) -> list[list[float]]:
    """Embed a list of texts efficiently in one pass (skips cached items)."""
    need_idx, need_texts = [], []
    keys = [hashlib.md5(t.encode()).hexdigest() for t in texts]

    for i, (k, t) in enumerate(zip(keys, texts)):
        if k not in _CACHE:
            need_idx.append(i)
            need_texts.append(t)

    if need_texts:
        model = _get_model()
        vecs = model.encode(need_texts, normalize_embeddings=True, batch_size=64).tolist()
        for idx, vec in zip(need_idx, vecs):
            if len(_CACHE) >= _CACHE_MAX:
                _CACHE.pop(next(iter(_CACHE)))
            _CACHE[keys[idx]] = vec

    return [_CACHE[k] for k in keys]
