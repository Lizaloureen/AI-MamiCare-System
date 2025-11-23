"""Quick test to check for empathy line repetition."""
import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app.api.chat_endpoints import send_chat_message_v2_endpoint
from app.models.requests import ChatRequest


async def test_repetition():
    """Test that 'I hear you' doesn't appear twice in responses."""
    print("Testing empathy line repetition fix...\n")
    
    # Turn 2 - should trigger MODERATE_RISK and empathy
    request = ChatRequest(
        message="My baby cries all the time and I have no time for myself, I just feel overwhelmed.",
        user_id="test_user_repetition",
        session_id="test_session_repetition",
        language="en"
    )
    
    response = await send_chat_message_v2_endpoint(request)
    
    print(f"BOT: {response.bot_reply}\n")
    print(f"Risk: {response.risk_level_text}")
    
    # Check for repetition
    bot_reply = response.bot_reply
    i_hear_you_count = bot_reply.lower().count("i hear you")
    
    if i_hear_you_count == 0:
        print("\n✓ PASS: No empathy line (might be okay depending on context)")
    elif i_hear_you_count == 1:
        print("\n✓ PASS: Single empathy line (no repetition)")
    else:
        print(f"\n✗ FAIL: 'I hear you' appears {i_hear_you_count} times (repetition detected)")
        
        # Show each occurrence
        import re
        matches = list(re.finditer(r"I hear you[^.]*\.", bot_reply, re.IGNORECASE))
        for i, match in enumerate(matches, 1):
            print(f"  Occurrence {i}: {match.group()}")


if __name__ == "__main__":
    from app.database.mongodb import connect_to_mongodb
    connect_to_mongodb()
    asyncio.run(test_repetition())
