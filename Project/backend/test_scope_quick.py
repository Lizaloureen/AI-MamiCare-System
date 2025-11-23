#!/usr/bin/env python3
"""Quick test of maternal scope routing."""

from app.services.maternal_lexicon import is_in_maternal_mental_scope
from app.services.out_of_scope import is_out_of_scope
from app.services.daily_life_classifier import is_daily_life_message

tests = [
    ("let's go to Dubai", "Should be OUT_OF_SCOPE"),
    ("I'm hungry", "Should be DAILY_LIFE"),
    ("I'm pregnant and anxious", "Should be MATERNAL_PIPELINE"),
    ("I want to go swimming but my postpartum stitches hurt", "Should be MATERNAL_PIPELINE"),
    ("Nataka kuenda Mombasa lakini nina ujauzito mkubwa", "Should be MATERNAL_PIPELINE"),
    ("bakery?", "Should be DAILY_LIFE"),
]

print("Quick Maternal Scope Test")
print("=" * 70)

for text, expected in tests:
    in_scope = is_in_maternal_mental_scope(text)
    oos = is_out_of_scope(text)
    daily, _ = is_daily_life_message(text)
    
    # Determine routing
    if in_scope:
        route = "MATERNAL_PIPELINE"
    elif oos:
        route = "OUT_OF_SCOPE"
    elif daily:
        route = "DAILY_LIFE"
    else:
        route = "MATERNAL_PIPELINE"
    
    status = "PASS" if expected.endswith(route) else "FAIL"
    
    print(f"\n[{status}] '{text[:50]}'")
    print(f"  Expected: {expected}")
    print(f"  Routed to: {route}")
    print(f"  (in_scope={in_scope}, oos={oos}, daily={daily})")

print("\n" + "=" * 70)
