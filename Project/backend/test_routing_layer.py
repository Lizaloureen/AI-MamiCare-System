#!/usr/bin/env python3
"""
Simple verification that routing layer is in place.
Shows which path each message would take WITHOUT calling full pipeline.
"""

from app.services.maternal_lexicon import (
    is_in_maternal_mental_scope,
    is_maternal_mental_context,
    is_maternal_with_place_or_activity,
)
from app.services.out_of_scope import is_out_of_scope
from app.services.daily_life_classifier import is_daily_life_message


def show_routing(message: str):
    """Show which routing path a message takes."""
    
    # Check maternal scope FIRST
    in_maternal = is_in_maternal_mental_scope(message)
    
    if in_maternal:
        route = "MATERNAL_PIPELINE"
        reason = ""
        if is_maternal_mental_context(message):
            reason = "(explicit mental-health concern)"
        elif is_maternal_with_place_or_activity(message):
            reason = "(maternal + place/activity)"
    else:
        # Check OOS and daily-life
        if is_out_of_scope(message):
            route = "OUT_OF_SCOPE"
            reason = "(no maternal context)"
        elif is_daily_life_message(message)[0]:
            route = "DAILY_LIFE"
            _, dl_reason = is_daily_life_message(message)
            reason = f"({dl_reason})"
        else:
            route = "MATERNAL_PIPELINE"
            reason = "(neutral message, allowed through)"
    
    return route, reason


def main():
    """Test routing for various messages."""
    
    test_messages = [
        # Out of scope
        "let's go to Dubai",
        "teach me about crypto",
        "Nataka kuenda Nairobi kushop",
        
        # Daily life
        "I'm hungry",
        "bakery?",
        "I want cake",
        
        # Maternal mental health (explicit)
        "I'm pregnant and feeling anxious",
        "Nina ujauzito na nimejawa na wasiwasi",
        "I just gave birth and I cry all the time",
        
        # Maternal + place/activity (implicit)
        "I want to go swimming but my postpartum stitches hurt",
        "Nataka kuenda Mombasa lakini nina ujauzito mkubwa",
        "I'm pregnant and want to travel",
        
        # Neutral
        "hello",
        "how are you",
    ]
    
    print("="*80)
    print("ROUTING LAYER VERIFICATION")
    print("="*80)
    print()
    
    for msg in test_messages:
        route, reason = show_routing(msg)
        print(f"'{msg[:50]}'")
        print(f"  -> {route} {reason}")
        print()


if __name__ == "__main__":
    main()
