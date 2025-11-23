"""
Simple test for maternal + travel precedence
"""
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.out_of_scope import is_out_of_scope
from app.services.maternal_lexicon import contains_maternal_term

test_cases = [
    ("I want to go to dubai for my surgery as my wounds haven't healed", False, "Has surgery + wounds"),
    ("I want to go to the beach but my baby is too small", False, "Has baby"),
    ("Can I travel to London while pregnant?", False, "Has pregnant"),
    ("I want to go to dubai", True, "Pure travel"),
    ("I want to shop in tanzania", True, "Shopping + travel"),
    ("Best hotels in Cape Town?", True, "Pure tourism"),
    ("I'm going to Paris with my newborn but anxious", False, "Has newborn + anxious"),
    ("Should I fly to Nairobi for my cesarean section follow-up?", False, "Has cesarean"),
]

print("\n" + "="*70)
print("MATERNAL PRECEDENCE TEST")
print("="*70)

passed = 0
failed = 0

for message, expected_oos, reason in test_cases:
    has_maternal = contains_maternal_term(message)
    is_oos = is_out_of_scope(message)
    
    status = "PASS" if is_oos == expected_oos else "FAIL"
    if status == "PASS":
        passed += 1
    else:
        failed += 1
    
    print(f"\n[{status}] {message}")
    print(f"  Expected OOS: {expected_oos}, Got: {is_oos}")
    print(f"  Has maternal: {has_maternal}")
    print(f"  Reason: {reason}")

print(f"\n{'='*70}")
print(f"SUMMARY: {passed} passed, {failed} failed out of {len(test_cases)} tests")
print(f"{'='*70}")
