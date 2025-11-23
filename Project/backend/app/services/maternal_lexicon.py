"""
Maternal and mental-health keyword library for MamiCare.

Defines pregnancy/postpartum terms and mental/emotional wellbeing terms
across English, Kiswahili, and Gikuyu to identify maternal mental-health context.
"""

from __future__ import annotations
from .kenya_lexicon import (
    contains_kenya_place,
    contains_food_or_treat,
    contains_leisure_activity,
)

# Pregnancy and postpartum terms (English, Kiswahili, Gikuyu)
MATERNAL_TERMS = [
    # English - Pregnancy
    "pregnant", "pregnancy", "expecting", "expecting a baby",
    "conception", "conceive", "trimester", "first trimester",
    "second trimester", "third trimester", "antenatal", "prenatal",
    "ultrasound", "scan", "due date", "baby bump",
    "contractions", "labour", "labor", "delivery",
    "giving birth", "give birth", "birth",
    
    # English - Postpartum
    "postpartum", "postnatal", "after birth", "after giving birth",
    "just gave birth", "new mum", "new mom", "new mother",
    "c-section", "caesarean", "cesarean", "c section",
    "stitches", "episiotomy", "scar", "delivery scar",
    "recovery", "healing", "wound", "surgical wound",
    "lochia", "bleeding", "discharge", "cramping",
    
    # English - Baby care
    "breastfeeding", "breast feeding", "nursing", "breastfeed",
    "nipple pain", "sore nipples", "latch", "milk supply",
    "bottle feeding", "formula", "baby crying",
    "newborn", "infant", "my baby", "the baby",
    "baby", "child", "kid", "toddler", "my child",
    "my son", "my daughter", "the child", "my kids",
    "child is sick", "baby is sick", "sick child", "sick baby",
    "crying child", "crying baby", "child cries", "baby cries",
    "caring for baby", "looking after baby", "feeding baby",
    "taking care of child", "looking after child",
    "child care", "childcare", "caring for child",
    
    # Kiswahili - Pregnancy
    "ujauzito", "mjamzito", "mja mzito", "nina ujauzito",
    "nina mimba", "kupata mimba", "kuzaa", "kujifungua",
    "uchungu wa uzazi", "maumivu ya kuzaa",
    "skafu", "kuchukuliwa picha ya tumbo",
    "wiki ya kuzaa", "mwezi wa tisa",
    
    # Kiswahili - Postpartum
    "baada ya kujifungua", "baada ya kuzaa", "nimejifungua",
    "mama mchanga", "mama mpya", "operesheni ya kuzaa",
    "shono", "shono za operesheni", "jeraha", "kupona",
    "damu baada ya kuzaa", "kutoka damu",
    
    # Kiswahili - Baby care
    "maziwa ya mama", "kumnyonyesha", "kumnyonyesha mtoto",
    "kunyonyesha", "mtoto analia", "mtoto wangu",
    "mwana", "mwana wangu", "mtoto", "watoto",
    "kulisha mtoto", "kutunza mtoto",
    
    # Gikuyu - Pregnancy
    "mimba", "kũgĩa na mimba", "mũtumia ũcio ũrĩa ũrĩ na mimba",
    "kũciarĩra", "ũciarĩrĩri", "rũrũ rwa gũciara",
    "mĩeri ya kũciara", "thaa cia kũciara",
    
    # Gikuyu - Postpartum
    "thutha wa kũciara", "ndaciara", "mũtumia ũcio ndaciara",
    "mama wa ciana", "mama mũciaria", "ciarĩto",
    "shono cia c-section", "shono cia gũteme", "ngurũ",
    "kũhona", "thakame thutha wa kũciara",
    
    # Gikuyu - Baby care
    "kũrerera mwana", "kũhe mwana iria",
    "mwana wakwa", "kaana", "kaana wakwa",
    "ciana", "mwanangu", "kũrũgamĩrĩra kaana",
]

# Mental health and emotional wellbeing terms (English, Kiswahili, Gikuyu)
MENTAL_HEALTH_TERMS = [
    # English - Sadness/Depression
    "sad", "sadness", "cry", "crying", "tearful", "tears",
    "depressed", "depression", "down", "low", "blue",
    "hopeless", "helpless", "worthless", "empty",
    "numb", "nothing feels good", "don't enjoy",
    
    # English - Anxiety/Worry
    "anxious", "anxiety", "worried", "worry", "worrying",
    "panic", "panicking", "panic attack", "scared", "fear",
    "afraid", "frightened", "nervous", "on edge",
    "can't relax", "racing thoughts", "overthinking",
    
    # English - Stress/Overwhelm
    "stressed", "stress", "overwhelmed", "can't cope",
    "cannot cope", "too much", "drowning", "struggling",
    "exhausted", "burnt out", "burned out",
    "tired in my mind", "mentally tired", "mentally exhausted",
    "tired", "so tired", "very tired",
    "feel overwhelmed", "just feel overwhelmed", "i just feel overwhelmed",
    "giving me a headache", "gives me a headache", "giving me headaches",
    
    # English - Physical symptoms indicating stress
    "headache", "head hurts", "my head hurts", "migraine",
    "giving me a headache", "its giving me a headache",
    "causing me a headache", "head is pounding",
    
    # English - Anger/Irritability
    "angry", "anger", "rage", "furious", "irritable",
    "irritated", "annoyed", "frustrated", "snappy",
    "short tempered", "losing my temper",
    
    # English - Loneliness/Isolation
    "lonely", "alone", "isolated", "no one understands",
    "no support", "by myself", "on my own",
    
    # English - Identity/Connection
    "don't feel like myself", "lost myself", "who am i",
    "can't bond", "don't feel connected", "disconnected",
    "not attached", "can't love my baby",
    
    # English - Guilt/Shame
    "guilty", "guilt", "bad mother", "failing", "failure",
    "not good enough", "ashamed", "shame",
    
    # Kiswahili - Sadness/Depression
    "nina huzuni", "huzuni", "ninalia", "machozi",
    "nimevunjika moyo", "moyo wangu umeumia",
    "nimejawa na huzuni", "sijiski vizuri kiroho",
    "nimekata tamaa", "sina matumaini",
    
    # Kiswahili - Anxiety/Worry
    "nina wasiwasi", "wasiwasi", "hofu", "nina hofu",
    "ninaogopa", "nimeshtuka", "panic", "ninapanic",
    "mawazo mengi", "nimejaa mawazo", "nawaza sana",
    "siwezi kupumzika", "siwezi kutulia",
    
    # Kiswahili - Stress/Overwhelm
    "nimestress", "stress", "nimevurugika", "nimechoka",
    "nimechoka sana", "nimechoka kichwa", "nimechoka kiakili",
    "siwezi kuhimili", "siwezi kucope", "ni mengi sana",
    "nimechoka kimwili na kiakili",
    
    # Kiswahili - Physical symptoms
    "maumivu ya kichwa", "kichwa kinaniuma", "headache",
    "inanipa headache", "inanipa maumivu ya kichwa",
    
    # Kiswahili - Anger/Irritability
    "nina hasira", "hasira", "nimekasirika", "nimewaka",
    "nachukizwa haraka", "nachukia", "sijiamini",
    
    # Kiswahili - Loneliness/Isolation
    "nahisi peke yangu", "niko peke yangu", "sina msaada",
    "hakuna mtu ananielewe", "nina upweke",
    
    # Kiswahili - Identity/Connection
    "sijiski kuwa mimi", "sioni kama ni mimi",
    "siwezi kumpenda mtoto wangu", "sina uhusiano na mtoto",
    
    # Kiswahili - Guilt/Shame
    "nina hatia", "najiona vibaya", "sina uwezo",
    "ninamfeli mtoto wangu", "aibu", "nina aibu",
    
    # Gikuyu - Sadness/Depression
    "ndĩ na kĩeha kĩa mũoyo", "ndĩ wendo wa mũoyo",
    "ndĩrarĩra", "nĩndĩ kĩeha", "ngoro yakwa nĩĩhenyete",
    "ndĩtarĩ na hinya", "ndĩtarĩ na mwĩhoko",
    
    # Gikuyu - Anxiety/Worry
    "ndĩ na thikĩrĩrĩro", "ndĩ na mawazo mũno",
    "ndĩroigua", "ndĩ na guoya", "nĩndĩtua mũno",
    "ndĩngĩhota kwĩhurũra",
    
    # Gikuyu - Stress/Overwhelm
    "ndĩnogete", "nĩndĩnogu mũno", "ndĩ hinya mũno",
    "ndĩtarĩ na ũgima wa meciiria", "ndigĩteithia",
    "ndĩ wee", "ndĩrĩ hinya mũthemba", "ndĩ na nda mũno",
    
    # Gikuyu - Anger/Irritability
    "ndĩ na marũrũ", "nĩndĩrakara", "ngoro yakwa nĩĩkũ",
    "ndĩhuĩhia mũno",
    
    # Gikuyu - Loneliness/Isolation
    "ndĩ nyuma", "ndĩrĩ wiki", "ndĩtarĩ na mũteithia",
    "gũtirĩ mũndũ ũngĩmenya",
    
    # Gikuyu - Identity/Connection
    "ndigikĩona ta niĩ", "ndingĩenda mwana wakwa",
    "ndĩtarĩ na ngwatanĩro na kaana",
    
    # Gikuyu - Guilt/Shame
    "ndĩ na thimoni", "ndĩĩonete ũũru", "ndĩona ũũru",
    "ndĩnogete nĩ ũndũ wa kaana", "ndĩ na coni",
]


def contains_maternal_term(text: str) -> bool:
    """
    Check if text mentions pregnancy or postpartum context.
    
    Args:
        text: Input text to check
        
    Returns:
        True if maternal terms are found
    """
    lower_text = text.lower()
    return any(term in lower_text for term in MATERNAL_TERMS)


def contains_mental_health_term(text: str) -> bool:
    """
    Check if text mentions mental/emotional wellbeing concerns.
    
    Args:
        text: Input text to check
        
    Returns:
        True if mental health terms are found
    """
    lower_text = text.lower()
    return any(term in lower_text for term in MENTAL_HEALTH_TERMS)


def is_maternal_mental_context(text: str) -> bool:
    """
    Check if message is explicitly about pregnancy OR postpartum
    AND mentions mood/feelings/thoughts/stress/worry OR physical stress symptoms.
    
    This is MamiCare's CORE scope: mental/emotional wellbeing of
    pregnant and postpartum women.
    
    Examples:
        - "I'm pregnant and feeling so anxious" → True
        - "Nina ujauzito na nimejawa na wasiwasi" → True
        - "I just gave birth and I cry all the time" → True
        - "My child is hungry and its giving me a headache" → True
        - "I'm pregnant" → False (no emotional context)
        - "I feel sad" → False (no maternal context)
    
    Args:
        text: Input text to check
        
    Returns:
        True if both maternal AND mental health context present
    """
    lower_text = text.lower()
    has_maternal = contains_maternal_term(text)
    has_mental_health = contains_mental_health_term(text)
    
    # Also check for physical stress symptoms that indicate mental load
    physical_stress_symptoms = [
        "headache", "head hurts", "my head hurts", "migraine",
        "giving me a headache", "its giving me a headache",
        "causing me a headache", "head is pounding",
        "maumivu ya kichwa", "kichwa kinaniuma",
        "inanipa headache", "inanipa maumivu",
    ]
    has_physical_stress = any(symptom in lower_text for symptom in physical_stress_symptoms)
    
    return has_maternal and (has_mental_health or has_physical_stress)


def is_maternal_with_place_or_activity(text: str) -> bool:
    """
    Check if message mentions pregnancy/postpartum AND
    (a Kenya place OR food/treat OR leisure activity).
    
    This captures messages where the emotional component might be implicit
    but the maternal context + real-world activity suggests wellbeing concern.
    
    Examples:
        - "I want to go swimming but my stitches from postpartum hurt" → True
        - "Nataka kuenda Mombasa lakini nina ujauzito mkubwa" → True
        - "Ngwenda gũthiĩ Nairobi no shono cia C-section ciũraga" → True
        - "I want to go to Dubai" → False (no maternal context)
        - "I'm pregnant" → False (no activity/place context)
    
    Args:
        text: Input text to check
        
    Returns:
        True if maternal context + Kenya place/food/activity present
    """
    has_maternal = contains_maternal_term(text)
    has_context = (
        contains_kenya_place(text) or
        contains_food_or_treat(text) or
        contains_leisure_activity(text)
    )
    
    return has_maternal and has_context


def is_in_maternal_mental_scope(text: str) -> bool:
    """
    Master check: Is this message within MamiCare's scope?
    
    MamiCare ONLY supports mental/emotional wellbeing of:
    1. Women who are currently pregnant, OR
    2. Women in the postpartum/after-birth period
    
    Returns True if:
    - Message has BOTH maternal AND mental health terms, OR
    - Message has maternal context AND place/food/activity (emotional concern implied)
    
    Args:
        text: Input text to check
        
    Returns:
        True if message is within MamiCare's maternal mental-health scope
    """
    return (
        is_maternal_mental_context(text) or
        is_maternal_with_place_or_activity(text)
    )
