#!/usr/bin/env python3
"""
Standalone test - manually includes all logic to avoid import issues.
"""

# ===== KENYA LEXICON =====
KENYA_CITIES = [
    "nairobi", "mombasa", "kisumu", "nakuru", "eldoret",
    "dubai",  # For testing out-of-scope
]

FOOD_KEYWORDS = [
    "food", "eat", "hungry", "cake", "bakery", "ugali",
]

ACTIVITY_KEYWORDS = [
    "swimming", "swim", "walking", "gym",
]

def contains_kenya_place(text):
    lower = text.lower()
    return any(city in lower for city in KENYA_CITIES)

def contains_food_or_treat(text):
    lower = text.lower()
    return any(kw in lower for kw in FOOD_KEYWORDS)

def contains_leisure_activity(text):
    lower = text.lower()
    return any(kw in lower for kw in ACTIVITY_KEYWORDS)


# ===== MATERNAL LEXICON =====
MATERNAL_TERMS = [
    "pregnant", "pregnancy", "postpartum", "gave birth",
    "c-section", "stitches", "breastfeeding",
    "ujauzito", "mjamzito", "kujifungua",
]

MENTAL_HEALTH_TERMS = [
    "anxious", "anxiety", "worried", "sad", "cry",
    "stressed", "overwhelmed", "scared", "fear",
    "wasiwasi", "huzuni", "hofu",
]

def contains_maternal_term(text):
    lower = text.lower()
    return any(term in lower for term in MATERNAL_TERMS)

def contains_mental_health_term(text):
    lower = text.lower()
    return any(term in lower for term in MENTAL_HEALTH_TERMS)

def is_maternal_mental_context(text):
    return contains_maternal_term(text) and contains_mental_health_term(text)

def is_maternal_with_place_or_activity(text):
    has_maternal = contains_maternal_term(text)
    has_context = (
        contains_kenya_place(text) or
        contains_food_or_treat(text) or
        contains_leisure_activity(text)
    )
    return has_maternal and has_context

def is_in_maternal_mental_scope(text):
    return (
        is_maternal_mental_context(text) or
        is_maternal_with_place_or_activity(text)
    )


# ===== OUT OF SCOPE =====
CLEAR_OOS_KEYWORDS = ["dubai", "crypto", "football"]

def is_out_of_scope(text):
    lower = text.lower()
    # Check maternal terms first
    if contains_maternal_term(text):
        return False
    # Check OOS keywords
    if any(kw in lower for kw in CLEAR_OOS_KEYWORDS):
        return True
    return False


# ===== DAILY LIFE =====
DAILY_LIFE_KEYWORDS = {"hungry", "cake", "bakery", "food", "eat"}

def is_daily_life_message(text):
    lower = text.lower()
    # If has maternal terms, not daily life
    if contains_maternal_term(text):
        return False
    # Check daily life keywords
    has_daily = any(kw in lower for kw in DAILY_LIFE_KEYWORDS)
    return has_daily


# ===== TESTS =====
tests = [
    ("let's go to Dubai", "OUT_OF_SCOPE"),
    ("I'm hungry", "DAILY_LIFE"),
    ("I'm pregnant and anxious", "MATERNAL_PIPELINE"),
    ("I want to go swimming but my postpartum stitches hurt", "MATERNAL_PIPELINE"),
    ("Nataka kuenda Mombasa lakini nina ujauzito mkubwa", "MATERNAL_PIPELINE"),
    ("bakery?", "DAILY_LIFE"),
]

print("Standalone Maternal Scope Test")
print("=" * 70)

for text, expected in tests:
    in_scope = is_in_maternal_mental_scope(text)
    oos = is_out_of_scope(text)
    daily = is_daily_life_message(text)
    
    # Determine routing
    if in_scope:
        route = "MATERNAL_PIPELINE"
    elif oos:
        route = "OUT_OF_SCOPE"
    elif daily:
        route = "DAILY_LIFE"
    else:
        route = "MATERNAL_PIPELINE"
    
    status = "PASS" if route == expected else "FAIL"
    
    print(f"\n[{status}] '{text}'")
    print(f"  Expected: {expected}, Got: {route}")

print("\n" + "=" * 70)
