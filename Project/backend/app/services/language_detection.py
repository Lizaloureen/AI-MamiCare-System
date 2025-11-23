"""
Simple language detection for WhatsApp messages.

Auto-detects Swahili, Kikuyu, and English based on keyword patterns.
Optimized for maternal mental health domain.
"""

import re
from typing import Literal

LanguageCode = Literal["en", "sw", "ki"]


# Swahili indicators (common words and maternal health terms)
SWAHILI_INDICATORS = {
    # Common Swahili words
    "nina", "sina", "niko", "siko", "nataka", "sitaki", "nini", "vipi", 
    "sana", "kidogo", "kubwa", "ndogo", "mimi", "wewe", "yeye", "sisi",
    "nyinyi", "wao", "hivi", "vile", "hapa", "pale", "kule", "wakati",
    "leo", "jana", "kesho", "wiki", "mwezi", "mwaka", "asubuhi", "jioni",
    "usiku", "kila", "zaidi", "chini", "juu", "mbele", "nyuma", "kando",
    
    # Maternal health specific Swahili
    "mama", "mtoto", "mimba", "uzazi", "kujifungua", "hospitali", "daktari",
    "ugonjwa", "homa", "maumivu", "dawa", "chakula", "maziwa", "nyunyizo",
    "kuzaa", "kiharusi", "ujauzito", "mpango", "familia", "bwana", "mume",
    
    # Emotional/mental health Swahili
    "huzuni", "furaha", "hofu", "wasiwasi", "msongo", "usingizi", "ndoto",
    "mawazo", "akili", "moyo", "roho", "upendo", "chuki", "hasira",
    
    # Crisis indicators in Swahili
    "kujiua", "kuishi", "maisha", "kifo", "kufa", "umwa", "machozi",
    "haibu", "aibu", "fedha", "pesa", "shida", "tatizo", "matatizo"
}

# Kikuyu indicators (common words and maternal health terms)
KIKUYU_INDICATORS = {
    # Common Kikuyu words
    "ndi", "ndî", "ti", "tî", "ni", "nî", "wa", "wî", "no", "nô",
    "na", "nâ", "ma", "mâ", "kana", "kâna", "o", "ô", "aria", "acio",
    "ici", "iri", "ria", "cia", "kwa", "kwâ", "wa", "wâ",
    
    # Numbers and time in Kikuyu
    "imwe", "igiri", "itatu", "inya", "itano", "ithathatu", "mugwanja",
    "munana", "kenda", "ikumi", "ũmũthĩ", "ira", "rũciũ", "kiumia",
    
    # Maternal health specific Kikuyu
    "nyina", "mwana", "nda", "gũciara", "kĩhonge", "mũrũaru", "ndagĩtarĩ",
    "mũtego", "mũtumia", "mũndũrũme", "nyũmba", "mũciĩ", "gĩkwa",
    
    # Emotional/mental health Kikuyu  
    "kĩeha", "kĩnyũ", "gĩkeno", "wĩtigĩri", "kĩmako", "toro", "kĩroto",
    "meciiria", "ũtaana", "ngoro", "wendo", "rũthiũ", "marakara",
    
    # Crisis indicators in Kikuyu
    "kwîhoyara", "gũtũũra", "mũoyo", "gũkua", "gĩkuũ", "rũũru", "maithori"
}

# English indicators (focus on non-universal words that are clearly English)
ENGLISH_INDICATORS = {
    # English-specific articles, prepositions, auxiliaries
    "the", "and", "that", "have", "for", "not", "with", "you", "this", 
    "but", "his", "from", "they", "she", "her", "been", "than", "its",
    "who", "did", "yes", "get", "has", "him", "had", "let", "put", "too",
    "old", "any", "may", "say", "she", "use", "each", "our", "out", "day",
    "two", "way", "how", "its", "who", "oil", "sit", "set", "run", "eat",
    
    # Maternal health specific English
    "pregnancy", "pregnant", "baby", "birth", "delivery", "hospital", 
    "doctor", "nurse", "midwife", "medication", "breastfeeding", "formula",
    "checkup", "appointment", "ultrasound", "due", "contractions", "labor",
    "caesarean", "episiotomy", "epidural", "postpartum", "newborn",
    
    # Emotional/mental health English
    "feeling", "depression", "anxiety", "mood", "stress", "worried", 
    "tired", "exhausted", "overwhelmed", "sad", "happy", "angry", "scared",
    "sleep", "insomnia", "thoughts", "mind", "heart", "love", "hate",
    
    # Crisis indicators in English
    "suicide", "kill", "myself", "death", "die", "hurt", "pain", "crying"
}


def detect_language(text: str) -> LanguageCode:
    """
    Detect language of input text based on keyword patterns.
    
    Args:
        text: Input text to analyze
        
    Returns:
        Language code: 'en', 'sw', or 'ki'
    """
    if not text or not text.strip():
        return "en"
    
    # Normalize text for comparison
    normalized_text = text.lower().strip()
    
    # Remove punctuation and split into words
    words = re.findall(r'\b[a-zA-Zāēīōūâêîôûàèìòùäëïöüčřšž]+\b', normalized_text, re.UNICODE)
    
    if not words:
        return "en"
    
    # Count matches for each language
    swahili_matches = sum(1 for word in words if word in SWAHILI_INDICATORS)
    kikuyu_matches = sum(1 for word in words if word in KIKUYU_INDICATORS)
    english_matches = sum(1 for word in words if word in ENGLISH_INDICATORS)
    
    total_words = len(words)
    
    # Calculate match percentages
    swahili_ratio = swahili_matches / total_words if total_words > 0 else 0
    kikuyu_ratio = kikuyu_matches / total_words if total_words > 0 else 0
    english_ratio = english_matches / total_words if total_words > 0 else 0
    
    # Decision logic
    # For short messages (1-3 words), require higher confidence
    if total_words <= 3:
        threshold = 0.5  # Need at least 50% matches for short texts
    else:
        threshold = 0.2  # Lower threshold for longer texts
    
    # Check for specific crisis patterns first (high priority)
    crisis_patterns_sw = ["nataka kujiua", "sitaki kuishi", "nina huzuni sana"]
    crisis_patterns_ki = ["ndikwenda kwîhoyara", "ndingĩenda gũkua"]
    crisis_patterns_en = ["want to kill myself", "don't want to live", "kill myself"]
    
    for pattern in crisis_patterns_sw:
        if pattern in normalized_text:
            return "sw"
    
    for pattern in crisis_patterns_ki:
        if pattern in normalized_text:
            return "ki"
    
    for pattern in crisis_patterns_en:
        if pattern in normalized_text:
            return "en"
    
    # Standard detection based on word ratios
    if swahili_ratio >= threshold and swahili_ratio >= kikuyu_ratio and swahili_ratio >= english_ratio:
        return "sw"
    elif kikuyu_ratio >= threshold and kikuyu_ratio >= english_ratio:
        return "ki"
    elif english_ratio >= threshold:
        return "en"
    
    # Special cases for very short messages
    if total_words == 1:
        word = words[0]
        if word in SWAHILI_INDICATORS:
            return "sw"
        elif word in KIKUYU_INDICATORS:
            return "ki"
        elif word in ENGLISH_INDICATORS:
            return "en"
    
    # Default to English if no clear pattern emerges
    return "en"


def get_language_confidence(text: str) -> dict[LanguageCode, float]:
    """
    Get confidence scores for all supported languages.
    
    Args:
        text: Input text to analyze
        
    Returns:
        Dictionary with confidence scores for each language
    """
    if not text or not text.strip():
        return {"en": 1.0, "sw": 0.0, "ki": 0.0}
    
    normalized_text = text.lower().strip()
    words = re.findall(r'\b[a-zA-Zāēīōūâêîôûàèìòùäëïöüčřšž]+\b', normalized_text, re.UNICODE)
    
    if not words:
        return {"en": 1.0, "sw": 0.0, "ki": 0.0}
    
    total_words = len(words)
    
    swahili_matches = sum(1 for word in words if word in SWAHILI_INDICATORS)
    kikuyu_matches = sum(1 for word in words if word in KIKUYU_INDICATORS)
    english_matches = sum(1 for word in words if word in ENGLISH_INDICATORS)
    
    # Calculate raw ratios
    sw_ratio = swahili_matches / total_words
    ki_ratio = kikuyu_matches / total_words  
    en_ratio = english_matches / total_words
    
    # Normalize to sum to 1.0
    total_score = sw_ratio + ki_ratio + en_ratio
    if total_score > 0:
        return {
            "sw": sw_ratio / total_score,
            "ki": ki_ratio / total_score,
            "en": en_ratio / total_score
        }
    else:
        # No matches - default to English with high confidence
        return {"en": 0.9, "sw": 0.05, "ki": 0.05}


def is_likely_code_mixed(text: str, threshold: float = 0.3) -> bool:
    """
    Detect if text contains multiple languages (code-mixing).
    
    Args:
        text: Input text to analyze
        threshold: Minimum score for secondary language to consider code-mixed
        
    Returns:
        True if text appears to mix languages
    """
    confidence_scores = get_language_confidence(text)
    
    # Sort by confidence
    sorted_scores = sorted(confidence_scores.values(), reverse=True)
    
    # If second-highest score is above threshold, consider it code-mixed
    return len(sorted_scores) >= 2 and sorted_scores[1] >= threshold