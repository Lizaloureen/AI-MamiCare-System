#!/usr/bin/env python3
"""
Test intent routing using the generated dataset.

Validates that classify_intent() correctly routes messages to:
- MATERNAL_MENTAL: pregnancy/postpartum + emotional strain
- DAILY_LIFE: light neutral tasks or preferences  
- OUT_OF_SCOPE: travel/crypto/politics/general knowledge
"""

import json
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.intent_classifier import classify_intent, get_intent_explanation


def load_dataset():
    """Load the generated dataset."""
    dataset_path = Path(__file__).parent.parent / "data" / "maternal_intent_training_500.jsonl"
    
    if not dataset_path.exists():
        print(f"❌ Dataset not found: {dataset_path}")
        print("Run: python scripts/generate_maternal_intent_dataset.py")
        sys.exit(1)
    
    examples = []
    with dataset_path.open("r", encoding="utf-8") as f:
        for line in f:
            examples.append(json.loads(line))
    
    return examples


def test_intent_routing():
    """Test intent classification on the full dataset."""
    examples = load_dataset()
    
    print("=" * 80)
    print(f"INTENT ROUTING TEST - {len(examples)} examples")
    print("=" * 80)
    print()
    
    # Track results
    results = {
        "MATERNAL_MENTAL": {"correct": 0, "total": 0, "errors": []},
        "DAILY_LIFE": {"correct": 0, "total": 0, "errors": []},
        "OUT_OF_SCOPE": {"correct": 0, "total": 0, "errors": []},
    }
    
    for ex in examples:
        text = ex["text"]
        expected = ex["intent"]
        category = ex["category"]
        lang = ex["lang"]
        
        # Classify
        actual = classify_intent(text)
        
        # Track result
        results[expected]["total"] += 1
        if actual == expected:
            results[expected]["correct"] += 1
        else:
            results[expected]["errors"].append({
                "text": text,
                "expected": expected,
                "actual": actual,
                "category": category,
                "lang": lang,
            })
    
    # Print summary
    print("📊 RESULTS SUMMARY")
    print("-" * 80)
    
    total_correct = 0
    total_examples = 0
    
    for intent, data in results.items():
        correct = data["correct"]
        total = data["total"]
        accuracy = (correct / total * 100) if total > 0 else 0
        
        total_correct += correct
        total_examples += total
        
        status = "[OK]" if accuracy > 90 else "[WARN]" if accuracy > 70 else "[FAIL]"
        print(f"{status} {intent}: {correct}/{total} ({accuracy:.1f}%)")
    
    overall_accuracy = (total_correct / total_examples * 100) if total_examples > 0 else 0
    print(f"\nOVERALL: {total_correct}/{total_examples} ({overall_accuracy:.1f}%)")
    print()
    
    # Print errors by intent
    for intent, data in results.items():
        if data["errors"]:
            print(f"\nERRORS - {intent} ({len(data['errors'])} misclassified)")
            print("-" * 80)
            for i, err in enumerate(data["errors"][:10], 1):  # Show first 10
                print(f"{i}. [{err['lang']}] {err['text'][:80]}")
                print(f"   Expected: {err['expected']} ({err['category']})")
                print(f"   Got: {err['actual']}")
                
                # Show explanation for first 3 errors
                if i <= 3:
                    explain = get_intent_explanation(err['text'])
                    print(f"   Debug: {explain['routing_step']} → {explain['checks']}")
                print()
            
            if len(data["errors"]) > 10:
                print(f"   ... and {len(data['errors']) - 10} more errors")
                print()
    
    # Return success if overall accuracy > 85%
    return overall_accuracy > 85.0


def test_specific_cases():
    """Test specific critical cases."""
    print("\n" + "=" * 80)
    print("CRITICAL TEST CASES")
    print("=" * 80)
    print()
    
    test_cases = [
        {
            "text": "I want to go to Dubai",
            "expected": "OUT_OF_SCOPE",
            "reason": "Travel with no maternal context",
        },
        {
            "text": "where can I buy milk",
            "expected": "DAILY_LIFE",
            "reason": "Food query with no maternal context",
        },
        {
            "text": "my child is hungry and it's giving me a headache",
            "expected": "MATERNAL_MENTAL",
            "reason": "Child + headache = maternal stress",
        },
        {
            "text": "I want milk because my baby is crying and I'm overwhelmed",
            "expected": "MATERNAL_MENTAL",
            "reason": "Baby + overwhelmed (maternal mental-health takes priority)",
        },
        {
            "text": "bakery?",
            "expected": "DAILY_LIFE",
            "reason": "Simple food preference",
        },
        {
            "text": "Tell me about bitcoin",
            "expected": "OUT_OF_SCOPE",
            "reason": "Crypto with no maternal context",
        },
    ]
    
    all_passed = True
    
    for i, test in enumerate(test_cases, 1):
        text = test["text"]
        expected = test["expected"]
        reason = test["reason"]
        
        actual = classify_intent(text)
        passed = actual == expected
        all_passed = all_passed and passed
        
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{status} Test {i}: \"{text}\"")
        print(f"   Expected: {expected} ({reason})")
        if not passed:
            print(f"   Got: {actual}")
            explain = get_intent_explanation(text)
            print(f"   Debug: {explain}")
        print()
    
    return all_passed


def main():
    """Run all tests."""
    print("\n")
    
    # Test specific critical cases
    critical_passed = test_specific_cases()
    
    # Test full dataset
    dataset_passed = test_intent_routing()
    
    # Final verdict
    print("\n" + "=" * 80)
    if critical_passed and dataset_passed:
        print("[SUCCESS] ALL TESTS PASSED")
        print("=" * 80)
        return 0
    else:
        print("[FAILED] SOME TESTS FAILED")
        print("=" * 80)
        if not critical_passed:
            print("- Critical test cases failed")
        if not dataset_passed:
            print("- Dataset accuracy below 85%")
        return 1


if __name__ == "__main__":
    sys.exit(main())
