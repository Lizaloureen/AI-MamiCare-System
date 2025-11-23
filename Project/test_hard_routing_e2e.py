"""
End-to-end test of hard routing layer with actual chat responses.

Tests complete flow through chat_service to verify:
1. Out-of-scope messages get fixed reply
2. Maternal messages go through full pipeline
3. Daily-life messages get simple reply
4. No history/recap for OOS/daily-life
"""
import asyncio
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.chat_service import generate_chat_response
from app.db.mongo import connect_to_mongo
from bson import ObjectId


async def test_end_to_end():
    """Test complete chat flow with hard routing."""
    await connect_to_mongo()
    print("="*70)
    print("END-TO-END HARD ROUTING TEST")
    print("="*70)
    
    test_cases = [
        {
            "message": "my child is sick and i just feel overwhelmed",
            "expected_category": "EMOTIONAL_SUPPORT or MATERNAL",
            "should_not_contain": ["out of scope", "outside what I can help"],
            "description": "Case A: Child + overwhelm → MATERNAL pipeline"
        },
        {
            "message": "I want to go to dubai",
            "expected_category": "OUT_OF_SCOPE",
            "should_contain": ["outside what I can help"],
            "should_not_contain": ["Earlier you", "depression"],
            "description": "Case B: Dubai → OUT_OF_SCOPE reply"
        },
        {
            "message": "taking care of a crying child gives me headaches",
            "expected_category": "EMOTIONAL_SUPPORT or MATERNAL",
            "should_not_contain": ["out of scope"],
            "description": "Case C: Crying child + headache → MATERNAL (NOT fallback)"
        },
        {
            "message": "i want to go shopping",
            "expected_category": "OUT_OF_SCOPE",
            "should_contain": ["outside what I can help"],
            "should_not_contain": ["Earlier you", "depression", "postpartum"],
            "description": "Case D: Shopping alone → OUT_OF_SCOPE"
        },
        {
            "message": "I want cake at the bakery",
            "expected_category": "SMALL_TALK or DAILY_LIFE",
            "should_contain": ["fine", "How are you feeling"],
            "should_not_contain": ["out of scope", "depression", "Earlier you"],
            "description": "Daily-life: Cake → Simple warm reply"
        }
    ]
    
    print("\n")
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_cases, 1):
        message = test["message"]
        description = test["description"]
        expected_category = test.get("expected_category", "")
        should_contain = test.get("should_contain", [])
        should_not_contain = test.get("should_not_contain", [])
        
        print(f"\n{'='*70}")
        print(f"Test {i}: {description}")
        print(f"{'='*70}")
        print(f"Input: \"{message}\"")
        
        try:
            # Generate unique session for each test
            session_id = f"test_hard_routing_{ObjectId()}"
            
            # Get chat response
            response, analysis = await generate_chat_response(
                session_id=session_id,
                user_message=message,
                language="en",
                user_id=session_id
            )
            
            bot_reply = response.bot_reply
            category = response.context_category or ""
            risk = response.risk_level_text
            
            print(f"\nCategory: {category if category else 'None'}")
            print(f"Risk: {risk}")
            print(f"Response: {bot_reply[:200]}...")
            
            # Check expected content
            contains_check = True
            for phrase in should_contain:
                if phrase.lower() not in bot_reply.lower():
                    contains_check = False
                    print(f"\n❌ Missing expected phrase: \"{phrase}\"")
            
            not_contains_check = True
            for phrase in should_not_contain:
                if phrase.lower() in bot_reply.lower():
                    not_contains_check = False
                    print(f"\n❌ Contains forbidden phrase: \"{phrase}\"")
            
            # Check category (loose matching)
            category_check = True
            if expected_category and category and expected_category not in category:
                # Allow some flexibility in category names
                if "OUT_OF_SCOPE" in expected_category and "OUT" in category:
                    category_check = True
                elif "SMALL_TALK" in expected_category and "SMALL" in category:
                    category_check = True
                elif "MATERNAL" in expected_category and ("EMOTIONAL" in category or "CRISIS" in category or "SUPPORT" in category):
                    category_check = True
                else:
                    category_check = False
                    print(f"\n⚠️ Category mismatch: expected \"{expected_category}\", got \"{category}\"")
            
            if contains_check and not_contains_check and category_check:
                print(f"\n✅ PASS")
                passed += 1
            else:
                print(f"\n❌ FAIL")
                failed += 1
                
        except Exception as e:
            print(f"\n❌ EXCEPTION: {e}")
            failed += 1
    
    print(f"\n{'='*70}")
    print(f"RESULTS: {passed} passed, {failed} failed")
    print(f"{'='*70}")
    
    if failed == 0:
        print("✅ ALL END-TO-END TESTS PASSED!")
    else:
        print(f"❌ {failed} TEST(S) FAILED")
    
    return failed == 0


if __name__ == "__main__":
    success = asyncio.run(test_end_to_end())
    sys.exit(0 if success else 1)
