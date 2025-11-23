"""
Source status cache manager for RAG downloader.

Tracks which URLs are working, dead, or require manual snapshots.
Prevents repeated attempts to fetch broken sources.
"""

import json
from pathlib import Path
from typing import Literal
import logging

logger = logging.getLogger(__name__)

StatusType = Literal["ok", "dead", "requires_manual_snapshot", "blocked", "unknown"]

STATUS_FILE = Path(__file__).resolve().parent.parent / "data" / "source_status.json"


def _load_status_cache() -> dict:
    """Load source status cache from JSON file."""
    if not STATUS_FILE.exists():
        return {"sources": {}}
    
    try:
        with STATUS_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
            return data if "sources" in data else {"sources": {}}
    except Exception as e:
        logger.warning(f"[status_cache] Failed to load {STATUS_FILE}: {e}")
        return {"sources": {}}


def _save_status_cache(cache: dict) -> None:
    """Save source status cache to JSON file."""
    try:
        STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with STATUS_FILE.open("w", encoding="utf-8") as f:
            json.dump(cache, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.warning(f"[status_cache] Failed to save {STATUS_FILE}: {e}")


def get_source_status(url: str) -> StatusType:
    """
    Get the cached status of a source URL.
    
    Returns:
        "ok" - URL works
        "dead" - URL returns 404/410 (permanently gone)
        "requires_manual_snapshot" - URL blocks scraping (403/429)
        "blocked" - Too many failures
        "unknown" - Not yet tested
    """
    cache = _load_status_cache()
    return cache["sources"].get(url, "unknown")


def set_source_status(url: str, status: StatusType) -> None:
    """
    Set the status of a source URL and persist to cache.
    
    Args:
        url: The source URL
        status: The new status
    """
    cache = _load_status_cache()
    cache["sources"][url] = status
    _save_status_cache(cache)
    logger.info(f"[status_cache] {url} -> {status}")


def get_status_summary() -> dict:
    """
    Get a summary of all source statuses.
    
    Returns:
        Dict with counts: {"ok": 10, "dead": 5, "requires_manual_snapshot": 3, "total": 51, ...}
    """
    cache = _load_status_cache()
    summary = {"ok": 0, "dead": 0, "requires_manual_snapshot": 0, "blocked": 0, "unknown": 0}
    
    for status in cache["sources"].values():
        if status in summary:
            summary[status] += 1
    
    summary["total"] = len(cache["sources"])
    return summary


def clear_status_cache() -> None:
    """Clear all cached source statuses (for testing or reset)."""
    _save_status_cache({"sources": {}})
    logger.info("[status_cache] Cleared all source statuses")
