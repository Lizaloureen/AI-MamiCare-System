"""
Out-of-scope filter for MamiCare.

Detects messages that are clearly unrelated to maternal health, pregnancy, or postpartum care.
Uses a simple, maintainable approach: check for maternal terms first, then check for clear OOS keywords.

Examples:
- "let's go to dubai" → OUT OF SCOPE
- "teach me crypto" → OUT OF SCOPE
- "I want to travel but I just gave birth" → IN SCOPE (has maternal context)
- "I'm hungry" → IN SCOPE (daily life, not OOS)
"""

from __future__ import annotations
from typing import Literal

Language = Literal["en", "sw", "ki"]

# Fixed out-of-scope responses (UNIVERSAL - NO variations, NO follow-ups)
OUT_OF_SCOPE_RESPONSE = {
    "en": (
        "I'm sorry, love. I'm MamiCare, and my role is to support the wellbeing of "
        "mothers and pregnant women. That topic is outside what I can help with."
    ),
    "sw": (
        "Samahani mpendwa. Mimi ni MamiCare, na jukumu langu ni kusaidia ustawi wa "
        "mama na mjamzito. Hilo suala liko nje ya ninachoweza kusaidia."
    ),
    "ki": (
        "Ngai kwaria mwega. Nĩ niĩ MamiCare, na ndirĩ ha gũheana ũhoro o na mũrimũ wa "
        "mũtumia kana mũmwe ũrĩa mũciarĩte. Ũguo ũhoro nĩ gũkũrũka handũ ha ũtugi wakwa."
    ),
}

# Words that PULL IT BACK IN SCOPE if mentioned
# If any of these appear, message is IN SCOPE (maternal health related)
MATERNAL_TERMS = [
    # Pregnancy (English)
    "pregnancy", "pregnant", "conceive", "conception", "expecting",
    "trimester", "ultrasound", "antenatal", "prenatal", "gestation",
    "contractions", "labour", "labor", "delivery", "due date",
    "giving birth", "give birth", "birth",
    
    # Postpartum (English)
    "postpartum", "postnatal", "after birth", "gave birth", "just delivered",
    "after giving birth",
    "c-section", "caesarean", "cesarean", "episiotomy", "stitches",
    "lochia", "bleeding", "discharge", "recovery", "healing",
    "wound", "wounds", "surgical wound", "incision",  # ADDED: surgical recovery terms
    "surgery", "operation",  # ADDED: medical procedure terms
    
    # Baby & Childcare (English)
    "baby", "newborn", "infant", "child", "breastfeeding", "nursing",
    "bottle feeding", "formula", "crying baby", "colic", "diaper", "nappy",
    "sun burn", "sunburn",  # ADDED: infant care concern
    
    # Physical Symptoms (English)
    "nipple pain", "breast pain", "mastitis", "engorgement",
    "cramping", "back pain", "swelling", "fever during pregnancy",
    
    # Emotional (English)
    "postpartum depression", "baby blues", "overwhelmed with baby",
    "anxious", "anxiety", "scared", "worried",  # ADDED: emotional states
    
    # Swahili
    "mimba", "mjamzito", "kuzaa", "uchungu", "kujifungua",
    "baada ya kuzaa", "mtoto", "mwana", "kunyonyesha", "mtoto mdogo",
    "jeraha", "upasuaji",  # ADDED: wound, surgery in Swahili
    
    # Kikuyu
    "mũciarĩte", "gũciara", "kaana",
]

# Obviously out-of-scope domains (unless combined with maternal terms above)
# IMPORTANT: If maternal terms (pregnancy, baby, wounds, etc.) appear WITH these keywords,
# the message is IN SCOPE. E.g., "I want to go to dubai for my surgery" = IN SCOPE.
CLEAR_OOS_KEYWORDS = [
    # Travel & Leisure - Africa
    "south africa", "cape town", "johannesburg", "pretoria", "durban",
    "nigeria", "lagos", "abuja", "port harcourt",
    "egypt", "cairo", "alexandria",
    "morocco", "casablanca", "marrakech",
    "tanzania", "dar es salaam", "arusha", "kilimanjaro",
    "uganda", "kampala", "entebbe",
    "rwanda", "kigali",
    "ghana", "accra", "kumasi",
    "ethiopia", "addis ababa",
    "senegal", "dakar",
    "ivory coast", "abidjan",
    "cameroon", "yaoundé", "douala",
    "zimbabwe", "harare",
    "botswana", "gaborone",
    "namibia", "windhoek",
    "mombasa", "diani", "zanzibar", "mũmbasa",  # East African tourist destinations
    
    # Travel & Leisure - Middle East
    "dubai", "abu dhabi", "sharjah", "doha", "riyadh", "jeddah",
    "kuwait", "bahrain", "muscat", "beirut", "amman",
    
    # Travel & Leisure - Europe
    "london", "paris", "rome", "madrid", "barcelona", "berlin",
    "amsterdam", "brussels", "vienna", "prague", "budapest",
    "athens", "lisbon", "dublin", "copenhagen", "stockholm",
    "oslo", "helsinki", "warsaw", "moscow", "istanbul",
    
    # Travel & Leisure - Americas
    "usa", "united states", "new york", "los angeles", "chicago",
    "miami", "houston", "san francisco", "washington dc",
    "canada", "toronto", "vancouver", "montreal",
    "mexico", "mexico city", "cancun",
    "brazil", "são paulo", "rio de janeiro",
    "argentina", "buenos aires",
    
    # Travel & Leisure - Asia
    "china", "beijing", "shanghai", "hong kong",
    "japan", "tokyo", "osaka", "kyoto",
    "india", "mumbai", "delhi", "bangalore",
    "singapore", "bangkok", "kuala lumpur", "manila",
    "seoul", "sydney", "melbourne",
    
    # Travel & Leisure - General
    "airport", "flight", "flights", "airplane", "flying", "airline",
    "vacation", "holiday", "holiday trip", "holidays",
    "tourism", "tourist", "sightseeing", "tour package",
    "bungee jumping", "bungee", "skydiving", "scuba diving", "paragliding",
    "cruise ship", "cruise", "yacht", "safari", "trekking",
    "swimming pool", "beach resort", "hotel booking", "resort",
    "beach", "bahari", "baharini", "pwani", "ufukweni",  # beach in English, Swahili (bahari=sea, pwani=coast)
    "go to the beach", "going to beach", "beach trip", "day at the beach",
    "swimming", "snorkeling", "water park", "amusement park", "theme park",
    "camping", "hiking", "mountain climbing", "rock climbing",
    "marafiki tu",  # Kikuyu: with friends only (leisure context)
    "likizo",  # Swahili: vacation
    "safari ya kupumzika",  # Swahili: relaxation trip
    "kwenda baharini",  # Swahili: going to the beach
    "kuenda pwani",  # Swahili: going to the coast
    "kuogelea", "kupanda mlima",  # Swahili: swimming, climbing mountain
    
    # Social activities & Entertainment
    "party", "birthday party", "wedding", "celebration", "anniversary",
    "going out with friends", "night out", "clubbing", "dancing",
    "concert", "music festival", "cinema", "movie", "watching a movie",
    "restaurant", "dining out", "eating out", "coffee shop", "cafe",
    "picnic", "barbecue", "braai", "family gathering",
    "sherehe", "karamu", "harusi", "siku ya kuzaliwa",  # Swahili: party, feast, wedding, birthday
    "kwenda sinema", "kuangalia filamu", "kuenda mkahawani",  # Swahili: go cinema, watch movie, go restaurant
    
    # Parks & Outdoor recreation
    "park", "playground", "playing outside", "play area",
    "botanical garden", "zoo", "aquarium", "museum",
    "nature walk", "bird watching", "fishing",
    "hifadhi", "bustani", "kucheza nje",  # Swahili: reserve/park, garden, playing outside
    
    # Shopping & Errands (when NOT maternal context)
    "shopping mall", "go shopping", "want to go shopping",
    "want to shop", "i want to shop", "shop in", "shop at",  # Added missing variations
    "buying clothes", "buying shoes", "fashion shopping",
    "window shopping", "shopping spree",
    "gucci", "prada", "louis vuitton", "chanel", "versace",
    "designer bags", "luxury shopping", "online shopping",
    "black friday", "cyber monday", "discount code",
    "shopping center", "boutique", "retail therapy",
    "makeup", "cosmetics", "hair salon", "nail salon",
    "spa day", "massage", "beauty treatment",
    "new dress", "new outfit", "trying on clothes",
    "grocery shopping", "supermarket", "market day",
    "electronics store", "buying phone", "new laptop", "new tv",
    "duka", "soko", "kununua nguo", "kununua viatu",  # Swahili: store, market, buying clothes, buying shoes
    "kwenda sokoni", "kuuza", "kununua",  # Swahili: going to market, selling, buying
    
    # Finance & Investment
    "crypto", "cryptocurrency", "bitcoin", "ethereum", "blockchain",
    "forex", "foreign exchange", "stocks", "stock market", "day trading",
    "arbitrage", "hedge fund", "mutual funds", "trading strategies",
    "investment portfolio", "invest in", "trading signals",
    "gũtonga",  # Kikuyu: to be rich
    "nyũmba cia gũtonga",  # Kikuyu: houses of wealth
    "make money fast", "get rich", "quick money",
    
    # Sports & Gaming
    "football match", "football", "fifa", "basketball", "soccer", "tennis", "cricket",
    "premier league", "champions league", "world cup",
    "rugby", "volleyball", "athletics", "marathon", "running race",
    "gym membership", "fitness", "workout", "exercise class", "yoga class",
    "swimming lessons", "sports club", "team practice",
    "who won", "score", "match result", "game highlights",
    "ps5", "xbox", "playstation", "gaming", "video games",
    "minecraft", "fortnite", "roblox", "call of duty",
    "poker", "blackjack", "casino", "gambling", "betting", "sports betting",
    "tv show", "series", "netflix", "streaming", "binge watching",
    "celebrity gossip", "entertainment news", "music videos",
    "mchezo", "mpira", "mbio", "mazoezi",  # Swahili: game/sport, ball/football, race, exercise
    "kuangalia mchezo", "timu yangu",  # Swahili: watching game, my team
    
    # Hobbies & Creative activities
    "painting", "drawing", "art class", "pottery",
    "knitting", "sewing", "crafts", "diy project",
    "reading club", "book club", "novel", "poetry",
    "planting flowers", "growing vegetables",
    "photography", "taking photos", "camera",
    "music lessons", "learning guitar", "piano lessons",
    
    # Crime & Illegal
    "steal", "stealing", "robbery", "burglary", "theft",
    "hacking", "cybercrime", "fraud", "smuggling",
    
    # Politics
    "vote", "voting", "election", "senator", "parliament", "referendum",
    "chama", "kampeni",  # Swahili: political party, campaign
    "nifanyie kampeni",  # Swahili: campaign for me
    
    # Technology & Engineering
    "quantum computing", "robotics", "blockchain technology",
    "machine learning algorithms", "nuclear fusion",
    "quantum physics", "explain quantum",
    "artificial intelligence", "coding", "programming", "software development",
    "website design", "app development", "computer science",
    "cryptocurrency", "bitcoin", "ethereum", "nft", "trading crypto",
    "social media", "instagram", "facebook", "tiktok", "twitter",
    "youtube channel", "making videos", "content creation",
    "smartphone", "tablet", "computer", "laptop", "gadget",
    "wifi", "internet connection", "download", "upload",
    "mitandao ya kijamii", "simu", "kompyuta",  # Swahili: social media, phone, computer
    
    # Pets
    "dog grooming", "cat café", "pet boarding",
    "puppy", "kitten", "pet training", "dog walking",
    "veterinarian", "pet food", "aquarium fish",
    "mbwa", "paka", "ndege", "wanyama wa kufuga",  # Swahili: dog, cat, bird, pets
    
    # Household & Home improvement
    "painting the house", "renovating", "remodeling", "home décor",
    "furniture shopping", "interior design", "new couch", "new bed",
    "gardening", "lawn mowing", "fixing roof", "plumbing",
    "electrician", "carpenter", "contractor",
    "marekebisho ya nyumba", "kupaka rangi",  # Swahili: house repairs, painting
    
    # Career & Education (non-maternal)
    "job interview", "new job", "career change", "promotion",
    "resume", "cv", "cover letter", "applying for jobs",
    "university", "college", "masters degree", "phd",
    "studying for exam", "thesis", "dissertation",
    "business startup", "entrepreneur", "my company",
    "kazi mpya", "mahojiano", "chuo kikuu",  # Swahili: new job, interview, university
    
    # Vehicles & Transportation
    "buying a car", "new car", "car loan", "auto loan",
    "motorcycle", "bicycle", "scooter",
    "driving lessons", "driver's license", "driving test",
    "car insurance", "car repair", "mechanic",
    "gari", "pikipiki", "baiskeli", "dereva",  # Swahili: car, motorcycle, bicycle, driver
    
    # Legal & Administrative (non-maternal)
    "lawyer", "court case", "lawsuit", "legal advice",
    "passport application", "visa", "immigration",
    "land title", "property deed", "inheritance",
    "mahakama", "mwanasheria", "pasipoti",  # Swahili: court, lawyer, passport
]


def is_out_of_scope(text: str) -> bool:
    """
    Return True if message is clearly not about maternal wellbeing.
    
    CRITICAL MATERNAL OVERRIDE:
    - If maternal term + OOS keyword BOTH present → Check for emotional/health context
    - If emotional context present → IN SCOPE (maternal mental health)
    - If NO emotional context → OUT OF SCOPE (pure leisure/travel)
    
    Logic:
    1. Check for OOS keywords first
    2. If OOS keyword found AND maternal term present → check emotional context
    3. If emotional context present → IN SCOPE (return False) 
    4. If no emotional context → OUT OF SCOPE (return True)
    5. If only maternal term, no OOS keyword → IN SCOPE (return False)
    
    Examples:
    - "nataka kuenda baharini" (want to go beach) → OUT OF SCOPE (True)
    - "nataka kuenda baharini na mtoto wangu" (beach with my child) → OUT OF SCOPE (True) - pure leisure
    - "mtoto wangu analia sana ninajisikia overwhelmed" (child crying, overwhelmed) → IN SCOPE (False)
    - "I want to travel but postpartum depression is hard" → IN SCOPE (False) - emotional context
    - "let's go to dubai" → OUT OF SCOPE (True)
    
    Args:
        text: User's message
        
    Returns:
        True if out of scope, False if in scope
    """
    if not text:
        return False
    
    lower = text.lower()
    
    # Check for OOS keywords FIRST
    has_oos_keyword = any(keyword in lower for keyword in CLEAR_OOS_KEYWORDS)
    has_maternal_term = any(term in lower for term in MATERNAL_TERMS)
    
    # If OOS keyword present
    if has_oos_keyword:
        # If maternal term also present, check for EMOTIONAL context
        if has_maternal_term:
            # Emotional/health keywords that indicate maternal MENTAL health concern
            emotional_keywords = [
                "overwhelm", "stress", "depress", "anxi", "worry", "tire", "exhaust",
                "cry", "sad", "lonely", "scared", "afraid", "pain", "hurt", "ache",
                "difficult", "hard", "struggling", "can't cope", "too much",
                "postpartum", "after birth", "recovery", "healing", "stitches",
                "wasiwasi", "machozi", "uchovu", "maumivu", "ugumu",
                "ninajisikia", "nahisi", "ninaumwa",  # feeling, I feel, I'm hurting
            ]
            has_emotional_context = any(kw in lower for kw in emotional_keywords)
            
            # If emotional context present → This is maternal mental health, IN SCOPE
            if has_emotional_context:
                return False
            # No emotional context → Pure leisure/travel with child mention, OUT OF SCOPE  
            else:
                return True
        # No maternal term → clearly OUT OF SCOPE
        else:
            return True
    
    # No OOS keyword found
    # If maternal term present → IN SCOPE (default maternal support)
    if has_maternal_term:
        return False
    
    # No OOS keyword, no maternal term → Default IN SCOPE for general support
    return False


def out_of_scope_reply(lang: Language) -> str:
    """
    Get the fixed out-of-scope response for the given language.
    
    NO variations, NO follow-ups, NO additions.
    
    Args:
        lang: Language code ('en', 'sw', 'ki')
        
    Returns:
        Fixed out-of-scope message
    """
    return OUT_OF_SCOPE_RESPONSE.get(lang, OUT_OF_SCOPE_RESPONSE["en"])


# Backwards compatibility aliases
def get_out_of_scope_response(language: str = "en") -> str:
    """Alias for backwards compatibility."""
    lang = language.lower()
    if lang not in ("en", "sw", "ki"):
        lang = "en"
    return out_of_scope_reply(lang)  # type: ignore


def strip_legacy_phrases(text: str) -> str:
    """
    Remove legacy problematic phrases from response text.
    
    These phrases shouldn't appear in our responses anymore, but this
    provides a safety net to catch them if they do.
    
    Args:
        text: Response text to clean
        
    Returns:
        Cleaned text with legacy phrases removed
    """
    LEGACY_PHRASES = [
        "I'm sorry you're experiencing this.",
        "Earlier you shared:",
        "Earlier you shared",
        "Does that still feel the same today?",
        "Speak to a GP",
        "Non-urgent advice",
        "Water after meals",
    ]
    
    for phrase in LEGACY_PHRASES:
        text = text.replace(phrase, "")
    
    return text.strip()
