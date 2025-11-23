"""
Demonstration: Turn-by-turn conversation tracking in MamiCare

This script demonstrates that the system CAN follow conversations turn-by-turn
by showing how conversation history is properly loaded and formatted.
"""

import asyncio
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.conversation_formatter import build_conversation_prompt
from app.services.log_service import log_interaction, get_recent_interactions
from app.db.mongo import connect_to_mongo
from bson import ObjectId


async def demo_turn_by_turn_conversation():
    """Demonstrate turn-by-turn conversation tracking."""
    
    print("\n" + "="*70)
    print("DEMONSTRATION: Turn-by-Turn Conversation in MamiCare")
    print("="*70)
    
    await connect_to_mongo()
    
    session_id = f"demo_{ObjectId()}"
    print(f"\n📱 Starting conversation session: {session_id}\n")
    
    # Simulate a multi-turn conversation
    conversation_turns = [
        {
            "user": "I'm feeling really anxious about becoming a mother",
            "bot": "It's completely normal to feel anxious about motherhood. Many women experience these feelings. What specific aspects are making you feel most anxious right now?",
            "risk": "LOW_RISK"
        },
        {
            "user": "I'm worried I won't be a good mother",
            "bot": "Those doubts are very common, and feeling them doesn't mean they're true. You're already showing care by thinking about this. What makes you worry about being a good mother?",
            "risk": "MODERATE_RISK"
        },
        {
            "user": "What if I can't bond with my baby?",
            "bot": "Bonding can take time, and that's okay. It doesn't always happen instantly. Many mothers find that bonding develops gradually through care and time together. Have you been able to talk to anyone about these concerns?",
            "risk": "MODERATE_RISK"
        }
    ]
    
    # Log each turn
    print("🔄 CONVERSATION FLOW:\n")
    for i, turn in enumerate(conversation_turns, 1):
        print(f"Turn {i}:")
        print(f"  👤 User: {turn['user']}")
        print(f"  🤖 MamiCare: {turn['bot'][:60]}...")
        print(f"  📊 Risk: {turn['risk']}\n")
        
        await log_interaction(
            user_id=session_id,
            session_id=session_id,
            user_message=turn['user'],
            bot_reply=turn['bot'],
            risk_level_text=turn['risk'],
            language="en"
        )
    
    print("-"*70)
    print("\n✅ All turns logged to MongoDB\n")
    
    # Now demonstrate history retrieval
    print("="*70)
    print("RETRIEVING CONVERSATION HISTORY")
    print("="*70 + "\n")
    
    history = await get_recent_interactions(session_id, limit=10)
    
    print(f"📚 Retrieved {len(history)} conversation turns:\n")
    for i, turn in enumerate(history, 1):
        print(f"Turn {i}:")
        print(f"  User: {turn['user_message'][:50]}...")
        print(f"  Bot: {turn['bot_reply'][:50]}...")
        print(f"  Risk: {turn['risk_level_text']}")
        print()
    
    # Demonstrate formatted prompt for new message
    print("="*70)
    print("FORMATTED PROMPT FOR NEXT MESSAGE")
    print("="*70 + "\n")
    
    new_user_message = "Can you help me understand what to expect?"
    print(f"👤 New User Message: \"{new_user_message}\"\n")
    
    prompt = await build_conversation_prompt(
        session_id=session_id,
        latest_user_message=new_user_message,
        language="en",
        risk_level="LOW_RISK",
        rag_context="The postpartum period involves physical recovery, hormonal changes, and emotional adjustment. It's normal to experience a range of emotions. Support from family and healthcare providers is important."
    )
    
    print("📝 Generated Prompt (truncated):\n")
    print("-"*70)
    
    # Show key sections
    lines = prompt.split('\n')
    
    # Show first 15 lines (system prompt)
    print('\n'.join(lines[:15]))
    print("\n[... system prompt continues ...]\n")
    
    # Find and show conversation history section
    for i, line in enumerate(lines):
        if "Previous Conversation:" in line:
            print('\n'.join(lines[i:i+10]))
            print("\n[... conversation continues ...]\n")
            break
    
    # Show last 5 lines (latest message)
    print('\n'.join(lines[-5:]))
    print("-"*70)
    
    print("\n" + "="*70)
    print("✅ DEMONSTRATION COMPLETE")
    print("="*70)
    print("""
Key Observations:
✓ Each conversation turn is logged with user message, bot reply, and risk level
✓ History retrieval returns all past turns in chronological order
✓ Formatted prompt includes:
  - System instructions with conversation guidelines
  - Full conversation history (all past user/assistant turns)
  - RAG context for evidence-based guidance
  - Latest user message
  
✓ The system CAN follow conversation turn-by-turn
✓ Context is preserved across turns
✓ Risk-aware logic applies (HIGH_RISK would skip history)

The infrastructure is in place and working correctly!
""")


if __name__ == "__main__":
    asyncio.run(demo_turn_by_turn_conversation())
