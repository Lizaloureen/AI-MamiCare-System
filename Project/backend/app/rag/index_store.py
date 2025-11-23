"""Utilities for loading and querying the FAISS knowledge base."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import List, Optional, Tuple

import faiss  # type: ignore
from sentence_transformers import SentenceTransformer

from ..core.config import settings
from ..i18n import ensure_language_code

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Global cache for encoder and indexes
_encoder_cache: Optional[SentenceTransformer] = None
_index_cache: dict = {}
_metadata_cache: dict = {}


def _load_encoder() -> SentenceTransformer:
    """Load encoder with optimized caching (no LRU overhead)."""
    global _encoder_cache
    if _encoder_cache is None:
        _encoder_cache = SentenceTransformer(MODEL_NAME)
    return _encoder_cache


def _resolve_paths(language: str) -> Tuple[Path, Path]:
    vector_dir = Path(settings.vector_store_dir)
    index_path = vector_dir / f"knowledge_base_{language}.index"
    meta_path = vector_dir / f"knowledge_base_{language}_meta.json"
    if index_path.exists() and meta_path.exists():
        return index_path, meta_path
    if language != "en":
        return _resolve_paths("en")
    raise FileNotFoundError(
        f"Vector store for language '{language}' not found. "
        "Run `python -m backend.app.rag.build_index` to generate the indices."
    )


@lru_cache
def _load_index(language: str) -> faiss.IndexFlatL2:
    if language in _index_cache:
        return _index_cache[language]
    index_path, _ = _resolve_paths(language)
    idx = faiss.read_index(str(index_path))
    _index_cache[language] = idx
    return idx


@lru_cache
def _load_metadata(language: str) -> List[dict]:
    if language in _metadata_cache:
        return _metadata_cache[language]
    _, meta_path = _resolve_paths(language)
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    _metadata_cache[language] = meta
    return meta


def search(query: str, language: str, top_k: int = 3) -> List[Tuple[float, dict]]:
    lang = ensure_language_code(language)
    encoder = _load_encoder()
    index = _load_index(lang)
    metadata = _load_metadata(lang)

    query_vector = encoder.encode([query], convert_to_numpy=True)
    distances, indices = index.search(query_vector, top_k)
    results: List[Tuple[float, dict]] = []

    for distance, idx in zip(distances[0], indices[0]):
        if idx == -1:
            continue
        results.append((float(distance), metadata[idx]))
    return results
