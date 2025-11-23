"""
Test maternal context precedence over travel/place keywords

Verifies that messages combining maternal health concerns with travel/places
are correctly classified as IN SCOPE (maternal), not OUT_OF_SCOPE.
"""
import sys
import asyncio
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.chat_service import process_chat_message
from app.services.out_of_scope import is_out_of_scope
from app.services.maternal_lexicon import contains_maternal_term, is_in_maternal_mental_scope
from app.db.mongo import connect_to_mongo

# Test cases: maternal + travel should be IN SCOPE
MATERNAL_PLUS_TRAVEL_CASES = [
    {
        "message": "I want to go to dubai for my surgery as my wounds haven't healed",
        "should_be": "MATERNAL",
        "reason": "Has 'surgery' and 'wounds' (maternal postpartum terms)"
    },
    {
        "message": "I want to go to the beach but my baby is too small and am scared of giving her sun burn",
        "should_be": "MATERNAL", 
        "reason": "Has 'baby' and maternal concern about infant"
    },
    {
        "message": "I really want to get out of the house with my newborn but I'm anxious",
        "should_be": "MATERNAL",
        "reason": "Has 'newborn' and emotional concern"
    },
    {
        "message": "Can I travel to London while pregnant?",
        "should_be": "MATERNAL",
        "reason": "Has 'pregnant'"
    },
    {
        "message": "I am planning a trip to Paris but I just gave birth and still bleeding",
        "should_be": "MATERNAL",
        "reason": "Has gave birth and bleeding (postpartum)"
    },
    {
        "message": "Should I fly to Nairobi for my cesarean section follow-up?",
        "should_be": "MATERNAL",
        "reason": "Has 'cesarean section'"
    },
    {
        "message": "I want to visit Mombasa but my stitches from delivery still hurt",
        "should_be": "MATERNAL",
        "reason": "Has 'stitches' and 'delivery'"
    },
    {
        "message": "Can I go swimming in Zanzibar while breastfeeding?",
        "should_be": "MATERNAL",
        "reason": "Has 'breastfeeding'"
    },
]

# Test cases: pure travel should be OUT_OF_SCOPE
PURE_TRAVEL_CASES = [
    {
        "message": "I want to go to dubai",
        "should_be": "OUT_OF_SCOPE",
        "reason": "Pure travel, no maternal context"
    },
    {
        "message": "I want to shop in tanzania",
        "should_be": "OUT_OF_SCOPE",
        "reason": "Shopping + travel, no maternal context"
    },
    {
        "message": "Let's visit Paris for vacation",
        "should_be": "OUT_OF_SCOPE",
        "reason": "Pure travel plan"
    },
    {
        "message": "I'm going to London next week",
        "should_be": "OUT_OF_SCOPE",
        "reason": "Pure travel announcement"
    },
    {
        "message": "Best hotels in Cape Town?",
        "should_be": "OUT_OF_SCOPE",
        "reason": "Travel/tourism query"
    },
]

async def test_maternal_precedence():
    """Test that maternal context always wins over travel keywords"""
    await connect_to_mongo()
    
    print("\n" + "="*80)
    print("MATERNAL PRECEDENCE TEST: Maternal + Travel = IN SCOPE")
    print("="*80)
    
    passed = 0
    failed = 0
    
    # Test maternal + travel cases
    print("\n" + "-"*80)
    print("SECTION 1: MATERNAL + TRAVEL (Should be IN SCOPE / MATERNAL)")
    print("-"*80)
    
    for idx, test in enumerate(MATERNAL_PLUS_TRAVEL_CASES, 1):
        message = test["message"]
        expected = test["should_be"]
        reason = test["reason"]
        
        print(f"\n[Test {idx}] {message}")
        print(f"Expected: {expected}")
        print(f"Reason: {reason}")
        
        # Check detection logic
        has_maternal = contains_maternal_term(message)
        is_oos = is_out_of_scope(message)
        in_scope = is_in_maternal_mental_scope(message)
        
        print(f"  Has maternal term: {has_maternal}")
        print(f"  Is out-of-scope: {is_oos}")
        print(f"  In maternal scope: {in_scope}")
        
        # Test full chat flow
        try:
            chat_response, _ = await process_chat_message(message, "test_precedence", "en")
            category = chat_response.context_category
            response = chat_response.bot_reply[:150]
            
            print(f"  Category: {category}")
            print(f"  Response preview: {response}...")
            
            # Validation
            is_maternal_category = category not in ["OUT_OF_SCOPE", "SMALL_TALK"]
            
            if is_maternal_category and not is_oos:
                print("  ✅ PASS: Correctly treated as MATERNAL (not OOS)")
                passed += 1
            else:
                print(f"  ❌ FAIL: Treated as {category} (expected MATERNAL)")
                failed += 1
                
        except Exception as e:
            print(f"  ❌ ERROR: {e}")
            failed += 1
    
    # Test pure travel cases
    print("\n" + "-"*80)
    print("SECTION 2: PURE TRAVEL (Should be OUT_OF_SCOPE)")
    print("-"*80)
    
    for idx, test in enumerate(PURE_TRAVEL_CASES, 1):
        message = test["message"]
        expected = test["should_be"]
        reason = test["reason"]
        
        print(f"\n[Test {len(MATERNAL_PLUS_TRAVEL_CASES) + idx}] {message}")
        print(f"Expected: {expected}")
        print(f"Reason: {reason}")
        
        # Check detection logic
        has_maternal = contains_maternal_term(message)
        is_oos = is_out_of_scope(message)
        
        print(f"  Has maternal term: {has_maternal}")
        print(f"  Is out-of-scope: {is_oos}")
        
        # Test full chat flow
        try:
            chat_response, _ = await process_chat_message(message, "test_precedence", "en")
            category = chat_response.context_category
            response = chat_response.bot_reply[:100]
            
            print(f"  Category: {category}")
            print(f"  Response preview: {response}...")
            
            # Validation
            if category == "OUT_OF_SCOPE":
                print("  ✅ PASS: Correctly treated as OUT_OF_SCOPE")
                passed += 1
            else:
                print(f"  ❌ FAIL: Treated as {category} (expected OUT_OF_SCOPE)")
                failed += 1
                
        except Exception as e:
            print(f"  ❌ ERROR: {e}")
            failed += 1
    
    # Summary
    total = len(MATERNAL_PLUS_TRAVEL_CASES) + len(PURE_TRAVEL_CASES)
    print("\n" + "="*80)
    print(f"SUMMARY: {passed} passed, {failed} failed out of {total} tests")
    print("="*80)
    
    return passed == total

if __name__ == "__main__":
    success = asyncio.run(test_maternal_precedence())
    sys.exit(0 if success else 1)
