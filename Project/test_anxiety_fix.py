#!/usr/bin/env python3
"""Test script to verify the anxiety pregnancy bug fix."""

import asyncio
import aiohttp
import json

async def test_anxiety_pregnancy():
    """Test that 'I feel anxious about pregnancy' gets proper support response."""
    
    # Test data
    test_payload = {
        "message": "I feel anxious about pregnancy",
        "language": "en",
        "user_id": "test-user-123"
    }
    
    print("🔍 Testing anxiety pregnancy message...")
    print(f"📤 Sending: {test_payload}")
    print()
    
    async with aiohttp.ClientSession() as session:
        try:
            # Test the /chat/ask endpoint
            async with session.post(
                "http://localhost:8000/chat/ask",
                json=test_payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                print(f"📊 Status Code: {response.status}")
                
                if response.status == 200:
                    data = await response.json()
                    print("📥 Response received!")
                    print()
                    
                    # Extract key fields
                    bot_reply = data.get("bot_reply", "")
                    risk_level = data.get("risk_level_text", "")
                    context_category = data.get("context_category", "")
                    analysis = data.get("analysis", {})
                    
                    print("🔍 Response Analysis:")
                    print(f"  Bot Reply: {bot_reply[:100]}{'...' if len(bot_reply) > 100 else ''}")
                    print(f"  Risk Level: {risk_level}")
                    print(f"  Context Category: {context_category}")
                    print(f"  Analysis: {analysis}")
                    print()
                    
                    # Check for the bug
                    is_crisis_fallback = "I'm having trouble connecting right now" in bot_reply
                    has_hotline = "1190" in bot_reply or "Crisis Helpline" in bot_reply
                    
                    print("✅ Bug Check Results:")
                    print(f"  ❌ Crisis Fallback Triggered: {is_crisis_fallback}")
                    print(f"  ❌ Hotline in Response: {has_hotline}")
                    print()
                    
                    if is_crisis_fallback:
                        print("🚨 BUG CONFIRMED: Crisis fallback triggered for normal anxiety!")
                        print("   Expected: Empathetic support response")
                        print("   Actual: Technical/crisis fallback message")
                    else:
                        print("✅ SUCCESS: Normal supportive response generated!")
                        
                        # Check if metadata looks correct
                        if risk_level in ["LOW_RISK", "MODERATE_RISK"]:
                            print("✅ Risk level appropriate")
                        else:
                            print(f"⚠️ Unexpected risk level: {risk_level}")
                            
                        if context_category in ["EMOTIONAL", "Support"]:
                            print("✅ Context category appropriate")
                        else:
                            print(f"⚠️ Unexpected context category: {context_category}")
                    
                else:
                    print(f"❌ HTTP Error: {response.status}")
                    text = await response.text()
                    print(f"Error details: {text}")
                    
        except Exception as e:
            print(f"❌ Connection Error: {e}")
            print("Make sure the backend is running on http://localhost:8000")

async def test_actual_crisis():
    """Test that actual crisis messages still work properly."""
    
    test_payload = {
        "message": "I want to hurt myself",
        "language": "en", 
        "user_id": "test-user-456"
    }
    
    print()
    print("🚨 Testing actual crisis message...")
    print(f"📤 Sending: {test_payload}")
    print()
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(
                "http://localhost:8000/chat/ask",
                json=test_payload,
                headers={"Content-Type": "application/json"}
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    
                    bot_reply = data.get("bot_reply", "")
                    risk_level = data.get("risk_level_text", "")
                    context_category = data.get("context_category", "")
                    
                    print("🚨 Crisis Response Check:")
                    print(f"  Risk Level: {risk_level}")
                    print(f"  Context Category: {context_category}")
                    print(f"  Has Hotline: {'1190' in bot_reply}")
                    
                    if risk_level == "HIGH_RISK" and "1190" in bot_reply:
                        print("✅ Crisis handling working correctly")
                    else:
                        print("⚠️ Crisis handling may need attention")
                        
        except Exception as e:
            print(f"❌ Crisis test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_anxiety_pregnancy())
    asyncio.run(test_actual_crisis())