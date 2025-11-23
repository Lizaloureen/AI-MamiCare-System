"""Quick test for daily-life and out-of-scope classifiers."""

import sys
sys.path.insert(0, '/c/Users/ADMIN/Downloads/Project/backend')

from app.services.daily_life_classifier import is_daily_life_message, get_daily_life_response
from app.services.out_of_scope import is_out_of_scope, get_out_of_scope_response

print("\n" + "="*60)
print("TEST 1: 'I want cake at the bakery'")
print("="*60)
msg1 = "I want cake at the bakery"
is_dl1, reason1 = is_daily_life_message(msg1)
print(f"Daily-life: {is_dl1}")
print(f"Reason: {reason1}")
if is_dl1:
    response1 = get_daily_life_response(msg1, 'en')
    print(f"Response: {response1}")
print()

print("="*60)
print("TEST 2: 'I like cake' (pure preference)")
print("="*60)
msg2 = "I like cake"
is_oos2 = is_out_of_scope(msg2)
print(f"Out-of-scope: {is_oos2}")
if is_oos2:
    response2 = get_out_of_scope_response('en')
    print(f"Response: {response2}")
print()

print("="*60)
print("TEST 3: 'I want cake but tired from breastfeeding'")
print("="*60)
msg3 = "I want cake but I am tired from breastfeeding"
is_dl3, reason3 = is_daily_life_message(msg3)
print(f"Daily-life: {is_dl3}")
print(f"Reason: {reason3}")
print("Expected: False (has maternal context)")
print()

print("="*60)
print("TEST 4: 'I'm cooking ugali'")
print("="*60)
msg4 = "I'm cooking ugali"
is_dl4, reason4 = is_daily_life_message(msg4)
print(f"Daily-life: {is_dl4}")
print(f"Reason: {reason4}")
if is_dl4:
    response4 = get_daily_life_response(msg4, 'en')
    print(f"Response: {response4}")
print()

print("\n" + "="*60)
print("ALL TESTS COMPLETE")
print("="*60)
