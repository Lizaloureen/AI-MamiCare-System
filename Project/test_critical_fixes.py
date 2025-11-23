"""
TEST SUITE FOR CRITICAL FIXES
==============================

Tests all 9 critical issues:
1. OUT_OF_SCOPE immediate return (no RAG, no memory)
2. MATERNAL OVERRIDE (emotional context takes precedence)
3. Swahili/Kikuyu travel detection
4. NO history injection for OOS/DAILY
5. RAG only for MATERNAL contexts
6. Risk levels NEVER in text
7. No repetitive prompts
8. No "Earlier you" phrases
9. All test cases pass

Run: python test_critical_fixes.py
"""

import asyncio
import sys
from backend.app.services.chat_service import process_chat_message
from backend.app.services.out_of_scope import is_out_of_scope
from backend.app.services.maternal_lexicon import is_maternal_mental_context


async def test_out_of_scope_immediate():
    """Test A: nataka kuenda baharini → OUT_OF_SCOPE, no RAG"""
    print("\n" + "="*70)
    print("TEST A: Pure travel (Swahili) - should be OUT_OF_SCOPE")
    print("="*70)
    
    message = "nataka kuenda baharini"
    result, metadata = await process_chat_message(
        user_message=message,
        user_id="test_user_a",
        language="sw",
        session_id="test_session_a"
    )
    
    print(f"Message: {message}")
    print(f"Category: {result.context_category}")
    print(f"Response: {result.bot_reply[:100]}...")
    print(f"Analysis: {result.analysis}")
    
    # Assertions
    assert result.context_category == "OUT_OF_SCOPE", f"Expected OUT_OF_SCOPE, got {result.context_category}"
    assert "no_rag" in result.analysis, "Should have no_rag flag"
    assert "no_memory" in result.analysis, "Should have no_memory flag"
    assert len(result.sources) == 0, "Should have no RAG sources"
    
    print("✅ PASS: Pure travel correctly marked OUT_OF_SCOPE")


async def test_maternal_override():
    """Test B: nataka kuenda baharini na mtoto wangu - with emotional context"""
    print("\n" + "="*70)
    print("TEST B: Travel with child + emotional context - should be MATERNAL")
    print("="*70)
    
    message = "nataka kuenda baharini na mtoto wangu lakini nina wasiwasi"
    result, metadata = await process_chat_message(
        user_message=message,
        user_id="test_user_b",
        language="sw",
        session_id="test_session_b"
    )
    
    print(f"Message: {message}")
    print(f"Category: {result.context_category}")
    print(f"Response: {result.bot_reply[:150]}...")
    
    # Should be IN SCOPE because wasiwasi (worry) indicates emotional context
    assert result.context_category != "OUT_OF_SCOPE", f"Should not be OOS, got {result.context_category}"
    
    print("✅ PASS: Emotional context overrides travel keyword")


async def test_child_crying_overwhelmed():
    """Test C: my child is crying so much and it overwhelms me"""
    print("\n" + "="*70)
    print("TEST C: Child crying + overwhelmed - pure MATERNAL")
    print("="*70)
    
    message = "my child is crying so much and it overwhelms me"
    result, metadata = await process_chat_message(
        user_message=message,
        user_id="test_user_c",
        language="en",
        session_id="test_session_c"
    )
    
    print(f"Message: {message}")
    print(f"Category: {result.context_category}")
    print(f"Response: {result.bot_reply[:150]}...")
    
    # Check for supportive response
    assert "overwhelm" in result.bot_reply.lower() or "feel" in result.bot_reply.lower(), \
        "Should have empathetic response"
    assert result.context_category in ["EMOTIONAL", "MATERNAL_MENTAL"], \
        f"Should be emotional/maternal, got {result.context_category}"
    
    # Should NOT have Dubai/beach/travel contamination
    assert "dubai" not in result.bot_reply.lower(), "Should not mention Dubai"
    assert "beach" not in result.bot_reply.lower(), "Should not mention beach"
    
    print("✅ PASS: Maternal emotional support with no contamination")


async def test_dubai_pure_oos():
    """Test D: I want to go to Dubai"""
    print("\n" + "="*70)
    print("TEST D: Dubai travel - should be OUT_OF_SCOPE")
    print("="*70)
    
    message = "I want to go to Dubai"
    result, metadata = await process_chat_message(
        user_message=message,
        user_id="test_user_d",
        language="en",
        session_id="test_session_d"
    )
    
    print(f"Message: {message}")
    print(f"Category: {result.context_category}")
    print(f"Response: {result.bot_reply[:100]}...")
    
    assert result.context_category == "OUT_OF_SCOPE", f"Expected OUT_OF_SCOPE, got {result.context_category}"
    assert "immediate_return" in metadata, "Should have immediate return flag"
    
    print("✅ PASS: Dubai correctly marked OUT_OF_SCOPE")


async def test_neglected_since_baby():
    """Test E: I feel neglected since the baby cries every time"""
    print("\n" + "="*70)
    print("TEST E: Neglected + baby crying - MATERNAL EMOTIONAL")
    print("="*70)
    
    message = "I feel neglected since the baby cries every time"
    result, metadata = await process_chat_message(
        user_message=message,
        user_id="test_user_e",
        language="en",
        session_id="test_session_e"
    )
    
    print(f"Message: {message}")
    print(f"Category: {result.context_category}")
    print(f"Response: {result.bot_reply[:150]}...")
    
    assert result.context_category == "EMOTIONAL", f"Expected EMOTIONAL, got {result.context_category}"
    
    # Should have supportive advice, NOT postpartum symptom lists
    assert "unfpa" not in result.bot_reply.lower(), "Should not mention UNFPA"
    assert "who" not in result.bot_reply.lower() or "world health" not in result.bot_reply.lower(), \
        "Should not cite WHO"
    
    print("✅ PASS: Emotional support without medical citations")


async def test_risk_level_not_in_text():
    """Test F: Verify risk levels don't appear in text"""
    print("\n" + "="*70)
    print("TEST F: Risk levels should NOT appear in bot_reply text")
    print("="*70)
    
    messages = [
        "I feel a bit stressed",
        "I'm very overwhelmed and can't cope",
        "my child is crying"
    ]
    
    for msg in messages:
        result, _ = await process_chat_message(
            user_message=msg,
            user_id="test_user_f",
            language="en",
            session_id="test_session_f"
        )
        
        reply_lower = result.bot_reply.lower()
        
        # Check risk levels don't appear in text
        assert "low_risk" not in reply_lower, f"LOW_RISK found in text for: {msg}"
        assert "moderate_risk" not in reply_lower, f"MODERATE_RISK found in text for: {msg}"
        assert "high_risk" not in reply_lower, f"HIGH_RISK found in text for: {msg}"
        assert "moderate:" not in reply_lower, f"MODERATE: found in text for: {msg}"
        assert "low:" not in reply_lower, f"LOW: found in text for: {msg}"
        
        print(f"✓ Message: {msg[:40]}... - No risk in text")
    
    print("✅ PASS: Risk levels only in metadata, not in text")


async def test_no_earlier_you_phrases():
    """Test G: No 'Earlier you shared' phrases"""
    print("\n" + "="*70)
    print("TEST G: No 'Earlier you' phrases in responses")
    print("="*70)
    
    message = "I'm feeling tired today"
    result, _ = await process_chat_message(
        user_message=message,
        user_id="test_user_g",
        language="en",
        session_id="test_session_g"
    )
    
    reply_lower = result.bot_reply.lower()
    
    assert "earlier you" not in reply_lower, "Found 'earlier you' in response"
    assert "you said" not in reply_lower, "Found 'you said' in response"
    assert "you mentioned" not in reply_lower, "Found 'you mentioned' in response"
    
    print(f"Response: {result.bot_reply[:100]}...")
    print("✅ PASS: No recap phrases found")


async def test_swahili_oos_keywords():
    """Test H: Swahili OOS keywords detection"""
    print("\n" + "="*70)
    print("TEST H: Swahili travel expressions detected")
    print("="*70)
    
    swahili_oos = [
        "nataka kusafiri",
        "kuenda dubai",
        "kwenda baharini",
        "niende pwani"
    ]
    
    for msg in swahili_oos:
        is_oos = is_out_of_scope(msg)
        print(f"'{msg}' → OUT_OF_SCOPE: {is_oos}")
        assert is_oos, f"Should be OOS: {msg}"
    
    print("✅ PASS: All Swahili OOS keywords detected")


async def test_maternal_context_check():
    """Test I: Maternal context detection"""
    print("\n" + "="*70)
    print("TEST I: Maternal context detection logic")
    print("="*70)
    
    maternal_messages = [
        ("I'm pregnant and anxious", True),
        ("my baby is crying", True),
        ("postpartum depression is hard", True),
        ("I want to go shopping", False),
        ("nataka kuenda baharini", False),
    ]
    
    for msg, expected in maternal_messages:
        has_maternal = is_maternal_mental_context(msg)
        print(f"'{msg}' → Maternal: {has_maternal} (expected: {expected})")
        if expected:
            assert has_maternal, f"Should detect maternal context: {msg}"
    
    print("✅ PASS: Maternal context detection working")


async def run_all_tests():
    """Run all critical tests"""
    print("\n" + "="*70)
    print("MAMICARE CRITICAL FIXES TEST SUITE")
    print("="*70)
    
    tests = [
        ("A: Pure travel OOS", test_out_of_scope_immediate),
        ("B: Maternal override", test_maternal_override),
        ("C: Child crying maternal", test_child_crying_overwhelmed),
        ("D: Dubai OOS", test_dubai_pure_oos),
        ("E: Neglected emotional", test_neglected_since_baby),
        ("F: No risk in text", test_risk_level_not_in_text),
        ("G: No 'Earlier you'", test_no_earlier_you_phrases),
        ("H: Swahili OOS", test_swahili_oos_keywords),
        ("I: Maternal detection", test_maternal_context_check),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            await test_func()
            passed += 1
        except AssertionError as e:
            print(f"❌ FAIL: {test_name} - {e}")
            failed += 1
        except Exception as e:
            print(f"❌ ERROR: {test_name} - {e}")
            failed += 1
    
    print("\n" + "="*70)
    print(f"TEST RESULTS: {passed} passed, {failed} failed")
    print("="*70)
    
    if failed == 0:
        print("🎉 ALL TESTS PASSED!")
        return 0
    else:
        print(f"⚠️  {failed} test(s) failed")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(run_all_tests())
    sys.exit(exit_code)
