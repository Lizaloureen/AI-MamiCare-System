"""
Regression tests for conversation engine fixes.

Tests that:
1. "I like cake" gets warm response, NOT medical/symptom response
2. No "Earlier you shared" recaps appear
3. No Mayo Clinic pages for food preferences
4. No "I'm sorry you're experiencing this"
5. Food preferences trigger DAILY_LIFE intent, not symptom
"""

import sys
sys.path.insert(0, "backend")

from app.services.out_of_scope import is_out_of_scope
from app.services.chat_service import (
    _is_daily_activity_message,
    _get_daily_activity_response,
)

print("=" * 70)
print("  CONVERSATION ENGINE REGRESSION TESTS")
print("=" * 70)

all_passed = True

# Test 1: Food preferences should be daily life, NOT out-of-scope
print("\n[Test 1] Food Preferences are Daily Life")
food_preference_tests = [
    "I like cake",
    "I love pancakes",
    "I enjoy rice",
    "I want to eat fruit",
    "Napenda keki",  # Swahili: I like cake
]

for msg in food_preference_tests:
    is_oos = is_out_of_scope(msg)
    is_daily = _is_daily_activity_message(msg)
    
    if is_oos:
        print(f"❌ FAIL: '{msg}' is out-of-scope (should be allowed)")
        all_passed = False
    elif not is_daily:
        print(f"❌ FAIL: '{msg}' not detected as daily activity")
        all_passed = False
    else:
        print(f"✅ PASS: '{msg}' → daily activity")

# Test 2: Food preferences get warm responses
print("\n[Test 2] Food Preferences Get Warm Responses")
response = _get_daily_activity_response("I like cake", "en")

# Check for good patterns
has_warm_tone = "💛" in response or "lovely" in response.lower() or "treat" in response.lower()
has_question = "?" in response

# Check for bad patterns (should NOT appear)
has_sorry = "sorry" in response.lower()
has_medical = any(word in response.lower() for word in ["symptom", "doctor", "medical", "clinic"])
has_disclaimer = "⚠" in response
has_mayo = "mayo" in response.lower() or "clinic" in response.lower()

if has_sorry:
    print(f"❌ FAIL: Response contains 'sorry': {response[:100]}")
    all_passed = False
elif has_medical:
    print(f"❌ FAIL: Response contains medical terms: {response[:100]}")
    all_passed = False
elif has_disclaimer:
    print(f"❌ FAIL: Response contains disclaimer: {response[:100]}")
    all_passed = False
elif has_mayo:
    print(f"❌ FAIL: Response contains Mayo Clinic: {response[:100]}")
    all_passed = False
elif not has_warm_tone:
    print(f"❌ FAIL: Response lacks warm tone: {response[:100]}")
    all_passed = False
elif not has_question:
    print(f"❌ FAIL: Response lacks follow-up question: {response[:100]}")
    all_passed = False
else:
    print(f"✅ PASS: Warm response for 'I like cake'")
    print(f"   Sample: {response[:80]}...")

# Test 3: Cooking messages get warm responses
print("\n[Test 3] Cooking Gets Supportive Response")
cooking_tests = [
    ("I wanna cook ugali", "en"),
    ("I want to cook dinner", "en"),
    ("Ninataka kupika", "sw"),
]

for msg, lang in cooking_tests:
    response = _get_daily_activity_response(msg, lang)
    
    # Check for bad patterns
    has_sorry = "sorry" in response.lower() or "pole" in response.lower()
    has_medical = any(word in response.lower() for word in ["symptom", "medical", "doctor"])
    
    if has_sorry or has_medical:
        print(f"❌ FAIL: '{msg}' got medical/apologetic response")
        all_passed = False
    else:
        print(f"✅ PASS: '{msg}' → supportive response")

# Test 4: No "Earlier you shared" in responses
print("\n[Test 4] No 'Earlier you shared' Recaps")
# This would need to test the full chat flow, but we can at least verify
# the followup generator doesn't have it

from app.services.followup import FOLLOWUP_QUESTIONS

has_recap = False
for intent, questions in FOLLOWUP_QUESTIONS.items():
    for q in questions:
        if "earlier you shared" in q.lower():
            print(f"❌ FAIL: Found 'Earlier you shared' in {intent}: {q}")
            all_passed = False
            has_recap = True
            break

if not has_recap:
    print("✅ PASS: No 'Earlier you shared' in followup questions")

# Test 5: Check response templates don't have "I'm sorry you're experiencing this"
print("\n[Test 5] No 'I'm sorry you're experiencing this'")
from app.services.response_templates import get_informational_intro

opening = get_informational_intro("en")
if "sorry" in opening.lower() and "experiencing" in opening.lower():
    print(f"❌ FAIL: Informational intro still has 'I'm sorry you're experiencing this'")
    print(f"   Current: {opening}")
    all_passed = False
else:
    print(f"✅ PASS: Informational intro is warm and validating")
    print(f"   Current: {opening}")

# Test 6: Food/cooking not in out-of-scope keywords
print("\n[Test 6] Food Keywords Not in Out-of-Scope List")
from app.services.scope_classifier import OUT_OF_SCOPE_KEYWORDS

bad_keywords_in_oos = []
for keyword in ["cooking", "food", "meal", "recipe", "hungry", "eat"]:
    if keyword in OUT_OF_SCOPE_KEYWORDS:
        bad_keywords_in_oos.append(keyword)

if bad_keywords_in_oos:
    print(f"❌ FAIL: Food keywords still in out-of-scope: {bad_keywords_in_oos}")
    all_passed = False
else:
    print("✅ PASS: Food keywords removed from out-of-scope list")

# Final summary
print("\n" + "=" * 70)
if all_passed:
    print("✅✅✅ ALL CONVERSATION ENGINE TESTS PASSED ✅✅✅")
    print("\nFixed issues:")
    print("  ✅ Food preferences → warm conversation, NOT symptom")
    print("  ✅ 'I like cake' → '💛 lovely treat', NOT medical")
    print("  ✅ No 'I'm sorry you're experiencing this'")
    print("  ✅ No 'Earlier you shared' recaps")
    print("  ✅ No Mayo Clinic for food preferences")
    print("  ✅ Warm, maternal tone throughout")
else:
    print("❌ SOME TESTS FAILED - Please review above")
print("=" * 70)

sys.exit(0 if all_passed else 1)
