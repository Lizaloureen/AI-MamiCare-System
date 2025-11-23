"""Pydantic models for chat session management.

Chat sessions store conversation history per user with automatic titles.
"""

from __future__ import annotations

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field

RiskLevel = Literal["LOW_RISK", "MODERATE_RISK", "HIGH_RISK", "Unknown"]
MessageRole = Literal["user", "assistant"]


class ChatMessage(BaseModel):
    """Individual message within a chat session."""
    
    role: MessageRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    context_category: Optional[str] = None
    risk_level: Optional[RiskLevel] = None


class ChatSessionModel(BaseModel):
    """Chat session document stored in MongoDB."""
    
    user_id: str = Field(..., description="User who owns this session")
    title: str = Field(..., description="Auto-generated title from first message")
    started_at: datetime = Field(default_factory=datetime.utcnow)
    last_updated_at: datetime = Field(default_factory=datetime.utcnow)
    language: str = Field(default="en", description="Language code for this session")
    last_risk_level: RiskLevel = Field(default="Unknown")
    messages: List[ChatMessage] = Field(default_factory=list)
    archived: bool = Field(default=False, description="Whether session is archived")
    
    @classmethod
    def from_mongo(cls, data: dict) -> "ChatSessionModel":
        """Convert MongoDB document to Pydantic model."""
        cleaned = dict(data)
        cleaned.pop("_id", None)
        return cls(**cleaned)


class ChatSessionSummary(BaseModel):
    """Summary of a chat session for list views."""
    
    id: str = Field(..., description="Session ID")
    title: str
    started_at: datetime
    last_updated_at: datetime
    language: str
    last_risk_level: RiskLevel
    message_count: int = Field(default=0)


class CreateSessionRequest(BaseModel):
    """Request to create a new chat session."""
    
    first_message: str = Field(..., description="First user message")
    language: str = Field(default="en")


class AppendMessagesRequest(BaseModel):
    """Request to append messages to an existing session."""
    
    session_id: str
    messages: List[ChatMessage]
    risk_level: Optional[RiskLevel] = None
