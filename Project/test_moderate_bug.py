"""
Quick test to see if MODERATE is being added to bot_reply
"""
import asyncio
from backend.app.services.chat_service import process_chat_message


async def test_moderate_in_text():
    message = "my child is crying so much and I cant handle it anymore am giving up"
    
    result, metadata = await process_chat_message(
        user_message=message,
        user_id="test_moderate",
        language="en",
        session_id="test_moderate_session"
    )
    
    print("="*70)
    print("MESSAGE:", message)
    print("="*70)
    print("BOT_REPLY:")
    print(result.bot_reply)
    print("="*70)
    print("RISK_LEVEL_TEXT:", result.risk_level_text)
    print("CONTEXT_CATEGORY:", result.context_category)
    print("="*70)
    
    # Check if MODERATE appears in text
    if "MODERATE" in result.bot_reply:
        print("❌ ERROR: 'MODERATE' found in bot_reply text!")
        print("Position:", result.bot_reply.index("MODERATE"))
    else:
        print("✅ PASS: No 'MODERATE' in bot_reply text")
    
    if "moderate" in result.bot_reply.lower() and "moderate" not in message.lower():
        print("⚠️  WARNING: 'moderate' found in bot_reply (case-insensitive)")
    
    return result


if __name__ == "__main__":
    asyncio.run(test_moderate_in_text())
