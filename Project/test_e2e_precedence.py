"""
End-to-end test: Verify maternal + travel gets maternal support (not OOS)
"""
import sys
import asyncio
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.chat_service import process_chat_message
from app.db.mongo import connect_to_mongo

async def test_e2e():
    await connect_to_mongo()
    
    test_cases = [
        {
            "msg": "I want to go to dubai for my surgery as my wounds haven't healed",
            "expect": "MATERNAL",
        },
        {
            "msg": "I want to go to the beach but my baby is too small and scared of sun burn",
            "expect": "MATERNAL",
        },
        {
            "msg": "I want to go to dubai",
            "expect": "OUT_OF_SCOPE",
        },
    ]
    
    print("\n" + "="*70)
    print("END-TO-END TEST: Maternal + Travel Routing")
    print("="*70)
    
    for idx, tc in enumerate(test_cases, 1):
        msg = tc["msg"]
        expect = tc["expect"]
        
        print(f"\n[Test {idx}] {msg[:60]}...")
        print(f"Expected: {expect}")
        
        chat_response, _ = await process_chat_message(msg, "test_e2e", "en")
        category = chat_response.context_category
        response = chat_response.bot_reply[:100]
        
        is_maternal = category not in ["OUT_OF_SCOPE", "SMALL_TALK"]
        actual = "MATERNAL" if is_maternal else category
        
        status = "PASS" if actual == expect else "FAIL"
        
        print(f"Actual: {category}")
        print(f"Response: {response}...")
        print(f"Status: {status}")
    
    print("\n" + "="*70)

if __name__ == "__main__":
    asyncio.run(test_e2e())
