"""Test NLP classification for the overwhelm message"""
import asyncio
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.nlp_service import analyze_text
from app.db.mongo import connect_to_mongo


async def main():
    await connect_to_mongo()
    print("Testing NLP classification...\n")
    
    messages = [
        "I've been feeling neglected since the baby cries every time.",
        "My baby cries all the time and I have no time for myself, I just feel overwhelmed.",
    ]
    
    for msg in messages:
        result = await analyze_text(msg, language="en")
        print(f"Message: {msg}")
        print(f"Intent: {result.intent}")
        print(f"Sentiment: {result.sentiment}")
        print(f"Risk: {result.risk_level_text}\n")


if __name__ == "__main__":
    asyncio.run(main())
