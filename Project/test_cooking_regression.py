"""
Quick regression test for the two critical fixes:
1. "I wanna cook ugali" should NOT be out-of-scope
2. No "All rights reserved" corrupted text should appear
"""

import sys
sys.path.insert(0, "backend")

from app.services.out_of_scope import is_out_of_scope, get_out_of_scope_response

print("=" * 70)
print("  REGRESSION TEST: Critical Fixes")
print("=" * 70)

# Test 1: Daily activities should NOT be blocked
print("\n📋 Test 1: Daily Activities Detection")
daily_tests = [
    "I wanna cook ugali",
    "I want to cook dinner",
    "Cooking for my baby",
    "I need to prepare food",
    "Ninataka kupika ugali",  # Swahili
    "I'm hungry",
    "Going shopping for groceries",
]

all_passed = True
for msg in daily_tests:
    result = is_out_of_scope(msg)
    status = "✅ PASS" if not result else "❌ FAIL"
    if result:
        all_passed = False
        print(f"{status} '{msg}' → BLOCKED (should be allowed)")
    else:
        print(f"{status} '{msg}' → ALLOWED")

# Test 2: No corrupted text in responses
print("\n📋 Test 2: Clean Responses (No Corruption)")
corrupted_patterns = [
    "All rights reserved",
    "Language: English English",
    "Español",
    "Arabic",
    "Chinese",
]

for lang in ["en", "sw", "ki"]:
    resp = get_out_of_scope_response(lang)
    has_corruption = False
    for pattern in corrupted_patterns:
        if pattern in resp:
            has_corruption = True
            print(f"❌ FAIL: {lang} response contains '{pattern}'")
            print(f"   Response: {resp[:100]}...")
            all_passed = False
            break
    
    if not has_corruption:
        print(f"✅ PASS: {lang} response is clean (no corrupted text)")

# Test 3: Verify specific case from user report
print("\n📋 Test 3: Specific User Report Case")
user_msg = "I wanna cook ugali"
is_blocked = is_out_of_scope(user_msg)

if is_blocked:
    print(f"❌ FAIL: '{user_msg}' is blocked (REGRESSION)")
    all_passed = False
else:
    print(f"✅ PASS: '{user_msg}' is allowed")
    # Show what the response would be
    from app.services.chat_service import _is_daily_activity_message, _get_daily_activity_response
    if _is_daily_activity_message(user_msg):
        response = _get_daily_activity_response(user_msg, "en")
        print(f"\n   Bot would respond:")
        print(f"   '{response[:120]}...'")

# Final summary
print("\n" + "=" * 70)
if all_passed:
    print("✅✅✅ ALL REGRESSION TESTS PASSED ✅✅✅")
    print("\nFixed issues:")
    print("  ✅ Daily activities (cooking, chores) are never blocked")
    print("  ✅ No 'All rights reserved' or language lists in responses")
    print("  ✅ 'I wanna cook ugali' gets warm, supportive reply")
else:
    print("❌ SOME TESTS FAILED - Please review above")
print("=" * 70)

sys.exit(0 if all_passed else 1)
