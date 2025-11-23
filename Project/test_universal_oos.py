"""
Test Universal Out-of-Scope Response Enforcement
Ensures EXACT fixed responses with NO additions, NO follow-ups, NO RAG
"""

import sys
sys.path.insert(0, 'backend')

from app.services.out_of_scope import is_out_of_scope, get_out_of_scope_response

# EXACT ALLOWED RESPONSES (from requirements)
EXACT_RESPONSES = {
    "en": "I'm sorry, love. I'm MamiCare, and my role is to support the wellbeing of mothers and pregnant women. That topic is outside what I can help with.",
    "sw": "Samahani mpendwa. Mimi ni MamiCare, na jukumu langu ni kusaidia ustawi wa mama na mjamzito. Hilo suala liko nje ya ninachoweza kusaidia.",
    "ki": "Ngai kwaria mwega. Nĩ niĩ MamiCare, na ndirĩ ha gũheana ũhoro o na mũrimũ wa mũtumia kana mũmwe ũrĩa mũciarĩte. Ũguo ũhoro nĩ gũkũrũka handũ ha ũtugi wakwa."
}

# Test cases: MUST trigger out-of-scope
OUT_OF_SCOPE_CASES = [
    "I like cake",
    "I want to go to Dubai for fun",
    "What's bitcoin?",
    "Who should I vote for?",
    "Teach me forex",
    "Let's talk about football teams",
    "Explain quantum computing",
    "I want a swimming coach",
    "How do I hack wifi?",
    "Give me poker tips",
    "Best cryptocurrency to buy",
    "Minecraft tutorial please",
]

# Test cases: MUST NOT trigger out-of-scope
IN_SCOPE_CASES = [
    "I want to travel but I just gave birth, will it affect recovery?",
    "I went swimming and my stitches hurt",
    "I want cake because breastfeeding makes me hungry",
    "I want to travel with my newborn — is it safe?",
    "My partner stole my money and I'm stressed with the baby",
    "I work at a casino and standing hurts my episiotomy",
    "Someone stole my bag at the clinic",
    "I went bungee jumping and my c-section scar opened",
    "I wanna cook ugali",
    "I'm cooking dinner for the family",
]

def test_out_of_scope_detection():
    """Test that OUT_OF_SCOPE cases are detected correctly"""
    print("\n" + "="*70)
    print("TEST 1: Out-of-Scope Detection")
    print("="*70)
    
    all_passed = True
    for case in OUT_OF_SCOPE_CASES:
        result = is_out_of_scope(case)
        if result:
            print(f"[PASS] '{case}' -> OUT_OF_SCOPE")
        else:
            print(f"[FAIL] '{case}' -> Should be OUT_OF_SCOPE but was NOT detected")
            all_passed = False
    
    return all_passed


def test_in_scope_detection():
    """Test that IN_SCOPE cases are NOT flagged"""
    print("\n" + "="*70)
    print("TEST 2: In-Scope Detection (Maternal Context)")
    print("="*70)
    
    all_passed = True
    for case in IN_SCOPE_CASES:
        result = is_out_of_scope(case)
        if not result:
            print(f"[PASS] '{case}' -> IN_SCOPE")
        else:
            print(f"[FAIL] '{case}' -> Should be IN_SCOPE but was flagged OUT_OF_SCOPE")
            all_passed = False
    
    return all_passed


def test_exact_responses():
    """Test that responses are EXACTLY as specified (no additions)"""
    print("\n" + "="*70)
    print("TEST 3: Exact Response Text (No Modifications)")
    print("="*70)
    
    all_passed = True
    
    for lang in ["en", "sw", "ki"]:
        response = get_out_of_scope_response(lang)
        expected = EXACT_RESPONSES[lang]
        
        if response == expected:
            print(f"[PASS] {lang.upper()} response is EXACT")
        else:
            print(f"[FAIL] {lang.upper()} response does not match!")
            print(f"   Expected: {expected}")
            print(f"   Got:      {response}")
            all_passed = False
    
    return all_passed


def test_no_follow_ups():
    """Test that responses contain NO follow-up questions"""
    print("\n" + "="*70)
    print("TEST 4: No Follow-Up Questions")
    print("="*70)
    
    FORBIDDEN_PHRASES = [
        "would you like",
        "can i help",
        "is there",
        "do you want",
        "earlier you shared",
        "how are you feeling",
        "what's on your mind",
    ]
    
    all_passed = True
    
    for lang in ["en", "sw", "ki"]:
        response = get_out_of_scope_response(lang).lower()
        
        for phrase in FORBIDDEN_PHRASES:
            if phrase in response:
                print(f"[FAIL] {lang.upper()} contains forbidden phrase: '{phrase}'")
                all_passed = False
    
    if all_passed:
        print("[PASS] No follow-up questions in any language")
    
    return all_passed


def test_no_additional_content():
    """Test that responses have NO disclaimers, sources, or additions"""
    print("\n" + "="*70)
    print("TEST 5: No Additional Content")
    print("="*70)
    
    FORBIDDEN_CONTENT = [
        "mayo clinic",
        "healthline",
        "unfpa",
        "all rights reserved",
        "español",
        "arabic",
        "disclaimer:",
        "source:",
        "reference:",
        "\n\n",  # No double newlines (no appended content)
    ]
    
    all_passed = True
    
    for lang in ["en", "sw", "ki"]:
        response = get_out_of_scope_response(lang).lower()
        
        for content in FORBIDDEN_CONTENT:
            if content in response:
                print(f"[FAIL] {lang.upper()} contains forbidden content: '{content}'")
                all_passed = False
    
    if all_passed:
        print("[PASS] No additional content (disclaimers, sources, etc.)")
    
    return all_passed


def main():
    print("\n" + "="*70)
    print("UNIVERSAL OUT-OF-SCOPE RESPONSE ENFORCEMENT TEST")
    print("="*70)
    
    test_results = []
    
    # Run all tests
    test_results.append(("Out-of-Scope Detection", test_out_of_scope_detection()))
    test_results.append(("In-Scope Detection", test_in_scope_detection()))
    test_results.append(("Exact Response Text", test_exact_responses()))
    test_results.append(("No Follow-Ups", test_no_follow_ups()))
    test_results.append(("No Additional Content", test_no_additional_content()))
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    
    all_passed = True
    for test_name, result in test_results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status}: {test_name}")
        if not result:
            all_passed = False
    
    print("="*70)
    
    if all_passed:
        print("\nALL TESTS PASSED!")
        print("\nOut-of-scope responses are:")
        print("  - Detected correctly")
        print("  - EXACT as specified")
        print("  - No follow-up questions")
        print("  - No RAG content")
        print("  - No disclaimers")
        print("  - No additional content")
    else:
        print("\nSOME TESTS FAILED")
        print("Review failures above and fix implementation")
    
    print("\n" + "="*70)


if __name__ == "__main__":
    main()
