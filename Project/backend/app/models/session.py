"""Pydantic models for session management."""

from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

PregnancyStage = Literal["antenatal", "postnatal", "unknown"]


class SessionInitRequest(BaseModel):
    user_id: Optional[str] = Field(default=None, description="Existing anonymous user identifier.")
    language: Optional[str] = Field(default=None, description="Preferred language code, e.g. 'en'.")
    pregnancy_stage: Optional[PregnancyStage] = Field(default=None)


class SessionUpdateRequest(BaseModel):
    language: Optional[str] = None
    pregnancy_stage: Optional[PregnancyStage] = None


class SessionModel(BaseModel):
    user_id: str
    language: str = "en"
    pregnancy_stage: PregnancyStage = "unknown"
    created_at: datetime
    last_seen: datetime

    @classmethod
    def from_mongo(cls, data: dict) -> "SessionModel":
        cleaned = dict(data)
        cleaned.pop("_id", None)
        return cls(**cleaned)
