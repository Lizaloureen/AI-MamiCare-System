"""Session management business logic."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from pymongo import ReturnDocument

from ..db import get_collection
from ..models.session import (
    SessionInitRequest,
    SessionModel,
    SessionUpdateRequest,
)

_COLLECTION_NAME = "sessions"


def _utcnow() -> datetime:
    return datetime.now(tz=timezone.utc)


async def get_or_create_session(payload: SessionInitRequest) -> SessionModel:
    """Return an existing session or create a new anonymous one."""
    sessions = get_collection(_COLLECTION_NAME)
    now = _utcnow()

    if payload.user_id:
        update_fields: dict[str, object] = {"last_seen": now}
        if payload.language:
            update_fields["language"] = payload.language
        if payload.pregnancy_stage:
            update_fields["pregnancy_stage"] = payload.pregnancy_stage

        existing = await sessions.find_one_and_update(
            {"user_id": payload.user_id},
            {"$set": update_fields},
            return_document=ReturnDocument.AFTER,
        )
        if existing:
            return SessionModel.from_mongo(existing)

    user_id = payload.user_id or str(uuid4())
    document = {
        "user_id": user_id,
        "language": payload.language or "en",
        "pregnancy_stage": payload.pregnancy_stage or "unknown",
        "created_at": now,
        "last_seen": now,
    }
    await sessions.insert_one(document)
    return SessionModel(**document)


async def update_session_metadata(user_id: str, payload: SessionUpdateRequest) -> Optional[SessionModel]:
    """Update a session's metadata and return the new record."""
    sessions = get_collection(_COLLECTION_NAME)
    now = _utcnow()
    update_fields: dict[str, object] = {"last_seen": now}

    if payload.language:
        update_fields["language"] = payload.language
    if payload.pregnancy_stage:
        update_fields["pregnancy_stage"] = payload.pregnancy_stage

    updated = await sessions.find_one_and_update(
        {"user_id": user_id},
        {"$set": update_fields},
        return_document=ReturnDocument.AFTER,
    )
    if not updated:
        return None
    return SessionModel.from_mongo(updated)
