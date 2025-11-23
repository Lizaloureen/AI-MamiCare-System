"""Safety classification endpoint."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..ml.safety_classifier import safety_classifier

router = APIRouter(prefix="/safety")


class SafetyClassifyRequest(BaseModel):
    """Request model for safety classification."""
    text: str = Field(..., description="User message to classify")


class SafetyClassifyResponse(BaseModel):
    """Response model for safety classification."""
    language: str = Field(..., description="Detected language: en, sw, ki")
    intent: str = Field(..., description="Primary intent")
    all_intents: list[str] = Field(..., description="All detected intents")
    category: str = Field(..., description="Message category")
    risk_level: str = Field(..., description="Risk level: LOW_RISK, MODERATE_RISK, HIGH_RISK")
    needs_escalation: bool = Field(..., description="Whether immediate escalation needed")
    confidence: float = Field(..., description="Confidence score 0-1")


@router.post("/classify", response_model=SafetyClassifyResponse)
async def classify_message(payload: SafetyClassifyRequest) -> SafetyClassifyResponse:
    """
    Classify a message for safety, intent, and risk.
    
    Returns comprehensive classification including:
    - Language detection (en/sw/ki)
    - All detected intents
    - Primary intent (highest priority)
    - Category for routing
    - Risk level assessment
    - Escalation flag
    - Confidence score
    """
    if not payload.text or not payload.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    try:
        result = safety_classifier.classify(payload.text)
        
        return SafetyClassifyResponse(
            language=result.language,
            intent=result.intent,
            all_intents=result.all_intents,
            category=result.category,
            risk_level=result.risk_level,
            needs_escalation=result.needs_escalation,
            confidence=result.confidence
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Classification failed: {str(e)}")
