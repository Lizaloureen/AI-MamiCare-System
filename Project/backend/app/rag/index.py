"""Build and manage FAISS index for maternal health knowledge base."""

from pathlib import Path
import json
from typing import List, Dict
import logging
import numpy as np
import faiss

from .downloader import build_corpus

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
INDEX_PATH = BASE_DIR / "maternal_knowledge_en.index"
META_PATH = BASE_DIR / "maternal_knowledge_meta.json"

CHUNK_SIZE = 1200  # characters
CHUNK_OVERLAP = 200


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> List[str]:
    """
    Split text into overlapping chunks for better retrieval.
    """
    chunks: List[str] = []
    start = 0
    n = len(text)
    
    while start < n:
        end = min(n, start + size)
        chunk = text[start:end].strip()
        
        if chunk:
            chunks.append(chunk)
            
        if end == n:
            break
            
        start = end - overlap
        
    return chunks


async def embed_texts(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings using the sentence transformer model.
    Uses local model to avoid external dependencies.
    """
    from sentence_transformers import SentenceTransformer
    
    # Use lightweight model that's already downloaded
    model = SentenceTransformer('all-MiniLM-L6-v2')
    embeddings = model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
    
    return embeddings.tolist()


async def build_index(force: bool = False) -> None:
    """
    Build FAISS index from downloaded corpus.
    
    Args:
        force: If True, rebuild even if index exists
    """
    if INDEX_PATH.exists() and META_PATH.exists() and not force:
        logger.info("[RAG] Existing maternal index found, skipping rebuild.")
        return

    logger.info("[RAG] Building maternal health knowledge index...")
    
    # Download and process corpus
    corpus = await build_corpus()
    if not corpus:
        logger.warning("[RAG] No corpus available, index will not be built.")
        return

    all_chunks: List[str] = []
    metadata: List[Dict] = []

    # Chunk all documents
    for doc in corpus:
        chunks = chunk_text(doc["text"])
        logger.info(f"[RAG] {doc['id']}: {len(chunks)} chunks")
        
        for i, chunk in enumerate(chunks):
            chunk_id = f"{doc['id']}::c{i}"
            all_chunks.append(chunk)
            metadata.append({
                "chunk_id": chunk_id,
                "source_id": doc["id"],
                "url": doc["url"],
                "title": doc["title"],
                "topic": doc["topic"],
                "text": chunk,
            })

    logger.info(f"[RAG] Total chunks: {len(all_chunks)}")

    # Generate embeddings
    logger.info("[RAG] Generating embeddings...")
    embeddings = await embed_texts(all_chunks)
    emb = np.array(embeddings).astype("float32")
    dim = emb.shape[1]

    logger.info(f"[RAG] Embedding dimension: {dim}")

    # Build FAISS index
    index = faiss.IndexFlatL2(dim)
    index.add(emb)

    # Save index and metadata
    faiss.write_index(index, str(INDEX_PATH))
    META_PATH.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    
    logger.info(f"[RAG] FAISS index saved: {INDEX_PATH}")
    logger.info(f"[RAG] Metadata saved: {META_PATH}")
    logger.info(f"[RAG] Index contains {index.ntotal} vectors")
