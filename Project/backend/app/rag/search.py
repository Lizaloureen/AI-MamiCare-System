"""Search the maternal health knowledge base using FAISS with advanced filtering.

Features:
- Multi-language support (en, sw, ki)
- Topic/stage/severity filtering
- Quality-based re-ranking
- Language fallback (try user language first, then English)
"""

import json
from pathlib import Path
from typing import List, Dict, Optional
import logging
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

from ..core.config import settings

logger = logging.getLogger(__name__)

# Cache for loaded indexes and metadata
_indexes: Dict[str, faiss.Index] = {}
_metadata: Dict[str, List[Dict]] = {}
_model: Optional[SentenceTransformer] = None


def get_embedding_model() -> SentenceTransformer:
    """Get or initialize the embedding model singleton."""
    global _model
    if _model is None:
        _model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
        logger.info("[RAG] Loaded embedding model")
    return _model


def load_index(language: str = "en"):
    """Load FAISS index and metadata for a specific language into memory.
    
    Args:
        language: Language code (en, sw, ki)
    """
    global _indexes, _metadata
    
    if language in _indexes:
        return  # Already loaded
    
    vector_dir = Path(settings.vector_store_dir)
    index_path = vector_dir / f"knowledge_base_{language}.index"
    meta_path = vector_dir / f"knowledge_base_{language}_meta.json"
    
    if not index_path.exists() or not meta_path.exists():
        logger.warning(f"[RAG] No index found for language '{language}' at {index_path}")
        return
    
    try:
        _indexes[language] = faiss.read_index(str(index_path))
        _metadata[language] = json.loads(meta_path.read_text(encoding="utf-8"))
        logger.info(f"[RAG] Loaded {language} index with {_indexes[language].ntotal} vectors")
    except Exception as exc:
        logger.error(f"[RAG] Failed to load {language} index: {exc}")


def embed_query(query: str) -> np.ndarray:
    """Generate embedding for search query."""
    model = get_embedding_model()
    embedding = model.encode([query], convert_to_numpy=True)
    return embedding[0]


def filter_chunks_by_criteria(
    chunks: List[Dict],
    topic: Optional[str] = None,
    stage: Optional[str] = None,
    min_quality: float = 0.0
) -> List[Dict]:
    """Filter chunks by topic, stage, and minimum quality score.
    
    Args:
        chunks: List of chunk dictionaries with metadata
        topic: Optional topic filter (anxiety, depression, breastfeeding, etc.)
        stage: Optional stage filter (pregnancy, postpartum, newborn, multi)
        min_quality: Minimum quality score threshold (0.0-1.0)
    
    Returns:
        Filtered list of chunks
    """
    filtered = []
    
    for chunk in chunks:
        # Quality filter
        if chunk.get("quality_score", 0.0) < min_quality:
            continue
        
        # Topic filter
        if topic:
            chunk_topics = chunk.get("topic", [])
            if isinstance(chunk_topics, str):
                chunk_topics = [chunk_topics]
            if topic not in chunk_topics and "general" not in chunk_topics:
                continue
        
        # Stage filter
        if stage:
            chunk_stage = chunk.get("stage", "multi")
            if chunk_stage != stage and chunk_stage != "multi":
                continue
        
        filtered.append(chunk)
    
    return filtered


def rerank_by_quality(chunks: List[Dict]) -> List[Dict]:
    """Re-rank chunks by combining similarity distance with quality score.
    
    Strategy: Lower distance = more similar (better)
              Higher quality_score = better source (WHO/CDC/NHS)
    
    Combined score = distance - (quality_score * 2.0)
    This gives quality a strong influence while preserving similarity ranking.
    """
    for chunk in chunks:
        distance = chunk.get("distance", 10.0)
        quality = chunk.get("quality_score", 0.5)
        chunk["combined_score"] = distance - (quality * 2.0)
    
    # Sort by combined score (lower is better)
    chunks.sort(key=lambda x: x.get("combined_score", 10.0))
    
    return chunks


async def query_knowledge_base(
    query: str,
    language: str = "en",
    k: int = 5,
    topic: Optional[str] = None,
    stage: Optional[str] = None,
    min_quality: float = 0.0
) -> List[Dict]:
    """Search the knowledge base with advanced filtering and quality re-ranking.
    
    Args:
        query: User's question or message
        language: Preferred language (en, sw, ki)
        k: Number of candidates to retrieve before filtering
        topic: Optional topic filter (anxiety, depression, breastfeeding, etc.)
        stage: Optional stage filter (pregnancy, postpartum, newborn)
        min_quality: Minimum quality score threshold (0.0-1.0)
    
    Returns:
        List of relevant chunks sorted by combined similarity + quality score
    """
    try:
        # Load index for requested language
        load_index(language)
        
        # Fallback to English if requested language not available
        if language not in _indexes:
            logger.info(f"[RAG] Language '{language}' not available, falling back to English")
            load_index("en")
            language = "en"
        
        if language not in _indexes or language not in _metadata:
            logger.error(f"[RAG] No index available for language '{language}'")
            return []
        
        index = _indexes[language]
        metadata = _metadata[language]
        
        # Generate query embedding
        emb = embed_query(query)
        vec = np.array([emb]).astype("float32")
        
        # Search index (retrieve more candidates for filtering)
        retrieval_k = min(k * 3, len(metadata))  # Get 3x candidates for filtering
        D, I = index.search(vec, retrieval_k)
        distances = D[0]
        idxs = I[0]
        
        # Collect results with metadata
        results: List[Dict] = []
        for idx, distance in zip(idxs, distances):
            if idx < 0 or idx >= len(metadata):
                continue
            
            chunk = metadata[idx].copy()
            chunk["distance"] = float(distance)
            results.append(chunk)
        
        # Apply filters
        if topic or stage or min_quality > 0.0:
            results = filter_chunks_by_criteria(results, topic=topic, stage=stage, min_quality=min_quality)
            logger.info(f"[RAG] Filtered to {len(results)} chunks (topic={topic}, stage={stage}, min_quality={min_quality})")
        
        # Re-rank by quality
        results = rerank_by_quality(results)
        
        # Return top k after filtering and re-ranking
        results = results[:k]
        
        if results:
            logger.info(f"[RAG] Returning {len(results)} chunks for query in language '{language}'")
        else:
            logger.info(f"[RAG] No results found for query in language '{language}'")
        
        return results
        
    except Exception as exc:
        logger.error(f"[RAG] Search failed: {exc}", exc_info=True)
        return []
