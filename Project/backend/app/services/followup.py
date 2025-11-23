"""
Service for generating contextual follow-up questions to keep the conversation engaging.
Includes manual overrides for high-priority intents in Swahili and Kikuyu.
"""

import random
from typing import List, Optional, Dict

# Manual overrides for high-priority intents to ensure native-sounding phrasing
# These bypass the machine translation layer for better quality.
INTENT_OVERRIDES: Dict[str, Dict[str, str]] = {
    "anxiety": {
        "sw": "Je, kuna jambo maalum linalokutia wasiwasi leo?",
        "ki": "Nĩ kĩĩ kĩra kũrehe meciria maingĩ ũmũthĩ?"
    },
    "sadness": {
        "sw": "Je, umekuwa ukijisikia hivi kwa muda gani?",
        "ki": "Wambĩrĩirie kũigua ũguo rĩ?"
    },
    "loneliness": {
        "sw": "Je, una mtu yeyote wa karibu unayeweza kuongea naye?",
        "ki": "Harĩ mũndũ ũngĩhota kwaria nake hakuhĩ?"
    },
    "pregnancy_health": {
        "sw": "Je, umemwona daktari au nesi hivi karibuni?",
        "ki": "Nĩwonete daktarĩ kana nesi ica ikuhĩ?"
    },
    "baby_health": {
        "sw": "Je, mtoto ananyonya na kulala vizuri?",
        "ki": "Kaana karonga na gakakoma wega?"
    },
    "general_support": {
        "sw": "Je, kuna kitu kingine ungependa tuchunguze pamoja?",
        "ki": "Kũrĩ ũndũ ũngĩ ũngĩenda twarĩrĩrie?"
    }
}

# Pool of English follow-up questions per intent
FOLLOWUP_QUESTIONS: Dict[str, List[str]] = {
    "anxiety": [
        "Is there something specific on your mind right now?",
        "Have you felt this way before during your pregnancy?",
        "Would you like to try a quick breathing exercise together?",
        "What usually helps you feel a bit calmer?"
    ],
    "sadness": [
        "How long have you been feeling this way?",
        "Have you been able to share this with anyone close to you?",
        "Is there anything small that brings you a little comfort?",
        "Would you like to talk more about what's weighing on you?"
    ],
    "loneliness": [
        "Do you have a friend or family member you can call today?",
        "Would you like to hear about local support groups for moms?",
        "It takes courage to share that. What would help you feel more connected?",
        "You are not alone in this. Would you like to hear how others cope?"
    ],
    "pregnancy_health": [
        "Have you mentioned this to your healthcare provider?",
        "How has your sleep been lately?",
        "Are you able to rest and eat well these days?",
        "Is this a new feeling or something you've felt before?"
    ],
    "baby_health": [
        "Is the baby feeding and sleeping well?",
        "Have you noticed any other changes in the baby?",
        "How are you coping with the baby's schedule?",
        "Do you have support with caring for the baby?"
    ],
    "general_support": [
        "What's on your mind right now?",
        "How are you feeling in your body today?",
        "Would you like to share a bit more?",
        "What part of today feels easiest or hardest?"
    ],
    "daily_life": [
        "What's on your mind right now?",
        "How are you feeling today as you move around?",
        "Is there anything you'd like to talk about?",
        "How has your day been going?"
    ],
    "greeting": [
        "How are you feeling today?",
        "Is there anything specific you'd like to ask?",
        "How has your week been going?"
    ]
}

def generate_contextual_followup_en(
    intent: str, 
    user_text: str, 
    history: List[str]
) -> str:
    """
    Selects a contextual follow-up question in English based on intent.
    Avoids repeating questions found in the history.
    """
    # Normalize intent
    intent = intent.lower() if intent else "general_support"
    
    # Fallback to general support if intent not found
    if intent not in FOLLOWUP_QUESTIONS:
        intent = "general_support"
        
    candidates = FOLLOWUP_QUESTIONS[intent]
    
    # Filter out candidates that appear in recent history (fuzzy match)
    valid_candidates = []
    for q in candidates:
        is_repeated = False
        for h in history:
            if not h:
                continue
            # Simple overlap check - if >80% of words match
            q_words = set(q.lower().split())
            h_words = set(h.lower().split())
            if not q_words:
                continue
            overlap = len(q_words.intersection(h_words))
            if overlap / len(q_words) > 0.8:
                is_repeated = True
                break
        
        if not is_repeated:
            valid_candidates.append(q)
            
    # If all filtered out, reset to full list (better to repeat than silence)
    if not valid_candidates:
        valid_candidates = candidates
        
    # Pick one randomly
    return random.choice(valid_candidates)

def get_manual_override(intent: str, language: str) -> Optional[str]:
    """
    Returns a manually translated follow-up if available.
    """
    if intent in INTENT_OVERRIDES and language in INTENT_OVERRIDES[intent]:
        return INTENT_OVERRIDES[intent][language]
    return None
