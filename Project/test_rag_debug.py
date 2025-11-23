"""Test to see exactly where repetition happens"""
import asyncio
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.rag_service import generate_empathetic_reply
from app.db.mongo import connect_to_mongo


async def main():
    await connect_to_mongo()
    print("Testing RAG service directly...\n")
    
    user_message = "My baby cries all the time and I have no time for myself, I just feel overwhelmed."
    
    reply, sources, passages = await generate_empathetic_reply(
        user_text=user_message,
        language="en",
        intent="expressing_overwhelm",
        sentiment="sad",
        risk_level="MODERATE_RISK",
        session_id="test_debug"
    )
    
    print(f"USER: {user_message}\n")
    print(f"BOT REPLY:\n{reply}\n")
    print(f"'I hear you' count: {reply.lower().count('i hear you')}\n")
    
    print("RAG Passages retrieved:")
    for i, passage in enumerate(passages, 1):
        print(f"{i}. {passage[:100]}...")
        if "i hear you" in passage.lower():
            print(f"   ^ Contains 'I hear you'")


if __name__ == "__main__":
    asyncio.run(main())
