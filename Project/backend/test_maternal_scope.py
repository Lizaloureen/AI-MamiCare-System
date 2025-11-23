#!/usr/bin/env python3
"""
Test maternal mental-health scope routing for MamiCare.

Verifies that:
1. Pure travel/food/city messages → OUT_OF_SCOPE or DAILY_LIFE
2. Maternal + mental-health context → IN SCOPE (maternal pipeline)
3. Maternal + place/activity → IN SCOPE (maternal pipeline)
"""

from app.services.kenya_lexicon import (
    contains_kenya_place,
    contains_food_or_treat,
    contains_leisure_activity,
)
from app.services.maternal_lexicon import (
    contains_maternal_term,
    contains_mental_health_term,
    is_maternal_mental_context,
    is_maternal_with_place_or_activity,
    is_in_maternal_mental_scope,
)
from app.services.out_of_scope import is_out_of_scope
from app.services.daily_life_classifier import is_daily_life_message


def test_routing():
    """Test the complete routing logic."""
    
    test_cases = [
        # ===== OUT OF SCOPE (no maternal context) =====
        {
            "input": "let's go to Dubai",
            "expected": "OUT_OF_SCOPE",
            "reason": "Travel with no maternal context",
        },
        {
            "input": "Nataka kuenda Nairobi kushop",
            "expected": "OUT_OF_SCOPE",
            "reason": "Kenya place with no maternal context",
        },
        {
            "input": "teach me crypto",
            "expected": "OUT_OF_SCOPE",
            "reason": "Finance topic, no maternal context",
        },
        {
            "input": "who won the football match",
            "expected": "OUT_OF_SCOPE",
            "reason": "Sports, no maternal context",
        },
        
        # ===== DAILY LIFE (no maternal context) =====
        {
            "input": "I'm hungry",
            "expected": "DAILY_LIFE",
            "reason": "Food desire, no maternal context",
        },
        {
            "input": "I love ugali and cake",
            "expected": "DAILY_LIFE",
            "reason": "Food preference, no maternal context",
        },
        {
            "input": "bakery?",
            "expected": "DAILY_LIFE",
            "reason": "Food place, no maternal context",
        },
        
        # ===== IN SCOPE: Maternal + Mental Health (EXPLICIT) =====
        {
            "input": "I'm pregnant and feeling so anxious",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Pregnancy + anxiety (explicit mental health)",
        },
        {
            "input": "Nina ujauzito na nimejawa na wasiwasi",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Pregnant + worried (Kiswahili, explicit)",
        },
        {
            "input": "I just gave birth and I cry all the time",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Postpartum + crying (explicit mental health)",
        },
        {
            "input": "Nimejifungua lakini nina huzuni sana",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Gave birth + sadness (Kiswahili, explicit)",
        },
        {
            "input": "Ndĩ na mimba na ndĩ na mawazo mũno",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Pregnant + worried thoughts (Gikuyu, explicit)",
        },
        
        # ===== IN SCOPE: Maternal + Place/Activity (IMPLICIT emotion) =====
        {
            "input": "I want to go swimming but my stitches from postpartum hurt",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Postpartum + activity + physical concern",
        },
        {
            "input": "Nataka kuenda Mombasa lakini nina ujauzito mkubwa",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Pregnant + Kenya place (Kiswahili)",
        },
        {
            "input": "Ngwenda gũthiĩ Nairobi no shono cia C-section ciũraga",
            "expected": "MATERNAL_PIPELINE",
            "reason": "C-section + Kenya place (Gikuyu)",
        },
        {
            "input": "I'm pregnant and want to travel to Mombasa",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Pregnant + travel place",
        },
        {
            "input": "Nina ujauzito na nataka kula ugali",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Pregnant + food (Kiswahili)",
        },
        {
            "input": "I just gave birth and want to go to the bakery",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Postpartum + food place",
        },
        
        # ===== Edge Cases =====
        {
            "input": "hello",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Neutral greeting - allow through",
        },
        {
            "input": "how are you",
            "expected": "MATERNAL_PIPELINE",
            "reason": "Neutral check-in - allow through",
        },
    ]
    
    print("="*80)
    print("MATERNAL MENTAL-HEALTH SCOPE ROUTING TEST")
    print("="*80)
    print()
    
    passed = 0
    failed = 0
    
    for i, tc in enumerate(test_cases, 1):
        text = tc["input"]
        expected = tc["expected"]
        reason = tc["reason"]
        
        # Run all checks
        in_scope = is_in_maternal_mental_scope(text)
        oos = is_out_of_scope(text)
        daily_life, dl_reason = is_daily_life_message(text)
        
        # Determine actual routing
        if in_scope:
            actual = "MATERNAL_PIPELINE"
        elif oos:
            actual = "OUT_OF_SCOPE"
        elif daily_life:
            actual = "DAILY_LIFE"
        else:
            actual = "MATERNAL_PIPELINE"  # Default fallback
        
        # Check if passed
        status = "✓ PASS" if actual == expected else "✗ FAIL"
        if actual == expected:
            passed += 1
        else:
            failed += 1
        
        # Print result
        print(f"{i}. {status}")
        print(f"   Input: \"{text}\"")
        print(f"   Expected: {expected}")
        print(f"   Actual: {actual}")
        print(f"   Reason: {reason}")
        
        # Show classification details on failures
        if actual != expected:
            print(f"   Details:")
            print(f"     - In maternal scope: {in_scope}")
            print(f"     - Out of scope: {oos}")
            print(f"     - Daily life: {daily_life} ({dl_reason})")
            print(f"     - Has maternal term: {contains_maternal_term(text)}")
            print(f"     - Has mental health term: {contains_mental_health_term(text)}")
            print(f"     - Has Kenya place: {contains_kenya_place(text)}")
            print(f"     - Has food/treat: {contains_food_or_treat(text)}")
            print(f"     - Has leisure activity: {contains_leisure_activity(text)}")
        
        print()
    
    print("="*80)
    print(f"RESULTS: {passed} passed, {failed} failed out of {len(test_cases)} tests")
    print("="*80)
    
    return failed == 0


if __name__ == "__main__":
    success = test_routing()
    exit(0 if success else 1)
