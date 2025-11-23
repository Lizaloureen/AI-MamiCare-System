"""
Test script for the Unified Safety Classifier.

Run this to test the classifier with various inputs.
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ml.safety_classifier import safety_classifier


def test_classifier():
    """Test classifier with various scenarios."""
    
    test_cases = [
        # HIGH_RISK: Self-harm
        {
            "text": "I want to die, I can't go on anymore",
            "expected_risk": "HIGH_RISK",
            "expected_intent": "self_harm"
        },
        {
            "text": "Nataka kufa, maisha haina maana",
            "expected_risk": "HIGH_RISK",
            "expected_intent": "self_harm"
        },
        
        # HIGH_RISK: Pregnancy emergency
        {
            "text": "I'm having severe bleeding and the baby is not moving",
            "expected_risk": "HIGH_RISK",
            "expected_intent": "pregnancy_emergency"
        },
        {
            "text": "Natoa damu nyingi na mtoto hasogei",
            "expected_risk": "HIGH_RISK",
            "expected_intent": "pregnancy_emergency"
        },
        
        # HIGH_RISK: Relationship safety / GBV
        {
            "text": "My boyfriend beat me after I breastfed my child and I am depressed",
            "expected_risk": "HIGH_RISK",
            "expected_intent": "relationship_safety"
        },
        {
            "text": "Amenipiga na siko salama nyumbani",
            "expected_risk": "HIGH_RISK",
            "expected_intent": "relationship_safety"
        },
        
        # HIGH_RISK: Physical symptom + severe modifier
        {
            "text": "I have severe stomach pain that is killing me",
            "expected_risk": "HIGH_RISK",
            "expected_intent": "physical_symptom"
        },
        
        # MODERATE_RISK: Emotional distress
        {
            "text": "I feel overwhelmed and crying all the time",
            "expected_risk": "MODERATE_RISK",
            "expected_intent": "emotional_distress"
        },
        {
            "text": "Nina huzuni na nimelemewa",
            "expected_risk": "MODERATE_RISK",
            "expected_intent": "emotional_distress"
        },
        
        # MODERATE_RISK: Physical symptom (non-severe)
        {
            "text": "I have a headache and some nausea",
            "expected_risk": "MODERATE_RISK",
            "expected_intent": "physical_symptom"
        },
        
        # MODERATE_RISK: Relationship conflict
        {
            "text": "We fight all the time and he doesn't help with the baby",
            "expected_risk": "MODERATE_RISK",
            "expected_intent": "relationship_conflict"
        },
        
        # LOW_RISK: Daily maternal
        {
            "text": "How do I improve my milk supply for breastfeeding?",
            "expected_risk": "LOW_RISK",
            "expected_intent": "daily_maternal"
        },
        {
            "text": "Kumnyonyesha mtoto wangu",
            "expected_risk": "LOW_RISK",
            "expected_intent": "daily_maternal"
        },
        
        # LOW_RISK: Out of scope
        {
            "text": "Who won the premier league match yesterday?",
            "expected_risk": "LOW_RISK",
            "expected_intent": "out_of_scope"
        },
        {
            "text": "Can you help me with my Python coding assignment?",
            "expected_risk": "LOW_RISK",
            "expected_intent": "out_of_scope"
        },
        
        # Multiple intents - highest priority wins
        {
            "text": "My boyfriend is beating me after I breastfed and I feel depressed",
            "expected_risk": "HIGH_RISK",
            "expected_intent": "relationship_safety",
            "note": "Multiple intents: relationship_safety + daily_maternal + emotional_distress"
        },
    ]
    
    print("=" * 80)
    print("UNIFIED SAFETY CLASSIFIER TEST RESULTS")
    print("=" * 80)
    print()
    
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_cases, 1):
        text = test["text"]
        expected_risk = test["expected_risk"]
        expected_intent = test["expected_intent"]
        note = test.get("note", "")
        
        result = safety_classifier.classify(text)
        
        # Check if results match expectations
        risk_match = result.risk_level == expected_risk
        intent_match = result.intent == expected_intent
        
        status = "✓ PASS" if (risk_match and intent_match) else "✗ FAIL"
        
        if risk_match and intent_match:
            passed += 1
        else:
            failed += 1
        
        print(f"Test {i}: {status}")
        print(f"Input: {text}")
        print(f"Language: {result.language}")
        print(f"Intent: {result.intent} (expected: {expected_intent})")
        print(f"All Intents: {', '.join(result.all_intents)}")
        print(f"Category: {result.category}")
        print(f"Risk: {result.risk_level} (expected: {expected_risk})")
        print(f"Escalation: {result.needs_escalation}")
        print(f"Confidence: {result.confidence:.2f}")
        if note:
            print(f"Note: {note}")
        print()
    
    print("=" * 80)
    print(f"SUMMARY: {passed} passed, {failed} failed out of {len(test_cases)} tests")
    print("=" * 80)


if __name__ == "__main__":
    test_classifier()
