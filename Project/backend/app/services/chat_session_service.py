"""Service for managing chat sessions.

Handles creation, retrieval, and updates of persistent chat sessions per user.
"""

from datetime import datetime
from typing import List, Optional
from bson import ObjectId
from pymongo.database import Database

from ..models.chat_session import (
    ChatMessage,
    ChatSessionModel,
    ChatSessionSummary,
    RiskLevel,
)


def generate_title_from_message(message: str, max_length: int = 60) -> str:
    """Generate a session title from the first user message.
    
    Args:
        message: First user message
        max_length: Maximum title length (default 60)
        
    Returns:
        Generated title, truncated with "…" if needed
    """
    if not message or not message.strip():
        return "Check-in"
    
    # Clean and truncate
    cleaned = message.strip()
    
    if len(cleaned) <= max_length:
        return cleaned
    
    # Truncate and add ellipsis
    return cleaned[:max_length].rsplit(' ', 1)[0] + "…"


async def create_session(
    db: Database,
    user_id: str,
    language: str,
    first_message: str,
    risk_level: Optional[RiskLevel] = None
) -> str:
    """Create a new chat session with the first user message.
    
    Args:
        db: MongoDB database instance
        user_id: User ID who owns the session
        language: Language code for the session
        first_message: First user message content
        risk_level: Optional risk level for the first message
        
    Returns:
        Session ID (string representation of ObjectId)
    """
    # Generate title from first message
    title = generate_title_from_message(first_message)
    
    # Create first message
    first_msg = ChatMessage(
        role="user",
        content=first_message,
        timestamp=datetime.utcnow(),
        risk_level=risk_level
    )
    
    # Create session document
    session = ChatSessionModel(
        user_id=user_id,
        title=title,
        started_at=datetime.utcnow(),
        last_updated_at=datetime.utcnow(),
        language=language,
        last_risk_level=risk_level or "Unknown",
        messages=[first_msg],
        archived=False
    )
    
    # Insert into database
    result = await db.chat_sessions.insert_one(session.model_dump())
    
    return str(result.inserted_id)


async def append_messages(
    db: Database,
    session_id: str,
    new_messages: List[ChatMessage],
    risk_level: Optional[RiskLevel] = None
) -> bool:
    """Append new messages to an existing session.
    
    Args:
        db: MongoDB database instance
        session_id: Session ID to update
        new_messages: List of messages to append
        risk_level: Optional risk level to update
        
    Returns:
        True if successful, False otherwise
    """
    try:
        obj_id = ObjectId(session_id)
    except Exception:
        return False
    
    # Prepare update
    update_doc = {
        "$push": {
            "messages": {
                "$each": [msg.model_dump() for msg in new_messages]
            }
        },
        "$set": {
            "last_updated_at": datetime.utcnow()
        }
    }
    
    # Update risk level if provided
    if risk_level:
        update_doc["$set"]["last_risk_level"] = risk_level
    
    # Execute update
    result = await db.chat_sessions.update_one(
        {"_id": obj_id},
        update_doc
    )
    
    return result.modified_count > 0


async def get_session(
    db: Database,
    session_id: str,
    user_id: str
) -> Optional[ChatSessionModel]:
    """Retrieve a full chat session by ID.
    
    Args:
        db: MongoDB database instance
        session_id: Session ID to retrieve
        user_id: User ID for authorization check
        
    Returns:
        ChatSessionModel if found and authorized, None otherwise
    """
    try:
        obj_id = ObjectId(session_id)
    except Exception:
        return None
    
    # Find session and verify ownership
    doc = await db.chat_sessions.find_one({
        "_id": obj_id,
        "user_id": user_id
    })
    
    if not doc:
        return None
    
    return ChatSessionModel.from_mongo(doc)


async def list_user_sessions(
    db: Database,
    user_id: str,
    include_archived: bool = False,
    limit: int = 50
) -> List[ChatSessionSummary]:
    """List all sessions for a user.
    
    Args:
        db: MongoDB database instance
        user_id: User ID to list sessions for
        include_archived: Whether to include archived sessions
        limit: Maximum number of sessions to return
        
    Returns:
        List of ChatSessionSummary objects, sorted by last_updated_at descending
    """
    # Build query
    query = {"user_id": user_id}
    if not include_archived:
        query["archived"] = False
    
    # Find sessions
    cursor = db.chat_sessions.find(query).sort(
        "last_updated_at", -1
    ).limit(limit)
    
    summaries = []
    async for doc in cursor:
        summaries.append(ChatSessionSummary(
            id=str(doc["_id"]),
            title=doc.get("title", "Check-in"),
            started_at=doc.get("started_at", datetime.utcnow()),
            last_updated_at=doc.get("last_updated_at", datetime.utcnow()),
            language=doc.get("language", "en"),
            last_risk_level=doc.get("last_risk_level", "Unknown"),
            message_count=len(doc.get("messages", []))
        ))
    
    return summaries


async def archive_session(
    db: Database,
    session_id: str,
    user_id: str
) -> bool:
    """Archive a chat session.
    
    Args:
        db: MongoDB database instance
        session_id: Session ID to archive
        user_id: User ID for authorization check
        
    Returns:
        True if successful, False otherwise
    """
    try:
        obj_id = ObjectId(session_id)
    except Exception:
        return False
    
    result = await db.chat_sessions.update_one(
        {"_id": obj_id, "user_id": user_id},
        {"$set": {"archived": True}}
    )
    
    return result.modified_count > 0
