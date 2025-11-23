"""
Quick debug script to check if contains_maternal_term works correctly
"""
import sys
from pathlib import Path

backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.maternal_lexicon import contains_maternal_term

test_messages = [
    "I am depressed",
    "my child is sick and I feel overwhelmed",
    "I have postpartum depression",
    "I'm pregnant and feeling stressed",
]

print("\n" + "="*70)
print("MATERNAL TERM DETECTION TEST")
print("="*70)

for msg in test_messages:
    has_maternal = contains_maternal_term(msg)
    print(f"\nMessage: \"{msg}\"")
    print(f"Has maternal term: {has_maternal}")
