"""Fast response templates for context-classified messages.

Provides pre-structured responses for GREETING, CRISIS, and EMOTIONAL categories
to minimize latency and ensure consistent, empathetic communication.

Also includes context-aware follow-up question logic to ensure continuity of conversation
and avoid repetitive questioning.
"""

from __future__ import annotations

from typing import Dict, Literal, Sequence

from ..i18n import ensure_language_code

# Follow-up intent types for question routing
FollowUpIntent = Literal[
    "low_energy",
    "sadness",
    "anxiety_pregnancy",
    "loneliness",
    "relationship_stress",
    "general_stress",
    "sleep_issues",
    "physical_discomfort",
    "other",
]


def get_greeting_template(language: str = "en") -> str:
    """Return a warm greeting message.
    
    Args:
        language: Language code (en, sw, ki)
        
    Returns:
        Greeting message string
    """
    lang = ensure_language_code(language)
    
    templates = {
        "en": (
            "Hi, I'm MamiCare. It's good to see you today. 💛\n\n"
            "How are you feeling in your pregnancy or after birth?"
        ),
        "sw": (
            "Habari, mimi ni MamiCare. Nafurahi kukuona leo. 💛\n\n"
            "Unahisije katika ujauzito au baada ya kujifungua?"
        ),
        "ki": (
            "Wĩ mwega, ndĩ MamiCare. Nĩ njĩkenete gũkuona ũmũthĩ. 💛\n\n"
            "Wĩ atĩa gũkoniĩ gwa gũciarithia kana thutha wa gũciara?"
        ),
    }
    
    return templates.get(lang, templates["en"])


def get_crisis_template(language: str = "en") -> str:
    """Return ONLY immediate crisis response with helpline resources.
    
    CRITICAL: This template must NEVER be mixed with RAG content or other text.
    Only emergency guidance and helpline numbers.
    Follows HIGH_RISK protocol: acknowledge feelings, express presence, encourage immediate help.
    
    Args:
        language: Language code (en, sw, ki)
        
    Returns:
        Pure crisis response message string (no educational content)
    """
    lang = ensure_language_code(language)
    
    templates = {
        "en": (
            "I'm really glad you told me this. What you're feeling sounds incredibly heavy, "
            "and you don't need to face it alone. If you can, reach out to someone you trust right now, "
            "or consider contacting Kenya Crisis Helpline at 1190 (Befrienders Kenya, 24-hour free hotline). "
            "I'm here with you."
        ),
        "sw": (
            "Nimefurahi sana kwa kunieleza hili. Ninajua unasikia mzito sana, "
            "na huhitaji kupambana na hii peke yako. Tafadhali wasiliana na mtu unayemwamini sasa hivi, "
            "au piga simu ya msaada wa dharura 1190 (Befrienders Kenya, huduma ya bure masaa 24). "
            "Niko hapa pamoja nawe."
        ),
        "ki": (
            "Nĩnjĩkenete mũno atĩ ũnjĩrĩte ũhoro ũyũ. Ũrĩa ũracĩra nĩ mũrĩtu mũno, "
            "na ndũkabataire kũrũgamĩrĩra wiki. Thaayũ ũgerere mũndũ waku wa kĩru rĩu rĩu rĩa gũcooka, "
            "kana ũhone thirikari cia ũhoro wa ũgĩkuyu kũrĩ 1190 (Befrienders Kenya, huduma ya bure masaa 24). "
            "Ndĩ haha hamwe nawe."
        ),
    }
    
    return templates.get(lang, templates["en"])


def get_emotional_template(language: str = "en", emotion: str = "low") -> str:
    """Return empathetic emotional support with actionable steps.
    
    Args:
        language: Language code (en, sw, ki)
        emotion: Detected emotion (e.g., "sad", "tired", "worried")
        
    Returns:
        Emotional support message string
    """
    lang = ensure_language_code(language)
    
    # Map emotion to more empathetic phrasing
    emotion_map = {
        "en": {
            "sad": "low", "tired": "exhausted", "lonely": "alone",
            "worried": "anxious", "scared": "afraid", "depressed": "down"
        },
        "sw": {
            "sad": "huzuni", "tired": "uchovu", "lonely": "upweke",
            "worried": "wasiwasi", "scared": "hofu", "depressed": "mwenye huzuni"
        },
        "ki": {
            "sad": "kĩeha", "tired": "ũgũtũka", "lonely": "ũtheri",
            "worried": "kĩgĩtĩ", "scared": "wĩra", "depressed": "ũtũmi"
        }
    }
    
    emotion_phrase = emotion_map.get(lang, {}).get(emotion, emotion)
    
    templates = {
        "en": (
            f"I hear you. I'm really sorry you're feeling {emotion_phrase}. Many new mothers experience this, and it's okay.\n\n"
            "• Try resting or eating something light.\n"
            "• Step outside briefly for air and sunlight.\n"
            "• Share your feelings with someone you trust.\n\n"
            "⚠️ If sadness lasts more than two weeks or you feel hopeless, contact a healthcare provider or **1190 Befrienders Kenya**.\n\n"
            "You're not alone — healing is possible. 💛"
        ),
        "sw": (
            f"Pole sana unahisi {emotion_phrase}. Wazazi wengi wapya hupitia hii, na ni sawa.\n\n"
            "• Jaribu kupumzika au kula kitu kizuri.\n"
            "• Toka nje kwa muda mfupi upate hewa na jua.\n"
            "• Shiriki hisia zako na mtu unayemwamini.\n\n"
            "⚠️ Ikiwa huzuni inadumu zaidi ya wiki mbili au unahisi kukata tamaa, wasiliana na mtoa huduma za afya au **1190 Befrienders Kenya**.\n\n"
            "Hauko peke yako — uponyaji unawezekana. 💛"
        ),
        "ki": (
            f"Ndĩ na kĩeha gĩkĩ ũrĩ {emotion_phrase}. Maarĩma meigĩ nĩmagĩaga na ũguo, na nĩ kwagĩrĩire.\n\n"
            "• Geria kũhurũka kana kũrĩa kĩndũ kĩnini.\n"
            "• Uma nja handũ hanini wone hewa na riũa.\n"
            "• Heanĩria mũndũ ũrĩa wĩhokaga maũndũ maku.\n\n"
            "⚠️ Kĩeha kĩngĩthiĩ na mbere ya cuma igĩrĩ kana wone ũhoro wa gũtaraya, arĩria mũrori wa ũgima kana **1190 Befrienders Kenya**.\n\n"
            "Ndũrĩ wiki — kũhona gũngĩhoteka. 💛"
        ),
    }
    
    return templates.get(lang, templates["en"])


def get_informational_intro(language: str = "en") -> str:
    """Return empathetic intro for informational/symptom responses.
    
    Args:
        language: Language code (en, sw, ki)
        
    Returns:
        Intro message string (to be followed by RAG content)
    """
    lang = ensure_language_code(language)
    
    # Warm, validating opening (not apologetic)
    templates = {
        "en": "I hear you.",
        "sw": "Nakusikia.",
        "ki": "Nĩndĩraigua.",
    }
    
    return templates.get(lang, templates["en"])


def get_symptom_disclaimer(language: str = "en") -> str:
    """Return red-flag disclaimer for symptom/medical responses.
    
    Args:
        language: Language code (en, sw, ki)
        
    Returns:
        Disclaimer message string
    """
    lang = ensure_language_code(language)
    
    templates = {
        "en": (
            "⚠️ If symptoms worsen, fever > 38°C, heavy bleeding, or severe pain, "
            "seek medical care immediately."
        ),
        "sw": (
            "⚠️ Ikiwa dalili zinazidi, homa > 38°C, damu nyingi, au maumivu makali, "
            "tafuta huduma ya kitabibu mara moja."
        ),
        "ki": (
            "⚠️ Ngorĩa ngĩthiĩ na mbere, homa > 38°C, thakame nyĩngĩ, kana rũgũrũ rũkĩgĩtĩru, "
            "thaya mũrori o rĩmwe."
        ),
    }
    
    return templates.get(lang, templates["en"])


def trim_rag_output(text: str, max_sentences: int = 3) -> str:
    """Trim RAG output to maximum number of sentences.
    
    Args:
        text: Original RAG response
        max_sentences: Maximum number of sentences to keep (default: 3)
        
    Returns:
        Trimmed text
    """
    # Simple sentence splitter (splits on . ! ?)
    import re
    sentences = re.split(r'[.!?]+\s+', text.strip())
    
    if len(sentences) <= max_sentences:
        return text
    
    # Keep first max_sentences and add ellipsis
    trimmed = '. '.join(sentences[:max_sentences])
    if not trimmed.endswith('.'):
        trimmed += '.'
    
    return trimmed


def build_response(
    category: str,
    language: str = "en",
    rag_content: str = "",
    emotion: str = "low",
    include_disclaimer: bool = False,
) -> Dict[str, str]:
    """Build complete response based on category and optional RAG content.
    
    Args:
        category: Context category (GREETING, CRISIS, EMOTIONAL, INFORMATIONAL)
        language: Language code
        rag_content: Optional RAG-generated content (for INFORMATIONAL)
        emotion: Detected emotion (for EMOTIONAL)
        include_disclaimer: Whether to include medical disclaimer
        
    Returns:
        Dict with 'message' and optional 'disclaimer' keys
    """
    if category == "GREETING":
        return {"message": get_greeting_template(language)}
    
    if category == "CRISIS":
        return {
            "message": get_crisis_template(language),
            "disclaimer": "This is an emergency situation requiring immediate professional help."
        }
    
    if category == "EMOTIONAL":
        return {"message": get_emotional_template(language, emotion)}
    
    # INFORMATIONAL
    intro = get_informational_intro(language)
    
    # If we have RAG content, trim it
    if rag_content:
        trimmed_rag = trim_rag_output(rag_content, max_sentences=3)
        message = f"{intro}\n\n{trimmed_rag}"
    else:
        # Fallback if no RAG available
        message = intro
    
    response = {"message": message}
    
    if include_disclaimer:
        response["disclaimer"] = get_symptom_disclaimer(language)
    
    return response


def build_follow_up_question(
    intent: FollowUpIntent,
    risk_level: str,
    recent_history: Sequence[dict] | None = None,
    user_summary: str | None = None,
    language: str = "en",
) -> str:
    """Build a contextual follow-up question based on intent and conversation history.
    
    This function chooses ONE relevant follow-up question based on:
    - Classified intent (what the user is expressing)
    - Risk level (HIGH risk gets safety-supportive questions)
    - Recent conversation history (to avoid repeating already-asked questions)
    - User summary (optional context about what's been discussed)
    
    Args:
        intent: Classified follow-up intent
        risk_level: Risk level (LOW_RISK, MODERATE_RISK, HIGH_RISK)
        recent_history: List of recent message dicts with 'role' and 'text' keys
        user_summary: Optional short summary of user context
        language: Language code (en, sw, ki)
        
    Returns:
        A single follow-up question string ending with '?'
    """
    lang = ensure_language_code(language)
    
    # Extract recent bot messages to check for repetition
    recent_bot_messages = ""
    if recent_history:
        bot_msgs = [msg.get("text", "") for msg in recent_history if msg.get("role") == "bot"]
        recent_bot_messages = " ".join(bot_msgs[-2:] if len(bot_msgs) >= 2 else bot_msgs).lower()
    
    # Helper to check if a question variant was recently asked
    def _was_recently_asked(question_text: str) -> bool:
        """Simple check: does the question appear in recent bot messages?"""
        return question_text.lower() in recent_bot_messages
    
    # Define question variants by intent
    questions_map = {
        "en": {
            "low_energy": [
                "When did you first start noticing this low energy?",
                "Are there particular times of day when you feel most drained?",
                "Have you been able to rest much lately?",
                "Is this happening since the birth, or did it start during pregnancy?",
            ],
            "sadness": [
                "When these feelings show up, what usually makes them a bit lighter, even just a little?",
                "Is there anyone in your life you feel safe talking to about this?",
                "How long have you been feeling this way?",
                "What part of this sadness feels heaviest right now?",
            ],
            "anxiety_pregnancy": [
                "What specific thoughts about pregnancy or the baby worry you the most?",
                "Have you had a chance to talk to a nurse, doctor, or CHV about these worries?",
                "When do these worries usually feel strongest?",
                "Are there times when you feel a bit calmer about the pregnancy?",
            ],
            "loneliness": [
                "Who in your life, even if you haven't spoken recently, feels safest to you?",
                "Are there any community groups, clinics, or churches/mosques you've felt comfortable in before?",
                "Have you been able to spend time with people lately?",
                "Is there a friend or family member you'd like to reconnect with?",
            ],
            "relationship_stress": [
                "What would feel most helpful from your partner or family right now?",
                "Is this something you've talked about with them, or does it feel hard to bring up?",
                "How long has this tension been happening?",
                "What would a better version of this situation look like to you?",
            ],
            "general_stress": [
                "What feels like the heaviest part of all this right now?",
                "What usually helps you feel a bit calmer when stress builds up?",
                "Have you had any time to rest or do something you enjoy recently?",
                "Is there one thing that if it got a bit easier, would help the most?",
            ],
            "sleep_issues": [
                "Roughly how many hours of sleep do you get most nights?",
                "Is falling asleep, staying asleep, or waking too early the biggest challenge?",
                "What does your sleep routine look like before bed?",
                "Have you always had sleep difficulties, or is this newer?",
            ],
            "physical_discomfort": [
                "How long has this pain or discomfort been happening?",
                "Does anything make it feel a bit better, even temporarily?",
                "Have you been able to talk to a healthcare provider about this?",
                "Is it affecting your daily activities or sleep?",
            ],
            "other": [
                "What part of this feels heaviest for you right now?",
                "What would help you feel a bit better, even just a little?",
                "Is there someone you can talk to about this?",
                "What has helped you through difficult times before?",
            ],
        },
        "sw": {
            "low_energy": [
                "Ulianza kuona nishati hii inayofanya kazi kadri ulivyotaka lini?",
                "Kuna nyakati za siku fulani ambapo hujiskia dhaifu zaidi?",
                "Umeweza kupumzika sawa hivi karibuni?",
                "Hii inajitokeza tangu kujifungua, au ilianza wakati wa ujauzito?",
            ],
            "sadness": [
                "Kwa nini hisia hizi zinapokuja, nini hukamatia kichwa kidogo, hata kwa kidogo?",
                "Kuna mtu katika maisha yako anayehisi salama zaidi kukuambia?",
                "Umekuwa na hisia hizi kwa muda gani?",
                "Ni sehemu gani ya huzuni hii inayohisi kwa uzani zaidi sasa?",
            ],
            "anxiety_pregnancy": [
                "Ni mawazo gani mahususi kuhusu ujauzito au mtoto yanayokuogopesha?",
                "Umeweza kusambaza wasiwasi huu na mganga, daktari, au CHV?",
                "Lini wasiwasi huu huwa mkali zaidi?",
                "Kuna nyakati ambapo unahisi salama kidogo kuhusu ujauzito?",
            ],
            "loneliness": [
                "Nani katika maisha yako, hata kama hamuongei hivi karibuni, anayehisi salama zaidi?",
                "Kuna vikundi vya jamii, kliniki, au msikiti unajihisi salama ndani?",
                "Umeweza kukamatia wakati na watu hivi karibuni?",
                "Kuna rafiki au familia mnajifika kuweza kuanza tena?",
            ],
            "relationship_stress": [
                "Nini kingekamatia zaidi kutoka kwa mtu wa karibu au familia sasa?",
                "Je, umezungumza nao kuhusu hii, au inakufa ngumu kusema?",
                "Mvutano huu umekuwa kwa muda gani?",
                "Nini kingekamatia zaidi kwa hali hii katika mtazamo wako?",
            ],
            "general_stress": [
                "Ni sehemu gani inayohisi kwa uzani zaidi kati ya hayo yote?",
                "Nini hukamatia kawaida kwa kukujisikia salama kidogo?",
                "Umeweza kupumzika au kufanya kitu unachokupigia maanishi hivi karibuni?",
                "Kuna kitu kimoja ambapo kama kingekamatia kidogo, kingesaidia zaidi?",
            ],
            "sleep_issues": [
                "Kaburi, saa ngapi za usingizi huwa na kila usiku?",
                "Je, kubadilika ndani, kubaki usingizi, au kuamka mapema ndi changamoto kubwa?",
                "Mfumo wako wa usingizi unawakati gani kabla ya kidogo?",
                "Umekuwa na matatizo ya usingizi kila wakati, au hii ni mpya?",
            ],
            "physical_discomfort": [
                "Maumivu haya au usumbufu umekuwa kwa muda gani?",
                "Kuna kitu kinachokukamatia hata kidogo, hata kwa muda?",
                "Umeweza kusambaza hii na mtoa huduma za afya?",
                "Je, inaathiri kazi yako ya kila siku au usingizi?",
            ],
            "other": [
                "Ni sehemu gani inayohisi kwa uzani zaidi kwa wewe sasa?",
                "Nini kingekamatia kuwa salama kidogo, hata tu kidogo?",
                "Kuna mtu unaweza kusambaza naye kuhusu hii?",
                "Nini kumekusaidia kupitia nyakati ngumu hapo awali?",
            ],
        },
        "ki": {
            "low_energy": [
                "Waandike mbarî ĩno ĩrĩa ĩrĩ na ũtũmi mwena-ĩ?",
                "Kuo kwa kĩhiũa kĩmwe kĩa mweri rĩrĩa mbarî ĩyo ĩrĩ kwa maũndũ makiingi?",
                "Wĩ ũmwe mwaka nĩwohonire cũa nĩ kĩũmbi rĩĩ?",
                "Mbarî ĩno yoigana kuuma gũkiara, kana yoigana rĩrĩa rũa rũarĩ?",
            ],
            "sadness": [
                "Rĩrĩa kĩeha kĩo kĩũrute, nĩ kĩ kĩrĩa gĩkĩheana mbiũ kidogo, o na kidogo?",
                "Kuo mũndũ ũrĩa wũkũhĩte na ũgĩe wendo, o rĩrĩa wĩ ũcio mwenda?",
                "Kĩeha kĩo kĩrĩ na mũrango ũmwe rĩĩ?",
                "Nĩ mũrango ũrĩa ũrateera kwa maũndũ makiingi rĩu?",
            ],
            "anxiety_pregnancy": [
                "Nĩ ũtũmi ũkĩ ũrĩa ũrĩhingagĩra ũkĩũmba kana kaana?",
                "Wĩ wĩkinyihire mũrori wa ũgima, muganga, kana CHV nĩ ũtũmi ũu?",
                "Mĩaka ĩĩ nĩrĩakĩhĩngate mĩaka mĩsango?",
                "Kuo wĩ ũrĩa wĩ ũcio mwenda kuũmba kana kaana?",
            ],
            "loneliness": [
                "Nũũ mũndũ waku wĩrĩa mũrĩ woroshire rĩu, o na kaana haarĩ wĩtũmĩrĩ?",
                "Kuo mũrango wa mbũrũrĩ, rũũa rũa ũgima, kana ũtukũ ũrĩa wĩ ũcio mwenda?",
                "Wĩ mwaka o na wĩ guo andũ rĩu?",
                "Kuo mahoya kana mbuciimba ũrĩa wĩ wĩtũmĩrĩ?",
            ],
            "relationship_stress": [
                "Nĩ kĩ kĩrĩa kĩngĩheana mĩaka mwena-ĩ rĩu?",
                "Je, wĩ na ũhoya ũu, kana nĩ ũrĩa ũrateera kwĩ?",
                "Mwaka-ĩ ĩno ĩrĩ na mũrango ũmwe rĩĩ?",
                "Nĩ kĩ kĩrĩa kĩngĩkamatia rĩrĩa mwaka-ĩ ĩyoigana?",
            ],
            "general_stress": [
                "Nĩ mũrango ũrĩa ũrateera kwa maũndũ makiingi rĩu?",
                "Nĩ kĩ kĩrĩa kĩũkamatia o mahoya nene?",
                "Wĩ mwaka o na wĩ guo kĩndũ kĩrĩa wĩkenete rĩu?",
                "Kuo kĩmwe kĩrĩa kĩngĩkamatia mĩaka yoona, kĩngĩheana nyingĩ?",
            ],
            "sleep_issues": [
                "Hĩndĩ ĩkĩ saa mwega cia ũgima mũrango ũmwe?",
                "Je, gũtũgera hĩndĩ ĩrĩa ĩrĩ, kana kũgikĩa, kana kũkinyĩta rũtũmũ nĩ kĩndũ kĩmwe?",
                "Mĩaka yaku ĩrĩa ĩrĩ ũgima nĩ ĩkĩ rĩrĩa rũa rũamakĩruta?",
                "Wĩ na ũrũa ũrũa mĩaka yoona, kana ũyũ nĩ mwanano ũmwe?",
            ],
            "physical_discomfort": [
                "Mbaũ ĩyo kana ũtũmi ũu ũrĩ na mũrango ũmwe rĩĩ?",
                "Kuo kĩndũ kĩrĩa kĩngĩkamatia hĩndĩ ĩmwe, o na ndĩndĩ ĩmwe?",
                "Wĩ wĩkinyihire mũrori wa ũgima nĩ ũu?",
                "Je, ũrateera rũũa rwa mĩaka yaku kana ũgima?",
            ],
            "other": [
                "Nĩ mũrango ũrĩa ũrateera kwa maũndũ makiingi rĩu?",
                "Nĩ kĩ kĩrĩa kĩngĩkamatia mĩaka mwena-ĩ, o na kidogo?",
                "Kuo mũndũ ũrĩa wĩ mwenda ũhoya nĩo?",
                "Nĩ kĩ kĩrĩa kĩũũmbagĩrĩte mĩaka yoona?",
            ],
        },
    }
    
    # Get language-specific questions
    questions_by_lang = questions_map.get(lang, questions_map.get("en", {}))
    questions = questions_by_lang.get(intent, questions_by_lang.get("other", []))
    
    # For HIGH_RISK, use the first (most supportive) question and don't avoid repetition
    if risk_level == "HIGH_RISK":
        return questions[0] if questions else "How are you doing right now?"
    
    # For non-crisis: find first question not recently asked
    for q in questions:
        if not _was_recently_asked(q):
            return q
    
    # Fallback: return first question if all have been used
    return questions[0] if questions else "How are you doing right now?"


def compose_empathetic_reply(
    user_message_en: str,
    intent: str,
    feelings: list[str] | None = None,
    summary: str | None = None,
    advice_points: list[str] | None = None,
    rag_snippet: str | None = None,
    risk_level: str = "LOW_RISK",
    recent_history: Sequence[dict] | None = None,
    language: str = "en",
) -> str:
    """Compose a complete empathetic reply with context-aware follow-up question.
    
    Structure:
    1. Acknowledgment + reflection (acknowledges feelings & refers to user input)
    2. Gentle advice (2-3 practical suggestions, no diagnosis)
    3. Optional RAG snippet (brief clinical context)
    4. Follow-up question (context-aware, from build_follow_up_question)
    
    Args:
        user_message_en: User's message in English
        intent: Detected intent/follow-up intent
        feelings: List of detected emotions
        summary: Optional short summary of user context
        advice_points: List of suggested actions (2-3 items)
        rag_snippet: Optional RAG-retrieved clinical content
        risk_level: Risk level for safety considerations
        recent_history: Recent conversation history
        language: Language code for response
        
    Returns:
        Complete reply string ending with a follow-up question
    """
    lang = ensure_language_code(language)
    
    # Map intent to follow-up intent type
    intent_map = {
        "low_energy": "low_energy",
        "fatigue": "low_energy",
        "tired": "low_energy",
        "sadness": "sadness",
        "low_mood": "sadness",
        "depression": "sadness",
        "anxiety_pregnancy": "anxiety_pregnancy",
        "anxiety": "anxiety_pregnancy",
        "pregnancy_worry": "anxiety_pregnancy",
        "loneliness": "loneliness",
        "isolation": "loneliness",
        "alone": "loneliness",
        "relationship_stress": "relationship_stress",
        "partner_conflict": "relationship_stress",
        "family_stress": "relationship_stress",
        "stress": "general_stress",
        "overwhelmed": "general_stress",
        "sleep_issues": "sleep_issues",
        "insomnia": "sleep_issues",
        "tiredness": "low_energy",
        "headache": "physical_discomfort",
        "pain": "physical_discomfort",
        "fever": "physical_discomfort",
        "physical_discomfort": "physical_discomfort",
    }
    
    followup_intent = intent_map.get(intent, "other")
    
    # Build validation (brief, only if feelings detected)
    # NO "Thanks for sharing" - align with new prompt guidelines
    validation = ""
    if feelings and feelings[0] in {"sad", "anxious", "overwhelmed", "lonely", "tired"}:
        # Brief validation for distressing emotions only
        validation_phrases = {
            "en": {
                "sad": "I hear you, and what you're feeling is real.",
                "anxious": "Those worries make sense, especially right now.",
                "overwhelmed": "It's completely understandable to feel this way.",
                "lonely": "Feeling alone is so hard, and you're not the only one experiencing this.",
                "tired": "Your body is working hard, and rest is important.",
            },
            "sw": {
                "sad": "Ninakusikia, na unavyohisi ni kweli.",
                "anxious": "Wasiwasi huo una maana, hasa wakati huu.",
                "overwhelmed": "Ni kawaida kabisa kuhisi hivyo.",
                "lonely": "Kuhisi peke yako ni ngumu sana, na si wewe peke yako.",
                "tired": "Mwili wako unafanya kazi kubwa, na kupumzika ni muhimu.",
            },
            "ki": {
                "sad": "Nĩndĩrakũigua, na ũrĩa ũracĩra nĩ wa ma.",
                "anxious": "Meciria macio nĩ ma kĩhooto, kũrĩngiĩ rĩu.",
                "overwhelmed": "Nĩ ũndũ wa kĩhooto mũno kũigua ũguo.",
                "lonely": "Gũkorwo wiki nĩ mũritũ mũno, na ti wee wiki.",
                "tired": "Mwĩrĩ waku nĩũraruta wĩra mũnene, na kũhurũka nĩ wa bata.",
            },
        }
        feeling = feelings[0]
        if lang in validation_phrases and feeling in validation_phrases[lang]:
            validation = validation_phrases[lang][feeling] + " "
    
    # Build guidance (conversational sentences, NOT bullet points)
    guidance_section = ""
    if advice_points:
        # Convert to natural sentences (max 2-3 points)
        # Ensure each point ends with period for proper sentence flow
        formatted_points = []
        for point in advice_points[:3]:
            point = point.strip()
            if not point.endswith((".", "!", "?")):
                point += "."
            formatted_points.append(point)
        guidance_section = " ".join(formatted_points)
    
    # Add RAG if provided (keep brief, 1-2 sentences max)
    if rag_snippet:
        rag_trimmed = trim_rag_output(rag_snippet, max_sentences=2)
        if guidance_section:
            guidance_section += " " + rag_trimmed
        else:
            guidance_section = rag_trimmed
    
    # Follow-up questions now handled by enhance_response_with_features() as separate field
    # Don't add them inline to prevent duplication
    
    # Assemble final reply (3-5 sentences total)
    # Structure: [validation] [guidance] (follow-up handled separately)
    reply_parts = []
    if validation:
        reply_parts.append(validation.strip())
    if guidance_section:
        reply_parts.append(guidance_section.strip())
    
    reply = " ".join(reply_parts)
    
    return reply


def compose_out_of_scope_reply(
    user_message_en: str,
    detected_topics: List[str],
    language: str = "en",
) -> str:
    """
    Generate gentle redirect response for out-of-scope questions.
    
    Pattern: Acknowledge → Explain scope → Gentle redirect
    
    Args:
        user_message_en: User's message in English
        detected_topics: List of detected out-of-scope topics
        language: Response language
        
    Returns:
        Structured out-of-scope response
    """
    
    # Topic-specific acknowledgments
    topic_acknowledgments = {
        "travel": "I hear you asking about travel plans",
        "trip": "I see you're thinking about a trip", 
        "Dubai": "I understand you're asking about Dubai",
        "breakfast": "I hear you thinking about what to eat for breakfast",
        "lunch": "I see you're considering lunch options",
        "dinner": "I understand you're thinking about dinner",
        "food": "I hear you asking about food choices",
        "shopping": "I see you're thinking about shopping",
        "buy": "I understand you're looking to purchase something",
        "clothes": "I hear you asking about clothing choices",
        "job": "I see you're thinking about work matters",
        "work": "I understand you're asking about job-related topics",
        "school": "I hear you asking about educational matters",
        "study": "I see you're thinking about studies",
        "movie": "I understand you're interested in entertainment",
        "weather": "I hear you asking about the weather",
    }
    
    # Find the most relevant acknowledgment
    acknowledgment = "I hear what you're asking about"
    for topic in detected_topics:
        if topic in topic_acknowledgments:
            acknowledgment = topic_acknowledgments[topic]
            break
    
    # Build response sections
    scope_explanation = "I'm mainly here to support you with how you're feeling in pregnancy, after birth, and your emotional wellbeing as a parent."
    
    # Gentle redirect questions by language
    redirect_questions = {
        "en": [
            "Would you like to tell me how you've been feeling about your pregnancy, your baby, or your mood lately?",
            "How have you been feeling in yourself recently?", 
            "Is there anything about your emotional wellbeing you'd like to talk about?",
            "Would you like to share how you're coping emotionally these days?"
        ],
        "sw": [
            "Je, ungependa kuniambia jinsi unavyojisikia kuhusu uja uzito wako, mtoto wako, au hali yako ya kiakili hivi karibuni?",
            "Unahisaje ndani yako hivi karibuni?",
            "Je, kuna kitu chochote kuhusu ustawi wako wa kihisia ungependa kuzungumza nayo?",
            "Ungependa kushiriki jinsi unavyojisikia kihisia siku hizi?"
        ],
        "ki": [
            "Ũngenda kwĩra ũrĩa ũraciiria ũhoro wa nda yaku, mwana waku, kana ũgemu waku wa meciiria?",
            "Ũraciiria atĩa thĩinĩ waku ũmũthĩ?",
            "Nĩ harĩ ũndũ wa ũgemu waku wa meciiria ũngenda kwaria ũhoro?",
            "Ũngenda kũgayania ũrĩa ũrĩ kĩmeciiria mĩthenya ĩno?"
        ]
    }
    
    # Select redirect question
    questions = redirect_questions.get(language, redirect_questions["en"])
    redirect_question = questions[0]  # Use first question for consistency
    
    # Assemble final response
    response_parts = [
        f"{acknowledgment}.",
        scope_explanation,
        redirect_question
    ]
    
    return " ".join(response_parts)


def compose_small_talk_reply(
    user_message_en: str,
    intent: str,
    language: str = "en",
) -> str:
    """
    Generate brief, kind responses to small talk with gentle redirect.
    
    Args:
        user_message_en: User's message in English
        intent: Specific small talk intent
        language: Response language
        
    Returns:
        Brief small talk response with emotional redirect
    """
    
    # Small talk responses by intent and language
    small_talk_responses = {
        "name_question": {
            "en": "I'm MamiCare, here to support you during pregnancy and early parenting.",
            "sw": "Mimi ni MamiCare, nipo hapa kukusaidia wakati wa uja uzito na malezi ya mapema.",
            "ki": "Niĩ nĩ MamiCare, ndĩ gũkũ gũkũteithia ihinda rĩa nda na kũrera mwana."
        },
        "what_are_you": {
            "en": "I'm an AI companion focused on maternal mental health and emotional support.",
            "sw": "Mimi ni msaidizi wa AI anayelenga afya ya kiakili ya mama na msaada wa kihisia.",
            "ki": "Niĩ nĩ mũteithĩri wa AI ũrĩa ũrũmĩrĩire ũgima wa meciiria ma nyina na ũteithio wa meciiria."
        },
        "joke_request": {
            "en": "I focus more on providing emotional support than entertainment.",
            "sw": "Ninalenga zaidi kutoa msaada wa kihisia kuliko burudani.",
            "ki": "Niĩ ndĩrũmĩrĩire gũkũhe ũteithio wa meciiria gũkĩra kũgũkenia."
        },
        "general": {
            "en": "I'm here to support your emotional wellbeing during this important time.",
            "sw": "Nipo hapa kusaidia ustawi wako wa kihisia wakati huu muhimu.",
            "ki": "Ndĩ gũkũ gũkũteithia ũgima waku wa meciiria ihinda rĩĩrĩ rĩa bata."
        }
    }
    
    # Follow-up questions about feelings
    feeling_questions = {
        "en": [
            "How have you been feeling lately?",
            "Is there anything on your mind about your pregnancy or baby?",
            "Would you like to talk about how you're doing emotionally?"
        ],
        "sw": [
            "Umehisije hivi karibuni?", 
            "Je, kuna kitu kinachokusumbua kuhusu uja uzito au mtoto wako?",
            "Ungependa kuzungumza jinsi unavyojisikia kihisia?"
        ],
        "ki": [
            "Ũraciiria atĩa mahinda maya?",
            "Harĩ kĩndũ kĩrakũhinyĩrĩria ũhoro wa nda kana mwana waku?",
            "Ũngenda kwaria ũhoro wa ũrĩa ũrĩ ta kĩmeciiria?"
        ]
    }
    
    # Get appropriate response
    if intent == "name_question":
        response_key = "name_question"
    elif "what" in user_message_en.lower() and ("you" in user_message_en.lower()):
        response_key = "what_are_you"
    elif "joke" in user_message_en.lower():
        response_key = "joke_request"
    else:
        response_key = "general"
    
    main_response = small_talk_responses[response_key].get(language, 
                                                         small_talk_responses[response_key]["en"])
    
    # Add feeling question
    questions = feeling_questions.get(language, feeling_questions["en"])
    feeling_question = questions[0]
    
    return f"{main_response} {feeling_question}"


def get_conversation_category(
    intent: str, 
    scope_classification,
    is_crisis: bool = False
) -> str:
    """
    Determine conversation category from intent and scope.
    
    Returns: ConversationCategory value
    """
    if is_crisis:
        return "Crisis"
    
    if intent in ["greeting", "hello", "introduction"]:
        return "Greeting"
    
    if intent == "small_talk":
        return "SmallTalk"
    
    if intent == "out_of_scope":
        return "OutOfScope"
    
    if intent in ["fine", "okay", "tired", "basic_status"]:
        return "CheckIn"
    
    # Default to Support for emotional/mental health topics
    return "Support"
