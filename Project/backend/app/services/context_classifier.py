"""Lightweight context classifier for fast message routing.

Classifies user messages into categories (GREETING, CRISIS, EMOTIONAL, INFORMATIONAL)
before LLM processing to optimize response time and appropriateness.
"""

from __future__ import annotations

from typing import Literal

ContextCategory = Literal["GREETING", "CRISIS", "EMOTIONAL", "INFORMATIONAL"]


def classify_context(text: str, language: str = "en") -> ContextCategory:
    """Classify user message into one of four context categories.
    
    Args:
        text: User input message
        language: Language code (en, sw, ki) for multilingual detection
        
    Returns:
        ContextCategory: GREETING, CRISIS, EMOTIONAL, or INFORMATIONAL
        
    Examples:
        >>> classify_context("hi")
        'GREETING'
        >>> classify_context("I want to hurt myself")
        'CRISIS'
        >>> classify_context("I feel so sad and tired")
        'EMOTIONAL'
        >>> classify_context("What foods should I eat?")
        'INFORMATIONAL'
    """
    t = text.lower().strip()
    word_count = len(t.split())
    
    # ============================================================
    # CRISIS - Highest priority (self-harm, suicide, severe danger)
    # ============================================================
    crisis_keywords_en = [
        # Self-harm / Suicide
        "hurt myself", "kill myself", "suicide", "dying", "end my life",
        "want to die", "better off dead", "no point living", "harm myself",
        "take my life", "can't go on", "ending it all",
        "drown myself", "burn myself", "hang myself", "jump off", "overdose",
        "slit my wrists", "cut myself", "end it", "want to disappear",
        "rather be dead", "wish I was dead", "don't want to be alive",
        "life isn't worth living", "no reason to live", "want it to end",
        "want to sleep and not wake up", "hope I don't wake up",
        
        # Harm to child / baby
        "hurt my baby", "harm my baby", "kill my baby", "hurt my child",
        "harm my child", "kill my child", "shake the baby", "throw the baby",
        "burn my baby", "drown my baby", "suffocate the baby",
        "hurt the baby", "harm the baby", "smother the baby",
        "drop the baby on purpose", "leave the baby outside",
        "put pillow over baby", "baby would be better off dead",
        
        # Harm to both
        "kill us both", "kill myself and my baby", "end both our lives",
        "burn myself and my child", "drown us both",
        "we'd both be better off dead", "take my baby with me",
        
        # Intense hatred toward baby (severe postpartum)
        "hate my baby", "hating my baby", "resent my baby", "can't stand my baby",
        "wish my baby was never born", "regret having my baby",
        "wish I never had this baby", "hate being a mother",
        "despise my baby", "can't bond with baby", "feel nothing for baby",
        "baby ruined my life", "wish baby would disappear",
        
        # Family harm ideation
        "hurt my family", "harm my family", "kill my family",
        "hate my family", "hating my family", "kill my husband",
        "hurt my partner", "harm my other children",
        
        # Intrusive violent thoughts / Postpartum psychosis
        "thoughts of hurting", "thoughts of killing", "violent thoughts",
        "scary thoughts about baby", "afraid I'll hurt",
        "voices telling me to hurt", "voices saying kill",
        "hear voices", "seeing things", "hallucinations",
        "baby is possessed", "baby is evil", "baby is the devil",
        "god told me to", "demon in my baby",
        "intrusive thoughts about harming", "can't stop thinking about hurting",
        "images of hurting baby", "visions of harming",
        
        # Abandonment ideation
        "leave my baby somewhere", "abandon my baby", "give baby away",
        "run away from my baby", "want to leave and never come back",
        "drive away and leave baby", "drop baby at hospital",
        
        # Passive death wishes
        "hope something happens to baby", "wish baby would die",
        "hope I get in accident", "wish we'd both die",
    ]
    crisis_keywords_sw = [
        # Self-harm / Suicide - CRITICAL
        "nataka kujiua", "nataka kujinyonga", "nataka kunyonga",  # want to kill self, hang self
        "nijiue", "kufa", "kujiua", "kujitia maumivu", "hatuwezi kuendelea",
        "maisha yako hayafai", "sina matumaini",
        "kujizamisha", "kujichoma", "kujiangushia",  # drown, burn, throw self
        "nataka kufa", "sitaki kuishi", "maisha sina thamani",  # want to die, don't want live, life no value
        "sitaki kuishi tena", "ningependa kufa", "natamani kufa",  # don't want to live anymore, wish to die
        "ninachukia maisha", "sina sababu ya kuishi",  # hate life, no reason to live
        "nimechoka kuishi", "nimechoka na maisha",  # tired of living
        "nataka kulala na saamuke",  # want to sleep and not wake
        
        # Harm to child
        "kuumiza mtoto", "kumdhuru mtoto", "kumuua mtoto",
        "kuchoma mtoto", "kuzamisha mtoto",  # burn child, drown child
        "kuchukia mtoto wangu", "sina upendo kwa mtoto",  # hate my child, no love for child
        "mtoto ameharibisha maisha yangu",  # child ruined my life
        "kumtupa mtoto", "kumkanyaga mtoto", "kumsonga mtoto",  # throw, shake, suffocate child
        "kuacha mtoto mahali", "kumwacha mtoto",  # abandon child somewhere
        
        # Harm to both
        "kutuua wote", "kufa pamoja na mtoto",  # kill us both, die with child
        "mtoto na mimi tufe",  # child and I should die
        
        # Family harm
        "kuumiza familia", "kumdhuru familia", "kuchukia familia yangu",
        "kuua mumewe", "kumdhuru mpenzi wangu",  # kill husband, harm partner
        
        # Intrusive thoughts / Psychosis
        "mawazo ya kuumiza", "mawazo ya kuua",  # thoughts of hurting, killing
        "sauti zinaniambia", "nasikia sauti",  # voices tell me, I hear voices
        "kuona vitu", "ndoto mbaya",  # seeing things, bad visions
        "mtoto ni shetani", "mtoto ni mwovu",  # baby is devil, baby is evil
        "mawazo yanayoumiza",  # intrusive thoughts
    ]
    crisis_keywords_ki = [
        # Self-harm / Suicide - CRITICAL
        "ngwenda kũjinyonga", "ngwenda kũjiua", "ngwenda kunyonga",  # want to hang self, kill self
        "ndĩkwĩũraga", "gũkua", "kũũraga", "kũrũma", "ndĩrĩ na kĩĩmũrio",
        "ndĩ naanĩrĩra gũkua", "ngwenda ndĩkũe",  # praying for death, want to die
        "ndĩkwenda gũkua", "ndikwenda gũtũũra muoyo",  # want to die, don't want stay alive
        "ndirikwenda gũtũũra muoyo",  # don't want to stay alive
        "mũtũũrĩre ndũrĩ bata",  # life is not worthwhile
        "ndirĩ na gĩtũmi gĩa gũtũũra muoyo",  # no reason to stay alive
        
        # Harm to child
        "gũtĩhia mwana", "kũũraga mwana", "gũthũũra mwana",  # harm child, kill child
        "ndĩrathũire mwana wakwa",  # I hate my child
        "kũhura mwana",  # abandon child
        "mwana nĩatonirie mũtũũrĩre wakwa",  # child ruined my life
        "gũtiga mwana", "gũtiganĩria mwana",  # leave child, abandon child
        
        # Harm to both
        "tũkue tweerĩ", "gũkua hamwe na mwana",  # die together, die with child
        
        # Intrusive thoughts
        "meciiria ma gũthĩĩna", "meciiria mooru",  # thoughts of harm, bad thoughts
        "ndĩraigua mĩgambo",  # I hear voices
        "mwana nĩ wa ũũru",  # child is evil
    ]
    
    all_crisis = crisis_keywords_en + crisis_keywords_sw + crisis_keywords_ki
    if any(keyword in t for keyword in all_crisis):
        return "CRISIS"
    
    # ============================================================
    # GREETING - Short, casual openings (≤3 words)
    # ============================================================
    greeting_keywords_en = ["hi", "hello", "hey", "good morning", "good afternoon", "good evening"]
    greeting_keywords_sw = ["habari", "sasa", "mambo", "shikamoo", "hujambo", "salama"]
    greeting_keywords_ki = ["wĩ mwega", "nĩ wĩ mwega", "ũrĩ o"]
    
    all_greetings = greeting_keywords_en + greeting_keywords_sw + greeting_keywords_ki
    if word_count <= 3 and any(greeting in t for greeting in all_greetings):
        return "GREETING"
    
    # ============================================================
    # EMOTIONAL - Distress, mood, feelings (not crisis)
    # ============================================================
    emotional_keywords_en = [
        # Core sadness/depression emotions
        "sad", "sadness", "depressed", "depression", "down", "low", "low mood", "blue",
        "unhappy", "miserable", "heartbroken", "devastated", "hopeless", "despair",
        "empty", "numb", "feel nothing", "disconnected", "lost", "dark place",
        
        # Fatigue/exhaustion
        "tired", "exhausted", "exhaustion", "fatigued", "drained", "worn out", "burnt out",
        "burnout", "no energy", "weak", "weary", "sluggish", "lethargic", "depleted",
        
        # Loneliness/isolation
        "lonely", "loneliness", "alone", "isolated", "isolation", "abandoned", "neglected",
        "ignored", "forgotten", "invisible", "no one cares", "by myself", "on my own",
        "no support", "no help", "nobody understands",
        
        # Anxiety/worry
        "anxious", "anxiety", "worried", "worry", "nervous", "scared", "afraid", "fear",
        "fearful", "terrified", "panic", "panicking", "panic attack", "racing thoughts",
        "can't stop thinking", "obsessing", "restless", "on edge", "tense", "jittery",
        
        # Overwhelm/stress
        "overwhelmed", "stressed", "stress", "can't cope", "too much", "drowning",
        "suffocating", "struggling", "barely managing", "falling apart", "breaking down",
        "breaking point", "at my limit", "can't take it", "can't handle",
        
        # Crying/emotional distress
        "crying", "cry", "tears", "sobbing", "weeping", "crying all the time",
        "can't stop crying", "breaking down", "emotional", "upset", "distressed",
        
        # Anger/irritation
        "angry", "anger", "mad", "furious", "rage", "irritated", "annoyed", "frustrated",
        "frustration", "agitated", "resentful", "bitter", "hostile", "snapping",
        
        # Helplessness/powerlessness
        "helpless", "powerless", "stuck", "trapped", "can't escape", "no way out",
        "out of control", "losing control", "can't do anything", "useless",
        
        # Guilt/shame
        "guilty", "guilt", "ashamed", "shame", "embarrassed", "regret", "remorse",
        "bad mother", "bad mom", "failing", "failure", "let down", "disappointed",
        "not good enough", "inadequate",
        
        # Self-worth issues
        "worthless", "unworthy", "hate myself", "don't deserve", "burden", "weight",
        "everyone better off without me", "pointless", "meaningless",
        
        # Sleep issues (emotional context)
        "can't sleep", "insomnia", "sleepless", "nightmares", "night terrors",
        "wake up crying", "tossing and turning",
        
        # Physical symptoms with emotional component
        "heart racing", "chest tight", "can't breathe", "choking", "shaking",
        "trembling", "nauseous from stress", "sick with worry",
        
        # Relationship/social distress
        "nobody loves me", "unloved", "unwanted", "rejected", "rejection",
        "left out", "excluded", "judged", "criticized", "attacked",
        
        # Maternal-specific emotional distress
        "can't bond", "don't feel connected", "resent the baby", "wish I never",
        "bad thoughts", "intrusive thoughts", "scary thoughts", "hurting baby thoughts",
        "don't want to be a mother", "regret having baby", "hate being a mom",
        
        # Crisis proximity (high distress but not immediate danger)
        "give up", "giving up", "no hope", "no point", "what's the point",
        "can't go on", "too hard", "unbearable", "can't take anymore"
    ]
    emotional_keywords_sw = [
        # Sadness/depression (Swahili)
        "huzuni", "huzuni sana", "dhiki", "kukata tamaa", "tamaa", "sina matumaini",
        "tupu", "giza", "kuhisi bure",
        
        # Fatigue/exhaustion (Swahili)
        "uchovu", "uchovu mwingi", "kuchoka", "dhaifu", "sina nishati", "kuchosha",
        
        # Loneliness/isolation (Swahili)
        "upweke", "peke yangu", "kujitenga", "kutengwa", "kusahaulika", "hakuna mtu",
        "sina msaada", "hakuna anayenielewa",
        
        # Anxiety/worry (Swahili)
        "wasiwasi", "hofu", "kuogopa", "msongo wa mawazo", "kuhangaika", "kutaabika",
        "panika",
        
        # Overwhelm/stress (Swahili)
        "taabani", "msongo", "kuvunjika", "kushindwa", "kuzama", "kupunguzwa nguvu",
        
        # Crying (Swahili)
        "kilio", "kulia", "machozi", "kulia kila wakati",
        
        # Anger/frustration (Swahili)
        "hasira", "kuchukia", "kukasirika", "uchungu", "kisasi",
        
        # Helplessness (Swahili)
        "kutokuwa na msaada", "sina uwezo", "nimeshindwa",
        
        # Guilt/shame (Swahili)
        "hatia", "aibu", "kujuta", "mama mbaya", "kushindwa",
        
        # Self-worth (Swahili)
        "hisia za bure", "sina thamani", "mzigo", "kuchukia nafsi",
        
        # Sleep issues (Swahili)
        "sina usingizi", "kutolala", "ndoto mbaya", "kuamka kwa kulia",
        
        # Maternal distress (Swahili)
        "sina uhusiano na mtoto", "mawazo mabaya", "kutaka kumuumiza mtoto"
    ]
    emotional_keywords_ki = [
        # Sadness/depression (Kikuyu)
        "kĩeha", "kĩeha kĩnene", "thĩna", "gũtaraya", "gũtigwo nĩ mwĩhoko",
        "kũhota", "kũriganĩrwo",
        
        # Fatigue/exhaustion (Kikuyu)
        "ũgũtũka", "ũnogu", "kũnoga", "kũremwo nĩ hinya", "nda-hinya",
        
        # Loneliness/isolation (Kikuyu)
        "ũtheri", "wiki", "gũtigwo", "gũtiganĩrio", "gũtarĩ ũteithie",
        "gũtarĩ ũndũ mũmenyi",
        
        # Anxiety/worry (Kikuyu)
        "kĩgĩtĩ", "wĩra", "gwĩtigĩra", "meciiria maingĩ", "kũhangaika",
        
        # Overwhelm/stress (Kikuyu)
        "ũtũmi", "kũremwo", "kũunĩka", "kũhehenjwo",
        
        # Crying (Kikuyu)
        "kũrĩra", "matharĩko", "gũthambĩrĩria kũrĩra",
        
        # Anger/frustration (Kikuyu)
        "marakara", "kũrakara", "ũrũmĩrĩru", "kũiguithio ũũru",
        
        # Helplessness (Kikuyu)
        "nda-kũhota", "gũtarĩ ũhoti", "kũremwo",
        
        # Guilt/shame (Kikuyu)
        "gũconoka", "thoni", "kũiguithia ũũru", "nyina mũũru",
        
        # Self-worth (Kikuyu)
        "gũtarĩ bata", "mũrigo", "kwĩthũũra",
        
        # Sleep issues (Kikuyu)
        "nda-toro", "kũremwo nĩ toro", "toro ndagĩa",
        
        # Maternal distress (Kikuyu)
        "gũtarĩ ngwatanĩro na mwana", "meciiria mooru", "kwenda kũrĩha mwana"
    ]
    
    all_emotional = emotional_keywords_en + emotional_keywords_sw + emotional_keywords_ki
    if any(keyword in t for keyword in all_emotional):
        return "EMOTIONAL"
    
    # ============================================================
    # EMOTIONAL (Physical discomfort that affects mood/wellbeing)
    # ============================================================
    # Pain and discomfort that isn't purely medical but impacts emotional state
    physical_emotional_keywords_en = [
        "pain", "hurting", "ache", "discomfort", "sore", "uncomfortable",
        "can't rest", "can't relax", "uncomfortable"
    ]
    physical_emotional_keywords_sw = [
        "maumivu", "machungu", "usumbufu", "kukosa utulivu"
    ]
    physical_emotional_keywords_ki = [
        "rũgũrũ", "thĩna", "kũremwo nĩ ũhoro"
    ]
    
    all_physical_emotional = (physical_emotional_keywords_en + 
                              physical_emotional_keywords_sw + 
                              physical_emotional_keywords_ki)
    if any(keyword in t for keyword in all_physical_emotional):
        # Context check: if paired with emotional language, classify as EMOTIONAL
        # Otherwise let it fall through to INFORMATIONAL
        emotion_present = any(emo in t for emo in all_emotional)
        if emotion_present:
            return "EMOTIONAL"
    
    # ============================================================
    # INFORMATIONAL - Medical symptoms (fever, headache), questions, advice-seeking
    # ============================================================
    # If not crisis, greeting, or emotional, treat as informational
    # This includes medical symptoms, nutrition questions, general advice
    informational_indicators_en = [
        "fever", "headache", "bleeding", "vomiting", "nausea", "sick",
        "what should", "how do", "can you tell", "advice", "help with",
        "information", "tell me about", "explain", "what is", "when should",
        "temperature", "swelling", "rash", "dizziness"
    ]
    informational_indicators_sw = [
        "homa", "kichwa", "damu", "kutapika", "kichefuchefu", "mgonjwa",
        "nifahamu", "nisaidie", "niambie", "elimu", "habari"
    ]
    informational_indicators_ki = [
        "ũrũaru", "mũtwe", "thakame", "kũharũka", "mũrimũ"
    ]
    
    all_informational = (informational_indicators_en + 
                         informational_indicators_sw + 
                         informational_indicators_ki)
    if any(indicator in t for indicator in all_informational):
        return "INFORMATIONAL"
    
    # ============================================================
    # DEFAULT - Informational for unmatched cases
    # ============================================================
    return "INFORMATIONAL"


def should_bypass_rag(category: ContextCategory, elapsed_time: float = 0.0) -> bool:
    """Determine if RAG lookup should be bypassed for speed.
    
    Args:
        category: Classified context category
        elapsed_time: Time elapsed so far in processing (seconds)
        
    Returns:
        True if RAG should be skipped (use template instead)
    """
    # Always bypass RAG for greetings and crisis
    if category in ("GREETING", "CRISIS"):
        return True
    
    # Bypass RAG if we're already running slow (> 1 second)
    if elapsed_time > 1.0:
        return True
    
    return False
