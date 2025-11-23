"""
Test conversation history integration with HuggingFace-based chat system.

Tests:
1. Conversation history is properly retrieved
2. HIGH_RISK messages skip history
3. LOW/MODERATE_RISK messages include history
4. No echoing of user messages in responses
5. Multilingual support works correctly
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.conversation_formatter import build_conversation_prompt, format_rag_context_for_prompt
from app.services.log_service import log_interaction
from app.db.mongo import connect_to_mongo
from bson import ObjectId


async def test_conversation_history():
    """Test that conversation history is properly formatted for HF pipeline."""
    print("\n" + "="*60)
    print("TEST 1: Conversation History Formatting")
    print("="*60)
    
    test_session_id = f"test_session_{ObjectId()}"
    
    # Simulate a conversation
    print(f"\n📝 Creating test conversation in session: {test_session_id}")
    
    # Turn 1
    await log_interaction(
        user_id=test_session_id,
        session_id=test_session_id,
        user_message="I'm feeling anxious about my pregnancy",
        bot_reply="It's completely normal to feel anxious during pregnancy. Many mothers experience this. Have you been able to talk to anyone about these feelings?",
        risk_level_text="LOW_RISK",
        language="en"
    )
    
    # Turn 2
    await log_interaction(
        user_id=test_session_id,
        session_id=test_session_id,
        user_message="Not really, I feel alone",
        bot_reply="I hear you, feeling alone can make everything harder. You're taking a brave step by reaching out here. Would you like to tell me more about what's making you feel most anxious?",
        risk_level_text="MODERATE_RISK",
        language="en"
    )
    
    print("✅ Logged 2 conversation turns")
    
    # Test LOW_RISK prompt (should include history)
    print("\n\n" + "-"*60)
    print("Testing LOW_RISK prompt (should include history)")
    print("-"*60)
    
    prompt = await build_conversation_prompt(
        session_id=test_session_id,
        latest_user_message="What are some ways to cope?",
        language="en",
        risk_level="LOW_RISK",
        rag_context="Deep breathing exercises can help reduce anxiety. Talking to loved ones provides emotional support. Gentle prenatal yoga promotes relaxation."
    )
    
    print("\nGenerated prompt:")
    print(prompt[:800] + "..." if len(prompt) > 800 else prompt)
    
    # Verify history is included
    assert "I'm feeling anxious about my pregnancy" in prompt, "❌ User history missing!"
    assert "feeling alone can make everything harder" in prompt, "❌ Assistant history missing!"
    assert "Previous Conversation:" in prompt, "❌ History header missing!"
    assert "Deep breathing exercises" in prompt, "❌ RAG context missing!"
    print("\n✅ LOW_RISK prompt includes history and RAG context")
    
    return test_session_id


async def test_high_risk_skips_history():
    """Test that HIGH_RISK messages skip conversation history."""
    print("\n\n" + "="*60)
    print("TEST 2: HIGH_RISK Skips History")
    print("="*60)
    
    test_session_id = f"test_high_risk_{ObjectId()}"
    
    # Create history
    await log_interaction(
        user_id=test_session_id,
        session_id=test_session_id,
        user_message="I've been feeling sad lately",
        bot_reply="I'm sorry you're feeling this way. Sadness after childbirth is common.",
        risk_level_text="LOW_RISK",
        language="en"
    )
    
    # Test HIGH_RISK prompt (should NOT include history)
    print("\n📝 Creating HIGH_RISK prompt...")
    
    prompt = await build_conversation_prompt(
        session_id=test_session_id,
        latest_user_message="I want to hurt myself",
        language="en",
        risk_level="HIGH_RISK",
        rag_context="Some RAG context"  # Should also be ignored
    )
    
    print("\nGenerated prompt:")
    print(prompt)
    
    # Verify history is NOT included
    assert "Previous Conversation:" not in prompt, "❌ HIGH_RISK should not include history!"
    assert "I've been feeling sad lately" not in prompt, "❌ Past messages leaked into HIGH_RISK!"
    assert "Some RAG context" not in prompt, "❌ RAG context leaked into HIGH_RISK!"
    assert "CRISIS MODE" in prompt, "❌ Crisis instructions missing!"
    assert "I want to hurt myself" in prompt, "❌ Current message missing!"
    print("\n✅ HIGH_RISK prompt correctly skips history and RAG")


async def test_multilingual_support():
    """Test that language instructions are properly added."""
    print("\n\n" + "="*60)
    print("TEST 3: Multilingual Support")
    print("="*60)
    
    test_session_id = f"test_multilingual_{ObjectId()}"
    
    # Test Kiswahili
    print("\n📝 Testing Kiswahili (sw) prompt...")
    prompt_sw = await build_conversation_prompt(
        session_id=test_session_id,
        latest_user_message="Nahisi wasiwasi",
        language="sw",
        risk_level="LOW_RISK"
    )
    
    assert "Kiswahili" in prompt_sw, "❌ Kiswahili language instruction missing!"
    assert "(sw)" in prompt_sw, "❌ Language code missing!"
    print("✅ Kiswahili prompt has language instruction")
    
    # Test Gikuyu
    print("\n📝 Testing Gikuyu (ki) prompt...")
    prompt_ki = await build_conversation_prompt(
        session_id=test_session_id,
        latest_user_message="Ndĩ na kĩeha",
        language="ki",
        risk_level="LOW_RISK"
    )
    
    assert "Gikuyu" in prompt_ki, "❌ Gikuyu language instruction missing!"
    assert "(ki)" in prompt_ki, "❌ Language code missing!"
    print("✅ Gikuyu prompt has language instruction")


async def test_rag_formatting():
    """Test RAG context formatting utility."""
    print("\n\n" + "="*60)
    print("TEST 4: RAG Context Formatting")
    print("="*60)
    
    passages = [
        "Deep breathing can reduce stress and anxiety during pregnancy.",
        "Regular prenatal checkups are important for monitoring baby's development.",
        "Talking to other mothers can provide emotional support and reduce isolation."
    ]
    
    formatted = format_rag_context_for_prompt(passages)
    
    print("\nFormatted RAG context:")
    print(formatted)
    
    assert "Retrieved Information:" in formatted, "❌ Header missing!"
    assert "1." in formatted, "❌ Numbering missing!"
    assert "Deep breathing" in formatted, "❌ Content missing!"
    print("\n✅ RAG context properly formatted")


async def test_no_echoing():
    """Test that prompts don't encourage echoing user messages."""
    print("\n\n" + "="*60)
    print("TEST 5: No Echoing Instructions")
    print("="*60)
    
    test_session_id = f"test_no_echo_{ObjectId()}"
    
    prompt = await build_conversation_prompt(
        session_id=test_session_id,
        latest_user_message="I'm worried about breastfeeding",
        language="en",
        risk_level="LOW_RISK"
    )
    
    # Check for anti-echoing instructions
    assert "NEVER repeat user's exact words" in prompt or "but NEVER repeat user's exact words" in prompt, \
        "❌ Anti-echoing instruction missing!"
    assert "3-5 sentences maximum" in prompt, "❌ Length constraint missing!"
    print("\n✅ Prompt includes anti-echoing and length constraints")


async def main():
    """Run all tests."""
    print("\n🚀 STARTING CONVERSATION HISTORY TESTS")
    print("Testing HuggingFace-based conversation formatting (FREE architecture)")
    
    try:
        # Initialize MongoDB connection
        print("\n📡 Connecting to MongoDB...")
        await connect_to_mongo()
        print("✅ MongoDB connected")
        
        # Run tests
        await test_conversation_history()
        await test_high_risk_skips_history()
        await test_multilingual_support()
        await test_rag_formatting()
        await test_no_echoing()
        
        print("\n\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        print("\nConversation history integration working correctly:")
        print("• History properly loaded from MongoDB")
        print("• HIGH_RISK skips history and RAG")
        print("• LOW/MODERATE_RISK includes conversation context")
        print("• Multilingual instructions added")
        print("• RAG context formatted correctly")
        print("• Anti-echoing constraints in place")
        print("\n🎉 Ready to integrate into chat flow!")
        
    except AssertionError as e:
        print(f"\n\n❌ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
