"""
Simple Multilingual Conversation Test
Tests 3 turns in each language without unicode characters
"""

import asyncio
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.chat_service import generate_chat_response
from app.db.mongo import connect_to_mongo
from bson import ObjectId


async def test_english():
    """Test English 3-turn conversation."""
    print("\n" + "="*70)
    print("TEST 1: ENGLISH")
    print("="*70)
    
    session_id = f"test_en_{ObjectId()}"
    
    # Turn 1
    print("\nTurn 1:")
    print("USER: I've been feeling neglected since the baby cries every time. What should I do?")
    response1, _ = await generate_chat_response(
        session_id=session_id,
        user_message="I've been feeling neglected since the baby cries every time. What should I do?",
        language="en",
        user_id=session_id
    )
    print(f"BOT: {response1.bot_reply}")
    print(f"Risk: {response1.risk_level_text}")
    
    # Turn 2
    await asyncio.sleep(1)
    print("\nTurn 2:")
    print("USER: My baby cries all the time and I have no time for myself, I just feel overwhelmed.")
    response2, _ = await generate_chat_response(
        session_id=session_id,
        user_message="My baby cries all the time and I have no time for myself, I just feel overwhelmed.",
        language="en",
        user_id=session_id
    )
    print(f"BOT: {response2.bot_reply}")
    print(f"Risk: {response2.risk_level_text}")
    
    # Turn 3
    await asyncio.sleep(1)
    print("\nTurn 3:")
    print("USER: The constant crying and demands are the hardest, but the easiest is that I love being a mother.")
    response3, _ = await generate_chat_response(
        session_id=session_id,
        user_message="The constant crying and demands are the hardest, but the easiest is that I love being a mother.",
        language="en",
        user_id=session_id
    )
    print(f"BOT: {response3.bot_reply}")
    print(f"Risk: {response3.risk_level_text}")
    
    return response1, response2, response3


async def test_kiswahili():
    """Test Kiswahili 3-turn conversation."""
    print("\n" + "="*70)
    print("TEST 2: KISWAHILI")
    print("="*70)
    
    session_id = f"test_sw_{ObjectId()}"
    
    # Turn 1
    print("\nTurn 1:")
    print("USER: Nimekuwa nikihisi kama sithaminiwi kwa sababu mtoto analia kila wakati. Nafaa nifanye nini?")
    response1, _ = await generate_chat_response(
        session_id=session_id,
        user_message="Nimekuwa nikihisi kama sithaminiwi kwa sababu mtoto analia kila wakati. Nafaa nifanye nini?",
        language="sw",
        user_id=session_id
    )
    print(f"BOT: {response1.bot_reply}")
    print(f"Risk: {response1.risk_level_text}")
    
    # Turn 2
    await asyncio.sleep(1)
    print("\nTurn 2:")
    print("USER: Mtoto analia kila wakati sina muda kabisa wa kujipumzisha, nahisi nimezidiwa.")
    response2, _ = await generate_chat_response(
        session_id=session_id,
        user_message="Mtoto analia kila wakati sina muda kabisa wa kujipumzisha, nahisi nimezidiwa.",
        language="sw",
        user_id=session_id
    )
    print(f"BOT: {response2.bot_reply}")
    print(f"Risk: {response2.risk_level_text}")
    
    # Turn 3
    await asyncio.sleep(1)
    print("\nTurn 3:")
    print("USER: Kilio na mahitaji ya mtoto ndiyo sehemu ngumu zaidi, lakini sehemu rahisi ni kwamba mimi ni mama.")
    response3, _ = await generate_chat_response(
        session_id=session_id,
        user_message="Kilio na mahitaji ya mtoto ndiyo sehemu ngumu zaidi, lakini sehemu rahisi ni kwamba mimi ni mama.",
        language="sw",
        user_id=session_id
    )
    print(f"BOT: {response3.bot_reply}")
    print(f"Risk: {response3.risk_level_text}")
    
    return response1, response2, response3


async def test_gikuyu():
    """Test Gikuyu 3-turn conversation."""
    print("\n" + "="*70)
    print("TEST 3: GIKUYU")
    print("="*70)
    
    session_id = f"test_ki_{ObjectId()}"
    
    # Turn 1
    print("\nTurn 1:")
    print("USER: Ndirathwo muno ni undo wa kurira kwa mwana wakwa hindi ciothe. Ni kii ngiika?")
    response1, _ = await generate_chat_response(
        session_id=session_id,
        user_message="Ndirathwo muno ni undo wa kurira kwa mwana wakwa hindi ciothe. Ni kii ngiika?",
        language="ki",
        user_id=session_id
    )
    print(f"BOT: {response1.bot_reply}")
    print(f"Risk: {response1.risk_level_text}")
    
    # Turn 2
    await asyncio.sleep(1)
    print("\nTurn 2:")
    print("USER: Mwana aririaga hindi ciothe na ndina ihinda ria kwihuruka, ndiraiguithia ndi kuremwo muno.")
    response2, _ = await generate_chat_response(
        session_id=session_id,
        user_message="Mwana aririaga hindi ciothe na ndina ihinda ria kwihuruka, ndiraiguithia ndi kuremwo muno.",
        language="ki",
        user_id=session_id
    )
    print(f"BOT: {response2.bot_reply}")
    print(f"Risk: {response2.risk_level_text}")
    
    # Turn 3
    await asyncio.sleep(1)
    print("\nTurn 3:")
    print("USER: Kurira na mahitaji ni kundo kuria kuri uritu muno, no undo uria muhuhu ni ati ni nyina na niendete kuriha kiira.")
    response3, _ = await generate_chat_response(
        session_id=session_id,
        user_message="Kurira na mahitaji ni kundo kuria kuri uritu muno, no undo uria muhuhu ni ati ni nyina na niendete kuriha kiira.",
        language="ki",
        user_id=session_id
    )
    print(f"BOT: {response3.bot_reply}")
    print(f"Risk: {response3.risk_level_text}")
    
    return response1, response2, response3


async def main():
    """Run all tests."""
    print("\nMAMICARE MULTILINGUAL CONVERSATION TESTS")
    print("Testing turn-by-turn conversation in 3 languages\n")
    
    await connect_to_mongo()
    print("Connected to MongoDB")
    
    # Run tests
    en1, en2, en3 = await test_english()
    sw1, sw2, sw3 = await test_kiswahili()
    ki1, ki2, ki3 = await test_gikuyu()
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    print(f"\nEnglish risks: {en1.risk_level_text} -> {en2.risk_level_text} -> {en3.risk_level_text}")
    print(f"Kiswahili risks: {sw1.risk_level_text} -> {sw2.risk_level_text} -> {sw3.risk_level_text}")
    print(f"Gikuyu risks: {ki1.risk_level_text} -> {ki2.risk_level_text} -> {ki3.risk_level_text}")
    print("\nAll tests completed!")


if __name__ == "__main__":
    asyncio.run(main())
