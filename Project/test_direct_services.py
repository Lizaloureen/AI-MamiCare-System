#!/usr/bin/env python3
"""Direct test of chat service function to debug the anxiety issue."""

import sys
import os

# Add the backend app to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

import asyncio
from app.services.context_classifier import classify_context
from app.services.nlp_service import analyze_text

async def test_context_classification():
    """Test the context classifier directly."""
    test_message = "I feel anxious about pregnancy"
    
    print("🔍 Testing Context Classification")
    print(f"📤 Message: '{test_message}'")
    
    # Test context classification
    context_category = classify_context(test_message, "en")
    print(f"📊 Context Category: {context_category}")
    
    # This should return "EMOTIONAL", not "CRISIS"
    if context_category == "EMOTIONAL":
        print("✅ Context classification working correctly")
    else:
        print(f"❌ Unexpected context category: {context_category}")
        
    return context_category

async def test_nlp_analysis():
    """Test the NLP analysis directly."""
    test_message = "I feel anxious about pregnancy"
    
    print()
    print("🧠 Testing NLP Analysis")
    print(f"📤 Message: '{test_message}'")
    
    try:
        # Test NLP analysis
        nlp_result = await analyze_text(test_message, "en")
        
        print(f"📊 NLP Results:")
        print(f"  Intent: {nlp_result.intent}")
        print(f"  Sentiment: {nlp_result.sentiment}")
        print(f"  Risk Level: {nlp_result.risk_level_text}")
        print(f"  Symptoms: {nlp_result.symptoms}")
        
        # Check if risk level is appropriate
        if nlp_result.risk_level_text in ["LOW_RISK", "MODERATE_RISK"]:
            print("✅ NLP risk assessment appropriate")
        else:
            print(f"❌ Unexpected risk level: {nlp_result.risk_level_text}")
            
        return nlp_result
        
    except Exception as e:
        print(f"❌ NLP Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return None

async def test_crisis_keywords():
    """Test crisis keyword detection."""
    print()
    print("🚨 Testing Crisis Keyword Detection")
    
    test_messages = [
        "I feel anxious about pregnancy",  # Should NOT be crisis
        "I want to hurt myself",  # SHOULD be crisis
        "I'm thinking about suicide",  # SHOULD be crisis
    ]
    
    crisis_keywords = [
        "hurt myself", "kill myself", "suicide", "dying", "end my life",
        "want to die", "better off dead", "harm myself", "take my life"
    ]
    
    for msg in test_messages:
        lowered = msg.lower()
        is_crisis = any(keyword in lowered for keyword in crisis_keywords)
        context = classify_context(msg, "en")
        
        print(f"📤 '{msg}'")
        print(f"  Keywords Crisis: {is_crisis}")
        print(f"  Context Category: {context}")
        
        if msg == "I feel anxious about pregnancy":
            if is_crisis or context == "CRISIS":
                print("  ❌ INCORRECTLY flagged as crisis!")
            else:
                print("  ✅ Correctly NOT flagged as crisis")
        else:
            if is_crisis or context == "CRISIS":
                print("  ✅ Correctly flagged as crisis")
            else:
                print("  ❌ MISSED crisis detection")
        print()

if __name__ == "__main__":
    asyncio.run(test_context_classification())
    asyncio.run(test_nlp_analysis())
    asyncio.run(test_crisis_keywords())