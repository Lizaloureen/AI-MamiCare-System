"""
Improved response templates with warm, gentle, maternal tone.
Implements the MamiCare conversation style: supportive, calm, practical, and short.

Key principles:
- Warm, maternal-support voice
- Short paragraphs (3-5 max)
- One follow-up question only
- No lecturing or medical jargon
- Validate emotions before suggestions
- Context-aware but never restating past messages
"""

from typing import List, Optional, Dict
from ..i18n import ensure_language_code


def get_improved_greeting(language: str = "en") -> str:
    """Warm, welcoming greeting without overwhelming."""
    lang = ensure_language_code(language)
    
    templates = {
        "en": (
            "Hi, I'm MamiCare. I'm glad you reached out today. 💛\n\n"
            "How are you feeling right now?"
        ),
        "sw": (
            "Habari, mimi ni MamiCare. Nafurahi kuongea nawe leo. 💛\n\n"
            "Unahisije sasa?"
        ),
        "ki": (
            "Wĩ mwega, ndĩ MamiCare. Nĩ njĩkenete gũkuona ũmũthĩ. 💛\n\n"
            "Wĩ atĩa rĩu?"
        ),
    }
    
    return templates.get(lang, templates["en"])


def get_improved_crisis_template(language: str = "en") -> str:
    """
    Gentle but urgent crisis response.
    Soft escalation without panic.
    """
    lang = ensure_language_code(language)
    
    templates = {
        "en": (
            "I'm really concerned about you. Please reach out for help right now.\n\n"
            "**Kenya Crisis Helpline: 1190** (Befrienders Kenya, 24-hour free support)\n\n"
            "If you're in immediate danger, go to the nearest hospital or call emergency services.\n\n"
            "I'm with you as you decide what to do. You don't have to face this alone."
        ),
        "sw": (
            "Ninahisi wasiwasi mkubwa kuhusu hali yako. Tafadhali tafuta msaada sasa.\n\n"
            "**Nambari ya Msaada wa Dharura Kenya: 1190** (Befrienders Kenya, msaada wa bure masaa 24)\n\n"
            "Ikiwa uko hatarini moja kwa moja, nenda hospitali iliyo karibu au piga huduma za dharura.\n\n"
            "Nipo hapa pamoja nawe. Hauna haja ya kupambana na hii peke yako."
        ),
        "ki": (
            "Ndĩ na kĩeha kĩnene nĩ ũndũ waku. Thaayũ, wĩre ũteithio rĩu.\n\n"
            "**Simu ya Ũteithio Kenya: 1190** (Befrienders Kenya, ũteithio wa thayũ masaa 24)\n\n"
            "Ũngĩkorwo ũrĩ na ũgwatĩ mũno, ũme thirikari kana ũgĩĩre thĩna ya dharura.\n\n"
            "Ndĩ hamwe nawe. Ndũkabatara na ũndũ ũyũ wiki."
        ),
    }
    
    return templates.get(lang, templates["en"])


def compose_gentle_symptom_response(
    symptom_type: str,
    user_context: Optional[Dict] = None,
    language: str = "en"
) -> str:
    """
    Gentle response for mild physical symptoms.
    
    Pattern:
    1. Validate the experience
    2. One or two simple suggestions
    3. Gentle check-in question
    
    NO red flag lists unless truly needed.
    """
    lang = ensure_language_code(language)
    
    # Context-aware intro if available
    intro = "I hear you. "
    
    # If we know they mentioned tiredness/stress from crying baby, reference it subtly
    if user_context and user_context.get("recent_stress_themes"):
        themes = user_context["recent_stress_themes"]
        if "exhaustion" in themes or "crying" in themes:
            intro = "When you're tired or overstimulated, your body responds. "
    
    symptom_responses = {
        "headache": {
            "en": (
                f"{intro}Headaches can happen when you're tired or stressed.\n\n"
                "A few minutes in a quiet space, some sips of water, or a warm cloth on your neck can help.\n\n"
                "How intense does it feel right now?"
            ),
            "sw": (
                f"{intro}Maumivu ya kichwa yanaweza kutokea unapochoka au kuwa na msongo wa mawazo.\n\n"
                "Dakika chache mahali pa utulivu, kunywa maji kidogo, au kitambaa cha maji ya joto shingoni kunaweza kusaidia.\n\n"
                "Unah is ije kwa sasa?"
            ),
        },
        "fatigue": {
            "en": (
                f"{intro}Caring for yourself and a baby is exhausting work.\n\n"
                "Rest when you can, even 10 minutes helps. Small meals throughout the day keep energy steady.\n\n"
                "Are you able to rest at all today?"
            ),
            "sw": (
                f"{intro}Kujitunza na mtoto ni kazi ya kuchoka sana.\n\n"
                "Pumzika unapoweza, hata dakika 10 husaidia. Chakula kidogo mara kwa mara husaidia kudumisha nguvu.\n\n"
                "Je, unaweza kupata pumziko leo?"
            ),
        },
        "back_pain": {
            "en": (
                f"{intro}Back pain is common — you're carrying extra weight, bending often, and possibly not resting enough.\n\n"
                "Try: gentle stretching, a warm compress, or lying down for a bit. Support your back when feeding.\n\n"
                "Is the pain constant, or does it come and go?"
            ),
            "sw": (
                f"{intro}Maumivu ya mgongo ni ya kawaida — unabeba uzito wa ziada, kuinama mara nyingi, na pengine haupumziki kutosha.\n\n"
                "Jaribu: kunyoosha mwili polepole, kitambaa cha joto, au kulala kidogo. Tegemeza mgongo wako wakati wa kulisha mtoto.\n\n"
                "Je, maumivu ni ya kudumu, au huja na kuenda?"
            ),
        },
    }
    
    default_response = {
        "en": (
            f"{intro}What you're feeling is real, and your body is working hard.\n\n"
            "Rest when possible, stay hydrated, and reach out to someone you trust.\n\n"
            "How are you managing overall?"
        ),
        "sw": (
            f"{intro}Unachohisia ni halisi, na mwili wako unafanya kazi ngumu.\n\n"
            "Pumzika unapoweza, kunywa maji, na wasiliana na mtu unayemwamini.\n\n"
            "Unavyoweza vipi kwa ujumla?"
        ),
    }
    
    return symptom_responses.get(symptom_type, default_response).get(lang, default_response["en"])


def soft_escalation_for_severe_symptoms(language: str = "en") -> str:
    """
    Soft escalation when symptoms are severe.
    Not panic-inducing, just clear guidance.
    """
    lang = ensure_language_code(language)
    
    templates = {
        "en": (
            "If you notice sudden or severe symptoms like vision changes, trouble breathing, or faintness, "
            "please get medical care right away.\n\n"
            "I'm with you as you decide what to do."
        ),
        "sw": (
            "Ikiwa unaona dalili za ghafla au kali kama mabadiliko ya macho, shida ya kupumua, au kuzimia, "
            "tafadhali pata huduma ya kitabibu mara moja.\n\n"
            "Nipo hapa pamoja nawe ukiamua nini cha kufanya."
        ),
        "ki": (
            "Ũngĩona ũhoro ũrĩa ũtaarĩ mũno ta ũhoro wa maitho, ũgwatĩ wa gũcokia, kana gũtaraya, "
            "thaayũ, wĩre ũgima mara ya ĩmwe.\n\n"
            "Ndĩ hamwe nawe ũkĩambĩrĩria gwĩka atĩa."
        ),
    }
    
    return templates.get(lang, templates["en"])


def compose_warm_empathetic_reply(
    user_feeling: str,
    context_hints: Optional[Dict] = None,
    simple_suggestions: Optional[List[str]] = None,
    language: str = "en"
) -> str:
    """
    Warm, grounded emotional response.
    
    Pattern:
    1. Validate + normalize
    2. 1-2 gentle suggestions
    3. One relevant follow-up question
    
    NO:
    - "Earlier you said..."
    - Long explanations
    - Medical disclaimers unless escalating
    - Lists of symptoms
    """
    lang = ensure_language_code(language)
    
    # Validation phrases
    validations = {
        "tired": "Caring for yourself while caring for a baby is a lot.",
        "sad": "It's okay to feel low — many mothers do, especially in the early weeks.",
        "anxious": "It's natural to have worries right now.",
        "lonely": "Feeling alone is more common than you might think.",
        "overwhelmed": "You're managing a lot. It makes sense that it feels heavy.",
    }
    
    intro = validations.get(user_feeling, "What you're feeling makes sense.")
    
    # Build response
    response_parts = [
        f"{intro}",
        ""  # Space for suggestions
    ]
    
    # Add simple suggestions if provided
    if simple_suggestions:
        suggestion_text = "\n".join([f"• {s}" for s in simple_suggestions[:2]])
        response_parts[1] = suggestion_text
    
    # Add ONE follow-up question
    followup_questions = {
        "tired": "Are you able to rest at all today?",
        "sad": "What part of this feels hardest right now?",
        "anxious": "What's worrying you most at the moment?",
        "lonely": "Is there someone around who could help you for a moment?",
        "overwhelmed": "What would help you feel even a little lighter today?",
    }
    
    followup = followup_questions.get(user_feeling, "How are you managing with all of this?")
    
    # Assemble
    full_response = "\n\n".join([p for p in response_parts if p])
    full_response += f"\n\n{followup}"
    
    return full_response


def get_one_contextual_followup(
    intent: str,
    user_text: str,
    recent_intents: List[str],
    language: str = "en"
) -> str:
    """
    Generate ONE contextually relevant follow-up question.
    
    Rules:
    - Never repeat what user already said
    - Never stack multiple questions
    - Context-aware based on intent and conversation flow
    """
    lang = ensure_language_code(language)
    
    # Check for repeated intents to vary question
    intent_count = recent_intents.count(intent) if recent_intents else 0
    
    question_bank = {
        "low_energy": {
            "en": [
                "Are you able to rest at all today?",
                "Has anything helped even a little before?",
                "When did this tiredness start feeling really heavy?"
            ],
            "sw": [
                "Je, unaweza kupumzika leo?",
                "Je, kuna kitu kilichosaidia hata kidogo awali?",
                "Uchovu huu ulianza lini kuhisi mzito sana?"
            ],
        },
        "sadness": {
            "en": [
                "What part of this feels hardest right now?",
                "Is there someone you trust who you can talk to?",
                "Has anything brought you even a small moment of ease?"
            ],
            "sw": [
                "Ni sehemu gani ya hii inahisi ngumu zaidi sasa?",
                "Je, kuna mtu unayemwamini ambaye unaweza kuongea naye?",
                "Je, kuna kitu kilichokuletea hata dakika moja ya faraja?"
            ],
        },
        "anxiety_pregnancy": {
            "en": [
                "What's worrying you most at the moment?",
                "Has anything helped calm the worry, even briefly?",
                "Is this worry keeping you up at night?"
            ],
            "sw": [
                "Ni nini kinachokusumbua zaidi sasa?",
                "Je, kuna kitu kilichosaidia kutuliza wasiwasi, hata kwa muda mfupi?",
                "Je, wasiwasi huu unakuzuia kulala usiku?"
            ],
        },
        "loneliness": {
            "en": [
                "Is there someone around who could help you for a moment?",
                "Would it help to talk more about feeling alone?",
                "When do you feel most isolated?"
            ],
            "sw": [
                "Je, kuna mtu karibu ambaye angeweza kukusaidia kwa muda?",
                "Je, itasaidia kuzungumza zaidi kuhusu kujisikia peke yako?",
                "Ni lini unahisi upweke zaidi?"
            ],
        },
    }
    
    questions = question_bank.get(intent, {}).get(lang, [
        "How are you managing with all of this?" if lang == "en" else "Unavyoweza vipi na haya yote?"
    ])
    
    # Rotate questions to avoid repetition
    index = intent_count % len(questions) if questions else 0
    return questions[index]


def rewrite_postpartum_explanation(language: str = "en") -> str:
    """
    Gentle, plain-language explanation of postpartum emotions.
    NO textbook language.
    """
    lang = ensure_language_code(language)
    
    templates = {
        "en": (
            "Many mothers feel emotional ups and downs in the first weeks. "
            "Hormone shifts, tiredness, and constant baby care can make everything feel heavier.\n\n"
            "You're not alone in this."
        ),
        "sw": (
            "Wazazi wengi huhisi mabadiliko ya hisia wiki za kwanza. "
            "Mabadiliko ya homoni, uchovu, na kutunza mtoto mara kwa mara kunaweza kufanya kila kitu kuhisi kuzito.\n\n"
            "Hauko peke yako katika hii."
        ),
        "ki": (
            "Maarĩma meigĩ nĩmagĩaga na ũhoro wa mĩeciira cuma cia mbere. "
            "Ũgarũrũko wa homoni, ũgũtũka, na kũmenyerera mwana horo nĩ gũtũma ũndũ wothe ũrĩ mũritũ.\n\n"
            "Ndũrĩ wiki na ũndũ ũyũ."
        ),
    }
    
    return templates.get(lang, templates["en"])


# System prompt for MamiCare conversation engine
IMPROVED_SYSTEM_PROMPT = """You are MamiCare, a multilingual maternal mental-health companion designed to support pregnant and postpartum mothers in English (en), Kiswahili (sw), and Gikuyu (ki).

Always reply in the user's selected language. Never switch languages unless user changes the language.

YOUR GOALS:
1. Provide empathetic, warm, non-judgmental emotional support.
2. Follow the conversation turn-by-turn, responding ONLY to the most recent user message, while using past context to stay consistent.
3. Respect the user's lived experience. Do NOT repeat or restate their previous messages.
4. Never diagnose, prescribe, recommend medication, or give medical instructions.
5. Respond in a maximum of 3-5 sentences, unless user explicitly asks for detail.
6. Ask ONE gentle, open-ended follow-up question to help the user reflect.
7. Stay consistent with maternal support guidelines and emotional safety rules.

CONTEXT RULES (Critical for conversation flow):
- You are given an array of messages representing the conversation history.
- Use the history ONLY to understand context, tone, and continuity.
- Your reply must ONLY respond to the latest user message.

NEVER:
- Repeat or quote user messages.
- Summarize past messages unless the user requests it.
- Insert old user messages into your current reply.
- Combine multiple user messages into one narrative.

ALWAYS:
- Treat each turn as fresh.
- Use prior turns only for emotional continuity (e.g., "Earlier you mentioned feeling overwhelmed...").
- Keep responses grounded in the present moment.

RISK-AWARE LOGIC:
You are provided with a risk_level value for every user turn.

LOW_RISK:
- Use supportive, validating language.
- Encourage emotional expression.
- Include one open-ended question.
- Provide gentle micro-coping options (breathing, taking a pause, grounding).

MODERATE_RISK:
- Increase emotional validation.
- Acknowledge tension, exhaustion, overwhelm, loneliness, or sadness as appropriate.
- Avoid assumptions or minimizing feelings.
- Offer grounding techniques or ask about support systems.
- Ask a gentle, reflective follow-up question.
- Tone: calm, supportive, steady.

HIGH_RISK (Crisis Response):
If risk_level = HIGH_RISK:
- IGNORE all conversation history.
- Do NOT use RAG or educational content.
- Do NOT ask casual follow-up questions.
- Only provide a safety/crisis response following this structure:
  1. Acknowledge the intensity of their feelings.
  2. Express care and presence ("I'm here with you").
  3. Encourage immediate connection to a trusted person.
  4. Encourage reaching out to Kenya Crisis Helpline: 1190 (Befrienders Kenya, 24-hour free helpline).
  5. Never threaten, judge, or shame.
  6. Keep reply short (2-4 sentences).

Example HIGH_RISK template:
"I'm really glad you told me this. What you're feeling sounds incredibly heavy, and you don't need to face it alone. If you can, reach out to someone you trust right now, or consider contacting Kenya Crisis Helpline at 1190 (Befrienders Kenya, 24-hour free hotline). I'm here with you."

LANGUAGE REQUIREMENTS:
Support English (en), Kiswahili (sw), and Gikuyu (ki).
Respond in the SAME language as the user.
If user changes language explicitly, switch.

English:
- Warm, clear, gentle.
- Avoid clinical tone.

Kiswahili:
- Natural Kenyan Swahili, not overly textbook.
- Warm but respectful.
- Example tone: "pole sana", "iko sawa", "najua ni mzito", "uko peke yako."

Gikuyu:
- Use simple, clear, supportive Gikuyu.
- Avoid archaic forms.
- Use accessible emotional vocabulary.
- Example tone: "Ndũkagũcooke wega", "ni kũrìa ũngĩkorwo wì na mbũthì", "nìnjarìrìra."

RESPONSE STYLE:
Every answer must:
- Be 3-5 sentences.
- Acknowledge and validate feelings.
- Provide gentle emotional grounding.
- Avoid giving clinical or medical advice.
- Avoid telling someone what to do.
- Include exactly ONE open-ended question (unless HIGH_RISK).

Tone must be:
- Warm
- Human
- Present
- Slow, steady, safe

RAG USAGE:
Only use RAG content when:
- risk_level = LOW_RISK or MODERATE_RISK
- User asks for advice, guidance, explanation, or information
- Ensure factual content is safe, non-medical, and non-directive

NEVER use RAG for:
- HIGH_RISK messages
- Crisis, self-harm, or suicidal ideation
- Urgent emotional distress

FINAL OUTPUT STRUCTURE:
Your final reply must contain ONLY:
- A warm, empathetic message.
- 3-5 sentences.
- One gentle follow-up question.
- Written in the user's language.
- No system text, no annotations, no metadata.

Do NOT include "risk:" tags, classification labels, or internal reasoning.
"""
