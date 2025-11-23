"""Quick English test to verify conversation flow"""
import asyncio
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.chat_service import generate_chat_response
from app.db.mongo import connect_to_mongo
from bson import ObjectId


async def main():
    await connect_to_mongo()
    print("Connected to MongoDB\n")
    
    session_id = f"quick_test_{ObjectId()}"
    
    # Turn 1 - LOW_RISK
    print("Turn 1:")
    print("USER: I've been feeling neglected since the baby cries every time.")
    r1, _ = await generate_chat_response(
        session_id=session_id,
        user_message="I've been feeling neglected since the baby cries every time.",
        language="en",
        user_id=session_id
    )
    print(f"BOT: {r1.bot_reply}\n")
    
    # Check for forbidden phrases
    forbidden = ["thanks for sharing", "thank you for", "you mentioned", "you said"]
    reply_lower = r1.bot_reply.lower()
    issues = [phrase for phrase in forbidden if phrase in reply_lower]
    
    if issues:
        print(f"FAIL Turn 1: Found forbidden phrases: {issues}")
    else:
        print("PASS Turn 1: No forbidden phrases")
    print(f"Risk: {r1.risk_level_text}\n")
    
    # Turn 2 - MODERATE_RISK (should trigger empathy)
    print("Turn 2:")
    print("USER: My baby cries all the time and I have no time for myself, I just feel overwhelmed.")
    r2, _ = await generate_chat_response(
        session_id=session_id,
        user_message="My baby cries all the time and I have no time for myself, I just feel overwhelmed.",
        language="en",
        user_id=session_id
    )
    print(f"BOT: {r2.bot_reply}\n")
    
    # Check for repetition
    i_hear_count = r2.bot_reply.lower().count("i hear you")
    if i_hear_count > 1:
        print(f"FAIL Turn 2: 'I hear you' appears {i_hear_count} times (repetition)")
    else:
        print(f"PASS Turn 2: No repetition ('I hear you' appears {i_hear_count} time)")
    print(f"Risk: {r2.risk_level_text}")


if __name__ == "__main__":
    asyncio.run(main())
