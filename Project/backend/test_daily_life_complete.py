"""
Comprehensive test for daily-life and out-of-scope classifiers.
Tests the exact requirements from the user.
"""

import sys
sys.path.insert(0, '/c/Users/ADMIN/Downloads/Project/backend')

from app.services.daily_life_classifier import is_daily_life_message, get_daily_life_response
from app.services.out_of_scope import is_out_of_scope, get_out_of_scope_response

print("\n" + "="*70)
print("MAMICARE DAILY-LIFE & OUT-OF-SCOPE CLASSIFIER TEST")
print("="*70)

# Test cases from user requirements
test_cases = [
    # Daily-life messages (should NOT go to RAG/depression modules)
    ("I'm hungry", "DAILY_LIFE", "Should get warm response, NO RAG"),
    ("I am hungry", "DAILY_LIFE", "Should get warm response, NO RAG"),
    ("I want cake at the bakery", "DAILY_LIFE", "Should get warm response, NO RAG"),
    ("I like cake", "DAILY_LIFE", "Should get warm response, NO RAG"),
    
    # Out-of-scope (completely unrelated)
    ("let's go to dubai", "OUT_OF_SCOPE", "Should get redirect, NO RAG"),
    ("explain crypto", "OUT_OF_SCOPE", "Should get redirect, NO RAG"),
    
    # In-scope (has maternal context - should go to full pipeline)
    ("I want to travel but I just gave birth", "MATERNAL", "Should get full support with RAG"),
    ("I'm hungry but can't eat from nausea", "MATERNAL", "Should get full support with RAG"),
]

print("\nTest Results:")
print("-"*70)

for msg, expected, description in test_cases:
    is_dl, reason_dl = is_daily_life_message(msg)
    is_oos = is_out_of_scope(msg)
    
    # Determine classification
    if is_oos:
        classification = "OUT_OF_SCOPE"
        response = get_out_of_scope_response('en')
    elif is_dl:
        classification = "DAILY_LIFE"
        response = get_daily_life_response(msg, 'en')
    else:
        classification = "MATERNAL"
        response = "Would go to full NLP pipeline"
    
    # Check if it matches expected
    match = "PASS" if classification == expected else "FAIL"
    
    print(f"\n[{match}] {msg}")
    print(f"  Expected: {expected}")
    print(f"  Got: {classification}")
    print(f"  Reason: {reason_dl if is_dl else ('OOS' if is_oos else 'No keywords')}")
    print(f"  Response: {response[:60]}...")

print("\n" + "="*70)
print("CRITICAL TEST: 'I am hungry'")
print("="*70)

msg = "I am hungry"
is_dl, reason = is_daily_life_message(msg)
is_oos = is_out_of_scope(msg)

print(f"Message: {msg}")
print(f"Daily-life: {is_dl} ({reason})")
print(f"Out-of-scope: {is_oos}")
print()

if is_dl:
    response = get_daily_life_response(msg, 'en')
    print("RESPONSE:")
    print(response)
    print()
    
    expected = "That sounds fine, love. How are you feeling today?"
    if response == expected:
        print("SUCCESS: Response matches exactly!")
    else:
        print(f"WARNING: Response doesn't match expected")
        print(f"Expected: {expected}")
else:
    print("FAILED: Message not classified as daily-life!")

print("\n" + "="*70)
print("TEST COMPLETE")
print("="*70)
