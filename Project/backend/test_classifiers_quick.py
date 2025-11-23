#!/usr/bin/env python3
"""Quick test of out-of-scope and daily-life classifiers."""

from app.services.out_of_scope import is_out_of_scope, get_out_of_scope_response, CLEAR_OOS_KEYWORDS
from app.services.daily_life_classifier import is_daily_life_message, get_daily_life_response

def test_classification():
    """Test the classification functions."""
    tests = [
        "I want to go to dubai",
        "bakery?",
        "I am hungry",
        "I want cake at the bakery",
        "teach me crypto",
        "I'm pregnant and want to travel to dubai",
    ]
    
    print("OOS Keywords sample:", CLEAR_OOS_KEYWORDS[:15])
    print("\n" + "="*60 + "\n")
    
    for test in tests:
        oos = is_out_of_scope(test)
        daily_life, reason = is_daily_life_message(test)
        
        print(f'Input: "{test}"')
        print(f'  Out-of-scope: {oos}')
        print(f'  Daily-life: {daily_life} (reason: {reason})')
        
        if oos:
            resp = get_out_of_scope_response('en')
            print(f'  Response: {resp[:80]}...')
        elif daily_life:
            resp = get_daily_life_response(test, 'en')
            print(f'  Response: {resp}')
        else:
            print(f'  Response: [Would go through full NLP pipeline]')
        
        print()

if __name__ == "__main__":
    test_classification()
