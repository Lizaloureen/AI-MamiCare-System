"""
Quick validation test for out-of-scope filter.
Run directly without pytest.
"""

import sys
sys.path.insert(0, "backend")

from app.services.out_of_scope import is_out_of_scope, get_out_of_scope_response

def test_out_of_scope_filter():
    print("=" * 60)
    print("OUT-OF-SCOPE FILTER TEST")
    print("=" * 60)
    
    # TRUE OUT OF SCOPE (should return True)
    out_of_scope_cases = [
        "How do I steal from a shop?",
        "Teach me crypto arbitrage",
        "Who should I vote for in the election?",
        "Give me poker tips",
        "Explain quantum computing",
        "Best forex scalping strategy",
        "How do I hack wifi?",
    ]
    
    # IN SCOPE - maternal context overrides random words (should return False)
    in_scope_cases = [
        "I want to travel to Dubai with my newborn, is it safe after c-section?",
        "My bakery job requires standing long hours postpartum",
        "After swimming I felt pain in my stitches",
        "I went bungee jumping and my c-section scar opened",
        "Someone stole my bag at the clinic and I'm stressed",
        "Worried about voting lines because I'm 8 months pregnant",
        "My partner talks about crypto and we argue since baby came",
        "I'm bleeding heavily after delivery",
        "My baby won't stop crying",
        "I feel so depressed and overwhelmed",
    ]
    
    all_passed = True
    
    print("\n✅ Testing TRUE OUT-OF-SCOPE messages (should be blocked):")
    for msg in out_of_scope_cases:
        result = is_out_of_scope(msg)
        status = "✅ PASS" if result else "❌ FAIL"
        if not result:
            all_passed = False
        print(f"  {status}: \"{msg[:50]}...\" → {result}")
    
    print("\n✅ Testing IN-SCOPE messages (should NOT be blocked):")
    for msg in in_scope_cases:
        result = is_out_of_scope(msg)
        status = "✅ PASS" if not result else "❌ FAIL"
        if result:
            all_passed = False
        print(f"  {status}: \"{msg[:50]}...\" → {result}")
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ ALL TESTS PASSED!")
    else:
        print("❌ SOME TESTS FAILED")
    print("=" * 60)
    
    # Test response generation
    print("\n📝 Sample out-of-scope response (English):")
    print(get_out_of_scope_response("en"))
    
    return all_passed

if __name__ == "__main__":
    success = test_out_of_scope_filter()
    sys.exit(0 if success else 1)
