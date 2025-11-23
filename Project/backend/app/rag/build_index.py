"""Build FAISS knowledge base index for RAG responses with advanced features:
1. Document expansion (local_docs + extra_sources.txt + manifest sources)
2. Quality ranking (WHO/UNICEF/CDC prioritized)
3. Document classification (topic/stage/severity)
4. Embeddings cache (avoid recomputing identical chunks)
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

import faiss  # type: ignore
import requests
from bs4 import BeautifulSoup
from sentence_transformers import SentenceTransformer

from ..core.config import settings
from ..i18n import ensure_language_code
from .manifest import get_all_sources
from .classification import classify_and_score_document

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
CACHE_DIR = "cache"
LOCAL_DOCS_DIR = "local_docs"


# ========================
# EMBEDDINGS CACHE (Feature 4)
# ========================

def _compute_text_hash(text: str) -> str:
    """Compute SHA256 hash of text for cache key."""
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def load_embeddings_cache() -> Dict[str, List[float]]:
    """Load embeddings cache from JSON file."""
    cache_dir = Path(settings.knowledge_base_dir) / CACHE_DIR
    cache_file = cache_dir / "embeddings_cache.json"
    
    if not cache_file.exists():
        print("[build_index] no embeddings cache found; will build from scratch")
        return {}
    
    try:
        with open(cache_file, "r", encoding="utf-8") as f:
            cache = json.load(f)
        print(f"[build_index] loaded embeddings cache with {len(cache)} entries")
        return cache
    except Exception as exc:
        print(f"[build_index] failed to load embeddings cache: {exc}")
        return {}


def save_embeddings_cache(cache: Dict[str, List[float]]) -> None:
    """Save embeddings cache to JSON file."""
    cache_dir = Path(settings.knowledge_base_dir) / CACHE_DIR
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / "embeddings_cache.json"
    
    try:
        with open(cache_file, "w", encoding="utf-8") as f:
            json.dump(cache, f)
        print(f"[build_index] saved embeddings cache with {len(cache)} entries")
    except Exception as exc:
        print(f"[build_index] failed to save embeddings cache: {exc}")


# ========================
# HELPER FUNCTIONS
# ========================

def _sanitize_html(text: str) -> str:
    """Remove HTML tags and normalize whitespace."""
    cleaned = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", text)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _infer_language_from_filename(filename: str) -> str:
    """Infer language code from filename: _en, _sw, _ki, or default to en."""
    name_lower = filename.lower()
    if name_lower.endswith("_sw.txt") or "_sw_" in name_lower:
        return "sw"
    if name_lower.endswith("_ki.txt") or "_ki_" in name_lower:
        return "ki"
    return "en"


# ========================
# DOCUMENT LOADING (Feature 1)
# ========================

def load_local_documents() -> List[dict]:
    """Load all local documents from backend/app/data/knowledge_base/local_docs/.
    
    Scans for .txt, .html, .pdf files and infers language from filename.
    Returns:
        List of dicts with keys: source, text, language, origin="local_file"
    """
    local_docs_path = Path(settings.knowledge_base_dir) / LOCAL_DOCS_DIR
    local_docs = []
    
    if not local_docs_path.exists():
        print(f"[build_index] local_docs folder not found: {local_docs_path}")
        return local_docs
    
    # Load .txt files
    for file_path in local_docs_path.glob("*.txt"):
        try:
            text = file_path.read_text(encoding="utf-8")
            if text.strip():
                language = _infer_language_from_filename(file_path.name)
                local_docs.append({
                    "source": file_path.name,
                    "text": text,
                    "language": language,
                    "origin": "local_file",
                })
                print(f"[build_index] loaded local document: {file_path.name} (language: {language})")
        except Exception as exc:
            print(f"[build_index] error reading local document {file_path.name}: {exc}")
    
    # Load .html files
    for file_path in local_docs_path.glob("*.html"):
        try:
            html = file_path.read_text(encoding="utf-8")
            text = _sanitize_html(html)
            if text.strip():
                language = _infer_language_from_filename(file_path.name)
                local_docs.append({
                    "source": file_path.name,
                    "text": text,
                    "language": language,
                    "origin": "local_file",
                })
                print(f"[build_index] loaded local HTML: {file_path.name} (language: {language})")
        except Exception as exc:
            print(f"[build_index] error reading local HTML {file_path.name}: {exc}")
    
    print(f"[build_index] loaded {len(local_docs)} local documents from {local_docs_path}")
    return local_docs


def fetch_url_with_cache(url: str, force_download: bool = False) -> str | None:
    """Fetch URL with browser headers and smart caching.
    
    Strategy:
    1. Check text cache first
    2. If not cached or force_download, try fetching with browser User-Agent
    3. If fetch fails, fallback to old cache if available
    4. Return None only if no data available anywhere
    """
    cache_dir = Path(settings.knowledge_base_dir) / CACHE_DIR
    cache_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate cache filename from URL hash
    url_hash = hashlib.md5(url.encode('utf-8')).hexdigest()
    text_cache_path = cache_dir / f"{url_hash}.txt"
    raw_cache_path = cache_dir / f"{url_hash}.html"
    
    # Check text cache first
    if not force_download and text_cache_path.exists():
        try:
            cached_text = text_cache_path.read_text(encoding="utf-8")
            if cached_text.strip():
                print(f"[build_index] using cached text for {url[:60]}...")
                return cached_text
        except Exception as exc:
            print(f"[build_index] failed to read text cache for {url}: {exc}")
    
    # Try downloading with browser headers
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }
        resp = requests.get(url, timeout=20, headers=headers)
        resp.raise_for_status()
        
        # Save raw HTML
        raw_cache_path.write_text(resp.text, encoding="utf-8")
        
        # Extract and save text
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()
        text = " ".join(soup.get_text(separator=" ").split())
        
        if len(text) < 300:
            print(f"[build_index] warning: {url[:60]}... produced very little text ({len(text)} chars)")
            # Still cache it in case it's valid
        
        text_cache_path.write_text(text, encoding="utf-8")
        print(f"[build_index] downloaded and cached {url[:60]}...")
        return text
        
    except Exception as exc:
        print(f"[build_index] download failed for {url[:60]}...: {exc}")
        
        # Fallback to old cache
        if text_cache_path.exists():
            try:
                old_text = text_cache_path.read_text(encoding="utf-8")
                print(f"[build_index] using stale cache for {url[:60]}...")
                return old_text
            except Exception:
                pass
        
        # Try parsing raw HTML cache as last resort
        if raw_cache_path.exists():
            try:
                html = raw_cache_path.read_text(encoding="utf-8")
                soup = BeautifulSoup(html, "html.parser")
                for tag in soup(["script", "style", "noscript"]):
                    tag.decompose()
                text = " ".join(soup.get_text(separator=" ").split())
                if text.strip():
                    print(f"[build_index] recovered text from raw HTML cache for {url[:60]}...")
                    return text
            except Exception:
                pass
        
        return None


def load_manifest_sources(force_download: bool = False) -> List[dict]:
    """Load all sources from manifest (static + extra_sources.txt).
    
    Uses smart caching with browser headers and fallback to old cache.
    Returns:
        List of dicts with keys: source, text, language, origin, url, category
    """
    all_sources = get_all_sources()
    print(f"[build_index] loaded {len(all_sources)} sources from manifest (static + extra_sources.txt)")
    
    manifest_docs = []
    success_count = 0
    fail_count = 0
    
    for rag_source in all_sources:
        text = fetch_url_with_cache(rag_source.url, force_download=force_download)
        
        if text and text.strip():
            manifest_docs.append({
                "source": rag_source.id,
                "text": text,
                "language": rag_source.language,
                "origin": rag_source.origin,
                "url": rag_source.url,
                "category": rag_source.category,
            })
            success_count += 1
        else:
            fail_count += 1
    
    print(f"[build_index] manifest sources: {success_count} loaded, {fail_count} failed")
    return manifest_docs


def refresh_external_guidance(force_download: bool = False) -> None:
    """Force refresh of external guidance sources."""
    print(f"[refresh_external_guidance] refreshing sources (force_download={force_download})")
    load_manifest_sources(force_download=force_download)


# ========================
# CHUNKING & CLASSIFICATION
# ========================




def _split_into_chunks(text: str, max_length: int = 400) -> List[str]:
    """Split text into semantic chunks of roughly max_length characters."""
    paragraphs = [para.strip() for para in re.split(r"\n{2,}", text) if para.strip()]
    chunks: List[str] = []
    
    for para in paragraphs:
        if len(para) <= max_length:
            chunks.append(para)
        else:
            sentences = re.split(r"(?<=[.!?])\s+", para)
            buffer = ""
            for sentence in sentences:
                tentative = f"{buffer} {sentence}".strip()
                if len(tentative) > max_length and buffer:
                    chunks.append(buffer.strip())
                    buffer = sentence
                else:
                    buffer = tentative
            if buffer:
                chunks.append(buffer.strip())
    
    return chunks


def load_documents(force_download: bool = False) -> Dict[str, List[dict]]:
    """Load and process all documents with classification and quality scoring.
    
    Implements all 4 features:
    1. Document expansion: local_docs + manifest sources (static + extra_sources.txt)
    2. Quality ranking: classify_and_score_document() for each source
    3. Document classification: topic/stage/severity tags on every chunk
    4. Embeddings cache: loaded/saved in build_index()
    
    Returns:
        Dict[language, List[chunk]] where each chunk has:
        - id, source, content, origin, url (if applicable), category
        - quality_score, quality_label, topic, stage, severity (from classification)
    """
    documents: Dict[str, List[dict]] = defaultdict(list)
    all_source_docs: List[dict] = []
    
    # STEP 1: Load local documents (Feature 1a)
    print("[build_index] === STEP 1: Loading local documents ===")
    local_docs = load_local_documents()
    all_source_docs.extend(local_docs)
    print(f"[build_index] loaded {len(local_docs)} local documents")
    
    # STEP 2: Load manifest sources (Feature 1b)
    print("[build_index] === STEP 2: Loading manifest sources ===")
    manifest_docs = load_manifest_sources(force_download=force_download)
    all_source_docs.extend(manifest_docs)
    print(f"[build_index] loaded {len(manifest_docs)} manifest sources")
    
    # STEP 3: Classify and score all source documents (Features 2 & 3)
    if not all_source_docs:
        print("[build_index] WARNING: no documents loaded; index will be empty")
        return documents
    
    print(f"[build_index] === STEP 3: Classifying {len(all_source_docs)} source documents ===")
    for source_doc in all_source_docs:
        # Classify entire document
        classification = classify_and_score_document(source_doc["text"], source_doc)
        
        # Determine language
        language = source_doc.get("language", "en")
        if language not in ("en", "sw", "ki"):
            language = _infer_language_from_filename(source_doc.get("source", ""))
        
        # Split into chunks and propagate classification metadata
        chunks = _split_into_chunks(source_doc["text"])
        for idx, chunk_text in enumerate(chunks):
            documents[language].append({
                "id": f"{source_doc['source']}-{idx}",
                "source": source_doc["source"],
                "content": chunk_text,
                "origin": source_doc.get("origin", "unknown"),
                "url": source_doc.get("url", ""),
                "category": source_doc.get("category", "general"),
                # Classification metadata (Features 2 & 3)
                "quality_score": classification["quality_score"],
                "quality_label": classification["quality_label"],
                "topic": classification["topic"],
                "stage": classification["stage"],
                "severity": classification["severity"],
            })
    
    if not documents:
        print("[build_index] WARNING: no chunks produced after processing")
        return documents
    
    # Log summary with quality breakdown
    for lang, lang_docs in documents.items():
        high_quality = sum(1 for d in lang_docs if d["quality_label"] == "high")
        medium_quality = sum(1 for d in lang_docs if d["quality_label"] == "medium")
        low_quality = sum(1 for d in lang_docs if d["quality_label"] == "low")
        print(f"[build_index] {lang}: {len(lang_docs)} chunks "
              f"(high: {high_quality}, medium: {medium_quality}, low: {low_quality})")
    
    return documents


# ========================
# INDEX BUILDING WITH EMBEDDINGS CACHE
# ========================

def build_index(force_download: bool = False) -> None:
    """Build FAISS indexes with all 4 features integrated.
    
    Features:
    1. Document expansion: local_docs + manifest sources
    2. Quality ranking: all chunks tagged with quality_score/quality_label
    3. Document classification: all chunks tagged with topic/stage/severity
    4. Embeddings cache: avoid recomputing identical text chunks
    
    Args:
        force_download: If True, bypass cache and re-download all manifest sources
    """
    print("[build_index] ========================================")
    print("[build_index] Starting FAISS index build with advanced features")
    print("[build_index] ========================================")
    
    # Load embeddings cache (Feature 4)
    embeddings_cache = load_embeddings_cache()
    cache_hits = 0
    cache_misses = 0
    
    # Load all documents with classification (Features 1, 2, 3)
    documents_by_language = load_documents(force_download=force_download)
    
    if not documents_by_language:
        print("[build_index] ERROR: no documents to index; aborting")
        return
    
    # Initialize embedding model
    print(f"[build_index] === Loading embedding model: {MODEL_NAME} ===")
    model = SentenceTransformer(MODEL_NAME)
    
    vector_dir = Path(settings.vector_store_dir)
    vector_dir.mkdir(parents=True, exist_ok=True)
    
    # Build separate index for each language
    for language, language_docs in documents_by_language.items():
        print(f"[build_index] === Building index for language: {language} ===")
        
        texts = [doc["content"] for doc in language_docs]
        embeddings_list = []
        
        # Compute embeddings with cache (Feature 4)
        for text in texts:
            text_hash = _compute_text_hash(text)
            
            if text_hash in embeddings_cache:
                embeddings_list.append(embeddings_cache[text_hash])
                cache_hits += 1
            else:
                embedding = model.encode(text, convert_to_numpy=True).tolist()
                embeddings_cache[text_hash] = embedding
                embeddings_list.append(embedding)
                cache_misses += 1
        
        # Convert to numpy array for FAISS
        import numpy as np
        embeddings = np.array(embeddings_list, dtype="float32")
        
        # Build FAISS index
        dimension = embeddings.shape[1]
        index = faiss.IndexFlatL2(dimension)
        index.add(embeddings)
        
        # Save index and metadata
        index_path = vector_dir / f"knowledge_base_{language}.index"
        metadata_path = vector_dir / f"knowledge_base_{language}_meta.json"
        
        faiss.write_index(index, str(index_path))
        metadata_path.write_text(json.dumps(language_docs, indent=2), encoding="utf-8")
        
        print(f"[build_index] wrote {language} index with {len(language_docs)} chunks to {index_path}")
    
    # Save updated embeddings cache (Feature 4)
    save_embeddings_cache(embeddings_cache)
    print(f"[build_index] embeddings cache: {cache_hits} hits, {cache_misses} misses")
    
    print("[build_index] ========================================")
    print("[build_index] FAISS index build complete!")
    print("[build_index] ========================================")


if __name__ == "__main__":
    build_index()
