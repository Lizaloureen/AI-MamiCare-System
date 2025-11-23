"""
Scope classifier for determining if user input is about maternal mental health
vs out-of-scope topics like travel, shopping, breakfast, job applications, etc.

Key Features:
- Distinguishes maternal mental health topics from general life questions
- Handles mixed contexts (e.g., "stressed about money during pregnancy" = IN scope)
- Provides clear classification for response routing
- Works with English text (post-translation)
"""

import logging
import re
from typing import List, Tuple, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class ScopeClassification:
    """Result of scope classification"""
    is_in_scope: bool
    category: str  # "maternal_mental_health", "out_of_scope", "mixed", "unclear"
    confidence: float  # 0.0 to 1.0
    detected_topics: List[str]
    reasoning: str

# Keywords that indicate maternal mental health topics (IN SCOPE)
MATERNAL_MENTAL_HEALTH_KEYWORDS = {
    # Pregnancy-related
    "pregnancy", "pregnant", "expecting", "baby", "fetus", "unborn",
    "trimester", "prenatal", "antenatal", "gestation",
    
    # Birth and postpartum
    "birth", "delivery", "labor", "labour", "postpartum", "postnatal",
    "breastfeeding", "nursing", "newborn", "infant",
    
    # Emotions and mental health
    "anxious", "worried", "scared", "frightened", "nervous",
    "sad", "depressed", "down", "low", "blue", "tearful",
    "lonely", "isolated", "alone", "overwhelmed", "exhausted",
    "hopeless", "helpless", "worthless", "guilty", "shame",
    "mood", "feelings", "emotions", "mental health",
    "stress", "stressed", "pressure", "burden",
    
    # Relationships and support
    "partner", "husband", "wife", "family", "mother", "father",
    "support", "help", "talk", "share", "understand",
    
    # Physical symptoms with emotional context
    "can't sleep", "insomnia", "tired", "energy", "appetite",
    "crying", "tears", "panic", "worry",
    
    # Crisis and self-harm
    "hurt myself", "kill myself", "suicide", "self-harm", "end it",
    "don't want to live", "better off dead", "no point",
    
    # Parenting concerns
    "motherhood", "parenting", "raising", "caring for baby",
    "maternal", "paternal", "bonding", "attachment"
}

# Keywords that indicate out-of-scope topics
# NOTE: Food, cooking, meals are NOT out-of-scope - they're daily maternal life
OUT_OF_SCOPE_KEYWORDS = {
    # Travel and logistics
    "travel", "trip", "vacation", "holiday", "flight", "hotel",
    "Dubai", "Paris", "London", "visa", "passport", "airport",
    "booking", "reservation", "itinerary", 
    
    # Shopping and purchases (non-baby related)
    "shopping mall", "buy clothes", "purchase fashion", "store", "online shopping",
    "shoes", "dress", "outfit", "fashion week",
    "price", "cost", "cheap", "expensive", "sale",
    
    # Work and career (non-pregnancy related)
    "job", "work", "career", "office", "meeting", "boss",
    "interview", "resume", "salary", "promotion",
    "deadline", "project", "colleague",
    
    # Education
    "school", "university", "college", "class", "exam",
    "homework", "study", "degree", "course", "teacher",
    
    # Technology
    "computer", "phone", "app", "software", "internet",
    "website", "download", "install", "update",
    
    # Entertainment
    "movie", "music", "game", "book", "TV", "show",
    "concert", "party", "fun", "entertainment",
    
    # General life admin
    "bank", "insurance", "taxes", "bills", "utilities",
    "car", "driving", "license", "repair",
    
    # Weather and environment
    "weather", "rain", "sun", "temperature", "hot", "cold",
}

# Context phrases that keep topics IN SCOPE even if out-of-scope keywords present
EMOTIONAL_CONTEXT_PHRASES = [
    "stressed about", "worried about", "anxious about", "upset about",
    "overwhelmed by", "can't handle", "struggling with", "difficult",
    "hard to", "makes me feel", "feeling", "emotional",
    "during pregnancy", "while pregnant", "after birth", "postpartum",
    "as a new mom", "as a mother", "with the baby"
]


class ScopeClassifier:
    """Classifier to determine if input is about maternal mental health"""
    
    def __init__(self):
        self.maternal_keywords = MATERNAL_MENTAL_HEALTH_KEYWORDS
        self.out_of_scope_keywords = OUT_OF_SCOPE_KEYWORDS
        self.emotional_context_phrases = EMOTIONAL_CONTEXT_PHRASES
    
    def classify_scope(self, text: str) -> ScopeClassification:
        """
        Classify if text is about maternal mental health or out-of-scope.
        
        Returns:
            ScopeClassification with detailed analysis
        """
        if not text or not text.strip():
            return ScopeClassification(
                is_in_scope=False,
                category="unclear",
                confidence=0.0,
                detected_topics=[],
                reasoning="Empty or whitespace-only input"
            )
        
        text_lower = text.lower()
        
        # Find maternal mental health keywords
        maternal_keywords_found = [
            kw for kw in self.maternal_keywords 
            if kw in text_lower
        ]
        
        # Find out-of-scope keywords  
        oos_keywords_found = [
            kw for kw in self.out_of_scope_keywords
            if kw in text_lower
        ]
        
        # Check for emotional context phrases
        has_emotional_context = any(
            phrase in text_lower 
            for phrase in self.emotional_context_phrases
        )
        
        # Classification logic
        if maternal_keywords_found and not oos_keywords_found:
            # Pure maternal mental health
            return ScopeClassification(
                is_in_scope=True,
                category="maternal_mental_health",
                confidence=0.9,
                detected_topics=maternal_keywords_found,
                reasoning=f"Contains maternal mental health keywords: {maternal_keywords_found}"
            )
        
        elif oos_keywords_found and not maternal_keywords_found:
            if has_emotional_context:
                # Out-of-scope topic but with emotional context
                return ScopeClassification(
                    is_in_scope=True,
                    category="mixed",
                    confidence=0.7,
                    detected_topics=oos_keywords_found + ["emotional_context"],
                    reasoning=f"Out-of-scope topics with emotional context: {oos_keywords_found}"
                )
            else:
                # Pure out-of-scope
                return ScopeClassification(
                    is_in_scope=False,
                    category="out_of_scope", 
                    confidence=0.8,
                    detected_topics=oos_keywords_found,
                    reasoning=f"Contains only out-of-scope keywords: {oos_keywords_found}"
                )
        
        elif maternal_keywords_found and oos_keywords_found:
            # Mixed topics - maternal mental health takes precedence
            return ScopeClassification(
                is_in_scope=True,
                category="mixed",
                confidence=0.8,
                detected_topics=maternal_keywords_found + oos_keywords_found,
                reasoning=f"Mixed topics, maternal mental health present: {maternal_keywords_found}"
            )
        
        else:
            # No clear keywords - check for emotional language
            emotional_indicators = [
                "feel", "feeling", "emotion", "mood", "mental",
                "help", "support", "talk", "share", "struggling"
            ]
            
            has_emotional_language = any(
                word in text_lower for word in emotional_indicators
            )
            
            if has_emotional_language:
                return ScopeClassification(
                    is_in_scope=True,
                    category="maternal_mental_health",
                    confidence=0.6,
                    detected_topics=["emotional_language"],
                    reasoning="Contains general emotional language"
                )
            else:
                return ScopeClassification(
                    is_in_scope=False,
                    category="unclear",
                    confidence=0.3,
                    detected_topics=[],
                    reasoning="No clear maternal mental health or emotional indicators"
                )
    
    def is_greeting(self, text: str) -> bool:
        """Check if text is a greeting"""
        greetings = [
            "hello", "hi", "hey", "good morning", "good afternoon", 
            "good evening", "how are you", "what's up", "greetings"
        ]
        text_lower = text.lower().strip()
        return any(greeting in text_lower for greeting in greetings)
    
    def is_small_talk(self, text: str) -> bool:
        """Check if text is small talk/casual conversation"""
        small_talk_patterns = [
            "what's your name", "who are you", "tell me about yourself",
            "what do you do", "how old are you", "where are you from",
            "tell me a joke", "what's the weather", "how's your day"
        ]
        text_lower = text.lower().strip()
        return any(pattern in text_lower for pattern in small_talk_patterns)


# Global classifier instance
scope_classifier = ScopeClassifier()


# Convenience functions
def classify_user_input_scope(text: str) -> ScopeClassification:
    """Classify if user input is about maternal mental health or out-of-scope"""
    return scope_classifier.classify_scope(text)


def is_maternal_mental_health_topic(text: str) -> bool:
    """Quick check if text is about maternal mental health"""
    classification = scope_classifier.classify_scope(text)
    return classification.is_in_scope


def get_scope_intent(text: str) -> str:
    """Get intent string for scope classification"""
    classification = scope_classifier.classify_scope(text)
    
    if scope_classifier.is_greeting(text):
        return "greeting"
    elif scope_classifier.is_small_talk(text):
        return "small_talk"
    elif not classification.is_in_scope:
        return "out_of_scope"
    elif classification.category == "mixed":
        return "mixed_context"
    else:
        return "maternal_support"