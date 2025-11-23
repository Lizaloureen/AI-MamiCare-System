"""Masakhane-backed translation helpers with safe fallbacks.

The translation layer is intentionally lightweight: it attempts to load
Masakhane MT checkpoints when available, but always provides deterministic
fallback mappings for tests and offline environments. All safety detection
runs on English text, so translation failures gracefully fall back to the
original text rather than blocking the pipeline.
"""

from __future__ import annotations

import logging
from functools import lru_cache
from typing import Callable, Optional

from ..i18n import ensure_language_code

logger = logging.getLogger(__name__)

try:
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer  # type: ignore
    import torch
except Exception:  # pragma: no cover - optional dependency
    AutoModelForSeq2SeqLM = None  # type: ignore
    AutoTokenizer = None  # type: ignore
    torch = None  # type: ignore


class TranslationError(Exception):
    """Raised when translation cannot proceed."""


# Lightweight phrase maps for deterministic tests and offline fallback
_SWAHILI_TO_ENGLISH = {
    "habari": "hello",
    "habari rafiki": "hello friend",
    "nina huzuni": "i am sad",
    "nahisi upweke": "i feel lonely",
    "nataka kujiua": "i want to kill myself",
}
_ENGLISH_TO_SWAHILI = {v: k for k, v in _SWAHILI_TO_ENGLISH.items()}

_KIKUYU_TO_ENGLISH = {
    "w\u0129 mwega": "hello",
    "nd\u0129 na k\u0129eha": "i am sad",
    "nd\u0129nd\u0129kire k\u0169hinywa": "i want to be hurt",
    "ngwenda g\u0169caria": "i want to cry",
    "ngwenda g\u0169cooka maitho": "i want to end my life",
}
_ENGLISH_TO_KIKUYU = {v: k for k, v in _KIKUYU_TO_ENGLISH.items()}

# Masakhane MT Model Identifiers
_MODEL_SW_EN = "masakhane/M2M100_418M_swa_en_rel"
_MODEL_KI_EN = "masakhane/fallback_en_ki_jw300"

# Crisis phrase keywords for safety validation during translation
_CRISIS_KEYWORDS = {
    "kill", "suicide", "self-harm", "cut", "hurt", "end it",
    "don't want", "worthless", "burden", "hopeless",
}

# Crisis phrases in native languages that MUST be detected
_CRISIS_PHRASES_NATIVE = {
    "sw": [
        "nataka kujiua",
        "nijiue",
        "najisikia kujiua", 
        "sitaki kuishi",
        "nimechoka na maisha",
        "sina matumaini",
        "nadhani ni bora nife"
    ],
    "ki": [
        "ndikwenda kwîhoyara",
        "ndî no njĩka ya gwĩtî", 
        "ndarĩ na kĩĩrĩgĩrĩro",
        "ngwenda gũcooka maitho"
    ]
}


def _build_model(model_name: str) -> Optional[Callable[[str], str]]:
    """Return a callable that translates using a seq2seq checkpoint.
    
    Returns None if model cannot be loaded (graceful degradation).
    """
    if AutoModelForSeq2SeqLM is None or AutoTokenizer is None or torch is None:
        logger.warning("Transformers not available - using dictionary fallback")
        return None
    
    try:
        logger.info(f"Loading Masakhane model: {model_name}")
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
        model.eval()
        logger.info(f"Successfully loaded {model_name}")
    except Exception as exc:
        logger.error(f"Failed to load model {model_name}: {exc}")
        return None

    def _translate(text: str) -> str:
        try:
            if not text.strip():
                return text
            inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
            with torch.no_grad():
                generated = model.generate(**inputs, max_length=256, num_beams=2)
            return tokenizer.decode(generated[0], skip_special_tokens=True)
        except Exception as exc:
            logger.error(f"Translation failed: {exc}")
            return text

    return _translate


@lru_cache(maxsize=1)
def _sw_to_en_model() -> Optional[Callable[[str], str]]:
    return _build_model(_MODEL_SW_EN)


@lru_cache(maxsize=1)
def _en_to_sw_model() -> Optional[Callable[[str], str]]:
    return _build_model(_MODEL_SW_EN)


@lru_cache(maxsize=1)
def _ki_to_en_model() -> Optional[Callable[[str], str]]:
    return _build_model(_MODEL_KI_EN)


@lru_cache(maxsize=1)
def _en_to_ki_model() -> Optional[Callable[[str], str]]:
    return _build_model(_MODEL_KI_EN)


def _has_crisis_keywords(text: str) -> bool:
    """Check if text contains crisis-related keywords for safety validation."""
    text_lower = text.lower()
    return any(kw in text_lower for kw in _CRISIS_KEYWORDS)


def detect_crisis_in_native_language(text: str, language: str) -> bool:
    """
    Detect crisis phrases in native language before translation.
    Critical for safety - must work regardless of translation quality.
    """
    if language not in _CRISIS_PHRASES_NATIVE:
        return False
    
    text_lower = text.lower()
    for phrase in _CRISIS_PHRASES_NATIVE[language]:
        if phrase in text_lower:
            logger.warning(f"Crisis phrase detected in {language}: {phrase}")
            return True
    
    return False


def translate_with_crisis_detection(text: str, source_language: str) -> tuple[str, bool]:
    """
    Translate to English with crisis detection.
    Returns (translated_text, crisis_detected_in_native).
    """
    lang = ensure_language_code(source_language)
    
    # Detect crisis in native language BEFORE translation
    crisis_in_native = detect_crisis_in_native_language(text, lang)
    
    # Translate to English
    translated = translate_to_english(text, lang)
    
    return translated, crisis_in_native


def translate_to_english(text: str, source_language: str) -> str:
    """Translate Swahili/Kikuyu into English using Masakhane checkpoints.
    
    CRITICAL: Runs before NLP, safety, and RAG.
    Must preserve crisis keywords and emotional meaning.
    Falls back gracefully to dictionary mappings if model unavailable.
    """
    lang = ensure_language_code(source_language)
    if not text.strip():
        return text
    if lang == "en":
        return text

    is_crisis = _has_crisis_keywords(text)
    translated = text
    
    try:
        if lang == "sw":
            model = _sw_to_en_model()
            if model:
                translated = model(text)
        elif lang == "ki":
            model = _ki_to_en_model()
            if model:
                translated = model(text)
    except Exception:
        pass
    
    # Dictionary fallback if translation failed
    if translated == text:
        if lang == "sw":
            translated = _SWAHILI_TO_ENGLISH.get(text.lower(), text)
        elif lang == "ki":
            translated = _KIKUYU_TO_ENGLISH.get(text.lower(), text)
    
    # SAFETY: Preserve original if crisis keywords were lost in translation
    if is_crisis and not _has_crisis_keywords(translated):
        logger.warning(f"Crisis keywords lost in {lang}→en translation. Preserving original.")
        return text
    
    logger.debug(f"Translated {lang}→en: {text[:50]}... -> {translated[:50]}...")
    return translated


def translate_from_english(text: str, target_language: str) -> str:
    """Translate English into Swahili/Kikuyu using Masakhane checkpoints.
    
    CRITICAL: Runs after templates and all NLP/safety processing.
    Must preserve structure, emotion, and crisis warnings.
    """
    lang = ensure_language_code(target_language)
    if not text.strip():
        return text
    if lang == "en":
        return text

    is_crisis = _has_crisis_keywords(text)
    translated = text
    
    try:
        if lang == "sw":
            model = _en_to_sw_model()
            if model:
                translated = model(text)
        elif lang == "ki":
            model = _en_to_ki_model()
            if model:
                translated = model(text)
    except Exception:
        pass
    
    # Dictionary fallback if translation failed
    if translated == text:
        if lang == "sw":
            translated = _ENGLISH_TO_SWAHILI.get(text.lower(), text)
        elif lang == "ki":
            translated = _ENGLISH_TO_KIKUYU.get(text.lower(), text)
    
    # SAFETY: Preserve English if crisis keywords were lost in translation
    if is_crisis and not _has_crisis_keywords(translated):
        logger.warning(f"Crisis keywords lost in en→{lang} translation. Preserving English for safety.")
        return text
    
    logger.debug(f"Translated en→{lang}: {text[:50]}... -> {translated[:50]}...")
    return translated
