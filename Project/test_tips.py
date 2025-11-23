"""Test tips extraction with logging"""
import asyncio
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.rag_service import get_supportive_answer, _tips_from_passages
from app.db.mongo import connect_to_mongo


async def main():
    await connect_to_mongo()
    print("Testing tips extraction...\n")
    
    user_message = "My baby cries all the time and I have no time for myself, I just feel overwhelmed."
    
    reply_text, sources, passages = get_supportive_answer(
        query=user_message,
        language="en",
        intent="emotional_distress",
        sentiment="sad",
        risk_level="MODERATE_RISK",
        top_k=3
    )
    
    print("RAW PASSAGES:")
    for i, p in enumerate(passages, 1):
        print(f"{i}. {p[:150]}...")
        if "i hear you" in p.lower():
            print("   ^ Contains 'I hear you'")
    
    print("\nEXTRACTED TIPS:")
    tips = _tips_from_passages(passages)
    for i, tip in enumerate(tips, 1):
        print(f"{i}. {tip}")
        if "i hear you" in tip.lower():
            print("   ^ Contains 'I hear you' - SANITIZATION FAILED!")


if __name__ == "__main__":
    asyncio.run(main())
