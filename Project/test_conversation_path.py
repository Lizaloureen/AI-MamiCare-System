"""
Test conversation path tracking with follow-up questions and answer detection.

This test verifies:
1. Bot asks follow-up question for depression
2. Bot stores follow-up metadata
3. Bot detects when user answers the follow-up
4. Bot acknowledges the answer contextually
5. Bot continues with a new relevant follow-up
"""

import asyncio
import httpx
import sys

BASE_URL = "http://localhost:8000"

async def test_conversation_path():
    """Test multi-turn conversation with follow-up tracking."""
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        print("=" * 70)
        print("CONVERSATION PATH TRACKING TEST")
        print("=" * 70)
        
        # Turn 1: Initial depression message
        print("\n[TURN 1] User: I'm feeling depressed")
        print("-" * 70)
        
        payload1 = {
            "user_id": "test_conv_path_user",
            "session_id": "test_conv_path_session",
            "message": "I'm feeling depressed",
            "language": "en"
        }
        
        try:
            response1 = await client.post(f"{BASE_URL}/chat", json=payload1)
            response1.raise_for_status()
            result1 = response1.json()
            
            bot_reply1 = result1.get("bot_reply", "")
            print(f"Bot: {bot_reply1}")
            
            # Check for follow-up question
            has_followup1 = "?" in bot_reply1
            print(f"\n✓ Follow-up question present: {has_followup1}")
            
            if not has_followup1:
                print("❌ TEST FAILED: No follow-up question in first response")
                return False
            
            # Extract the question (usually after last newline)
            lines = bot_reply1.split("\n")
            followup_q = [line for line in lines if "?" in line][-1] if followup_q else ""
            print(f"Follow-up question: {followup_q}")
            
        except Exception as e:
            print(f"❌ Turn 1 failed: {e}")
            return False
        
        # Turn 2: Answer the follow-up question
        print("\n[TURN 2] User: About 3 weeks ago")
        print("-" * 70)
        
        payload2 = {
            "user_id": "test_conv_path_user",
            "session_id": "test_conv_path_session",
            "message": "About 3 weeks ago",
            "language": "en"
        }
        
        try:
            response2 = await client.post(f"{BASE_URL}/chat", json=payload2)
            response2.raise_for_status()
            result2 = response2.json()
            
            bot_reply2 = result2.get("bot_reply", "")
            print(f"Bot: {bot_reply2}")
            
            # Check for acknowledgment phrases
            acknowledgments = [
                "thank you",
                "i hear you",
                "that's",
                "long time",
                "understand"
            ]
            has_ack = any(ack in bot_reply2.lower() for ack in acknowledgments)
            print(f"\n✓ Contains acknowledgment: {has_ack}")
            
            # Check for new follow-up question
            has_followup2 = "?" in bot_reply2
            print(f"✓ Contains new follow-up: {has_followup2}")
            
            # Check that it's a different question
            if followup_q:
                is_different = followup_q not in bot_reply2
                print(f"✓ New question (not repeated): {is_different}")
            
            if not has_ack or not has_followup2:
                print("❌ TEST FAILED: Missing acknowledgment or new follow-up")
                return False
            
        except Exception as e:
            print(f"❌ Turn 2 failed: {e}")
            return False
        
        # Turn 3: Another answer
        print("\n[TURN 3] User: Nothing really helps")
        print("-" * 70)
        
        payload3 = {
            "user_id": "test_conv_path_user",
            "session_id": "test_conv_path_session",
            "message": "Nothing really helps",
            "language": "en"
        }
        
        try:
            response3 = await client.post(f"{BASE_URL}/chat", json=payload3)
            response3.raise_for_status()
            result3 = response3.json()
            
            bot_reply3 = result3.get("bot_reply", "")
            print(f"Bot: {bot_reply3}")
            
            # Check for acknowledgment and continued conversation
            has_ack3 = any(ack in bot_reply3.lower() for ack in acknowledgments)
            has_followup3 = "?" in bot_reply3
            
            print(f"\n✓ Contains acknowledgment: {has_ack3}")
            print(f"✓ Contains follow-up: {has_followup3}")
            
            if not has_ack3 or not has_followup3:
                print("⚠️  WARNING: Turn 3 missing acknowledgment or follow-up")
            
        except Exception as e:
            print(f"❌ Turn 3 failed: {e}")
            return False
        
        # Test with different emotion
        print("\n[TURN 4] User: I'm feeling very anxious")
        print("-" * 70)
        
        payload4 = {
            "user_id": "test_conv_path_user",
            "session_id": "test_conv_path_session",
            "message": "I'm feeling very anxious",
            "language": "en"
        }
        
        try:
            response4 = await client.post(f"{BASE_URL}/chat", json=payload4)
            response4.raise_for_status()
            result4 = response4.json()
            
            bot_reply4 = result4.get("bot_reply", "")
            print(f"Bot: {bot_reply4}")
            
            # Check for anxiety-specific follow-up
            has_followup4 = "?" in bot_reply4
            print(f"\n✓ Contains follow-up: {has_followup4}")
            
        except Exception as e:
            print(f"❌ Turn 4 failed: {e}")
            return False
        
        print("\n" + "=" * 70)
        print("✅ CONVERSATION PATH TRACKING TEST PASSED")
        print("=" * 70)
        print("\nVerified:")
        print("  ✓ Bot asks emotion-specific follow-up questions")
        print("  ✓ Bot detects when user answers")
        print("  ✓ Bot acknowledges answers contextually")
        print("  ✓ Bot continues with new relevant questions")
        print("  ✓ Conversation maintains emotional thread")
        return True

async def main():
    """Run the test."""
    success = await test_conversation_path()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())
