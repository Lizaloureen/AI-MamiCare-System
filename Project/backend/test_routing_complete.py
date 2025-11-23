#!/usr/bin/env python3
"""
Test the complete routing flow to ensure hard routing layer executes first.

Tests:
1. Out-of-scope messages (no maternal context) → Fixed response, no RAG, no recap
2. Daily-life messages (no maternal context) → Fixed response, no RAG, no recap
3. Maternal mental-health messages → Full pipeline with RAG/NLP
"""

import asyncio
import sys
sys.path.insert(0, '.')

from app.services.chat_service import generate_chat_response


async def test_routing():
    """Test the complete routing flow."""
    
    test_cases = [
        {
            "message": "let's go to Dubai",
            "expected_category": "OUT_OF_SCOPE",
            "should_contain": "I'm sorry, love. I'm MamiCare",
            "should_not_contain": ["I'm sorry you're experiencing this", "Earlier you shared", "Mayo", "NHS"],
        },
        {
            "message": "I'm hungry",
            "expected_category": "SMALL_TALK",
            "should_contain": "That sounds fine, love",
            "should_not_contain": ["I'm sorry you're experiencing this", "Earlier you shared", "RAG", "depression"],
        },
        {
            "message": "bakery?",
            "expected_category": "SMALL_TALK",
            "should_contain": "That sounds fine, love",
            "should_not_contain": ["I'm sorry you're experiencing this", "postpartum depression"],
        },
        {
            "message": "I'm pregnant and feeling anxious",
            "expected_category": "EMOTIONAL",  # Or whatever the maternal category is
            "should_contain": None,  # We don't check exact content, just that it went through pipeline
            "should_not_contain": ["I'm sorry you're experiencing this", "Earlier you shared:"],
        },
        {
            "message": "I want to go swimming but my postpartum stitches hurt",
            "expected_category": "EMOTIONAL",  # Should go to maternal pipeline
            "should_contain": None,
            "should_not_contain": ["I'm sorry you're experiencing this", "Earlier you shared:"],
        },
    ]
    
    print("="*80)
    print("COMPLETE ROUTING FLOW TEST")
    print("="*80)
    print()
    
    passed = 0
    failed = 0
    
    for i, tc in enumerate(test_cases, 1):
        message = tc["message"]
        expected_category = tc["expected_category"]
        should_contain = tc["should_contain"]
        should_not_contain = tc["should_not_contain"]
        
        print(f"{i}. Testing: \"{message}\"")
        print(f"   Expected category: {expected_category}")
        
        try:
            # Call the actual chat service
            response, analysis = await generate_chat_response(
                session_id="test_session",
                user_message=message,
                language="en",
                user_id="test_user",
                channel="web"
            )
            
            actual_category = response.context_category
            bot_reply = response.bot_reply
            
            print(f"   Actual category: {actual_category}")
            print(f"   Response: {bot_reply[:100]}...")
            
            # Check category
            category_match = actual_category == expected_category
            if not category_match:
                print(f"   ✗ CATEGORY MISMATCH: expected {expected_category}, got {actual_category}")
            
            # Check should_contain
            contains_check = True
            if should_contain:
                if should_contain not in bot_reply:
                    print(f"   ✗ MISSING EXPECTED TEXT: \"{should_contain}\"")
                    contains_check = False
            
            # Check should_not_contain
            not_contains_check = True
            if should_not_contain:
                for phrase in should_not_contain:
                    if phrase in bot_reply:
                        print(f"   ✗ CONTAINS FORBIDDEN TEXT: \"{phrase}\"")
                        not_contains_check = False
            
            if category_match and contains_check and not_contains_check:
                print(f"   ✓ PASS")
                passed += 1
            else:
                print(f"   ✗ FAIL")
                failed += 1
                
        except Exception as e:
            print(f"   ✗ ERROR: {e}")
            failed += 1
        
        print()
    
    print("="*80)
    print(f"RESULTS: {passed} passed, {failed} failed out of {len(test_cases)} tests")
    print("="*80)
    
    return failed == 0


if __name__ == "__main__":
    success = asyncio.run(test_routing())
    sys.exit(0 if success else 1)
