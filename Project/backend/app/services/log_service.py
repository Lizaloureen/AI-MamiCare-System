"""Persist interaction logs and provide lightweight conversation history access."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from ..db import get_collection

_COLLECTION_NAME = "interaction_logs"


async def log_interaction(
    *,
    user_id: str,
    user_message: str,
    user_message_original: Optional[str] = None,
    bot_reply: str,
    bot_reply_en: Optional[str] = None,
    risk_level_text: str,
    language: str,
    session_id: Optional[str] = None,
    context_category: Optional[str] = None,
    epds_score_if_any: Optional[int] = None,
    sources: Optional[List[str]] = None,
    channel: str = "web",
) -> None:
    """Store a single user/assistant turn in Mongo.

    Gracefully no-ops if the database is unavailable (useful for unit tests).
    """
    document = {
        "user_id": user_id,
        "session_id": session_id,
        "timestamp": datetime.now(tz=timezone.utc),
        "user_message": user_message,
        "user_message_original": user_message_original,
        "bot_reply": bot_reply,
        "bot_reply_en": bot_reply_en,
        "risk_level_text": risk_level_text,
        "language": language,
        "channel": channel,  # Track communication channel (web, whatsapp, etc.)
    }
    if context_category:
        document["context_category"] = context_category
    if epds_score_if_any is not None:
        document["epds_score_if_any"] = epds_score_if_any
    if sources:
        document["sources"] = sources

    try:
        collection = get_collection(_COLLECTION_NAME)
    except Exception:
        # During tests or local runs without Mongo, skip persistence quietly.
        return
    await collection.insert_one(document)


async def get_recent_interactions(session_id: str, limit: int = 5) -> List[dict]:
    """Return the most recent MATERNAL interactions for a session to build memory.
    
    CRITICAL: Only returns MATERNAL_MENTAL conversations.
    Excludes OUT_OF_SCOPE and DAILY_LIFE to prevent contamination.
    """
    if not session_id:
        return []

    try:
        collection = get_collection(_COLLECTION_NAME)
    except Exception:
        return []

    # Filter to MATERNAL messages only - exclude OUT_OF_SCOPE and SMALL_TALK (daily-life)
    query = {
        "session_id": session_id,
        "context_category": {"$nin": ["OUT_OF_SCOPE", "SMALL_TALK"]}
    }
    
    cursor = (
        collection.find(query)
        .sort("timestamp", -1)
        .limit(limit)
    )
    interactions: List[dict] = []
    async for item in cursor:
        # Drop Mongo internal id for cleaner downstream handling
        item.pop("_id", None)
        interactions.append(item)

    return list(reversed(interactions))
