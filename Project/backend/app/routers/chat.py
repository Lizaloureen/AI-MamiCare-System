"""Chat endpoints driven by RAG."""

from datetime import datetime
from typing import List

from fastapi import APIRouter, HTTPException, Query

from ..db.mongo import get_database
from ..models.chat import ChatRequest, ChatResponse
from ..models.chat_schemas import ChatResponse as StructuredChatResponse
from ..models.chat_session import ChatMessage, ChatSessionSummary
from ..services.chat_service import generate_chat_response, generate_structured_chat_response
from ..services import chat_session_service

router = APIRouter(prefix="/chat")


@router.post("/ask", response_model=ChatResponse)
async def chat_ask(payload: ChatRequest) -> ChatResponse:
    """Process a chat message and optionally save to session."""
    import logging
    logger = logging.getLogger(__name__)
    
    # Debug logging
    logger.info(f"[CHAT] incoming text={payload.message!r}, lang={payload.language}, user_id={payload.user_id}")
    
    db = get_database()
    session_id = payload.session_id

    # Ensure a session exists so the orchestrator can use memory
    session_precreated = False
    if not session_id:
        session_id = await chat_session_service.create_session(
            db=db,
            user_id=payload.user_id,
            language=payload.language,
            first_message=payload.message,
        )
        session_precreated = True

    try:
        # Process the message using the new orchestrator
        response, analysis_data = await generate_chat_response(
            session_id=session_id,
            user_message=payload.message,
            language=payload.language,
            user_id=payload.user_id,
        )
        
        # Debug logging for response
        logger.info(f"[CHAT] response generated - risk_level={response.risk_level_text}, context_category={response.context_category}")
        logger.info(f"[CHAT] analysis_data={analysis_data}")
        
    except Exception as exc:
        logger.exception(f"[CHAT] generate_chat_response failed: {exc}", exc_info=exc)
        # Return a proper non-crisis technical error response
        safe_text = (
            "I'm sorry — I ran into a technical problem processing that. "
            "Your feelings still matter. Could you try sending it again?"
        )
        response = ChatResponse(
            bot_reply=safe_text,
            risk_level_text="LOW_RISK",
            escalation=False,
            sources=[],
            language=payload.language or "en",
            show_risk_badge=False,
            show_disclaimer=False,
            disclaimer_text=None,
            analysis={"error": str(exc), "intent": "technical_error"},
            context_category="Other",
            response_time_ms=0,
            session_id=session_id,
        )
        analysis_data = {"error": str(exc)}

    # Persist chat session history
    if session_precreated:
        # User message already captured in create_session
        assistant_msg = ChatMessage(
            role="assistant",
            content=response.bot_reply,
            timestamp=datetime.utcnow(),
            context_category=response.context_category,
            risk_level=response.risk_level_text,
        )
        await chat_session_service.append_messages(
            db=db,
            session_id=session_id,
            new_messages=[assistant_msg],
            risk_level=response.risk_level_text,
        )
    else:
        # Append both user and assistant messages to existing session
        user_msg = ChatMessage(
            role="user",
            content=payload.message,
            timestamp=datetime.utcnow(),
        )
        assistant_msg = ChatMessage(
            role="assistant",
            content=response.bot_reply,
            timestamp=datetime.utcnow(),
            context_category=response.context_category,
            risk_level=response.risk_level_text,
        )

        await chat_session_service.append_messages(
            db=db,
            session_id=session_id,
            new_messages=[user_msg, assistant_msg],
            risk_level=response.risk_level_text,
        )

    # Add session_id to response
    response.session_id = session_id

    return response


@router.post("/v2", response_model=ChatResponse)
async def chat_v2(payload: ChatRequest) -> ChatResponse:
    """
    Legacy chat endpoint - now wraps /chat/ask for consistency.
    
    Features:
    - Multilingual support (EN/SW/KI) via Masakhane translation
    - Out-of-scope detection and handling
    - Crisis detection across languages
    - Structured metadata for frontend insights
    """
    # Simply delegate to chat_ask to unify the logic
    return await chat_ask(payload)


@router.get("/sessions", response_model=List[ChatSessionSummary])
async def list_sessions(
    user_id: str = Query(..., description="User ID")
) -> List[ChatSessionSummary]:
    """List all chat sessions for a user."""
    db = get_database()
    sessions = await chat_session_service.list_user_sessions(
        db=db,
        user_id=user_id,
        include_archived=False,
        limit=50
    )
    return sessions


@router.get("/sessions/{session_id}")
async def get_session(
    session_id: str,
    user_id: str = Query(..., description="User ID for authorization")
):
    """Retrieve a full chat session with all messages."""
    db = get_database()
    session = await chat_session_service.get_session(
        db=db,
        session_id=session_id,
        user_id=user_id
    )
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return session


@router.post("/sessions/new")
async def create_new_session(
    user_id: str = Query(..., description="User ID"),
    language: str = Query("en", description="Language code")
):
    """Create a new empty conversation session."""
    db = get_database()
    
    # Create a new session with a default first message
    session_id = await chat_session_service.create_session(
        db=db,
        user_id=user_id,
        language=language,
        first_message="New conversation",
        risk_level="Unknown"
    )
    
    # Retrieve the full session to return
    session = await chat_session_service.get_session(
        db=db,
        session_id=session_id,
        user_id=user_id
    )
    
    if not session:
        raise HTTPException(status_code=500, detail="Failed to create session")
    
    # Return as ChatSessionSummary format for frontend compatibility
    return {
        "id": session_id,
        "session_id": session_id,
        "title": session.title,
        "started_at": session.started_at.isoformat() if hasattr(session.started_at, 'isoformat') else str(session.started_at),
        "last_updated_at": session.last_updated_at.isoformat() if hasattr(session.last_updated_at, 'isoformat') else str(session.last_updated_at),
        "language": session.language,
        "last_risk_level": session.last_risk_level,
        "message_count": len(session.messages) if hasattr(session, 'messages') else 0
    }


@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: str,
    user_id: str = Query(..., description="User ID for authorization")
):
    """Delete a chat session (soft delete via archive)."""
    db = get_database()
    
    # Verify session belongs to user before deleting
    session = await chat_session_service.get_session(
        db=db,
        session_id=session_id,
        user_id=user_id
    )
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Archive the session
    success = await chat_session_service.archive_session(
        db=db,
        session_id=session_id,
        user_id=user_id
    )
    
    if not success:
        raise HTTPException(status_code=404, detail="Failed to delete session")
    
    return {"deleted": True, "success": True, "message": "Session deleted successfully"}


@router.get("/mood-history/{session_id}")
async def get_mood_history_by_session(
    session_id: str,
    days: int = Query(7, ge=1, le=90, description="Number of days to look back (1-90)"),
    user_id: str = Query(None, description="User ID for authorization (optional)")
):
    """
    Get mood history and trend analysis for a specific session.
    
    Returns sentiment scores, risk levels, and alerts for mental health tracking.
    """
    from ..services.mood_tracker import MoodTracker
    
    tracker = MoodTracker()
    
    try:
        mood_data = await tracker.get_mood_history(
            session_id=session_id,
            days=days,
            include_trend_analysis=True
        )
        
        return mood_data
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve mood history: {str(e)}"
        )


@router.get("/mood-history")
async def get_mood_history_by_user(
    user_id: str = Query(..., description="User ID to get mood history for"),
    days: int = Query(7, ge=1, le=90, description="Number of days to look back (1-90)"),
    session_scope: str = Query("all", description="Session scope: 'current', 'last3', or 'all'")
):
    """
    Get mood history and trend analysis for conversations by a user.
    
    Session scope options:
    - 'current': Only the current/latest session
    - 'last3': Last 3 sessions
    - 'all': All sessions (default)
    
    Returns sentiment scores, risk levels, and alerts for mental health tracking.
    """
    from ..services.mood_tracker import MoodTracker
    
    tracker = MoodTracker()
    
    try:
        mood_data = await tracker.get_mood_history_by_user(
            user_id=user_id,
            days=days,
            session_scope=session_scope,
            include_trend_analysis=True
        )
        
        return mood_data
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve mood history: {str(e)}"
        )
