"""Pydantic models for screening endpoints."""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class EPDSQuestion(BaseModel):
    id: int
    text: str
    options: List[str]


class EPDSStartResponse(BaseModel):
    questions: List[EPDSQuestion]
    language: str = Field(default="en")


class EPDSSubmitRequest(BaseModel):
    user_id: Optional[str] = Field(default=None)
    responses: List[int] = Field(..., min_length=10, max_length=10)
    language: Optional[str] = Field(default="en")


class EPDSResultModel(BaseModel):
    user_id: str
    timestamp: datetime
    tool: str = "EPDS"
    total_score: int
    risk_level: str
    language: str = "en"
    feedback_message: Optional[str] = None

    @classmethod
    def from_mongo(cls, data: dict) -> "EPDSResultModel":
        cleaned = dict(data)
        cleaned.pop("_id", None)
        return cls(**cleaned)
