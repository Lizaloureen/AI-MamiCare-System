"""Symptom-specific response templates with empathy, self-care, and red-flag warnings."""

from __future__ import annotations


def get_symptom_template(symptom_intent: str, language: str = "en") -> str:
    """Return a safe, empathetic symptom-specific response template.
    
    Templates include:
    - Empathy acknowledgment
    - Gentle self-care suggestions
    - Red-flag warnings (when to seek urgent care)
    
    Args:
        symptom_intent: One of 'headache', 'abdominal_pain', 'fever', 'fatigue', 'general_sickness'
        language: Language code ('en', 'sw', 'ki'). Currently defaults to English for all.
    
    Returns:
        Template text or empty string if intent not recognized.
    """
    
    templates = {}
    
    # ========== HEADACHE ==========
    templates["headache"] = (
        "Thanks for telling me that. A strong headache on top of caring for a baby can feel really heavy.\n\n"
        "A few gentle things that sometimes help are stepping into a quieter space for a few minutes, "
        "sipping some water, and placing a warm or cool cloth on your forehead or neck.\n\n"
        "If you ever notice sudden, very severe pain or strange symptoms like confusion or trouble seeing, "
        "it's safest to get checked by a doctor."
    )
    
    # ========== ABDOMINAL PAIN ==========
    templates["abdominal_pain"] = (
        "Abdominal pain can be normal as your uterus contracts and heals, but it can also signal "
        "infection, bleeding, or other issues that need attention.\n\n"
        "You can try:\n"
        "• Rest with your feet raised on a pillow.\n"
        "• Use gentle warmth (warm water bottle wrapped in cloth) on your lower belly if it feels comforting.\n"
        "• Stay hydrated and eat small, light meals.\n"
        "• Avoid straining during bowel movements.\n"
        "• Ask about safe pain relief options from your doctor.\n\n"
        "See a doctor urgently if you have:\n"
        "• Severe pain that doesn't ease with rest\n"
        "• Pain accompanied by fever, chills, or foul-smelling discharge\n"
        "• Heavy vaginal bleeding or large clots\n"
        "• Spreading redness or swelling around surgical stitches\n"
        "• Pain with nausea, vomiting, or inability to keep food down"
    )
    
    # ========== FEVER ==========
    templates["fever"] = (
        "A fever after birth is your body's sign that it may be fighting an infection. It's important "
        "to take it seriously but stay calm.\n\n"
        "Self-care steps:\n"
        "• Drink plenty of water, warm tea, or broth to stay hydrated.\n"
        "• Rest in a cool, well-ventilated space.\n"
        "• Wear light, breathable clothing.\n"
        "• If comfortable, use a lukewarm (not cold) sponge bath or cool compress on forehead.\n"
        "• Do NOT use over-the-counter fever medications unless approved by your doctor.\n\n"
        "Seek urgent medical attention if you have:\n"
        "• Temperature of 38°C (100.4°F) or higher\n"
        "• Chills or sweating\n"
        "• Fever accompanied by abdominal pain, lower back pain, or painful urination\n"
        "• Foul-smelling vaginal discharge or heavy bleeding\n"
        "• Breast redness, swelling, or tenderness (possible mastitis)"
    )
    
    # ========== FATIGUE / TIREDNESS ==========
    templates["fatigue"] = (
        "Caring for yourself and a baby is exhausting work.\n\n"
        "Rest when you can, even 10 minutes helps. Small meals throughout the day keep energy steady. "
        "If someone can hold the baby for a bit, let yourself rest without guilt.\n\n"
        "If the tiredness starts feeling very heavy or is mixed with deep sadness, "
        "it's good to talk to a healthcare provider."
    )
    
    # ========== GENERAL SICKNESS (nausea, vomiting, weakness, dizziness) ==========
    templates["general_sickness"] = (
        "I'm sorry you're feeling unwell. Recovery after childbirth can be unpredictable, and your body "
        "may be fighting off an infection or simply overwhelmed by the demands of the postpartum period.\n\n"
        "Comfort steps:\n"
        "• Rest and allow your body time to heal.\n"
        "• Sip water, clear broths, ginger tea, or sports drinks with electrolytes.\n"
        "• Eat small, light meals—crackers, toast, plain rice, or bland foods.\n"
        "• Avoid strong smells and greasy or spicy foods if nausea is present.\n"
        "• Try slow, deep breathing or position changes if dizziness occurs.\n"
        "• Monitor your temperature and any discharge or bleeding.\n\n"
        "Seek medical care if you experience:\n"
        "• Persistent vomiting (unable to keep food or water down for more than a few hours)\n"
        "• High fever (38°C/100.4°F or above)\n"
        "• Severe abdominal or chest pain\n"
        "• Shortness of breath or chest tightness\n"
        "• Severe dizziness, fainting, or confusion\n"
        "• Worsening symptoms instead of gradual improvement"
    )
    
    if symptom_intent in templates:
        return templates[symptom_intent]
    
    return ""


def get_symptom_disclaimer() -> str:
    """Return a gentle disclaimer for symptom-based responses."""
    return (
        "I can't examine you like a doctor, but I can help you think through what might support you right now. "
        "If anything ever feels suddenly severe or just 'not right' in your body, it's always okay to get checked by a health worker."
    )


def get_baby_blues_snippet(language: str = "en") -> str:
    """
    Return a gentle, brief explanation of baby blues/postpartum mood changes.
    
    Only use when user explicitly mentions mood, sadness, or emotional struggles.
    NOT for physical symptoms like headaches unless mood is also mentioned.
    
    Args:
        language: Language code ('en', 'sw', 'ki')
        
    Returns:
        Brief, warm explanation
    """
    snippets = {
        "en": (
            "Many mothers notice emotional ups and downs in the first weeks after birth. "
            "Hormone shifts, tiredness, and constant baby care can make you feel teary or overwhelmed, "
            "even when you love your baby."
        ),
        "sw": (
            "Wazazi wengi wanaona mabadiliko ya hisia wiki za kwanza baada ya kujifungua. "
            "Mabadiliko ya homoni, uchovu, na kutunza mtoto mara kwa mara kunaweza kukufanya uhisi "
            "machozi au kulemewa, hata unapompenda mtoto wako."
        ),
        "ki": (
            "Maarĩma meigĩ nĩmagĩaga na mabadiliko ma mĩeciira cuma cia mbere thutha wa gũciara. "
            "Ũgarũrũko wa homoni, ũgũtũka, na kũmenyerera mwana horo nĩ gũtũma ũhũe kana ũremwo, "
            "o na ũngĩenda mwana waku."
        ),
    }
    
    return snippets.get(language, snippets["en"])


def build_headache_support_text(user_context: dict | None = None, language: str = "en") -> str:
    """
    Build a gentle, context-aware headache response.
    
    Uses conversation context to infer if headache is likely stress/noise-related
    without explicitly restating what the user said.
    
    Args:
        user_context: Dict with keys like 'recent_messages', 'stress_themes', etc.
        language: Language code
        
    Returns:
        Gentle, supportive headache response
    """
    lines = []
    
    # Check if crying baby / noise stress was mentioned recently
    from_baby_crying = False
    if user_context:
        recent_text = " ".join([
            msg.get("text", "").lower() 
            for msg in user_context.get("recent_messages", [])
        ])
        from_baby_crying = any(word in recent_text for word in ["cry", "crying", "cries", "screaming", "noise"])
    
    # Adapt intro based on context
    if from_baby_crying:
        lines.append(
            "Thanks for telling me that. When a baby cries a lot, the constant noise and tension can build up in your head and body."
        )
    else:
        lines.append(
            "Thanks for telling me that. A strong headache on top of caring for a baby can feel really heavy."
        )
    
    lines.append(
        "A few gentle things that sometimes help are stepping into a quieter space for a few minutes, "
        "sipping some water, and placing a warm or cool cloth on your forehead or neck."
    )
    
    lines.append(
        "If you ever notice sudden, very severe pain or strange symptoms like confusion or trouble seeing, "
        "it's safest to get checked by a doctor."
    )
    
    # Add ONE follow-up question
    lines.append(
        "Right now, would you say the headache feels mild, moderate, or very strong?"
    )
    
    return "\n\n".join(lines)
