"""
Test cases for HARD ROUTING LAYER implementation.

Verifies:
1. Out-of-scope detection (dubai, crypto, football, etc.)
2. Maternal mental-health detection (child + emotion = maternal)
3. Daily-life detection (food without maternal context)
4. Mixed messages (maternal + travel = still maternal)
"""
import asyncio
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.out_of_scope import is_out_of_scope
from app.services.maternal_lexicon import is_maternal_mental_context, contains_maternal_term, contains_mental_health_term
from app.services.daily_life_classifier import is_daily_life_message
from app.db.mongo import connect_to_mongo


async def test_hard_routing():
    """Test the hard routing layer with all critical cases."""
    await connect_to_mongo()
    print("="*70)
    print("HARD ROUTING LAYER TEST CASES")
    print("="*70)
    
    test_cases = [
        # ============================================================
        # CASE A: MATERNAL_MENTAL (child + emotion/overwhelm)
        # ============================================================
        {
            "input": "my child is sick and i just feel overwhelmed",
            "expected_route": "MATERNAL_MENTAL",
            "expected_oos": False,
            "expected_maternal": True,
            "description": "Child + overwhelm = MATERNAL_MENTAL"
        },
        {
            "input": "taking care of a crying child gives me headaches",
            "expected_route": "MATERNAL_MENTAL",
            "expected_oos": False,
            "expected_maternal": True,
            "description": "Crying child + headache = MATERNAL_MENTAL"
        },
        {
            "input": "my baby cries all the time and i have no time for myself",
            "expected_route": "MATERNAL_MENTAL",
            "expected_oos": False,
            "expected_maternal": True,
            "description": "Baby crying + overwhelm = MATERNAL_MENTAL"
        },
        {
            "input": "I'm pregnant and feeling so anxious",
            "expected_route": "MATERNAL_MENTAL",
            "expected_oos": False,
            "expected_maternal": True,
            "description": "Pregnant + anxious = MATERNAL_MENTAL"
        },
        
        # ============================================================
        # CASE B: OUT_OF_SCOPE (no maternal context)
        # ============================================================
        {
            "input": "I want to go to dubai",
            "expected_route": "OUT_OF_SCOPE",
            "expected_oos": True,
            "expected_maternal": False,
            "description": "Dubai without maternal = OUT_OF_SCOPE"
        },
        {
            "input": "teach me crypto",
            "expected_route": "OUT_OF_SCOPE",
            "expected_oos": True,
            "expected_maternal": False,
            "description": "Crypto without maternal = OUT_OF_SCOPE"
        },
        {
            "input": "who won the football match",
            "expected_route": "OUT_OF_SCOPE",
            "expected_oos": True,
            "expected_maternal": False,
            "description": "Football without maternal = OUT_OF_SCOPE"
        },
        {
            "input": "i want to go shopping",
            "expected_route": "OUT_OF_SCOPE",
            "expected_oos": True,
            "expected_maternal": False,
            "description": "Shopping without maternal = OUT_OF_SCOPE"
        },
        {
            "input": "let's go to paris for vacation",
            "expected_route": "OUT_OF_SCOPE",
            "expected_oos": True,
            "expected_maternal": False,
            "description": "Paris vacation without maternal = OUT_OF_SCOPE"
        },
        
        # ============================================================
        # CASE C: MATERNAL overrides OUT_OF_SCOPE
        # ============================================================
        {
            "input": "I want to travel to dubai but I'm 8 months pregnant",
            "expected_route": "MATERNAL_MENTAL",
            "expected_oos": False,
            "expected_maternal": True,
            "description": "Dubai + pregnant = MATERNAL (overrides OOS)"
        },
        {
            "input": "can I go shopping after giving birth",
            "expected_route": "MATERNAL_MENTAL",
            "expected_oos": False,
            "expected_maternal": True,
            "description": "Shopping + postpartum = MATERNAL"
        },
        {
            "input": "my newborn keeps me from swimming",
            "expected_route": "MATERNAL_MENTAL",
            "expected_oos": False,
            "expected_maternal": True,
            "description": "Swimming + newborn = MATERNAL"
        },
        
        # ============================================================
        # CASE D: DAILY_LIFE (food/activities without maternal)
        # ============================================================
        {
            "input": "i want cake at the bakery",
            "expected_route": "DAILY_LIFE",
            "expected_oos": False,
            "expected_maternal": False,
            "description": "Cake without maternal = DAILY_LIFE"
        },
        {
            "input": "I'm cooking ugali",
            "expected_route": "DAILY_LIFE",
            "expected_oos": False,
            "expected_maternal": False,
            "description": "Cooking without maternal = DAILY_LIFE"
        },
        {
            "input": "I like swimming",
            "expected_route": "DAILY_LIFE",
            "expected_oos": False,
            "expected_maternal": False,
            "description": "Swimming without maternal = DAILY_LIFE"
        },
    ]
    
    print("\n")
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_cases, 1):
        input_text = test["input"]
        expected_route = test["expected_route"]
        expected_oos = test["expected_oos"]
        expected_maternal = test["expected_maternal"]
        description = test["description"]
        
        # Run checks
        is_oos = is_out_of_scope(input_text)
        has_maternal = contains_maternal_term(input_text)
        has_mental = contains_mental_health_term(input_text)
        is_maternal_mh = is_maternal_mental_context(input_text)
        is_daily, daily_reason = is_daily_life_message(input_text)
        
        # Determine actual route
        if is_maternal_mh or has_maternal:
            actual_route = "MATERNAL_MENTAL"
        elif is_oos:
            actual_route = "OUT_OF_SCOPE"
        elif is_daily:
            actual_route = "DAILY_LIFE"
        else:
            actual_route = "MATERNAL_MENTAL"  # default
        
        # Check if correct
        route_correct = (actual_route == expected_route)
        oos_correct = (is_oos == expected_oos)
        maternal_correct = (has_maternal == expected_maternal)
        
        all_correct = route_correct and oos_correct and maternal_correct
        
        if all_correct:
            status = "✅ PASS"
            passed += 1
        else:
            status = "❌ FAIL"
            failed += 1
        
        print(f"{status} Case {i}: {description}")
        print(f"   Input: \"{input_text}\"")
        print(f"   Expected route: {expected_route}")
        print(f"   Actual route:   {actual_route}")
        
        if not all_correct:
            print(f"   Details:")
            print(f"     - is_out_of_scope: {is_oos} (expected {expected_oos})")
            print(f"     - has_maternal_term: {has_maternal} (expected {expected_maternal})")
            print(f"     - has_mental_health: {has_mental}")
            print(f"     - is_maternal_mh_context: {is_maternal_mh}")
            print(f"     - is_daily_life: {is_daily} ({daily_reason})")
        
        print()
    
    print("="*70)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("="*70)
    
    if failed == 0:
        print("✅ ALL TESTS PASSED!")
    else:
        print(f"❌ {failed} TEST(S) FAILED")
    
    return failed == 0


if __name__ == "__main__":
    success = asyncio.run(test_hard_routing())
    sys.exit(0 if success else 1)
