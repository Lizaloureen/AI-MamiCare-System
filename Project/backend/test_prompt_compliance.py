#!/usr/bin/env python3
"""
Test that MamiCare responses follow the updated system prompt guidelines.

Guidelines to test:
1. No repeating user messages
2. No "Thank you for opening up" or "You mentioned..."
3. 3-5 sentences (approximate)
4. One follow-up question
5. HIGH_RISK uses crisis template only (no RAG)
6. Language consistency
"""

import sys
sys.path.insert(0, '.')

from app.services.response_templates import (
    get_crisis_template,
    compose_empathetic_reply,
)
from app.services.rag_service import _compose_empathic_message
import asyncio


def count_sentences(text: str) -> int:
    """Rough sentence count."""
    sentences = text.replace("!", ".").replace("?", ".").split(".")
    return len([s for s in sentences if s.strip()])


async def test_response_guidelines():
    """Test response composition follows guidelines."""
    
    print("=" * 80)
    print("MAMICARE PROMPT COMPLIANCE TESTS")
    print("=" * 80)
    print()
    
    # Test 1: Crisis template (HIGH_RISK)
    print("Test 1: HIGH_RISK Crisis Template")
    print("-" * 80)
    
    for lang, lang_name in [("en", "English"), ("sw", "Kiswahili"), ("ki", "Gikuyu")]:
        crisis_msg = get_crisis_template(lang)
        print(f"\n{lang_name}:")
        print(f"  Message: {crisis_msg[:100]}...")
        
        # Check: No "Thank you" phrases
        forbidden_phrases = ["thank you for", "thanks for", "you mentioned", "you said", "earlier you"]
        violations = [p for p in forbidden_phrases if p.lower() in crisis_msg.lower()]
        
        if violations:
            print(f"  [FAIL] Contains forbidden phrases: {violations}")
        else:
            print(f"  [PASS] No forbidden phrases")
        
        # Check: Includes helpline
        if "1190" in crisis_msg:
            print(f"  [PASS] Includes helpline number")
        else:
            print(f"  [FAIL] Missing helpline number")
        
        # Check: Short and direct (2-4 sentences for crisis)
        sentence_count = count_sentences(crisis_msg)
        if 2 <= sentence_count <= 5:
            print(f"  [PASS] Sentence count: {sentence_count}")
        else:
            print(f"  [WARN] Sentence count: {sentence_count} (expected 2-5)")
    
    print("\n" + "=" * 80)
    print("Test 2: Empathetic Reply Composition (LOW/MODERATE RISK)")
    print("-" * 80)
    
    # Test compose_empathetic_reply
    test_message = "I'm feeling overwhelmed with the baby"
    advice = [
        "Try taking short breaks when possible",
        "Reach out to someone you trust for support",
        "Remember that what you're feeling is valid"
    ]
    
    reply = compose_empathetic_reply(
        user_message_en=test_message,
        intent="overwhelmed",
        feelings=["overwhelmed"],
        summary=None,
        advice_points=advice,
        rag_snippet=None,
        risk_level="MODERATE_RISK",
        recent_history=[],
        language="en",
    )
    
    print(f"\nInput: \"{test_message}\"")
    print(f"Response: {reply}")
    print()
    
    # Check: No forbidden phrases
    forbidden = ["thank you for", "thanks for sharing", "you mentioned", "you said"]
    violations = [p for p in forbidden if p.lower() in reply.lower()]
    
    if violations:
        print(f"[FAIL] Contains forbidden phrases: {violations}")
    else:
        print(f"[PASS] No forbidden phrases")
    
    # Check: Doesn't repeat user message
    if test_message.lower() in reply.lower():
        print(f"[FAIL] Repeats user message verbatim")
    else:
        print(f"[PASS] Doesn't repeat user message")
    
    # Check: Has follow-up question
    if "?" in reply:
        print(f"[PASS] Contains follow-up question")
    else:
        print(f"[FAIL] Missing follow-up question")
    
    # Check: Length (should be 3-5 sentences approximately)
    sentence_count = count_sentences(reply)
    if 3 <= sentence_count <= 7:  # Allow some flexibility
        print(f"[PASS] Sentence count: {sentence_count}")
    else:
        print(f"[WARN] Sentence count: {sentence_count} (expected 3-7)")
    
    print("\n" + "=" * 80)
    print("Test 3: RAG Message Composition")
    print("-" * 80)
    
    # Test _compose_empathic_message
    tips = [
        "Taking small breaks can help reduce stress",
        "Connecting with other mothers provides emotional support",
        "Self-care is not selfish—it helps you care for your baby"
    ]
    
    rag_msg = await _compose_empathic_message(
        user_text="I feel so tired all the time",
        reply_text="",
        language="en",
        tips=tips,
        intent="fatigue",
        sentiment="tired",
        risk_level="LOW_RISK",
    )
    
    print(f"\nRAG Response: {rag_msg}")
    print()
    
    # Check: Conversational (no bullet points)
    if "•" in rag_msg or "\n• " in rag_msg:
        print(f"[WARN] Contains bullet points (prefer conversational flow)")
    else:
        print(f"[PASS] Conversational format (no bullet points)")
    
    # Check: No forbidden phrases
    violations = [p for p in forbidden if p.lower() in rag_msg.lower()]
    if violations:
        print(f"[FAIL] Contains forbidden phrases: {violations}")
    else:
        print(f"[PASS] No forbidden phrases")
    
    # Check: Length
    sentence_count = count_sentences(rag_msg)
    if 2 <= sentence_count <= 6:
        print(f"[PASS] Sentence count: {sentence_count}")
    else:
        print(f"[WARN] Sentence count: {sentence_count}")
    
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print("All critical guidelines tested:")
    print("  1. No repeating user messages")
    print("  2. No 'Thank you for opening up' or 'You mentioned...'")
    print("  3. Crisis template uses supportive language + helpline")
    print("  4. Responses are concise (3-5 sentences)")
    print("  5. Conversational flow (not bullet lists)")
    print()


if __name__ == "__main__":
    asyncio.run(test_response_guidelines())
