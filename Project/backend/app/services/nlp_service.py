"""Aggregate NLP analysis components."""

from __future__ import annotations

from ..ml.entity_extractor import symptom_extractor
from ..ml.intent_model import intent_detector
from ..ml.risk_classifier import risk_classifier
from ..ml.sentiment_model import sentiment_analyzer
from ..ml.text_normalizer import normalise_text
from ..ml.safety_classifier import safety_classifier
from ..models.nlp import TextAnalysisResponse

# Simple greetings in multiple languages
_SIMPLE_GREETINGS = {
    "hi", "hello", "hey", "hola", "bonjour", "hallo", "yo", "yow",
    "habari", "jambo", "habari yako",  # Swahili
    "gũtũmĩrĩra", "wĩ",  # Gikuyu
    "sasa", "habari gani",
}

# Physical symptom keywords for intent detection
_SYMPTOM_KEYWORDS = {
    "headache": "headache",
    "migraine": "headache",
    "head": "headache",
    "pain": "pain",
    "stomach": "abdominal_pain",
    "abdomen": "abdominal_pain",
    "belly": "abdominal_pain",
    "cramp": "abdominal_pain",
    "cramping": "abdominal_pain",
    "fever": "fever",
    "chills": "fever",
    "temperature": "fever",
    "hot": "fever",
    "sick": "general_sickness",
    "nausea": "general_sickness",
    "vomit": "general_sickness",
    "vomiting": "general_sickness",
    "dizziness": "general_sickness",
    "dizzy": "general_sickness",
    "tired": "fatigue",
    "fatigue": "fatigue",
    "exhausted": "fatigue",
    "weakness": "general_sickness",
    "weak": "general_sickness",
}


def _is_simple_greeting(text: str) -> bool:
    """Check if text is a simple greeting (short, basic greetings only)."""
    normalized = text.lower().strip()
    word_count = len(normalized.split())
    
    # Must be 3 words or fewer
    if word_count > 3:
        return False
    
    # Check if any word matches a known greeting
    words = normalized.split()
    return any(word in _SIMPLE_GREETINGS for word in words)


def detect_symptom_intent(text: str) -> str:
    """Detect if text contains physical symptom keywords.
    
    Returns the symptom intent type (e.g., 'headache', 'fever', 'abdominal_pain')
    or an empty string if no symptom detected.
    """
    lowered = text.lower()
    for keyword, intent_type in _SYMPTOM_KEYWORDS.items():
        if keyword in lowered:
            return intent_type
    return ""


async def analyze_text(text: str, language: str = "en") -> TextAnalysisResponse:
    normalized = normalise_text(text)
    
    # Fast-path detection for simple greetings
    if _is_simple_greeting(text):
        return TextAnalysisResponse(
            intent="greeting",
            sentiment="neutral",
            symptoms=[],
            risk_level_text="LOW_RISK",
        )
    
    # Use unified safety classifier for comprehensive analysis
    safety_result = safety_classifier.classify(text)
    
    # Fallback to legacy classifiers for sentiment and symptoms
    sentiment = sentiment_analyzer.predict(normalized)
    symptoms = symptom_extractor.extract(normalized)
    
    # Use safety classifier results as primary
    intent = safety_result.intent
    risk_level = safety_result.risk_level
    
    # If old classifier detected more symptoms or higher risk, merge results
    old_risk = risk_classifier.assess(normalized, sentiment, symptoms)
    if old_risk == "HIGH_RISK" and risk_level != "HIGH_RISK":
        risk_level = "HIGH_RISK"
    
    return TextAnalysisResponse(
        intent=intent,
        sentiment=sentiment,
        symptoms=symptoms,
        risk_level_text=risk_level,
    )
