"""
Debug script to trace why RAG is not being called for maternal messages
"""
import sys
import asyncio
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.chat_service import process_chat_message
from app.services.maternal_lexicon import contains_maternal_term
from app.db.mongo import connect_to_mongo

async def debug_rag_flow():
    """Debug RAG flow for maternal messages"""
    await connect_to_mongo()
    
    test_message = "my child is sick and I feel overwhelmed"
    test_phone = "+1234567890"
    
    print("\n" + "="*70)
    print("RAG FLOW DEBUG")
    print("="*70)
    print(f"\nMessage: \"{test_message}\"")
    print(f"Has maternal term: {contains_maternal_term(test_message)}")
    
    print("\n--- Processing message ---")
    chat_response, analysis_dict = await process_chat_message(test_message, test_phone, "en")
    
    print(f"\nContext Category: {chat_response.context_category}")
    print(f"Sources: {len(chat_response.sources or [])}")
    print(f"Response: {chat_response.bot_reply[:200]}...")
    print(f"\nAnalysis: {analysis_dict}")
    
if __name__ == "__main__":
    asyncio.run(debug_rag_flow())
