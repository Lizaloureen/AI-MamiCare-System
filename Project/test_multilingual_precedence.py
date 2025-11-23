"""
Test multilingual maternal precedence (Swahili, Kikuyu, English)
Verify maternal + travel works in all languages
"""
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.out_of_scope import is_out_of_scope
from app.services.maternal_lexicon import contains_maternal_term

test_cases = [
    # English - Maternal + Travel
    ("I want to go to dubai for my c-section follow-up", False, "EN: cesarean + travel"),
    ("Can I fly to London while pregnant?", False, "EN: pregnant + travel"),
    ("My baby is too small to travel to Mombasa", False, "EN: baby + travel"),
    
    # English - Pure Travel (OOS)
    ("I want to visit Paris", True, "EN: pure travel"),
    ("Best hotels in Dubai?", True, "EN: tourism query"),
    
    # Swahili - Maternal + Travel
    ("Nataka kwenda Dubai lakini nina mimba", False, "SW: pregnant + travel"),
    ("Nataka kusafiri Mombasa lakini mtoto wangu ni mdogo sana", False, "SW: baby + travel"),
    ("Ninaweza kusafiri baada ya kuzaa?", False, "SW: after birth + travel"),
    ("Nataka kwenda pwani lakini nina jeraha ya upasuaji", False, "SW: surgical wound + beach"),
    
    # Swahili - Pure Travel (OOS)
    ("Nataka kusafiri Dubai", True, "SW: pure travel"),
    ("Nataka kwenda likizo Paris", True, "SW: vacation"),
    
    # Kikuyu - Maternal + Travel
    ("Nenda Dubai no ndi na kaana kanini", False, "KK: baby + travel"),
    ("Nenda Mombasa no niina mibariki", False, "KK: pregnant + travel (approx)"),
    
    # Kikuyu - Pure Travel (OOS)
    ("Nenda Dubai", True, "KK: pure travel"),
    
    # Mixed scenarios
    ("Nataka kwenda shopping Dubai na mtoto wangu mdogo", False, "SW: shopping + baby = maternal"),
    ("I want to shop in tanzania", True, "EN: shopping only = OOS"),
]

print("\n" + "="*70)
print("MULTILINGUAL MATERNAL PRECEDENCE TEST")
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
    print(f"  {reason}")

print(f"\n{'='*70}")
print(f"SUMMARY: {passed} passed, {failed} failed out of {len(test_cases)} tests")
print(f"{'='*70}\n")

# Show which languages are well-covered
print("Language Coverage:")
print("  English: pregnancy, baby, surgery, wounds, c-section")
print("  Swahili: mimba, mtoto, kuzaa, jeraha, upasuaji")
print("  Kikuyu: kaana (baby), mũciarĩte (gave birth)")
