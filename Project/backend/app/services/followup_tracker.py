"""
Lightweight conversation path tracking for follow-up questions.

Stores the last follow-up question asked in each session so the bot can
provide contextual acknowledgments when users answer.
"""

import re
from datetime import datetime, timezone
from typing import Dict, Optional
from ..db import get_database

# Short answer patterns (yes/no, simple affirmatives)
SHORT_ANSWER_RE = re.compile(r"^(yes|no|yeah|yep|nah|kidogo|ndiyo|la|sawa|ok|okay)$", re.I)


async def set_last_followup(session_id: str, followup: dict):
    """
    Store the last follow-up question asked in this session.
    
    Args:
        session_id: Session identifier
        followup: Dict containing question, type, emotion, language, timestamp
    """
    db =  get_database()
    await db.conversation_sessions.update_one(
        {"session_id": session_id},
        {"$set": {"last_followup": followup}},
        upsert=True
    )


async def get_last_followup(session_id: str) -> Optional[dict]:
    """
    Get the last follow-up question asked in this session.
    
    Args:
        session_id: Session identifier
        
    Returns:
        Follow-up dict or None if no follow-up was asked
    """
    db = get_database()
    session = await db.conversation_sessions.find_one({"session_id": session_id})
    return session.get("last_followup") if session else None


async def clear_last_followup(session_id: str):
    """
    Clear the stored follow-up question for this session.
    
    Args:
        session_id: Session identifier
    """
    db = get_database()
    await db.conversation_sessions.update_one(
        {"session_id": session_id},
        {"$unset": {"last_followup": ""}}
    )


def looks_like_answer(text: str, last_followup: Optional[dict]) -> bool:
    """
    Heuristic to detect if user's message is answering the last follow-up question.
    
    Args:
        text: User's message
        last_followup: Last follow-up question dict
        
    Returns:
        True if message appears to be an answer
    """
    if not last_followup:
        return False
    
    t = text.strip().lower()
    
    # Very short direct answers (6 words or less - increased threshold)
    if len(t.split()) <= 6:
        return True
    
    # Emotion words that indicate answering a "how are you feeling" type question
    emotion_indicators = [
        "depress", "sad", "hopeless", "down", "anxious", "worried", "fear", "scared",
        "overwhelm", "stress", "exhaust", "tired", "alone", "lonely", "isolated",
        "angry", "frustrate", "upset", "crying", "cry", "panic", "numb",
        "huzuni", "sikitiko", "wasiwasi", "hofu", "lemaa", "peke",
        "kũtinana", "kĩguoywo", "kwĩtia", "ũgwati", "ũritũ", "ngũrĩ"
    ]
    if any(word in t for word in emotion_indicators):
        return True
    
    # Duration-type questions (e.g., "How long have you been feeling this way?")
    if last_followup.get("type") == "duration":
        # Check for time words
        if re.search(r"\b(day|days|week|weeks|month|months|year|years|jani|mwezi|wiki|siku)\b", t, re.I):
            return True
        # Check for numbers
        if re.search(r"\b\d+\b", t):
            return True
    
    # Needs-type questions (e.g., "What support do you need?")
    if last_followup.get("type") == "needs":
        if re.search(r"\b(i need|i want|nataka|nahitaji|ndenda|ngũtaga)\b", t, re.I):
            return True
    
    # Trigger-type questions (e.g., "What made you feel this way?")
    if last_followup.get("type") == "trigger":
        if re.search(r"\b(because|when|after|since|it was|tangu|wakati|baada)\b", t, re.I):
            return True
    
    return False


def get_acknowledgment(followup_type: str, language: str = "en") -> str:
    """
    Get contextual acknowledgment based on follow-up type and language.
    
    Args:
        followup_type: Type of follow-up question (duration/trigger/needs/open/safety)
        language: Language code (en/sw/ki)
        
    Returns:
        Acknowledgment text
    """
    acknowledgments = {
        "en": {
            "duration": "Thank you for sharing that. That's a long time to carry this.",
            "trigger": "Thanks for telling me. That sounds like a lot to handle.",
            "needs": "I hear you. Your needs matter.",
            "open": "Thank you for explaining that.",
            "safety": "I'm really glad you told me.",
        },
        "sw": {
            "duration": "Asante kwa kushiriki. Huo ni muda mrefu kubeba hisia hizi.",
            "trigger": "Asante kwa kuniambia. Inaonekana ni mengi sana.",
            "needs": "Nimekusikia. Mahitaji yako ni muhimu.",
            "open": "Asante kwa kunieleza.",
            "safety": "Nashukuru umeniambia.",
        },
        "ki": {
            "duration": "Niwega wa kũnyarĩra. Huo nĩ mũthenya mũraihu wa kũbata wendo ũyũ.",
            "trigger": "Niwega wa kũnyarĩra. Ũguo nĩ mũthĩngĩ mũnene.",
            "needs": "Ndĩkũthikire. Thayu yaku nĩ ya maana.",
            "open": "Niwega wa kũnyarĩra ũguo.",
            "safety": "Niwega mũno ũnyarĩrire.",
        }
    }
    
    return acknowledgments.get(language, acknowledgments["en"]).get(
        followup_type, 
        acknowledgments.get(language, acknowledgments["en"])["open"]
    )


def classify_followup_type(question: str) -> str:
    """
    Classify the type of follow-up question based on its content.
    
    Args:
        question: The follow-up question text
        
    Returns:
        Type: duration, trigger, needs, safety, or open
    """
    q_lower = question.lower()
    
    # Duration questions
    if any(word in q_lower for word in ["how long", "when did", "muda gani", "lini", "rĩrĩĩ"]):
        return "duration"
    
    # Trigger/cause questions  
    if any(word in q_lower for word in ["what made", "what caused", "why", "nini kili", "kĩí gĩtũ"]):
        return "trigger"
    
    # Needs/support questions
    if any(word in q_lower for word in ["what support", "what help", "what do you need", "msaada gani", "thayũ"]):
        return "needs"
    
    # Safety questions
    if any(word in q_lower for word in ["are you safe", "do you feel safe", "uko salama", "ũrĩ hagitĩre"]):
        return "safety"
    
    # Default to open-ended
    return "open"
