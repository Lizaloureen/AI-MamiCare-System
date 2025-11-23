"""
Daily-life message classifier for MamiCare.

Detects messages about normal daily activities, food preferences, errands, and hobbies
that should receive simple, warm responses WITHOUT medical framing, RAG retrieval,
or postpartum depression content.

Examples:
- "I want cake at the bakery" → DAILY_LIFE
- "I like swimming" → DAILY_LIFE
- "I'm cooking ugali" → DAILY_LIFE
- "I want cake because I'm stressed about breastfeeding" → MATERNAL_HEALTH (has context)
"""

from typing import List, Tuple
import re


# Daily-life keywords (food, activities, errands, neutral preferences)
DAILY_LIFE_KEYWORDS = {
    # Food & Drinks & Hunger
    "hungry", "hunger", "cake", "bakery", "food", "eat", "eating", "ugali", "chapati", "bread",
    "market", "cook", "cooking", "tea", "milk", "juice", "rice", "fruit",
    "pancake", "sandwich", "soup", "vegetables", "meat", "fish",
    "maandazi", "mandazi",  # Swahili donuts
    
    # Cooking & Meal Prep
    "prepare", "preparing", "meal", "meals", "kitchen", "stove", "bake", "baking",
    "fry", "frying", "boil", "boiling", "roast",
    
    # Hobbies & Activities (English)
    "swimming", "walking", "running", "gym", "movie", "movies", "tv", "show",
    "reading", "book", "music", "hobby", "like", "prefer", "enjoy",
    
    # Shopping & Errands
    "mall", "supermarket", "shopping", "store", "buying", "groceries",
    "travel", "trip", "visit", "visiting",
    
    # Swahili (Food & Activities)
    "kupika", "kuandaa", "chakula", "mboga", "nyama", "wali", "uji",
    "mchuzi", "kula", "njaa", "soko", "duka",
    "kutembea", "tembea", "jioni", "ninapenda", "napenda",  # walking, evening, I like
    "nataka", "chai", "mkate",  # I want, tea, bread
    
    # Kikuyu (Food & Activities)
    "gũcooka", "gũthera", "gĩkũrũ", "ũgali", "ĩria", "mbembe",
    "ngima", "irio", "mũthooko",
    "kũtembega", "tembega", "gũcoka", "mbere", "nyũmba",  # walking, to go, before, house
    "ngwenda", "kũnyua",  # I want, to drink
    "ndĩ na",  # I have (e.g., "ndĩ na njaa" = I have hunger)
}

# Maternal health keywords - if ANY appear, message is NOT daily-life
MATERNAL_HEALTH_KEYWORDS = {
    # Pregnancy
    "pregnancy", "pregnant", "conceive", "conception", "expecting",
    "trimester", "ultrasound", "antenatal", "prenatal", "gestation",
    "contractions", "labour", "labor", "delivery", "due date",
    "mimba", "mjamzito", "kuzaa", "uchungu", "kujifungua",  # Swahili
    
    # Postpartum
    "postpartum", "postnatal", "after birth", "gave birth", "just delivered",
    "c-section", "caesarean", "cesarean", "episiotomy", "stitches",
    "lochia", "bleeding", "discharge", "recovery", "healing",
    "baada ya kuzaa", "kujifungua",  # Swahili
    
    # Baby & Childcare
    "baby", "newborn", "infant", "child", "my son", "my daughter",
    "breastfeeding", "nursing", "bottle feeding", "formula",
    "crying baby", "colic", "sleeping issues", "diaper", "nappy",
    "mtoto", "mwana", "kunyonyesha", "mtoto mdogo",  # Swahili
    
    # Physical Symptoms
    "nipple pain", "breast pain", "mastitis", "engorgement",
    "cramping", "back pain", "swelling", "fever", "headache",
    "fatigue", "exhaustion", "dizzy", "nausea", "vomiting",
    "pain", "ache", "hurt", "hurting", "sore",
    "maumivu", "homa", "kichefuchefu", "uchovu",  # Swahili
    
    # Emotional & Mental Health
    "depression", "anxiety", "overwhelmed", "stressed about baby",
    "scared", "afraid", "crying", "mood swings", "emotional",
    "sad", "lonely", "isolated", "hopeless", "suicidal",
    "tears", "tolerating", "cant handle", "can't handle", "exhausted",
    "giving up", "too much", "struggling", "hard time", "difficult",
    "breaking down", "falling apart", "at my limit",
    "wasiwasi", "huzuni", "mshangao", "machozi",  # Swahili (added machozi=tears)
    
    # Medical & Care
    "doctor", "midwife", "clinic", "hospital", "nurse",
    "checkup", "medical", "health worker", "daktari", "kliniki",  # Swahili
}


def is_daily_life_message(user_text: str) -> Tuple[bool, str]:
    """
    Classify if a message is about daily life (food, hobbies, errands).
    
    A message is DAILY_LIFE if:
    1. It contains daily-life keywords AND
    2. It does NOT contain maternal health keywords
    
    Args:
        user_text: The user's message
        
    Returns:
        Tuple of (is_daily_life: bool, reason: str)
        
    Examples:
        >>> is_daily_life_message("I want cake at the bakery")
        (True, "daily_life: cake, bakery")
        
        >>> is_daily_life_message("I want cake but I'm too tired from breastfeeding")
        (False, "maternal_context: breastfeeding")
        
        >>> is_daily_life_message("I like swimming")
        (True, "daily_life: swimming")
    """
    if not user_text or len(user_text.strip()) < 3:
        return False, "too_short"
    
    text_lower = user_text.lower()
    
    # Step 1: Check for maternal health context (OVERRIDES daily-life)
    maternal_keywords_found = []
    for keyword in MATERNAL_HEALTH_KEYWORDS:
        if keyword in text_lower:
            maternal_keywords_found.append(keyword)
    
    if maternal_keywords_found:
        return False, f"maternal_context: {', '.join(maternal_keywords_found[:3])}"
    
    # Step 2: Check for daily-life keywords
    daily_life_keywords_found = []
    for keyword in DAILY_LIFE_KEYWORDS:
        if keyword in text_lower:
            daily_life_keywords_found.append(keyword)
    
    if daily_life_keywords_found:
        return True, f"daily_life: {', '.join(daily_life_keywords_found[:3])}"
    
    # Step 3: No daily-life keywords found
    return False, "no_daily_life_keywords"


def get_daily_life_response(user_text: str, language: str = "en") -> str:
    """
    Generate a warm, simple response for daily-life messages.
    
    NO medical framing, NO risk assessment, NO RAG, NO recap.
    
    Args:
        user_text: The user's message
        language: Response language (en, sw, ki)
        
    Returns:
        Simple, warm response appropriate for the daily-life topic
    """
    text_lower = user_text.lower()
    
    # Use simple, short, warm responses as specified
    # "That sounds fine, love. How are you feeling today?"
    responses = {
        "en": "That sounds fine, love. How are you feeling today?",
        "sw": "Hiyo iko sawa mpendwa. Unaendeleaje leo?",
        "ki": "Nĩ wega mwega. Ũrĩ gũtũma atĩa ũmũthenya?"
    }
    
    return responses.get(language, responses["en"])


def extract_daily_life_keywords(user_text: str) -> List[str]:
    """
    Extract which daily-life keywords appear in the message.
    
    Useful for debugging and logging.
    
    Args:
        user_text: The user's message
        
    Returns:
        List of matched daily-life keywords
    """
    text_lower = user_text.lower()
    matched_keywords = []
    
    for keyword in DAILY_LIFE_KEYWORDS:
        if keyword in text_lower:
            matched_keywords.append(keyword)
    
    return matched_keywords


# ============================================================
# EXAMPLE USAGE & TESTS
# ============================================================

if __name__ == "__main__":
    test_cases = [
        # DAILY LIFE (should return True)
        ("I want cake at the bakery", True),
        ("I like swimming", True),
        ("I'm cooking ugali", True),
        ("Let's go to the market", True),
        ("I enjoy reading books", True),
        ("Napenda kupika chakula", True),
        
        # NOT DAILY LIFE (has maternal context)
        ("I want cake but I'm too tired from breastfeeding", False),
        ("I like swimming but my c-section stitches hurt", False),
        ("I'm cooking but my baby keeps crying", False),
        ("Market trip was hard because I'm 8 months pregnant", False),
        ("I'm too exhausted to cook after delivery", False),
        
        # NOT DAILY LIFE (no keywords)
        ("How are you?", False),
        ("Tell me about depression", False),
        ("I feel sad", False),
    ]
    
    print("Testing daily-life classifier:\n")
    all_passed = True
    
    for message, expected_daily_life in test_cases:
        result, reason = is_daily_life_message(message)
        status = "✅" if result == expected_daily_life else "❌"
        
        if result != expected_daily_life:
            all_passed = False
            print(f"{status} FAILED: \"{message}\"")
            print(f"   Expected: {expected_daily_life}, Got: {result}")
            print(f"   Reason: {reason}")
        else:
            print(f"{status} PASSED: \"{message[:50]}...\"")
            print(f"   Reason: {reason}")
    
    print(f"\n{'✅ All tests passed!' if all_passed else '❌ Some tests failed'}")
    
    # Test response generation
    print("\n" + "="*60)
    print("Testing response generation:")
    print("="*60)
    
    test_messages = [
        "I want cake at the bakery",
        "I'm cooking ugali",
        "I like swimming",
    ]
    
    for msg in test_messages:
        is_dl, reason = is_daily_life_message(msg)
        print(f"\nMessage: {msg}")
        print(f"Daily-life: {is_dl} ({reason})")
        if is_dl:
            response_en = get_daily_life_response(msg, "en")
            print(f"Response: {response_en}")
