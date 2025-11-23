"""
Quick test for "I want to shop in tanzania" detection
"""
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.out_of_scope import is_out_of_scope
from app.services.maternal_lexicon import contains_maternal_term, is_in_maternal_mental_scope

test_messages = [
    "I want to shop in tanzania",
    "I want to go shopping in dubai",
    "i want to buy a cake",
    "my child is sick and i want to shop",  # This should be MATERNAL (child + activity)
]

print("\n" + "="*70)
print("OUT-OF-SCOPE DETECTION TEST")
print("="*70)

for msg in test_messages:
    is_oos = is_out_of_scope(msg)
    has_maternal = contains_maternal_term(msg)
    in_scope = is_in_maternal_mental_scope(msg)
    
    print(f"\nMessage: \"{msg}\"")
    print(f"  Has maternal term: {has_maternal}")
    print(f"  Is out-of-scope: {is_oos}")
    print(f"  In maternal scope: {in_scope}")
    print(f"  → Expected route: {'MATERNAL' if in_scope else ('OUT_OF_SCOPE' if is_oos else 'DAILY_LIFE')}")
