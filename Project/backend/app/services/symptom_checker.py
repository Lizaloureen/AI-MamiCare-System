"""
Red Flag Symptom Checker for Maternal Health

Detects urgent medical symptoms and provides urgency classification:
- URGENT: Go to emergency room immediately
- SOON: Call doctor/midwife today
- MONITOR: Watch for 24-48 hours, contact if worsens

Integrated with existing chat pipeline without breaking anything.
"""

from typing import Tuple, Optional, Dict, List
import re


# Urgency levels
URGENT = "URGENT"
SOON = "SOON"
MONITOR = "MONITOR"
NONE = "NONE"


# Emergency symptoms requiring immediate medical attention
URGENT_SYMPTOMS = {
    # Postpartum hemorrhage
    "en": [
        "heavy bleeding", "soaking pad in an hour", "soaking pad in 1 hour",
        "bleeding through pad", "blood clots larger than", "large blood clots",
        "gushing blood", "blood won't stop", "bleeding heavily",
        "pad every hour", "changing pad every hour",
    ],
    "sw": [
        "kutokwa damu nyingi", "damu nyingi sana", "kutokwa damu kwa wingi",
        "pad inajaa haraka", "damu haisimami",
    ],
    "ki": [
        "gũtwarũka thakame nyingĩ", "thakame nyingĩ mũno",
    ],
}

URGENT_SYMPTOMS["en"].extend([
    # Severe infection signs
    "fever above 38", "fever above 39", "fever over 38", "high fever",
    "fever with chills", "shaking chills", "rigors", "nina homa",
    "homa na", "fever and", "breast pain",
    "foul smelling discharge", "bad smell discharge", "smelly discharge",
    
    # Preeclampsia/eclampsia
    "severe headache won't go away", "blurred vision", "seeing spots",
    "pain under ribs", "sudden swelling face", "sudden swelling hands",
    
    # Sepsis
    "very sick", "can't get out of bed", "too weak to stand",
    "confused", "not making sense", "dizzy and weak",
    
    # Baby danger signs
    "baby won't wake", "baby won't feed", "baby not moving",
    "baby is floppy", "baby turning blue", "baby not breathing well",
    "baby fever high", "baby very hot",
])

# Symptoms needing medical attention within 24 hours
SOON_SYMPTOMS = {
    "en": [
        # Mastitis
        "red streak on breast", "breast red and hot", "breast pain and fever",
        "breast hard and painful", "breast lump painful",
        
        # Wound infection
        "c-section incision red", "c-section incision is red", "stitches red", "wound leaking",
        "incision is red and leaking", "leaking pus", "red and leaking pus",
        "wound smells bad", "pus from wound", "incision opening",
        
        # Depression red flags
        "thoughts of hurting baby", "thoughts of hurting my baby", "want to hurt myself", "suicidal thoughts",
        "i have thoughts of hurting", "thoughts about hurting",
        "can't stop crying", "can't get out of bed for days",
        "not eating anything", "can't sleep even when baby sleeps",
        
        # Urinary issues
        "can't urinate", "burning when urinating", "blood in urine",
        
        # DVT warning
        "leg swollen and painful", "calf pain and swelling", "leg red and hot",
    ],
    "sw": [
        "ziwa la ziwa ni jekundu", "ziwa la ziwa linaniuma na moto",
        "ziwa langu ni jekundu", "ziwa linaniuma na moto", "titing'o zinaniuma",
        "jeraha linatolea usaha", "jeraha linanuka",
        "nataka kujidhuru", "nafikiri kujiua",
        "mguu umevimba na unaniuma",
    ],
    "ki": [
        "gĩthũ nĩ kĩrũrũ na kĩrĩ ũrũrũ",
        "ironda rĩrĩ na mũnũka mũũru",
    ],
}

# Symptoms to monitor (normal postpartum but need watching)
MONITOR_SYMPTOMS = {
    "en": [
        "mild cramping", "light bleeding", "sore nipples",
        "engorged breasts", "baby blues", "tearful",
        "tired all the time", "back pain", "perineal pain",
        "constipation", "hemorrhoids",
    ],
    "sw": [
        "uchungu mdogo", "damu kidogo", "tiring",
        "machungu ya ziwa", "huzuni kidogo",
    ],
    "ki": [
        "kũrũrũka kanini", "kũnoga",
    ],
}


# Emergency contact numbers for East Africa
EMERGENCY_CONTACTS = {
    "kenya": {
        "emergency": "999 or 112",
        "ambulance": "999",
        "maternal_helpline": "+254 709 970 000 (Beyond Zero Campaign)",
        "hospitals": [
            "Kenyatta National Hospital: +254 20 272 6300",
            "Nairobi Hospital: +254 20 284 5000",
            "Aga Khan Hospital: +254 20 366 2000",
        ],
    },
    "tanzania": {
        "emergency": "112 or 114 or 115",
        "ambulance": "114",
        "hospitals": [
            "Muhimbili National Hospital: +255 22 215 0302",
            "Aga Khan Hospital Dar es Salaam: +255 22 211 5151",
        ],
    },
    "general": {
        "emergency": "Call emergency services (999/112/911)",
        "advice": "Contact your midwife, doctor, or nearest hospital immediately",
    },
}


def detect_symptom_urgency(text: str, language: str = "en") -> Tuple[str, List[str], str]:
    """
    Detect symptom urgency level in user message.
    
    Args:
        text: User's message
        language: Language code (en, sw, ki)
        
    Returns:
        Tuple of (urgency_level, matched_symptoms, guidance_key)
    """
    if not text:
        return NONE, [], ""
    
    lower_text = text.lower()
    lang = language.lower() if language in ["en", "sw", "ki"] else "en"
    
    matched_symptoms = []
    
    # Check URGENT symptoms first
    urgent_terms = URGENT_SYMPTOMS.get(lang, [])
    for symptom in urgent_terms:
        if symptom in lower_text:
            matched_symptoms.append(symptom)
    
    if matched_symptoms:
        return URGENT, matched_symptoms, "urgent_care"
    
    # Check SOON symptoms
    soon_terms = SOON_SYMPTOMS.get(lang, [])
    for symptom in soon_terms:
        if symptom in lower_text:
            matched_symptoms.append(symptom)
    
    if matched_symptoms:
        return SOON, matched_symptoms, "contact_provider_today"
    
    # Check MONITOR symptoms
    monitor_terms = MONITOR_SYMPTOMS.get(lang, [])
    for symptom in monitor_terms:
        if symptom in lower_text:
            matched_symptoms.append(symptom)
    
    if matched_symptoms:
        return MONITOR, matched_symptoms, "normal_but_watch"
    
    return NONE, [], ""


def get_urgency_guidance(urgency_level: str, language: str = "en", country: str = "kenya") -> Dict[str, str]:
    """
    Get guidance message for urgency level.
    
    Args:
        urgency_level: URGENT, SOON, MONITOR, or NONE
        language: Language code
        country: Country code for local emergency numbers
        
    Returns:
        Dict with guidance message and emergency contacts
    """
    lang = language.lower() if language in ["en", "sw", "ki"] else "en"
    
    guidance = {
        "en": {
            URGENT: (
                "⚠️ URGENT: This needs immediate medical attention.\n\n"
                "Please go to the nearest emergency room or call an ambulance right away. "
                "Don't wait - your safety and baby's safety come first."
            ),
            SOON: (
                "⚠️ Important: Please contact your doctor, midwife, or clinic today.\n\n"
                "While not an immediate emergency, this needs medical attention within 24 hours. "
                "Call your healthcare provider or visit a clinic today."
            ),
            MONITOR: (
                "ℹ️ This is common after birth, but keep an eye on it.\n\n"
                "Watch for the next 24-48 hours. Contact your healthcare provider if it gets worse, "
                "doesn't improve, or you feel concerned."
            ),
        },
        "sw": {
            URGENT: (
                "⚠️ DHARURA: Hii inahitaji msaada wa haraka.\n\n"
                "Tafadhali nenda hospitali ya dharura au piga simu ambulance mara moja. "
                "Usalama wako na wa mtoto ni muhimu zaidi."
            ),
            SOON: (
                "⚠️ Muhimu: Tafadhali wasiliana na daktari au mkunga wako leo.\n\n"
                "Hii siyo dharura ya haraka, lakini inahitaji msaada wa kitabibu ndani ya masaa 24. "
                "Piga simu au tembelea kliniki leo."
            ),
            MONITOR: (
                "ℹ️ Hii ni ya kawaida baada ya kuzaa, lakini fuatilia.\n\n"
                "Angalia kwa masaa 24-48 zijazo. Wasiliana na daktari ikiwa inazidi, "
                "haifaulu, au unajisikia wasiwasi."
            ),
        },
        "ki": {
            URGENT: (
                "⚠️ HIARĨ: Ũndũ ũyũ nĩũbataire ũteithio wa narua.\n\n"
                "Thiĩ hospitali ya hiarĩ kana hooya ambulance o narua. "
                "Ũgitĩri waku na wa kaana nĩguo ũrĩ bata."
            ),
            SOON: (
                "⚠️ Ũndũ wa bata: Tũma kũrĩ daktari kana mũciarithia ũmũthĩ.\n\n"
                "Ũyũ ti wa hiarĩ, no nĩũbataire ũteithio wa mathagurĩ thĩinĩ wa matuku 24."
            ),
            MONITOR: (
                "ℹ️ Ũndũ ũyũ nĩ wa ihooto thutha wa gũciara, no cokagĩra.\n\n"
                "Cokagĩra matuku 24-48. Tũma kũrĩ daktari akorwo ũkĩaga kana ũkaũa."
            ),
        },
    }
    
    message = guidance.get(lang, guidance["en"]).get(urgency_level, "")
    
    # Add emergency contacts for URGENT and SOON
    if urgency_level in [URGENT, SOON]:
        contacts = EMERGENCY_CONTACTS.get(country, EMERGENCY_CONTACTS["general"])
        
        contact_text = "\n\n📞 Emergency Contacts:\n"
        if urgency_level == URGENT:
            contact_text += f"Emergency: {contacts.get('emergency', '999/112')}\n"
            if "ambulance" in contacts:
                contact_text += f"Ambulance: {contacts['ambulance']}\n"
        
        if "maternal_helpline" in contacts:
            contact_text += f"Maternal Helpline: {contacts['maternal_helpline']}\n"
        
        if "hospitals" in contacts and urgency_level == URGENT:
            contact_text += "\nNearest Hospitals:\n"
            for hospital in contacts["hospitals"][:2]:
                contact_text += f"• {hospital}\n"
        
        message += contact_text
    
    return {
        "guidance": message,
        "urgency_level": urgency_level,
        "emergency_contacts": EMERGENCY_CONTACTS.get(country, EMERGENCY_CONTACTS["general"]),
    }


def should_escalate_response(urgency_level: str) -> bool:
    """Check if urgency level requires immediate escalation."""
    return urgency_level == URGENT
