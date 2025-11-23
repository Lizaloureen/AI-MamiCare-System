"""
Structured schemas for chat responses with metadata.
Supports multilingual responses and comprehensive metadata tracking.
"""

from pydantic import BaseModel, Field
from typing import Optional, Literal, List
from datetime import datetime

# Risk levels for safety classification
RiskLevel = Literal["LOW_RISK", "MODERATE_RISK", "HIGH_RISK", "UNKNOWN"]

# Conversation categories for intent classification
ConversationCategory = Literal[
    "Greeting",      # Initial greetings, introductions
    "CheckIn",       # "I'm fine", "just tired", basic status
    "Support",       # Emotional/mental health support (not crisis)
    "Crisis",        # Self-harm, suicidal ideation, immediate danger
    "OutOfScope",    # Travel, shopping, breakfast, job questions, etc.
    "SmallTalk",     # "What's your name?", "Tell me a joke"
    "Other"          # Fallback category
]

# Supported languages using Masakhane translation
LanguageCode = Literal["en", "sw", "ki"]


class ChatMetadata(BaseModel):
    """Comprehensive metadata for chat interactions"""
    
    category: ConversationCategory = Field(
        ...,
        description="Primary conversation category"
    )
    
    mood: Optional[str] = Field(
        None,
        description="Detected mood from NLP analysis"
    )
    
    intent: Optional[str] = Field(
        None,
        description="Specific intent (e.g., 'low_energy', 'anxiety_pregnancy', 'out_of_scope', 'suicidal_ideation')"
    )
    
    risk_level: RiskLevel = Field(
        "UNKNOWN",
        description="Safety risk assessment"
    )
    
    language: LanguageCode = Field(
        "en",
        description="Response language (en=English, sw=Swahili, ki=Kikuyu)"
    )
    
    response_time_ms: Optional[float] = Field(
        None,
        description="Response generation time in milliseconds"
    )
    
    used_rag: bool = Field(
        False,
        description="Whether RAG knowledge was used in response"
    )
    
    sources: Optional[List[str]] = Field(
        None,
        description="RAG sources used (if any)"
    )
    
    confidence_score: Optional[float] = Field(
        None,
        description="Overall confidence in classification (0.0-1.0)"
    )
    
    translation_used: bool = Field(
        False,
        description="Whether Masakhane translation was applied"
    )
    
    session_id: Optional[str] = Field(
        None,
        description="Session identifier for conversation tracking"
    )


class ChatResponse(BaseModel):
    """Complete structured response with message and metadata"""
    
    message: str = Field(
        ...,
        description="Final reply message in user's requested language"
    )
    
    raw_message_en: Optional[str] = Field(
        None,
        description="Same message in English (for logging/debugging)"
    )
    
    metadata: ChatMetadata = Field(
        ...,
        description="Comprehensive metadata about the interaction"
    )
    
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Response timestamp"
    )


# Quick response for simple acknowledgments
class QuickResponse(BaseModel):
    """Lightweight response for simple interactions"""
    
    message: str
    category: ConversationCategory
    risk_level: RiskLevel = "LOW_RISK"
    language: LanguageCode = "en"


# Error response structure
class ChatErrorResponse(BaseModel):
    """Error response structure"""
    
    error: str = Field(..., description="Error message")
    error_code: str = Field(..., description="Error classification")
    fallback_message: str = Field(..., description="Safe fallback response")
    metadata: ChatMetadata = Field(..., description="Partial metadata if available")