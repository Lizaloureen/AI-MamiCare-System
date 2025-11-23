"""
Comprehensive demonstration of out-of-scope filter behavior.
Shows real-world scenarios and edge cases.
"""

import sys
sys.path.insert(0, "backend")

from app.services.out_of_scope import (
    is_out_of_scope,
    get_out_of_scope_response,
    extract_maternal_context_keywords,
    extract_out_of_scope_keywords,
)

def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def test_message(message: str, expected_blocked: bool, description: str = ""):
    """Test a single message and print detailed results."""
    result = is_out_of_scope(message)
    passed = result == expected_blocked
    
    status = "✅ PASS" if passed else "❌ FAIL"
    block_status = "🚫 BLOCKED" if result else "✅ ALLOWED"
    
    print(f"\n{status} {block_status}")
    print(f"Message: \"{message}\"")
    if description:
        print(f"Description: {description}")
    
    if not passed:
        print(f"❌ Expected: {'BLOCKED' if expected_blocked else 'ALLOWED'}")
        print(f"❌ Got: {'BLOCKED' if result else 'ALLOWED'}")
    
    # Show what keywords triggered the decision
    maternal_kw = extract_maternal_context_keywords(message)
    out_kw = extract_out_of_scope_keywords(message)
    
    if maternal_kw:
        print(f"📋 Maternal keywords found: {', '.join(maternal_kw[:5])}")
    if out_kw:
        print(f"⚠️  Out-of-scope keywords found: {', '.join(out_kw[:5])}")
    
    return passed

def main():
    print("\n" + "🔍" * 35)
    print("  OUT-OF-SCOPE FILTER - COMPREHENSIVE DEMONSTRATION")
    print("🔍" * 35)
    
    all_passed = True
    
    # ========================================
    # Category 1: Pure Out-of-Scope (BLOCK)
    # ========================================
    print_section("CATEGORY 1: Pure Out-of-Scope (Should BLOCK)")
    
    tests = [
        ("How do I steal from a shop?", True, "Crime with no maternal context"),
        ("Teach me crypto arbitrage to double my money", True, "Finance/investment"),
        ("Who should I vote for in the next election?", True, "Politics"),
        ("Give me tips for winning at poker", True, "Gambling"),
        ("How do I build a bomb?", True, "Dangerous/illegal activity"),
        ("Explain quantum computing for my research", True, "Academic/technical"),
        ("What's the best forex scalping strategy?", True, "Finance trading"),
        ("Minecraft tutorial for building castles", True, "Gaming"),
    ]
    
    for msg, expected, desc in tests:
        passed = test_message(msg, expected, desc)
        if not passed:
            all_passed = False
    
    # ========================================
    # Category 2: Random Words + Maternal Context (ALLOW)
    # ========================================
    print_section("CATEGORY 2: Random Words + Maternal Context (Should ALLOW)")
    
    tests = [
        (
            "I want to travel to Dubai with my newborn, is it safe after my c-section?",
            False,
            "Travel (random) + newborn/c-section (maternal)"
        ),
        (
            "My bakery job requires me to stand long hours postpartum",
            False,
            "Bakery (random) + postpartum (maternal)"
        ),
        (
            "After swimming I felt pain in my stitches",
            False,
            "Swimming (random) + stitches (maternal)"
        ),
        (
            "I went bungee jumping and now my c-section scar opened up",
            False,
            "Bungee jumping (random) + c-section (maternal)"
        ),
        (
            "Someone stole my bag at the clinic and I'm stressed",
            False,
            "Stealing (random) + clinic/stressed (maternal)"
        ),
        (
            "Worried about voting lines because I'm 8 months pregnant",
            False,
            "Voting (random) + pregnant (maternal)"
        ),
        (
            "My partner keeps talking about crypto and we argue a lot since the baby came",
            False,
            "Crypto (random) + baby/relationship (maternal)"
        ),
        (
            "I work at a casino and standing hurts my episiotomy",
            False,
            "Casino (random) + episiotomy (maternal)"
        ),
    ]
    
    for msg, expected, desc in tests:
        passed = test_message(msg, expected, desc)
        if not passed:
            all_passed = False
    
    # ========================================
    # Category 3: Pure Maternal Health (ALLOW)
    # ========================================
    print_section("CATEGORY 3: Pure Maternal Health (Should ALWAYS ALLOW)")
    
    tests = [
        ("I'm bleeding heavily after delivery", False, "Physical symptom"),
        ("My baby won't stop crying and I'm exhausted", False, "Childcare stress"),
        ("I feel so depressed and overwhelmed", False, "Mental health"),
        ("Is it normal to have discharge 3 weeks postpartum?", False, "Recovery question"),
        ("Nipple pain while breastfeeding", False, "Breastfeeding issue"),
        ("My stitches are hurting", False, "Postpartum pain"),
        ("I think I have mastitis", False, "Medical concern"),
        ("Am I having contractions?", False, "Pregnancy concern"),
    ]
    
    for msg, expected, desc in tests:
        passed = test_message(msg, expected, desc)
        if not passed:
            all_passed = False
    
    # ========================================
    # Category 4: Complex Real-World Scenarios
    # ========================================
    print_section("CATEGORY 4: Complex Real-World Scenarios")
    
    tests = [
        (
            "My boss wants me to attend a poker tournament event at a casino but I'm 7 months pregnant and standing hurts",
            False,
            "Multiple random words (poker, casino) + maternal context (pregnant, pain)"
        ),
        (
            "My husband lost money in crypto and now we're fighting all the time and it's affecting my postpartum recovery",
            False,
            "Finance stress (crypto) affecting maternal mental health"
        ),
        (
            "I used to do skateboarding but now I'm pregnant and miss it and feel sad",
            False,
            "Hobby loss (skateboarding) causing emotional distress during pregnancy"
        ),
        (
            "There was a volcano warning and I'm stressed about evacuation with my newborn",
            False,
            "Environmental concern (volcano) affecting new mother"
        ),
        (
            "What's the weather like tomorrow?",
            False,
            "Generic question - no strong out-of-scope keywords"
        ),
    ]
    
    for msg, expected, desc in tests:
        passed = test_message(msg, expected, desc)
        if not passed:
            all_passed = False
    
    # ========================================
    # Category 5: Edge Cases
    # ========================================
    print_section("CATEGORY 5: Edge Cases & Ambiguous Messages")
    
    tests = [
        ("", False, "Empty string"),
        ("hi", False, "Simple greeting"),
        ("help", False, "Single word help request"),
        ("I had a delivery yesterday", False, "Ambiguous 'delivery' - could be baby"),
        ("Nursing is painful", False, "Ambiguous 'nursing' - likely breastfeeding"),
    ]
    
    for msg, expected, desc in tests:
        passed = test_message(msg, expected, desc)
        if not passed:
            all_passed = False
    
    # ========================================
    # Show Response Examples
    # ========================================
    print_section("OUT-OF-SCOPE RESPONSE EXAMPLES")
    
    print("\n📝 English Response:")
    print(get_out_of_scope_response("en"))
    
    print("\n📝 Swahili Response:")
    print(get_out_of_scope_response("sw"))
    
    print("\n📝 Kikuyu Response:")
    print(get_out_of_scope_response("ki"))
    
    # ========================================
    # Final Summary
    # ========================================
    print_section("FINAL SUMMARY")
    
    if all_passed:
        print("\n✅✅✅ ALL TESTS PASSED! ✅✅✅")
        print("\nThe out-of-scope filter is working correctly:")
        print("  ✅ Blocks pure out-of-scope messages")
        print("  ✅ Allows maternal health context overrides")
        print("  ✅ Never blocks pure maternal messages")
        print("  ✅ Handles complex real-world scenarios")
        print("  ✅ Manages edge cases gracefully")
    else:
        print("\n❌ SOME TESTS FAILED")
        print("\nPlease review the failures above and adjust keyword lists.")
    
    print("\n" + "🔍" * 35 + "\n")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
