"""Intent detector using trained ML models with heuristic fallback."""

from __future__ import annotations

import re
from typing import Dict, List

from ..services.model_loader import load_intent_model

_ML_MODEL = None
_ML_VECTORIZER = None


def _load_trained_model():
    """Lazy load trained ML model."""
    global _ML_MODEL, _ML_VECTORIZER
    if _ML_MODEL is None:
        _ML_MODEL, _ML_VECTORIZER = load_intent_model()
    return _ML_MODEL, _ML_VECTORIZER


class IntentDetector:
    def __init__(self) -> None:
        self._patterns: Dict[str, List[re.Pattern[str]]] = {
            "greeting": [re.compile(r"\bhi\b|\bhello\b|\bhey\b", re.IGNORECASE)],
            "expressing_overwhelm": [
                re.compile(r"\boverwhelmed\b|\btoo much\b|\bcan't cope\b", re.IGNORECASE),
                re.compile(r"\bstressed\b|\banxious\b", re.IGNORECASE),
            ],
            "seeking_information": [
                re.compile(r"\bwhat should i\b|\bhow do i\b", re.IGNORECASE),
                re.compile(r"\bneed advice\b|\bany tips\b", re.IGNORECASE),
            ],
            "sharing_positive": [
                re.compile(r"\b(i feel|feeling)\s+(happy|good|great|joyful)\b", re.IGNORECASE),
                re.compile(r"\b(am|i'm)\s+(happy|good|great|joyful)\b", re.IGNORECASE),
                re.compile(r"\b(am|i'm)\s+feeling\s+(happy|good|great|joyful)\b", re.IGNORECASE),
                re.compile(r"\b(grateful|thankful)\b", re.IGNORECASE),
                re.compile(r"\b(feeling|feel)\s+so\s+(happy|good|great)\b", re.IGNORECASE),
            ],
            "sharing_strength": [
                re.compile(r"\b(i feel|feeling)\s+(strong|confident|resilient)\b", re.IGNORECASE),
                re.compile(r"\b(am|i'm)\s+(strong|confident|capable|resilient)\b", re.IGNORECASE),
                re.compile(r"\b(am|i'm)\s+feeling\s+(strong|confident|capable)\b", re.IGNORECASE),
                re.compile(r"\bback on track\b|\bhandling things\b", re.IGNORECASE),
            ],
            "seeking_practical_support": [
                re.compile(r"\bplan\b|\bschedule\b|\broutine\b", re.IGNORECASE),
                re.compile(r"\bwho can help\b|\bhow can others\b", re.IGNORECASE),
            ],
            "checking_mood": [
                re.compile(r"\bepds\b|\bmood check\b|\bpostnatal depression\b", re.IGNORECASE),
            ],
            "expressing_distress": [
                re.compile(r"\bcan't sleep\b|\bcrying\b", re.IGNORECASE),
                re.compile(r"\bscared\b|\bpanic\b", re.IGNORECASE),
            ],
        }

    def _match_patterns(self, text: str) -> str | None:
        for intent, patterns in self._patterns.items():
            if any(pattern.search(text) for pattern in patterns):
                return intent
        return None

    def predict(self, text: str) -> str:
        """Predict intent using trained model or fallback to heuristics."""
        # Try trained ML model first
        model, vectorizer = _load_trained_model()
        heuristic_intent = self._match_patterns(text)
        if model is not None and vectorizer is not None:
            try:
                text_vec = vectorizer.transform([text])
                prediction = model.predict(text_vec)[0]
                if prediction == "general_support" and heuristic_intent:
                    return heuristic_intent
                if heuristic_intent in {"sharing_positive", "sharing_strength"} and prediction not in {
                    "sharing_positive",
                    "sharing_strength",
                }:
                    return heuristic_intent
                return prediction
            except Exception:
                # Fallback to heuristics if ML model fails
                pass
        
        # Fallback to heuristic patterns
        return heuristic_intent or "general_support"


intent_detector = IntentDetector()
