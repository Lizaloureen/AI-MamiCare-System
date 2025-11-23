"""Download and cache maternal health content from authoritative sources."""

from pathlib import Path
from typing import Optional, List, Dict
import httpx
from bs4 import BeautifulSoup
import logging

from .manifest import get_all_sources, RagSource
from .source_status import get_source_status, set_source_status, get_status_summary
from .local_docs_loader import load_local_docs

logger = logging.getLogger(__name__)

# Minimum text length to include in corpus (500 chars)
MIN_TEXT_LENGTH = 500

SOURCES = get_all_sources()

BASE_DIR = Path(__file__).resolve().parent
CACHE_DIR = BASE_DIR / "cache"
TEXT_DIR = BASE_DIR / "texts"

CACHE_DIR.mkdir(parents=True, exist_ok=True)
TEXT_DIR.mkdir(parents=True, exist_ok=True)

USER_AGENT = "MamiCareRAG/1.0 (educational maternal health assistant)"


async def fetch_source(session: httpx.AsyncClient, src: RagSource) -> Optional[str]:
    """
    Fetch and extract text from a single source.
    Returns extracted text or None if failed.
    """
    # Check status cache first
    status = get_source_status(src.url)
    if status == "dead":
        logger.info(f"[RAG] Skipping {src.id} - marked as dead (404)")
        return None
    elif status == "requires_manual_snapshot":
        logger.info(f"[RAG] Skipping {src.id} - requires manual snapshot (403/blocked)")
        return None
    elif status == "blocked":
        logger.info(f"[RAG] Skipping {src.id} - blocked by site")
        return None
    
    cache_path = CACHE_DIR / f"{src.id}.html"
    text_path = TEXT_DIR / f"{src.id}.txt"

    # Use cached text if available
    if text_path.exists():
        text = text_path.read_text(encoding="utf-8")
        # Apply minimum length filter to cached text too
        if len(text) < MIN_TEXT_LENGTH:
            logger.warning(f"[RAG] Cached text for {src.id} too short ({len(text)} chars < {MIN_TEXT_LENGTH}), skipping")
            return None
        logger.info(f"[RAG] Using cached text for {src.id} ({len(text)} chars)")
        return text

    try:
        # Use cached HTML if available
        if cache_path.exists():
            html = cache_path.read_text(encoding="utf-8")
            logger.info(f"[RAG] Using cached HTML for {src.id}")
        else:
            # Download fresh content
            logger.info(f"[RAG] Downloading {src.id} from {src.url}")
            resp = await session.get(
                src.url,
                headers={"User-Agent": USER_AGENT},
                timeout=20.0,
                follow_redirects=True
            )
            
            if resp.status_code == 404:
                logger.warning(f"[RAG] {src.id} -> 404 Not Found, marking as dead")
                set_source_status(src.url, "dead")
                return None
            elif resp.status_code == 403:
                logger.warning(f"[RAG] {src.id} -> 403 Forbidden, marking as requires_manual_snapshot")
                set_source_status(src.url, "requires_manual_snapshot")
                return None
            elif resp.status_code != 200:
                logger.warning(f"[RAG] {src.id} -> HTTP {resp.status_code}, skipping")
                return None
                
            html = resp.text
            cache_path.write_text(html, encoding="utf-8")
            logger.info(f"[RAG] Cached HTML for {src.id}")
            
            # Mark as OK since we successfully downloaded it
            set_source_status(src.url, "ok")

        # Extract clean text
        soup = BeautifulSoup(html, "html.parser")
        
        # Remove unwanted elements
        for tag in soup(["script", "style", "noscript", "header", "footer", "nav", "aside"]):
            tag.decompose()
        
        # Get text and clean whitespace
        text = " ".join(soup.get_text(separator=" ").split())
        
        if not text or len(text) < MIN_TEXT_LENGTH:
            logger.warning(f"[RAG] Text for {src.id} too short ({len(text)} chars < {MIN_TEXT_LENGTH}), skipping")
            return None

        # Cache the extracted text
        text_path.write_text(text, encoding="utf-8")
        logger.info(f"[RAG] Extracted text for {src.id} ({len(text)} chars)")
        return text

    except httpx.TimeoutException:
        logger.warning(f"[RAG] Timeout fetching {src.id} ({src.url})")
        return None
    except httpx.HTTPStatusError as exc:
        logger.warning(f"[RAG] HTTP error for {src.id}: {exc}")
        return None
    except Exception as exc:
        logger.warning(f"[RAG] Error fetching {src.id} ({src.url}): {exc}")
        return None


async def build_corpus() -> List[Dict]:
    """
    Download and extract text from all sources.
    Returns list of dicts: {id, url, title, topic, text}
    """
    import asyncio

    docs: List[Dict] = []
    
    # Try to download from web sources
    async with httpx.AsyncClient(follow_redirects=True) as client:
        tasks = [fetch_source(client, src) for src in SOURCES]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    web_loaded = 0
    for src, result in zip(SOURCES, results):
        if isinstance(result, Exception):
            logger.warning(f"[RAG] Exception for {src.id}: {result}")
            continue
            
        if not result:
            continue
            
        docs.append({
            "id": src.id,
            "url": src.url,
            "title": src.title,
            "topic": src.topic,
            "text": result,
        })
        web_loaded += 1

    # Load local docs (manual snapshots for blocked sites)
    local_docs = load_local_docs()
    docs.extend(local_docs)
    
    # Get status summary for logging
    status_summary = get_status_summary()
    
    logger.info(
        f"[RAG] Corpus build complete: "
        f"web: {web_loaded}/{len(SOURCES)} loaded, "
        f"local: {len(local_docs)} docs, "
        f"total: {len(docs)} docs | "
        f"Status cache: {status_summary['ok']} ok, "
        f"{status_summary['dead']} dead, "
        f"{status_summary['requires_manual_snapshot']} need snapshot, "
        f"{status_summary['blocked']} blocked"
    )
    
    return docs
