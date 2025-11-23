"""
Kenya-specific context lexicon for MamiCare.

Provides location, food, and activity keywords across English, Kiswahili, and Gikuyu
to help distinguish between pure daily-life/travel talk vs. maternal mental-health context.
"""

from __future__ import annotations

# Major Kenyan cities and towns
KENYA_CITIES = [
    # Major cities
    "nairobi", "mombasa", "kisumu", "nakuru", "eldoret",
    "thika", "nyeri", "kisii", "kakamega", "malindi",
    "kitale", "garissa", "machakos", "meru", "embu",
    "kericho", "bungoma", "naivasha", "voi", "nanyuki",
    "ruiru", "kikuyu", "kajiado", "kilifi", "kwale",
    "homa bay", "migori", "busia", "siaya", "vihiga",
    
    # Common neighborhoods/estates (Nairobi)
    "westlands", "kibera", "karen", "langata", "kasarani",
    "embakasi", "mathare", "dagoretti", "makadara",
    "roysambu", "umoja", "buruburu", "south c", "south b",
    "donholm", "komarock", "kileleshwa", "lavington",
]

# All 47 Kenyan counties
KENYA_COUNTIES = [
    "nairobi", "mombasa", "kwale", "kilifi", "tana river",
    "lamu", "taita taveta", "garissa", "wajir", "mandera",
    "marsabit", "isiolo", "meru", "tharaka nithi", "embu",
    "kitui", "machakos", "makueni", "nyandarua", "nyeri",
    "kirinyaga", "murang'a", "kiambu", "turkana", "west pokot",
    "samburu", "trans nzoia", "uasin gishu", "elgeyo marakwet",
    "nandi", "baringo", "laikipia", "nakuru", "narok",
    "kajiado", "kericho", "bomet", "kakamega", "vihiga",
    "bungoma", "busia", "siaya", "kisumu", "homa bay",
    "migori", "kisii", "nyamira",
]

# Generic place terms (English, Kiswahili, Gikuyu)
KENYA_PLACE_TERMS = [
    # English
    "village", "town", "city", "estate", "neighborhood",
    "county", "location", "area", "place",
    
    # Kiswahili
    "kijiji", "mji", "mtaa", "jimbo", "kaunti",
    "sehemu", "mahali", "eneo",
    
    # Gikuyu
    "gĩcagi", "itũũra", "bũrũri", "kaunti",
]

# Food and treats (English, Kiswahili, Gikuyu)
FOOD_KEYWORDS = [
    # General food
    "food", "eat", "eating", "hungry", "hunger", "meal", "snack", "snacks",
    "chakula", "kula", "njaa", "mlo",
    
    # Specific Kenyan foods
    "ugali", "ũgali", "chapati", "githeri", "gĩtheri",
    "mukimo", "irio", "nyama choma", "nyama",
    "mandazi", "mahindi", "sukuma wiki", "kunde",
    "wali", "rice", "pilau", "biryani",
    
    # Treats and beverages
    "cake", "keki", "kek", "bakery", "bakeri",
    "chai", "tea", "coffee", "kahawa",
    "juice", "soda", "chips", "crisps",
    "ice cream", "aiskrimu", "sweet", "tamu",
    "chocolate", "chokoleti", "candy", "pipi",
    
    # Dining out
    "restaurant", "mkahawa", "hotel", "canteen",
    "kiosk", "kibanda", "mama mboga",
]

# Leisure activities (English, Kiswahili, Gikuyu)
ACTIVITY_KEYWORDS = [
    # Exercise/sports
    "swimming", "kuogelea", "swim", "pool",
    "walking", "kutembea", "tembea", "jogathini",
    "gym", "exercise", "workout", "kuworkout",
    "jogging", "running", "kukimbia",
    
    # Entertainment
    "movie", "film", "sinema", "kuangalia movie",
    "tv", "television", "redio", "radio",
    "music", "muziki", "kucheza", "dancing",
    
    # Social outings
    "outing", "kutoka", "kupumzika", "kustarehe",
    "shopping", "ununuzi", "shopping mall",
    "kununua", "market", "soko", "maketi",
    "visit", "kutembelea", "kugura", "party",
    "sherehe", "karamu", "church", "kanisa",
    "kanitha", "mosque", "msikiti",
    
    # Travel/tourism
    "travel", "safari", "kusafiri", "trip",
    "vacation", "holiday", "likizo", "kustarehe",
    "beach", "pwani", "park", "national park",
    "game drive", "hiking", "mountain", "mlima",
]


def contains_kenya_place(text: str) -> bool:
    """
    Check if text mentions a Kenyan location (city, county, or generic place term).
    
    Args:
        text: Input text to check
        
    Returns:
        True if a Kenya place reference is found
    """
    lower_text = text.lower()
    
    # Check cities
    if any(city in lower_text for city in KENYA_CITIES):
        return True
    
    # Check counties
    if any(county in lower_text for county in KENYA_COUNTIES):
        return True
    
    # Check generic place terms
    if any(term in lower_text for term in KENYA_PLACE_TERMS):
        return True
    
    return False


def contains_food_or_treat(text: str) -> bool:
    """
    Check if text mentions food, treats, or beverages.
    
    Args:
        text: Input text to check
        
    Returns:
        True if food/treat keywords are found
    """
    lower_text = text.lower()
    return any(keyword in lower_text for keyword in FOOD_KEYWORDS)


def contains_leisure_activity(text: str) -> bool:
    """
    Check if text mentions leisure activities (exercise, entertainment, social outings).
    
    Args:
        text: Input text to check
        
    Returns:
        True if leisure activity keywords are found
    """
    lower_text = text.lower()
    return any(keyword in lower_text for keyword in ACTIVITY_KEYWORDS)


def has_kenya_context(text: str) -> bool:
    """
    Check if text has any Kenya-specific context (place, food, or activity).
    
    Args:
        text: Input text to check
        
    Returns:
        True if any Kenya context is found
    """
    return (
        contains_kenya_place(text) or
        contains_food_or_treat(text) or
        contains_leisure_activity(text)
    )
