#!/usr/bin/env python3
"""Test milk + child + headache maternal mental-health classification."""

import sys
sys.path.insert(0, '.')

from app.services.maternal_lexicon import (
    is_in_maternal_mental_scope,
    is_maternal_mental_context,
    contains_maternal_term,
    contains_mental_health_term,
)
from app.services.out_of_scope import is_out_of_scope
from app.services.daily_life_classifier import is_daily_life_message

def test_milk_child_headache():
    """Test the specific user flow."""
    
    tests = [
        {
            "message": "where can I buy milk",
            "expected": "DAILY_LIFE",
            "reason": "No maternal context, just food question",
        },
        {
            "message": "I want milk because my child is hungry and its giving me a headache",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Has child (maternal) + headache (stress symptom)",
        },
        {
            "message": "my baby needs milk and it's causing me a headache",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Has baby (maternal) + headache (stress symptom)",
        },
        {
            "message": "taking care of my child is overwhelming",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Has child (maternal) + overwhelming (mental health)",
        },
    ]
    
    print("=" * 80)
    print("MILK + CHILD + HEADACHE CLASSIFICATION TEST")
    print("=" * 80)
    print()
    
    for i, test in enumerate(tests, 1):
        msg = test["message"]
        expected = test["expected"]
        reason = test["reason"]
        
        # Run classification
        in_scope = is_in_maternal_mental_scope(msg)
        oos = is_out_of_scope(msg)
        daily, dl_reason = is_daily_life_message(msg)
        
        has_maternal = contains_maternal_term(msg)
        has_mental = contains_mental_health_term(msg)
        is_context = is_maternal_mental_context(msg)
        
        # Determine routing
        if in_scope:
            actual = "MATERNAL_PIPELINE"
        elif oos:
            actual = "OUT_OF_SCOPE"
        elif daily:
            actual = "DAILY_LIFE"
        else:
            actual = "MATERNAL_PIPELINE"
        
        status = "PASS" if actual == expected else "FAIL"
        
        print(f"{i}. [{status}] \"{msg}\"")
        print(f"   Expected: {expected}")
        print(f"   Actual: {actual}")
        print(f"   Reason: {reason}")
        
        if status == "FAIL":
            print(f"   DEBUG:")
            print(f"     - has_maternal_term: {has_maternal}")
            print(f"     - has_mental_health_term: {has_mental}")
            print(f"     - is_maternal_mental_context: {is_context}")
            print(f"     - is_in_maternal_mental_scope: {in_scope}")
            print(f"     - is_out_of_scope: {oos}")
            print(f"     - is_daily_life: {daily} ({dl_reason})")
        
        print()

if __name__ == "__main__":
    test_milk_child_headache()
