"""EPDS screening service."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from ..core.config import settings
from ..db import get_collection
from ..i18n import (
    ensure_language_code,
    translate_epds_option,
    translate_epds_question,
    translate_phrase,
)
from ..ml.epds_scoring import classify_epds_risk, score_epds
from ..models.screening import (
    EPDSQuestion,
    EPDSResultModel,
    EPDSStartResponse,
    EPDSSubmitRequest,
)
from .log_service import log_interaction

_COLLECTION_NAME = "screenings"
_RAW_QUESTIONS: Optional[List[Dict]] = None


def _questions_path() -> Path:
    return Path(settings.data_dir) / "epds_questions.json"


def _load_raw_questions() -> List[Dict]:
    global _RAW_QUESTIONS
    if _RAW_QUESTIONS is None:
        path = _questions_path()
        with path.open("r", encoding="utf-8") as handle:
            _RAW_QUESTIONS = json.load(handle)
    return _RAW_QUESTIONS


def get_epds_questions(language: str) -> EPDSStartResponse:
    lang = ensure_language_code(language)
    questions: List[EPDSQuestion] = []
    for raw in _load_raw_questions():
        question_id = raw["id"]
        translated_text = translate_epds_question(question_id, raw["text"], lang)
        translated_options = [
            translate_epds_option(question_id, idx, option, lang)
            for idx, option in enumerate(raw["options"])
        ]
        questions.append(
            EPDSQuestion(
                id=question_id,
                text=translated_text,
                options=translated_options,
            )
        )
    return EPDSStartResponse(questions=questions, language=lang)


async def evaluate_epds(payload: EPDSSubmitRequest) -> EPDSResultModel:
    lang = ensure_language_code(payload.language)
    responses = payload.responses
    total_score = score_epds(responses)
    risk_level = classify_epds_risk(total_score)
    now = datetime.now(tz=timezone.utc)
    user_id = payload.user_id or "anonymous"

    feedback_key = {
        "LOW": "epds_low_feedback",
        "MODERATE": "epds_moderate_feedback",
        "HIGH": "epds_high_feedback",
    }[risk_level]
    feedback_message = translate_phrase(feedback_key, lang)

    record = {
        "user_id": user_id,
        "timestamp": now,
        "tool": "EPDS",
        "total_score": total_score,
        "risk_level": risk_level,
        "language": lang,
        "feedback_message": feedback_message,
    }

    collection = get_collection(_COLLECTION_NAME)
    await collection.insert_one(record)

    await log_interaction(
        user_id=user_id,
        user_message="[EPDS] Screening completed",
        bot_reply=f"Score {total_score} ({risk_level})",
        risk_level_text=f"{risk_level}_RISK",
        language=lang,
        epds_score_if_any=total_score,
    )

    return EPDSResultModel(**record)
