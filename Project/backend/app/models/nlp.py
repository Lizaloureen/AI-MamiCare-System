"""Pydantic models for NLP analysis endpoints."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class TextAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=1, description="User input to analyse.")
    user_id: Optional[str] = Field(default=None, description="Anonymous session identifier.")


class TextAnalysisResponse(BaseModel):
    intent: str
    sentiment: str
    symptoms: List[str]
    risk_level_text: str = Field(description="LOW_RISK/MODERATE_RISK/HIGH_RISK.")
