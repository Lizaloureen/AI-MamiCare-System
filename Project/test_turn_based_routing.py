"""
Comprehensive Test Suite for Turn-Based Routing and Memory Separation

Tests verify:
1. OUT_OF_SCOPE messages return immediately and DON'T contaminate maternal memory
2. DAILY_LIFE messages return immediately and DON'T contaminate maternal memory
3. MATERNAL_MENTAL messages use full pipeline with RAG
4. Memory only includes MATERNAL messages (no OOS, no daily-life)
5. No "Earlier context:" injection with out-of-scope contamination
6. Sequence test: OOS followed by maternal doesn't mix content
"""

import sys
import asyncio
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.chat_service import process_chat_message
from app.services.log_service import get_recent_interactions
from app.db.mongo import connect_to_mongo, get_collection

async def test_turn_based_routing():
    """Test that turn-based routing prevents out-of-scope contamination"""
    await connect_to_mongo()
    
    # Clear any existing test data
    test_session = "test_routing_12345"
    try:
        collection = get_collection("interaction_logs")
        await collection.delete_many({"session_id": test_session})
    except Exception:
        pass
    
    print("\n" + "="*80)
    print("TURN-BASED ROUTING & MEMORY SEPARATION TEST")
    print("="*80)
    
    test_cases = [
        {
            "name": "A) Maternal + Emotional (Child Crying)",
            "message": "my child is crying so much and it overwhelms me",
            "expected_category": "EMOTIONAL",
            "should_use_rag": True,
            "should_be_logged": True,
            "description": "Should route to MATERNAL_MENTAL pipeline, use RAG, store in memory"
        },
        {
            "name": "B) Maternal + Emotional (Child Sick)",
            "message": "my child is sick and i just feel overwhelmed",
            "expected_category": "EMOTIONAL",
            "should_use_rag": True,
            "should_be_logged": True,
            "description": "Should route to MATERNAL_MENTAL pipeline, use RAG, store in memory"
        },
        {
            "name": "C) Out-of-Scope (Dubai Shopping)",
            "message": "I want to go shopping in dubai",
            "expected_category": "OUT_OF_SCOPE",
            "should_use_rag": False,
            "should_be_logged": False,
            "description": "Should return OOS reply immediately, NO RAG, NOT stored in memory"
        },
        {
            "name": "D) Daily-Life (Cake)",
            "message": "i want to buy a cake",
            "expected_category": "SMALL_TALK",
            "should_use_rag": False,
            "should_be_logged": False,
            "description": "Should return simple reply immediately, NO RAG, NOT stored in memory"
        },
        {
            "name": "E) Out-of-Scope (Travel - Swahili)",
            "message": "nataka kusafiri leo kuenda dubai",
            "expected_category": "OUT_OF_SCOPE",
            "should_use_rag": False,
            "should_be_logged": False,
            "description": "Should return OOS reply immediately (multilingual)"
        },
    ]
    
    passed = 0
    failed = 0
    
    for idx, test in enumerate(test_cases, 1):
        print(f"\n{'='*80}")
        print(f"[Test {idx}] {test['name']}")
        print(f"Message: \"{test['message']}\"")
        print(f"Expected Category: {test['expected_category']}")
        print(f"Description: {test['description']}")
        print("-" * 80)
        
        try:
            chat_response, analysis_dict = await process_chat_message(
                test['message'], 
                test_session, 
                "en"
            )
            
            response_text = chat_response.bot_reply
            category = chat_response.context_category
            
            # Check for RAG content patterns
            has_rag_content = any(pattern in response_text.lower() for pattern in [
                "speak to your gp", "talk to your midwife", "healthcare provider",
                "concerned your", "postpartum depression:", "perinatal mental health"
            ])
            
            # Check for out-of-scope patterns
            has_oos_reply = any(pattern in response_text.lower() for pattern in [
                "i'm mamicare", "outside what i can help", "wellbeing of mothers",
                "support the wellbeing", "pregnant women"
            ])
            
            # Check for daily-life patterns
            has_daily_reply = any(pattern in response_text.lower() for pattern in [
                "sounds fine", "that's nice", "how are you feeling", "enjoy"
            ])
            
            print(f"\nResponse (first 150 chars):\n{response_text[:150]}...")
            print(f"\nCategory: {category}")
            print(f"RAG Content Detected: {has_rag_content}")
            print(f"OOS Reply Pattern: {has_oos_reply}")
            print(f"Daily-Life Reply Pattern: {has_daily_reply}")
            
            # Validation checks
            checks = []
            
            # Check category
            if category == test['expected_category']:
                checks.append(f"✅ Category correct: {category}")
            else:
                checks.append(f"❌ Category wrong: got {category}, expected {test['expected_category']}")
            
            # Check RAG usage
            if test['should_use_rag'] and not has_rag_content:
                checks.append(f"❌ Expected RAG content but not found")
            elif not test['should_use_rag'] and has_rag_content:
                checks.append(f"❌ RAG content found when NOT expected")
            else:
                checks.append(f"✅ RAG usage correct")
            
            # Check for out-of-scope reply pattern
            if test['expected_category'] == "OUT_OF_SCOPE":
                if has_oos_reply:
                    checks.append(f"✅ Correct OOS reply pattern")
                else:
                    checks.append(f"❌ Missing OOS reply pattern")
            
            # Check for daily-life reply pattern
            if test['expected_category'] == "SMALL_TALK":
                if has_daily_reply:
                    checks.append(f"✅ Correct daily-life reply pattern")
                else:
                    checks.append(f"❌ Missing daily-life reply pattern")
            
            print("\nValidation:")
            for check in checks:
                print(f"  {check}")
            
            # Count pass/fail
            if all("✅" in check for check in checks):
                print("\n✅ TEST PASSED")
                passed += 1
            else:
                print("\n❌ TEST FAILED")
                failed += 1
                
        except Exception as e:
            print(f"\n❌ TEST ERROR: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
    
    # ============================================================
    # CRITICAL SEQUENCE TEST
    # ============================================================
    print(f"\n{'='*80}")
    print("SEQUENCE TEST: Out-of-Scope → Maternal (Memory Contamination Check)")
    print("="*80)
    
    # Clear session
    try:
        collection = get_collection("interaction_logs")
        await collection.delete_many({"session_id": test_session})
    except Exception:
        pass
    
    # Step 1: Send out-of-scope message
    print("\n[Step 1] Sending OUT_OF_SCOPE message: 'I want to go to dubai'")
    chat_response1, _ = await process_chat_message("I want to go to dubai", test_session, "en")
    print(f"Response: {chat_response1.bot_reply[:100]}...")
    print(f"Category: {chat_response1.context_category}")
    
    # Check memory - should be EMPTY (OOS not logged)
    memory_after_oos = await get_recent_interactions(test_session, limit=10)
    print(f"\nMemory after OOS message: {len(memory_after_oos)} items")
    if len(memory_after_oos) == 0:
        print("✅ Correct: OUT_OF_SCOPE not stored in maternal memory")
    else:
        print(f"❌ ERROR: OUT_OF_SCOPE stored in memory: {memory_after_oos}")
    
    # Step 2: Send maternal message
    print("\n[Step 2] Sending MATERNAL message: 'my child is crying so much and it overwhelms me'")
    chat_response2, _ = await process_chat_message(
        "my child is crying so much and it overwhelms me", 
        test_session, 
        "en"
    )
    response2_text = chat_response2.bot_reply
    print(f"Response: {response2_text[:200]}...")
    print(f"Category: {chat_response2.context_category}")
    
    # CRITICAL CHECKS
    sequence_checks = []
    
    # Check 1: Response should NOT contain dubai/travel
    if "dubai" not in response2_text.lower() and "travel" not in response2_text.lower():
        sequence_checks.append("✅ Response does NOT contain Dubai/travel keywords")
    else:
        sequence_checks.append(f"❌ Response contains Dubai/travel: {response2_text}")
    
    # Check 2: Response should NOT contain cake/food
    if "cake" not in response2_text.lower() and "bakery" not in response2_text.lower():
        sequence_checks.append("✅ Response does NOT contain cake/food keywords")
    else:
        sequence_checks.append(f"❌ Response contains cake/food: {response2_text}")
    
    # Check 3: Response should NOT contain "Earlier you shared: I want to go to dubai"
    if "earlier" not in response2_text.lower() or "dubai" not in response2_text.lower():
        sequence_checks.append("✅ Response does NOT repeat out-of-scope history")
    else:
        sequence_checks.append(f"❌ Response repeats out-of-scope history")
    
    # Check 4: Memory should only contain MATERNAL message
    memory_after_maternal = await get_recent_interactions(test_session, limit=10)
    print(f"\nMemory after MATERNAL message: {len(memory_after_maternal)} items")
    for item in memory_after_maternal:
        print(f"  - {item.get('user_message', '')} [{item.get('context_category', 'UNKNOWN')}]")
    
    if len(memory_after_maternal) == 1:
        if "crying" in memory_after_maternal[0].get("user_message", "").lower():
            sequence_checks.append("✅ Memory contains ONLY maternal message (1 item)")
        else:
            sequence_checks.append(f"❌ Memory contains wrong message: {memory_after_maternal}")
    else:
        sequence_checks.append(f"❌ Memory has {len(memory_after_maternal)} items, expected 1")
    
    print("\nSequence Test Validation:")
    for check in sequence_checks:
        print(f"  {check}")
    
    if all("✅" in check for check in sequence_checks):
        print("\n✅ SEQUENCE TEST PASSED")
        passed += 1
    else:
        print("\n❌ SEQUENCE TEST FAILED")
        failed += 1
    
    # Summary
    total = passed + failed
    print("\n" + "="*80)
    print(f"SUMMARY: {passed} passed, {failed} failed out of {total} tests")
    print("="*80)
    
    # Cleanup
    try:
        collection = get_collection("interaction_logs")
        await collection.delete_many({"session_id": test_session})
    except Exception:
        pass
    
    return passed == total

if __name__ == "__main__":
    success = asyncio.run(test_turn_based_routing())
    sys.exit(0 if success else 1)
