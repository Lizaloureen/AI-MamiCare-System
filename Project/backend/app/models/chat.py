"""Models for chat endpoint."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    user_id: Optional[str] = Field(default=None, description="Anonymous session identifier.")
    message: str = Field(..., min_length=1, description="User chat message.")
    language: Optional[str] = Field(default="en", description="Conversation language code (en, sw, ki).")
    session_id: Optional[str] = Field(default=None, description="Optional chat session ID to continue existing conversation.")


class ChatResponse(BaseModel):
    bot_reply: str
    raw_english_reply: Optional[str] = Field(
        default=None,
        description="Untranslated English reply when output is localized.",
    )
    risk_level_text: str
    escalation: bool
    sources: List[str] = Field(default_factory=list)
    language: str = Field(default="en")
    show_risk_badge: bool = Field(default=False)
    show_disclaimer: bool = Field(default=False)
    disclaimer_text: Optional[str] = Field(default=None)
    analysis: Optional[Dict[str, Any]] = Field(
        default=None,
        description="NLP metadata such as intent, sentiment, symptoms, and risk level.",
    )
    context_category: Optional[str] = Field(
        default=None,
        description="Context category: GREETING, CRISIS, EMOTIONAL, or INFORMATIONAL.",
    )
    response_time_ms: Optional[int] = Field(
        default=None,
        description="Response generation time in milliseconds.",
    )
    session_id: Optional[str] = Field(
        default=None,
        description="Chat session ID for this conversation.",
    )
    urgency_level: Optional[str] = Field(
        default=None,
        description="Symptom urgency level: URGENT, SOON, MONITOR, or NONE.",
    )
    urgency_guidance: Optional[str] = Field(
        default=None,
        description="Guidance message for detected symptom urgency.",
    )
    follow_up_question: Optional[str] = Field(
        default=None,
        description="Personalized follow-up question based on conversation context.",
    )
    mood_status: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Quick mood check status with trends and alerts.",
    )
