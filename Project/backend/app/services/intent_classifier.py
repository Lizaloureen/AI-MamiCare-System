#!/usr/bin/env python3
"""
Intent classifier for MamiCare.

Classifies user messages into:
- MATERNAL_MENTAL: pregnancy/postpartum + emotional strain
- DAILY_LIFE: light neutral tasks or preferences
- OUT_OF_SCOPE: travel/crypto/politics/general knowledge
"""

from typing import Literal
from app.services.maternal_lexicon import (
    is_maternal_mental_context,
    is_maternal_with_place_or_activity,
    is_in_maternal_mental_scope,
)
from app.services.out_of_scope import is_out_of_scope
from app.services.daily_life_classifier import is_daily_life_message

IntentType = Literal["MATERNAL_MENTAL", "DAILY_LIFE", "OUT_OF_SCOPE"]


def classify_intent(text: str) -> IntentType:
    """
    Classify user message intent using hard routing rules.
    
    Routing order:
    1. Check maternal mental-health scope FIRST (always takes priority)
    2. Check out-of-scope (travel/crypto/politics with no maternal context)
    3. Check daily-life (food/chores with no maternal context)
    4. Default to maternal mental-health (safe fallback)
    
    Args:
        text: User message (any language)
        
    Returns:
        Intent category: "MATERNAL_MENTAL", "DAILY_LIFE", or "OUT_OF_SCOPE"
    """
    # Step 1: Maternal scope has absolute priority
    # If message contains maternal terms + mental health context, it's MATERNAL_MENTAL
    # even if it mentions food, places, or activities
    if is_in_maternal_mental_scope(text):
        return "MATERNAL_MENTAL"
    
    # Step 2: Out-of-scope filter (no maternal context)
    # Travel, crypto, politics, sports, etc.
    if is_out_of_scope(text):
        return "OUT_OF_SCOPE"
    
    # Step 3: Daily-life filter (no maternal context)
    # Simple food requests, preferences, light activities
    is_daily, reason = is_daily_life_message(text)
    if is_daily:
        return "DAILY_LIFE"
    
    # Step 4: Safe fallback - treat as maternal mental-health
    # Better to be cautious with ambiguous messages
    return "MATERNAL_MENTAL"


def get_intent_explanation(text: str) -> dict:
    """
    Get detailed explanation of why a message was classified a certain way.
    
    Useful for debugging and testing.
    
    Returns:
        {
            "intent": "MATERNAL_MENTAL" | "DAILY_LIFE" | "OUT_OF_SCOPE",
            "checks": {
                "in_maternal_scope": bool,
                "is_out_of_scope": bool,
                "is_daily_life": bool,
                "daily_life_reason": str,
            },
            "routing_step": "maternal_scope" | "out_of_scope" | "daily_life" | "fallback"
        }
    """
    in_scope = is_in_maternal_mental_scope(text)
    oos = is_out_of_scope(text)
    daily, daily_reason = is_daily_life_message(text)
    
    # Determine routing
    if in_scope:
        intent = "MATERNAL_MENTAL"
        step = "maternal_scope"
    elif oos:
        intent = "OUT_OF_SCOPE"
        step = "out_of_scope"
    elif daily:
        intent = "DAILY_LIFE"
        step = "daily_life"
    else:
        intent = "MATERNAL_MENTAL"
        step = "fallback"
    
    return {
        "intent": intent,
        "checks": {
            "in_maternal_scope": in_scope,
            "is_out_of_scope": oos,
            "is_daily_life": daily,
            "daily_life_reason": daily_reason,
        },
        "routing_step": step,
    }
