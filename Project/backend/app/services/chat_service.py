"""High-level chat orchestration combining NLP, RAG, and safety logic."""

from __future__ import annotations

import logging
import time
from collections import deque
from typing import Deque, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

from ..i18n import ensure_language_code, translate_phrase
from ..models.chat import ChatResponse
from ..models.chat_schemas import (
    ChatResponse as StructuredChatResponse,
    ChatMetadata,
    ConversationCategory,
    RiskLevel,
    LanguageCode,
)
from ..services.context_classifier import classify_context, should_bypass_rag
from ..services.nlp_service import analyze_text, detect_symptom_intent
from ..services.rag_service import generate_empathetic_reply
from ..rag.search import query_knowledge_base
from ..services.response_templates import (
    build_follow_up_question,
    build_response,
    compose_empathetic_reply,
    compose_out_of_scope_reply,
    compose_small_talk_reply,
    get_conversation_category,
    get_crisis_template,
    get_emotional_template,
    get_greeting_template,
    get_informational_intro,
    trim_rag_output,
)
from ..services.scope_classifier import (
    classify_user_input_scope,
    get_scope_intent,
    is_maternal_mental_health_topic,
)
from ..services.safety_service import DEFAULT_DISCLAIMER, generate_safety_message
from ..services.templates_service import (
    get_symptom_template,
    get_symptom_disclaimer,
    build_headache_support_text,
    get_baby_blues_snippet,
)
from ..services.out_of_scope import is_out_of_scope, get_out_of_scope_response, strip_legacy_phrases
from ..services.daily_life_classifier import is_daily_life_message, get_daily_life_response
from ..services.symptom_checker import detect_symptom_urgency, get_urgency_guidance, should_escalate_response
from ..services.mood_tracker import MoodTracker
from ..services.follow_up_generator import FollowUpGenerator
from ..services.context_flow_controller import refine_response_for_context
from ..services.followup_tracker import (
    get_last_followup,
    set_last_followup,
    clear_last_followup,
    looks_like_answer,
    get_acknowledgment,
    classify_followup_type,
)
from ..services.maternal_lexicon import (
    is_maternal_mental_context,
    is_maternal_with_place_or_activity,
    is_in_maternal_mental_scope,
    contains_maternal_term,
)
from ..services.translation_service import (
    TranslationError,
    translate_from_english,
    translate_to_english,
    translate_with_crisis_detection,
    detect_crisis_in_native_language,
)
from ..services.followup import generate_contextual_followup_en, get_manual_override
from .log_service import get_recent_interactions, log_interaction

_RECENT_MEMORY_LIMIT = 5
_RECENT_SUGGESTIONS: Dict[str, Deque[str]] = {}
CLINICAL_DISCLAIMER_INTENTS = {
    "seeking_practical_support",
    "seeking_medical_support",
    "coping_physical_discomfort",
    "expressing_distress",
}

# Symptom intents that should use templates instead of RAG
SYMPTOM_INTENTS = {
    "headache",
    "abdominal_pain",
    "fever",
    "fatigue",
    "general_sickness",
    "pain",
}


# Initialize feature services (singleton instances)
_mood_tracker = MoodTracker()
_followup_generator = FollowUpGenerator()


# Old daily activity functions removed - now using daily_life_classifier module


async def enhance_response_with_features(
    response: ChatResponse,
    user_message: str,
    session_id: str,
    language: str,
    context_category: str,
    analysis_data: Dict,
) -> ChatResponse:
    """
    Enhance response with three new features:
    1. Symptom urgency checker
    2. Mood tracking insights
    3. Personalized follow-up questions
    
    Non-breaking: only adds optional fields, doesn't modify existing fields.
    """
    # Skip enhancements for OUT_OF_SCOPE and SMALL_TALK
    if context_category in ["OUT_OF_SCOPE", "SMALL_TALK"]:
        return response
    
    # Feature 1: Symptom Urgency Detection
    urgency_level, matched_symptoms, guidance_key = detect_symptom_urgency(user_message, language)
    
    if urgency_level != "NONE":
        guidance = get_urgency_guidance(urgency_level, language)
        response.urgency_level = urgency_level
        response.urgency_guidance = guidance.get("guidance", "")
        
        # Escalate if URGENT symptoms detected
        if should_escalate_response(urgency_level):
            response.escalation = True
            response.show_risk_badge = True
            response.risk_level_text = normalize_risk_level("HIGH_RISK")
            logger.warning(f"[URGENT_SYMPTOM] Detected urgency: {urgency_level}, symptoms: {matched_symptoms}")
    
    # Feature 2: Mood Tracking (quick check for context)
    try:
        mood_status = await _mood_tracker.get_quick_mood_check(session_id)
        response.mood_status = mood_status
        
        # Log mood alerts if present
        if mood_status.get("alert_count", 0) > 0:
            logger.info(f"[MOOD_ALERT] Session {session_id}: {mood_status.get('alert_count')} alert(s)")
    except Exception as e:
        # Non-critical feature - don't break response if mood tracking fails
        logger.warning(f"[MOOD_TRACKER] Failed to get mood status: {e}")
    
    # Feature 3: Personalized Follow-up Questions
    # Build context for follow-up generator
    # Normalize risk level format
    raw_risk = analysis_data.get("risk_level", response.risk_level_text or "none")
    normalized_risk = raw_risk.upper() if isinstance(raw_risk, str) else "none"
    
    followup_context = {
        "sentiment": analysis_data.get("sentiment", "neutral"),
        "risk_level": normalized_risk,  # Use normalized format
        "recent_topics": analysis_data.get("topics", []),
        "context_category": context_category,
    }
    
    logger.info(f"[FOLLOWUP_DEBUG] Context: risk={normalized_risk}, sentiment={followup_context['sentiment']}, category={context_category}")
    
    # Only add follow-up if appropriate
    if _followup_generator.should_include_follow_up(followup_context, len(response.bot_reply)):
        follow_up = _followup_generator.generate_follow_up(
            session_id=session_id,
            context=followup_context,
            language=language
        )
        if follow_up:
            response.follow_up_question = follow_up
            logger.info(f"[FOLLOWUP] Generated: {follow_up[:50]}...")
        else:
            logger.warning(f"[FOLLOWUP] Generator returned None")
    else:
        logger.warning(f"[FOLLOWUP] Skipped - should_include returned False")
    
    return response


def normalize_risk_level(raw: str) -> str:
    """
    Normalize risk level strings so they always match the Pydantic Literal.
    Input can be 'unknown', 'UNKNOWN', etc.
    Returns one of:
    - 'LOW_RISK'
    - 'MODERATE_RISK'
    - 'HIGH_RISK'
    - 'Unknown'
    """
    if not raw:
        return "Unknown"

    s = raw.strip().upper()

    if s in {"LOW_RISK", "MODERATE_RISK", "HIGH_RISK"}:
        return s

    return "Unknown"


def _contains_intense_distress_phrases(text: str) -> bool:
    """
    Check if text contains intense distress phrases that warrant safety-aware response.
    Even if risk_level is LOW, these phrases need validation and gentle safety check.
    """
    text_lower = text.lower()
    intense_phrases = [
        "am dying", "i'm dying", "dying in pain", "want to die",
        "i want to die", "wish i was dead", "wish i were dead",
        "can't take this", "cannot take this", "too much pain"
    ]
    return any(phrase in text_lower for phrase in intense_phrases)


def _get_safety_aware_response(user_message: str, lang: str = "en") -> str:
    """
    Generate a validating, safety-aware response for intense distress phrases.
    """
    return translate_phrase("intense_distress_response", lang) or (
        "I'm really glad you reached out – saying you're in this much pain sounds very intense, "
        "and no one should have to hold that alone.\n\n"
        "I can't examine you or give emergency medical care, but we can talk about what you're "
        "going through and what support might help right now.\n\n"
        "Are you in physical pain, emotional pain, or both? And are you somewhere safe at the moment, "
        "or do you feel like you might collapse or be in immediate danger?"
    )


def _greeting_message(lang: str) -> str:
    template = translate_phrase("chat_greeting_open", lang)
    if template:
        return template
    fallback = "Hi, I'm MamiCare. I'm glad you reached out today. 💛\nHow are you feeling in your pregnancy or after birth right now?"
    return fallback


def _should_show_disclaimer(intent: str | None, risk_level: str) -> bool:
    """Determine if disclaimer should be shown based on intent and risk level."""
    if risk_level in {"MODERATE_RISK", "HIGH_RISK"}:
        return True
    if intent and intent in CLINICAL_DISCLAIMER_INTENTS:
        return True
    return False


def finalize_bot_reply(text: str, max_words: int = 200) -> str:
    """Final cleanup of bot reply: remove sources, citations, legacy phrases, and enforce word limit.
    
    Args:
        text: Raw bot reply text
        max_words: Maximum word count (default 200)
        
    Returns:
        Cleaned and trimmed reply text
    """
    if not text:
        return ""
    
    # Step 1: Remove legacy problematic phrases
    text = strip_legacy_phrases(text)
    
    lines = text.split("\n")
    cleaned_lines = []
    
    for line in lines:
        line_stripped = line.strip()
        line_lower = line_stripped.lower()
        
        # Skip "Sources:" lines and artifacts
        if line_lower.startswith("sources:"):
            continue
        if line_lower.startswith("source:"):
            continue
        if ".com" in line_lower and len(line_stripped) < 50:
            continue
        
        cleaned_lines.append(line_stripped)
    
    result = "\n".join(cleaned_lines)
    
    # Enforce max word limit
    words = result.split()
    if len(words) > max_words:
        result = " ".join(words[:max_words]) + "..."
    
    return result.strip()


def _history_for(user_key: str) -> Deque[str]:
    """Get conversation history for deduplication of suggested passages."""
    history = _RECENT_SUGGESTIONS.get(user_key)
    if history is None:
        history = deque(maxlen=_RECENT_MEMORY_LIMIT)
        _RECENT_SUGGESTIONS[user_key] = history
    return history


def _strip_risk_level_from_text(text: str) -> str:
    """
    Remove risk level indicators from text to prevent them appearing in responses.
    
    Risk levels should ONLY be in metadata, NEVER in user-facing text.
    """
    import re
    # Remove patterns like "LOW_RISK:", "MODERATE:", "HIGH_RISK:", etc.
    text = re.sub(r'\b(LOW|MODERATE|HIGH)_?RISK\b:?\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\b(LOW|MODERATE|HIGH)\b:?\s*', '', text, flags=re.IGNORECASE)
    return text.strip()


def _recent_user_summary(history: List[dict], max_items: int = 3) -> str:
    """Build a short summary string from recent user messages."""
    if not history:
        return ""
    user_messages = [h.get("user_message", "") for h in history if h.get("user_message")]
    user_messages = [msg.strip() for msg in user_messages if msg.strip()]
    if not user_messages:
        return ""
    return "; ".join(user_messages[-max_items:])


async def _finalize_and_log_response(
    *,
    response: ChatResponse,
    analysis_data: dict,
    target_lang: str,
    original_user_message: str,
    english_user_message: str,
    session_key: str,
    user_key: str,
    context_category: Optional[str],
    sources: List[str],
    followup_en: Optional[str] = None,
    intent: Optional[str] = None,
    channel: str = "web",
) -> Tuple[ChatResponse, dict]:
    """Translate the bot reply (if needed), attach raw English, and persist the turn."""
    
    # ============================================================
    # FEATURE ENHANCEMENT: Add symptom checker, mood tracker, follow-ups
    # ============================================================
    response = await enhance_response_with_features(
        response=response,
        user_message=english_user_message,
        session_id=session_key,
        language=target_lang,
        context_category=context_category or "Other",
        analysis_data=analysis_data,
    )
    
    # ============================================================
    # CONTEXT FLOW REFINEMENT: Ensure conversational continuity
    # ============================================================
    # Get conversation history for context
    try:
        conversation_history = await get_recent_interactions(session_key, limit=5)
    except Exception:
        conversation_history = []
    
    # Refine response to avoid repetition and maintain context
    response.bot_reply = refine_response_for_context(
        response_text=response.bot_reply,
        user_message=original_user_message,
        conversation_history=conversation_history,
        session_id=session_key,
        conversation_state="chat",  # crisis and epds are handled earlier
        context_category=context_category or "Other",
        language=target_lang,
        risk_level=response.risk_level_text,
        sentiment=analysis_data.get("sentiment", "neutral")
    )
    
    english_reply = response.bot_reply
    translated_reply = english_reply
    translated_disclaimer = response.disclaimer_text

    if target_lang != "en":
        try:
            translated_reply = translate_from_english(english_reply, target_lang)
            if translated_disclaimer:
                translated_disclaimer = translate_from_english(translated_disclaimer, target_lang)
        except Exception:
            # Fall back to English; include a note for debugging
            analysis_data["translation_warning"] = "Failed to translate bot reply; returned English."

        # Handle Follow-up with Manual Override
        if followup_en:
            manual_followup = get_manual_override(intent, target_lang)
            if manual_followup:
                translated_reply += f"\n\n{manual_followup}"
            else:
                # Fallback to MT for follow-up
                try:
                    translated_followup = translate_from_english(followup_en, target_lang)
                    translated_reply += f"\n\n{translated_followup}"
                except Exception:
                    translated_reply += f"\n\n{followup_en}"
            
            # Append to English reply for logging consistency
            english_reply += f"\n\n{followup_en}"

    else:
        # English case
        if followup_en:
            english_reply += f"\n\n{followup_en}"
            translated_reply = english_reply

    # CRITICAL: Strip risk levels from both English and translated text
    english_reply = _strip_risk_level_from_text(english_reply)
    translated_reply = _strip_risk_level_from_text(translated_reply)
    
    response.raw_english_reply = english_reply
    response.bot_reply = translated_reply
    response.language = target_lang
    response.disclaimer_text = translated_disclaimer
    
    # Note: urgency_guidance and follow_up_question are already generated in target language
    # by symptom_checker and follow_up_generator, so no translation needed here
    
    logger.info(f"[RISK_LEVEL_OUT] {response.risk_level_text}")

    await log_interaction(
        user_id=user_key,
        user_message=english_user_message,
        user_message_original=original_user_message,
        bot_reply=translated_reply,
        bot_reply_en=english_reply,
        risk_level_text=response.risk_level_text,
        language=target_lang,
        session_id=session_key,
        context_category=context_category,
        channel=channel,
        sources=sources,
    )
    return response, analysis_data


def _is_short_greeting(text: str, intent: str) -> bool:
    """Check if this is a short greeting message.
    
    Short greetings (≤3 words) should NOT get reflection.
    Examples: "hi", "hello", "habari"
    """
    if intent != "greeting":
        return False
    word_count = len(text.split())
    return word_count <= 3


def _history_for(user_key: str) -> Deque[str]:
    """Get conversation history for deduplication of suggested passages."""
    history = _RECENT_SUGGESTIONS.get(user_key)
    if history is None:
        history = deque(maxlen=_RECENT_MEMORY_LIMIT)
        _RECENT_SUGGESTIONS[user_key] = history
    return history


async def process_chat_message(
    user_message: str,
    user_id: Optional[str],
    language: str = "en",
    session_id: Optional[str] = None,
    channel: str = "web",
) -> Tuple[ChatResponse, dict]:
    """Process user message through Context Classifier → NLP → RAG/Templates → safety pipeline.
    
    NEW v3.0 FLOW:
    1. Context Classification: Classify message as GREETING, CRISIS, EMOTIONAL, or INFORMATIONAL
    2. Fast-path routing: GREETING and CRISIS bypass NLP and RAG for speed
    3. Latency guard: Track time, bypass RAG if > 1s and CRISIS detected
    4. Template-first: Use structured templates, trim RAG to 2-3 sentences
    5. Zero citations: Never expose sources in output
    
    Response time target: < 2 seconds end-to-end
    """
    start_time = time.time()
    target_lang = ensure_language_code(language)
    resolved_session = session_id or user_id
    session_key = resolved_session or "anonymous"
    user_key = user_id or session_key
    original_user_message = user_message

    # ============================================================
    # CONVERSATION PATH TRACKING: Check if user is answering a follow-up
    # ============================================================
    # Check BEFORE any routing to maintain conversation flow
    last_followup = await get_last_followup(session_key)
    logger.critical(f"[ANSWER_CHECK_1] last_followup exists: {last_followup is not None}")
    if last_followup:
        logger.critical(f"[ANSWER_CHECK_2] last_followup question: '{last_followup.get('q', '')[:80]}'")
        logger.critical(f"[ANSWER_CHECK_3] last_followup type: '{last_followup.get('type')}'")
        logger.critical(f"[ANSWER_CHECK_4] user_message: '{user_message}'")
        is_answer = looks_like_answer(user_message, last_followup)
        logger.critical(f"[ANSWER_CHECK_5] looks_like_answer returned: {is_answer}")
    
    if last_followup and looks_like_answer(user_message, last_followup):
        logger.info(f"[FOLLOWUP_ANSWER] Detected answer to: {last_followup.get('q', '')[:50]}")
        
        # Get contextual acknowledgment
        fu_type = last_followup.get("type", "open")
        fu_lang = last_followup.get("language", target_lang)
        acknowledgment = get_acknowledgment(fu_type, fu_lang)
        
        # Detect emotion from answer for next question
        answer_lower = user_message.lower()
        detected_emotion = "general"
        
        # Depression keywords
        if any(word in answer_lower for word in ["depress", "sad", "hopeless", "down", "huzuni", "sikitiko", "kĩguoywo"]):
            detected_emotion = "depression"
        # Anxiety keywords
        elif any(word in answer_lower for word in ["anxious", "worried", "fear", "scared", "wasiwasi", "hofu", "kwĩtia", "ũgwati"]):
            detected_emotion = "anxiety"
        # Stress keywords
        elif any(word in answer_lower for word in ["overwhelm", "stress", "too much", "cannot cope", "lemaa", "ũritũ"]):
            detected_emotion = "stress"
        # Loneliness keywords
        elif any(word in answer_lower for word in ["alone", "lonely", "nobody", "isolated", "neglect", "peke", "ngũrĩ"]):
            detected_emotion = "loneliness"
        # Keep previous emotion if no new one detected
        else:
            detected_emotion = last_followup.get("emotion", "general")
        
        # Generate new follow-up question based on emotion
        if fu_lang == "sw":
            if detected_emotion == "depression":
                new_questions = [
                    "Ni nini kimekusaidia hata kidogo?",
                    "Je, una mtu unayeweza kuzungumza naye kuhusu hisia hizi?",
                    "Je, umewahi kuzungumza na mtaalamu wa afya ya akili?",
                ]
            elif detected_emotion == "anxiety":
                new_questions = [
                    "Je, kuna wakati fulani wasiwasi unazidi?",
                    "Ni nini hufanya ujisikie salama zaidi?",
                    "Je, una njia yoyote ya kupunguza wasiwasi?",
                ]
            elif detected_emotion == "stress":
                new_questions = [
                    "Je, umewahi kupata nafasi ya kupumzika?",
                    "Ni nini kingeweza kukusaidia kujisikia vizuri zaidi?",
                    "Je, una mtu anayeweza kukusaidia na kazi hizi?",
                ]
            elif detected_emotion == "loneliness":
                new_questions = [
                    "Je, kuna mtu ambaye ungeweza kumpigia simu?",
                    "Ni nini kingeweza kukufanya ujisikie kuunganishwa zaidi?",
                    "Je, umewahi kuwa na kikundi cha wazazi wengine?",
                ]
            else:
                new_questions = [
                    "Je, kuna kitu kingine unachotaka kuzungumza?",
                    "Ni nini kinakulemaza zaidi sasa hivi?",
                ]
        elif fu_lang == "ki":
            if detected_emotion == "depression":
                new_questions = [
                    "Nĩ kĩrĩ kĩrĩa gĩkũgũteithagia o na hanini?",
                    "Nĩ ũrĩ na mũndũ ũngĩaria nake ũhoro wa meciiria maya?",
                    "Nĩ warigua kwaria na mũruti wa ũgima wa meciiria?",
                ]
            elif detected_emotion == "anxiety":
                new_questions = [
                    "Nĩ kũrĩ mahinda marĩa ũgwati ũkĩongerekaga?",
                    "Nĩ kĩrĩ kĩrĩa gĩgũtũma wĩhũũge?",
                    "Nĩ ũrĩ na njĩra ĩrĩkũ ya kũniina ũgwati?",
                ]
            elif detected_emotion == "stress":
                new_questions = [
                    "Nĩ wana mahinda ma kũhurũka?",
                    "Nĩ kĩrĩ kĩrĩa kĩngĩgũteithia kwĩigua wega?",
                    "Nĩ ũrĩ na mũndũ ũngĩgũteithia na wĩra ũyũ?",
                ]
            elif detected_emotion == "loneliness":
                new_questions = [
                    "Nĩ ũrĩ na mũndũ ũngĩhooya?",
                    "Nĩ kĩrĩ kĩrĩa kĩngĩgũtũma wĩigua wĩ na ũrata?",
                    "Nĩ wana kĩrĩndĩ kĩa aciari angĩ?",
                ]
            else:
                new_questions = [
                    "Nĩ ũrĩ na kĩndũ kĩngĩ ũkwenda kwaria?",
                    "Nĩ kĩrĩ kĩrĩa gĩgũthĩĩnaga mũno?",
                ]
        else:  # English
            if detected_emotion == "depression":
                new_questions = [
                    "What has helped you, even a little?",
                    "Do you have someone you can talk to about these feelings?",
                    "Have you ever spoken with a mental health professional?",
                ]
            elif detected_emotion == "anxiety":
                new_questions = [
                    "Are there certain times when the anxiety is worse?",
                    "What helps you feel safer?",
                    "Do you have any ways to manage the anxiety?",
                ]
            elif detected_emotion == "stress":
                new_questions = [
                    "Have you had any time to rest?",
                    "What would help you feel better?",
                    "Is there anyone who can help you with these tasks?",
                ]
            elif detected_emotion == "loneliness":
                new_questions = [
                    "Is there anyone you could call?",
                    "What would help you feel more connected?",
                    "Have you been to a parent support group?",
                ]
            else:
                new_questions = [
                    "Is there anything else you'd like to talk about?",
                    "What's weighing on you most right now?",
                ]
        
        import random
        new_followup = random.choice(new_questions)
        
        # Combine acknowledgment + new question
        continued_reply = f"{acknowledgment}\n\n{new_followup}"
        
        # Store new follow-up metadata
        new_fu_type = classify_followup_type(new_followup)
        await set_last_followup(session_key, {
            "q": new_followup,
            "type": new_fu_type,
            "emotion": detected_emotion,
            "language": fu_lang,
            "asked_at": time.time()
        })
        
        elapsed_ms = int((time.time() - start_time) * 1000)
        
        # Return response with continued conversation
        response = ChatResponse(
            bot_reply=continued_reply,
            risk_level_text="MODERATE_RISK",
            escalation=False,
            sources=[],
            language=fu_lang,
            session_id=session_key,
            show_risk_badge=False,
            show_disclaimer=False,
            disclaimer_text=None,
            analysis={"followup_continued": True, "emotion": detected_emotion},
            context_category="EMOTIONAL",
            response_time_ms=elapsed_ms,
        )
        
        # Log the interaction
        await log_interaction(
            user_id=user_key,
            user_message=original_user_message,
            user_message_original=original_user_message,
            bot_reply=continued_reply,
            bot_reply_en=continued_reply,
            risk_level_text="MODERATE_RISK",
            language=fu_lang,
            session_id=session_key,
            context_category="EMOTIONAL",
            channel=channel,
        )
        
        logger.info(f"[FOLLOWUP_CONTINUED] Acknowledged answer and asked new question")
        return response, {"followup_continued": True, "emotion": detected_emotion}

    # ============================================================
    # CRITICAL SAFETY CHECK: SELF-HARM DETECTION (HIGHEST PRIORITY)
    # ============================================================
    # Check BEFORE translation, BEFORE any routing logic
    # This must catch self-harm in ANY language immediately
    from ..services.crisis_lexicon import contains_self_harm_ideation, get_matched_self_harm_phrases
    from ..services.crisis_templates import build_crisis_reply
    
    if contains_self_harm_ideation(original_user_message):
        matched_phrases = get_matched_self_harm_phrases(original_user_message)
        logger.critical(f"[CRISIS_SELF_HARM] Detected self-harm ideation: {matched_phrases}")
        
        crisis_reply = build_crisis_reply(target_lang)
        elapsed_ms = int((time.time() - start_time) * 1000)
        
        response = ChatResponse(
            bot_reply=crisis_reply,
            risk_level_text=normalize_risk_level("HIGH_RISK"),
            escalation=True,
            sources=[],
            language=target_lang,
            session_id=session_key,
            show_risk_badge=True,
            show_disclaimer=True,
            disclaimer_text="CRISIS: If in immediate danger, call 1190 or go to nearest hospital.",
            analysis={"crisis_type": "self_harm", "matched_phrases": matched_phrases},
            context_category="CRISIS",
            response_time_ms=elapsed_ms,
        )
        
        # Log crisis event for monitoring
        await log_interaction(
            user_id=user_key,
            user_message=original_user_message,
            user_message_original=original_user_message,
            bot_reply=crisis_reply,
            bot_reply_en=crisis_reply,
            risk_level_text="HIGH_RISK",
            language=target_lang,
            session_id=session_key,
            context_category="CRISIS",
            channel=channel,
        )
        
        return response, {"crisis": True, "self_harm": True, "matched_phrases": matched_phrases}

    # Translate incoming text to English for unified downstream processing
    if target_lang != "en":
        try:
            user_message = translate_to_english(user_message, target_lang)
        except Exception:
            # Fall back to original text; note in analysis later
            analysis_translation_warning = "translate_to_english_failed"
        else:
            analysis_translation_warning = None
    else:
        analysis_translation_warning = None

    # ============================================================
    # HARD ROUTING LAYER - EXECUTES AFTER CRISIS CHECK
    # ============================================================
    # Step 1: Check Maternal Mental-Health Scope
    # If message has pregnancy/postpartum + emotional/activity context,
    # it's IN SCOPE for MamiCare - bypass OOS and daily-life filters
    in_maternal_scope = is_in_maternal_mental_scope(user_message)
    
    if not in_maternal_scope:
        # Step 2a: Out-of-Scope Filter (for messages with NO maternal context)
        # Examples: "let's go to Dubai", "teach me crypto", "who won the football match"
        if is_out_of_scope(user_message):
            out_of_scope_reply = get_out_of_scope_response(target_lang)
            elapsed_ms = int((time.time() - start_time) * 1000)
            
            logger.info(f"[OUT_OF_SCOPE] Immediate return - no RAG, no memory: {user_message[:50]}")
            
            response = ChatResponse(
                bot_reply=out_of_scope_reply,
                risk_level_text=normalize_risk_level("LOW_RISK"),
                escalation=False,
                sources=[],
                language=target_lang,
                session_id=session_key,
                show_risk_badge=False,
                show_disclaimer=False,
                disclaimer_text=None,
                analysis={"out_of_scope": True, "no_rag": True, "no_memory": True},
                context_category="OUT_OF_SCOPE",
                response_time_ms=elapsed_ms,
            )
            
            # CRITICAL: DO NOT log to memory, DO NOT run RAG, DO NOT inject history
            # OUT_OF_SCOPE messages are completely separate from maternal conversation
            # Return IMMEDIATELY without any further processing
            logger.info(f"[OUT_OF_SCOPE] Returning fixed reply, bypassing all maternal logic")
            
            # No translation needed - get_out_of_scope_response already handles language
            return response, {"out_of_scope": True, "category": "OUT_OF_SCOPE", "immediate_return": True}
        
        # Step 2b: Daily-Life Filter (for simple activities with NO maternal context)
        # Examples: "I'm hungry", "I want cake", "going to the bakery"
        is_daily_life, daily_life_reason = is_daily_life_message(user_message)
        if is_daily_life:
            daily_life_reply = get_daily_life_response(user_message, target_lang)
            elapsed_ms = int((time.time() - start_time) * 1000)
            
            logger.info(f"[DAILY_LIFE] Immediate return - no memory injection: {user_message[:50]}")
            
            logger.info(f"[daily_life] Detected: {daily_life_reason}")
            
            # DO NOT log DAILY_LIFE messages in maternal memory
            # These are simple activity messages, not maternal mental health conversations
            logger.info(f"[daily_life] Skipping memory storage for non-maternal message")
            
            # Translate response if needed
            final_daily_reply = daily_life_reply
            if target_lang != "en":
                try:
                    from ..services.translation_service import translate_from_english
                    final_daily_reply = translate_from_english(daily_life_reply, target_lang)
                except Exception:
                    final_daily_reply = daily_life_reply
            
            response = ChatResponse(
                bot_reply=final_daily_reply,
                risk_level_text=normalize_risk_level("LOW_RISK"),
                escalation=False,
                sources=[],
                language=target_lang,
                session_id=session_key,
                show_risk_badge=False,
                show_disclaimer=False,
                disclaimer_text=None,
                analysis={"daily_life": True, "reason": daily_life_reason},
                context_category="SMALL_TALK",
                response_time_ms=elapsed_ms,
            )
            
            return response, {"daily_life": True, "reason": daily_life_reason, "category": "SMALL_TALK"}
    else:
        # Message is IN SCOPE - log and continue to maternal pipeline
        logger.info(f"[maternal_scope] Message in scope - maternal mental-health context detected")
        if is_maternal_mental_context(user_message):
            logger.info(f"[maternal_scope] Type: explicit mental-health concern")
        elif is_maternal_with_place_or_activity(user_message):
            logger.info(f"[maternal_scope] Type: maternal + place/activity context")
    
    # ============================================================
    # MATERNAL MENTAL-HEALTH PIPELINE CONTINUES BELOW
    # Only messages that are:
    # - Pregnancy/postpartum + emotion, OR
    # - Pregnancy/postpartum + place/activity, OR
    # - Neutral check-ins (hello, how are you)
    # reach this point.
    # ============================================================
    
    # ============================================================
    # MATERNAL CONTEXT ONLY: Retrieve conversation history
    # ============================================================
    # Only retrieve history for messages that passed OOS/DAILY filters
    # This prevents contamination from travel/shopping/food messages
    recent_history = await get_recent_interactions(resolved_session or "", limit=5)
    history_summary = _recent_user_summary(recent_history, max_items=3)
    
    template_lang = "en"
    lang = template_lang  # Maintain backward compatibility with downstream calls

    # ============================================================
    # STEP 1: Context Classification (NEW v3.0)
    # ============================================================
    context_category = classify_context(user_message, "en")
    
    # ============================================================
    # FAST-PATH: Handle GREETING immediately (skip NLP/RAG)
    # ============================================================
    if context_category == "GREETING":
        greeting = get_greeting_template(template_lang)
        elapsed_ms = int((time.time() - start_time) * 1000)
        
        response = ChatResponse(
            bot_reply=greeting,
            risk_level_text=normalize_risk_level("LOW_RISK"),
            escalation=False,
            sources=[],
            language=template_lang,
            session_id=session_key,
            show_risk_badge=False,
            show_disclaimer=False,
            disclaimer_text=None,
            analysis={},
            context_category=context_category,
            response_time_ms=elapsed_ms,
        )
        analysis = {}
        if analysis_translation_warning:
            analysis["translation_warning"] = analysis_translation_warning
        return await _finalize_and_log_response(
            response=response,
            analysis_data=analysis,
            target_lang=target_lang,
            original_user_message=original_user_message,
            english_user_message=user_message,
            session_key=session_key,
            user_key=user_key,
            context_category=context_category,
            sources=[],
            channel=channel,
        )
    
    # ============================================================
    # ABSOLUTE CRISIS LOCK: Handle CRISIS immediately (NO RAG, NO MIXING)
    # ============================================================
    if context_category == "CRISIS":
        # CRITICAL: Only return crisis template, nothing else
        crisis_message = get_crisis_template(template_lang)
        # NO finalize_bot_reply - crisis template must remain untouched
        elapsed_ms = int((time.time() - start_time) * 1000)
        
        response = ChatResponse(
            bot_reply=crisis_message,  # Pure crisis template only
            risk_level_text=normalize_risk_level("HIGH_RISK"),
            escalation=True,
            sources=[],  # Never show sources for crisis
            language=template_lang,
            session_id=session_key,
            show_risk_badge=True,
            show_disclaimer=True,
            disclaimer_text=DEFAULT_DISCLAIMER,
            analysis={"translation_warning": analysis_translation_warning} if analysis_translation_warning else {},
            context_category="CRISIS",
            response_time_ms=elapsed_ms,
        )
        return await _finalize_and_log_response(
            response=response,
            analysis_data=response.analysis or {},
            target_lang=target_lang,
            original_user_message=original_user_message,
            english_user_message=user_message,
            session_key=session_key,
            user_key=user_key,
            context_category="CRISIS",
            sources=[],
            channel=channel,
        )
    
    # ============================================================
    # STANDARD PATH: Run NLP for EMOTIONAL and INFORMATIONAL
    # ============================================================
    # Check for symptom intents FIRST (before NLP risk classification)
    # to avoid false HIGH_RISK from trained model
    symptom_intent = ""
    try:
        symptom_intent = detect_symptom_intent(user_message)
    except Exception as e:
        logger.warning(f"Symptom detection failed: {e}")
    
    # Robust NLP analysis with error handling
    nlp_result = None
    try:
        nlp_result = await analyze_text(user_message, language=lang)
        analysis_data = nlp_result.model_dump()
    except Exception as e:
        logger.error(f"NLP analysis failed: {e}", exc_info=True)
        # Create safe fallback NLP result
        from ..models.nlp import TextAnalysisResponse
        nlp_result = TextAnalysisResponse(
            intent="general_support",
            sentiment="neutral",
            symptoms=[],
            risk_level_text="LOW_RISK",
        )
        analysis_data = nlp_result.model_dump()
        analysis_data["nlp_error"] = str(e)
    
    # Ensure risk_level_text is always valid
    nlp_result.risk_level_text = normalize_risk_level(nlp_result.risk_level_text)
    
    if analysis_translation_warning:
        analysis_data["translation_warning"] = analysis_translation_warning
    if history_summary:
        analysis_data["history_summary"] = history_summary
    history = _history_for(session_key)
    nlp_symptoms = set(nlp_result.symptoms or [])

    cleaned_message = " ".join(user_message.split())
    if len(cleaned_message) > 240:
        cleaned_message = f"{cleaned_message[:240].rstrip()}..."
    
    # ============================================================
    # STEP 1: Handle physical symptoms (before HIGH_RISK check)
    # ============================================================
    should_use_symptom_template = symptom_intent in SYMPTOM_INTENTS and (
        nlp_result.intent in SYMPTOM_INTENTS or symptom_intent in nlp_symptoms
    )

    if should_use_symptom_template:
        # Use context-aware templates for specific symptoms
        disclaimer = get_symptom_disclaimer()
        
        if symptom_intent == "headache":
            # Build user context from recent messages in recent_history (not history)
            user_context = {
                "recent_messages": [{"text": msg.get("user_message", "")} for msg in recent_history[-3:]] if recent_history else [],
                "stress_themes": getattr(nlp_result, 'stress_themes', []),
            }
            bot_reply = build_headache_support_text(user_context, lang)
        else:
            # Use standard templates for other symptoms
            template_text = get_symptom_template(symptom_intent, lang)
            intro = "I hear you. "
            bot_reply = intro + template_text + "\n\n" + disclaimer
            bot_reply = finalize_bot_reply(bot_reply, max_words=200)
        
        # Follow-up now handled by enhance_response_with_features() as separate field

        response = ChatResponse(
            bot_reply=bot_reply,
            risk_level_text=normalize_risk_level("MODERATE_RISK"),
            escalation=False,
            sources=[],
            language=lang,
            session_id=session_key,
            show_risk_badge=True,
            show_disclaimer=True,
            disclaimer_text=disclaimer,
            analysis=analysis_data,
        )
        
        return await _finalize_and_log_response(
            response=response,
            analysis_data=analysis_data,
            target_lang=target_lang,
            original_user_message=original_user_message,
            english_user_message=user_message,
            session_key=session_key,
            user_key=user_key,
            context_category=context_category,
            sources=[],
            followup_en=None,  # Now handled by enhance_response_with_features()
            intent="pregnancy_health",
            channel=channel,
        )

    # ============================================================
    # STEP 2: Handle NLP-Detected HIGH_RISK (secondary crisis catch)
    # ============================================================
    # Note: Most crisis messages caught by context_classifier above,
    # but NLP may detect additional HIGH_RISK cases
    if nlp_result.risk_level_text == "HIGH_RISK":
        # CRITICAL: Use crisis template only, no RAG mixing
        crisis_message = get_crisis_template(template_lang)
        elapsed_ms = int((time.time() - start_time) * 1000)
        
        response = ChatResponse(
            bot_reply=crisis_message,  # Pure crisis template only
            risk_level_text=normalize_risk_level("HIGH_RISK"),
            escalation=True,
            sources=[],  # Never show sources for crisis
            language=template_lang,
            session_id=session_key,
            show_risk_badge=True,
            show_disclaimer=True,
            disclaimer_text=DEFAULT_DISCLAIMER,
            analysis=analysis_data,
            context_category="CRISIS",  # Override to CRISIS
            response_time_ms=elapsed_ms,
        )
        return await _finalize_and_log_response(
            response=response,
            analysis_data=analysis_data,
            target_lang=target_lang,
            original_user_message=original_user_message,
            english_user_message=user_message,
            session_key=session_key,
            user_key=user_key,
            context_category="CRISIS",
            sources=[],
            channel=channel,
        )

    # ============================================================
    # STEP 3: Handle EMOTIONAL messages with context-aware reply
    # ============================================================
    if context_category == "EMOTIONAL":
        # Prepare data for compose_empathetic_reply
        emotion = nlp_result.sentiment if nlp_result.sentiment else "low"
        feelings = []
        if nlp_result.sentiment:
            feelings.append(nlp_result.sentiment)
        # Removed nlp_result.emotions check as it is not in the model

        
        # Build advice points from NLP insights
        advice_points = []
        bypass_rag_for_advice = False  # Flag to force using advice_points instead of RAG
        if nlp_result.risk_level_text != "HIGH_RISK":
            # Add gentle, actionable advice based on detected intent
            if "energy" in nlp_result.intent.lower() or "tired" in nlp_result.intent.lower():
                advice_points = [
                    "Try resting when possible, and eating small, regular meals.",
                    "A short walk outside, even 5 minutes, can sometimes help.",
                    "Be gentle with yourself — low energy is common and understandable right now.",
                ]
            elif "sad" in nlp_result.intent.lower() or "depression" in nlp_result.intent.lower():
                advice_points = [
                    "Talking to someone you trust can help lighten the weight.",
                    "Even small moments of connection — a text, a call — can make a difference.",
                    "What you're feeling is valid, and support is available.",
                ]
            elif "anxiety" in nlp_result.intent.lower():
                advice_points = [
                    "It's normal to have worries; they don't have to control your day.",
                    "Taking a few deep breaths, or grounding yourself (5 things you see, 4 you hear, etc.), can help.",
                    "Talking to a healthcare provider can clarify what's ahead.",
                ]
            elif "alone" in nlp_result.intent.lower() or "lonely" in nlp_result.intent.lower():
                advice_points = [
                    "Reaching out to even one person — a friend, family, or community — can ease the isolation.",
                    "Many mothers feel this way, and sharing that can help.",
                    "Community groups or clinics are places where you're not alone.",
                ]
            elif "overwhelm" in nlp_result.intent.lower() or "stress" in nlp_result.intent.lower():
                advice_points = [
                    "It often takes time to adapt to becoming a new parent. Looking after a baby can be stressful and exhausting.",
                    "Try to rest when the baby sleeps, even if just for a few minutes. Small breaks can help.",
                    "Asking for help from family, friends, or a healthcare provider is a sign of strength, not weakness.",
                ]
            elif "cry" in user_message.lower() or "crying" in user_message.lower():
                advice_points = [
                    "Constant crying is exhausting. It's okay to put your baby in a safe place and take a short break if you need it.",
                    "Sometimes babies cry without an obvious reason — it's not your fault. You're doing your best.",
                    "If the crying feels overwhelming, talking to a healthcare provider can help identify if there's a specific issue.",
                ]
            elif "sleep" in user_message.lower():
                advice_points = [
                    "Sleep deprivation is incredibly hard. Try sleeping when your baby sleeps, even during the day.",
                    "If possible, ask someone to watch the baby for a few hours so you can rest.",
                    "Even short naps can make a difference in how you feel.",
                ]
            elif any(phrase in user_message.lower() for phrase in ["don't like my baby", "dont like my baby", "not bonding", "can't bond", "cant bond", "feel nothing for", "no connection", "don't feel attached", "dont feel attached", "hate my baby", "resent my baby"]):
                # Baby bonding issues - CRITICAL: Bypass RAG and use specific advice
                advice_points = [
                    "Not feeling an instant bond with your baby is more common than you might think. Bonding can take time, and that's okay.",
                    "Try spending small moments of skin-to-skin contact, or simply holding your baby while they sleep. Connection can grow gradually.",
                    "These feelings can be a sign of postpartum depression. Please talk to a healthcare provider who can offer support.",
                ]
                bypass_rag_for_advice = True  # Force using these advice points, not RAG
            elif any(phrase in user_message.lower() for phrase in ["husband", "partner", "spouse", "relationship", "marriage", "distant from", "fighting with", "argument"]):
                # Partner/relationship issues
                advice_points = [
                    "Having a new baby changes every relationship, and it's normal to feel disconnected or frustrated with your partner.",
                    "Try to have short, honest conversations when you both have a moment — even just acknowledging how hard things are can help.",
                    "If possible, find small ways to spend time together, even 10 minutes, to stay connected through this challenging time.",
                ]
            elif any(phrase in user_message.lower() for phrase in ["family", "mother", "in-laws", "relatives", "parents", "siblings"]):
                # Family relationship issues
                advice_points = [
                    "Family relationships can become strained during the postpartum period, especially if expectations or advice feel overwhelming.",
                    "It's okay to set boundaries about what help you need and when. Your wellbeing matters.",
                    "Try to communicate clearly about what would actually help you right now, whether it's specific tasks or just emotional support.",
                ]
            else:
                # Default advice for general emotional distress
                advice_points = [
                    "What you're experiencing is valid, and many mothers go through similar feelings.",
                    "Taking small steps — like talking to someone, resting, or asking for help — can make a difference.",
                    "Remember that seeking support is important and shows strength.",
                ]
        
        # CRITICAL: Only enrich with RAG if MATERNAL CONTEXT present
        # Messages like "I am depressed" without pregnancy/baby context should NOT use RAG
        rag_snippet = None
        emotional_sources: List[str] = []
        has_maternal_context = contains_maternal_term(user_message)
        
        # Skip RAG if we have specific advice that should take priority
        if has_maternal_context and not bypass_rag_for_advice:
            # Only use RAG for maternal mental-health messages
            # DO NOT inject history_summary - it may contain out-of-scope messages
            rag_input = user_message
            
            logger.info(f"[maternal_rag] Calling RAG for maternal message: {user_message[:50]}")
            try:
                rag_reply, emotional_sources, used_contents = await generate_empathetic_reply(
                    rag_input,
                    language=lang,
                    intent=nlp_result.intent,
                    sentiment=nlp_result.sentiment,
                    risk_level=nlp_result.risk_level_text,
                    exclude_contents=list(history),
                    top_k=1,
                    session_id=session_key,
                )
                logger.info(f"[maternal_rag] RAG returned: reply={bool(rag_reply)}, sources={len(emotional_sources)}")
                if rag_reply:
                    # Strip empathy intro from RAG - compose_empathetic_reply adds its own
                    rag_snippet = rag_reply
                    # Remove leading empathy sentences (compose_empathetic_reply will add validation)
                    import re
                    rag_snippet = re.sub(r"^(I hear you[^.]*\.\s*|That sounds[^.]*\.\s*|What you're feeling[^.]*\.\s*)+", "", rag_snippet, flags=re.IGNORECASE)
                    rag_snippet = rag_snippet.strip()
                    
                    for passage in used_contents:
                        if passage:
                            history.append(passage.lower())
                else:
                    logger.warning(f"[maternal_rag] RAG returned empty reply despite maternal context")
            except Exception as e:
                logger.warning(f"RAG generation failed for emotional response: {e}")
                emotional_sources = []
        else:
            # No RAG for general emotional messages without maternal context
            logger.info(f"[no_maternal_rag] Skipping RAG - no pregnancy/baby context detected")
            rag_snippet = None
            emotional_sources = []
        
        # Compose the full empathetic reply with follow-up question
        emotional_message = compose_empathetic_reply(
            user_message_en=user_message,
            intent=nlp_result.intent or "other",
            feelings=feelings,
            summary=history_summary,
            advice_points=advice_points,
            rag_snippet=rag_snippet,
            risk_level=nlp_result.risk_level_text,
            recent_history=recent_history,
            language=lang,
        )
        
        emotional_message = finalize_bot_reply(
            emotional_message,
            max_words=250,  # Slightly higher to accommodate follow-up question
        )
        
        # CRITICAL: Strip risk levels from text before returning to user
        emotional_message = _strip_risk_level_from_text(emotional_message)
        
        # Add emotion-specific follow-up question for MODERATE_RISK and HIGH_RISK
        logger.critical(f"[FOLLOWUP_DEBUG_1] risk_level_text = '{nlp_result.risk_level_text}'")
        logger.critical(f"[FOLLOWUP_DEBUG_2] Checking MODERATE/HIGH condition: {nlp_result.risk_level_text in ['MODERATE_RISK', 'HIGH_RISK']}")
        
        if nlp_result.risk_level_text in ["MODERATE_RISK", "HIGH_RISK"]:
            logger.critical(f"[FOLLOWUP_DEBUG_3] ✓ INSIDE MODERATE_RISK block - starting followup generation")
            import random
            
            # Detect specific emotion from intent/sentiment/message
            user_lower = user_message.lower()
            logger.critical(f"[FOLLOWUP_DEBUG_4] user_lower = '{user_lower[:100]}'")
            
            # HIGH_RISK: Safety-focused questions
            if nlp_result.risk_level_text == "HIGH_RISK":
                followups = {
                    "en": [
                        "Are you safe right now?",
                        "Is there someone with you who can help?",
                        "Have you been able to reach out to anyone you trust?",
                        "What would help you feel safer in this moment?",
                    ],
                    "sw": [
                        "Je, uko salama sasa hivi?",
                        "Kuna mtu pamoja nawe anayeweza kukusaidia?",
                        "Je, umeweza kufikia mtu yeyote unayemwamini?",
                        "Ni nini kingeweza kukusaidia kujisikia salama zaidi sasa?",
                    ],
                    "ki": [
                        "Ũrĩ hagitĩre rĩu?",
                        "Nĩ ũrĩ na mũndũ ũngĩgũteithia?",
                        "Ũkorire kũgeria mũndũ ũmũigĩrĩra gwĩtĩkie?",
                        "Nĩ kĩrĩ kĩngĩgũtũma wĩigue ũrĩ hagitĩre rĩu?",
                    ],
                }
            # MODERATE_RISK: Emotion-specific questions
            elif any(word in user_lower for word in ["depress", "sad", "hopeless", "down", "huzuni", "sikitiko"]):
                # DEPRESSION questions
                followups = {
                    "en": [
                        "When did you first start feeling this way?",
                        "What thoughts keep coming back the most lately?",
                        "Are you able to sleep or eat well these days?",
                        "What has been weighing on you most?",
                    ],
                    "sw": [
                        "Umeanza kuhisi hivi lini?",
                        "Ni mawazo gani yanayojirudia sana siku hizi?",
                        "Je, unaweza kula au kulala vizuri siku hizi?",
                        "Ni nini kinakulemea zaidi?",
                    ],
                    "ki": [
                        "Nĩ rĩrĩĩ ũgĩtandũka kũigua ũguo?",
                        "Nĩ mawĩra maingĩ marĩ kwena rĩrĩa mũno rĩu?",
                        "Ũhota kũrĩria kana kũhuruka wega mĩthenya ĩno?",
                        "Nĩ kĩí gĩkũrutaga hinya?",
                    ],
                }
            elif any(word in user_lower for word in ["anxious", "worried", "fear", "scared", "wasiwasi", "hofu"]):
                # ANXIETY questions
                followups = {
                    "en": [
                        "What's the main thing you're afraid might happen?",
                        "When the anxiety rises, what do you feel first in your body?",
                        "Has anything helped calm you even a little?",
                    ],
                    "sw": [
                        "Ni jambo gani hasa unalohofia linaweza kutokea?",
                        "Wasiwasi unapoongezeka, unahisi nini mwilini kwanza?",
                        "Kuna kitu chochote kimekusaidia kutulia kidogo?",
                    ],
                    "ki": [
                        "Nĩ kĩí kĩũgũtahĩka nĩgũkũgaithĩtie gũguũra?",
                        "Rĩrĩa wendo wa kũguoya wĩhaanda, ũigua kĩ?",
                        "Nĩ kĩí gĩtũrage kũkũhũrũka o hanini?",
                    ],
                }
            elif any(word in user_lower for word in ["overwhelm", "stress", "too much", "cannot cope", "lemaa"]):
                # STRESS/OVERWHELM questions
                followups = {
                    "en": [
                        "If you could take one thing off your plate, what would it be?",
                        "Are you getting any rest at all these days?",
                        "What feels like too much right now?",
                    ],
                    "sw": [
                        "Kama ungeweza kuondoa mzigo mmoja, ungeondoa upi?",
                        "Je, unapata mapumziko yoyote siku hizi?",
                        "Ni nini kinaonekana kuwa kingi sana sasa?",
                    ],
                    "ki": [
                        "Rĩrĩa ũngĩhota kũremwo ũndũ ũmwe, ũngĩremwo ũcio?",
                        "Nĩ gũkũrĩa ciaku gũgĩteithagia ũgũhuruka?",
                        "Nĩ kĩí kĩgũkũhota mũno rĩu?",
                    ],
                }
            elif any(word in user_lower for word in ["alone", "lonely", "nobody", "isolated", "neglect", "peke"]):
                # LONELINESS questions
                followups = {
                    "en": [
                        "What support do you wish you had right now?",
                        "Is there someone you normally feel safe talking to?",
                        "When do you notice that feeling the most?",
                    ],
                    "sw": [
                        "Ni msaada gani ungependa kuwa nao sasa?",
                        "Kuna mtu ambaye kawaida unahisi unaweza kumwamini?",
                        "Ni wakati gani unahisi hivyo zaidi?",
                    ],
                    "ki": [
                        "Nĩ thayũ ĩrĩa ũngĩenda kũheo rĩu?",
                        "Nũũ ũngĩhota kũheana nake rĩu kũgĩũka?",
                        "Nĩ rĩ rĩo ũguigua ta ũrĩ mũno ũtari na mũndũ?",
                    ],
                }
            else:
                # GENERAL emotional distress
                followups = {
                    "en": [
                        "How long have you been feeling this way?",
                        "Have you been able to talk to anyone about how you're feeling?",
                        "What would help you feel even a little better right now?",
                    ],
                    "sw": [
                        "Umekuwa ukijisikia hivyo kwa muda gani?",
                        "Je, umeweza kuzungumza na mtu yeyote kuhusu jinsi unavyojisikia?",
                        "Ni nini kinachoweza kukufanya ujisikie vizuri kidogo sasa?",
                    ],
                    "ki": [
                        "Wĩigua ũguo ihinda rĩrĩkũ?",
                        "Ũkorire kwaria na mũndũ ũhoro wa ũrĩa ũraigua?",
                        "Nĩ kĩĩ kĩngĩgũtũma wĩigue wega hanini rĩu?",
                    ],
                }
            
            followup = random.choice(followups.get(lang, followups["en"]))
            logger.critical(f"[FOLLOWUP_DEBUG_5] Selected followup: '{followup}'")
            logger.critical(f"[FOLLOWUP_DEBUG_6] emotional_message BEFORE append (last 100 chars): '{emotional_message[-100:]}'")
            
            emotional_message += f"\n\n{followup}"
            
            logger.critical(f"[FOLLOWUP_DEBUG_7] emotional_message AFTER append (last 100 chars): '{emotional_message[-100:]}'")
            logger.critical(f"[FOLLOWUP_DEBUG_8] Full emotional_message length: {len(emotional_message)}")
            
            # Store follow-up metadata for conversation path tracking
            detected_emotion = "general"
            if any(word in user_lower for word in ["depress", "sad", "hopeless", "down", "huzuni", "sikitiko"]):
                detected_emotion = "depression"
            elif any(word in user_lower for word in ["anxious", "worried", "fear", "scared", "wasiwasi", "hofu"]):
                detected_emotion = "anxiety"
            elif any(word in user_lower for word in ["overwhelm", "stress", "too much", "cannot cope", "lemaa"]):
                detected_emotion = "stress"
            elif any(word in user_lower for word in ["alone", "lonely", "nobody", "isolated", "neglect", "peke"]):
                detected_emotion = "loneliness"
            
            followup_type = classify_followup_type(followup)
            await set_last_followup(session_key, {
                "q": followup,
                "type": followup_type,
                "emotion": detected_emotion,
                "language": lang,
                "asked_at": time.time()
            })
            logger.info(f"[FOLLOWUP_STORED] Type={followup_type}, Emotion={detected_emotion}, Q={followup[:50]}")
        
        elapsed_ms = int((time.time() - start_time) * 1000)
        show_risk_badge = nlp_result.risk_level_text in {"MODERATE_RISK", "HIGH_RISK"}
        show_disclaimer = show_risk_badge

        # Follow-up now handled by enhance_response_with_features() as separate field

        logger.critical(f"[FOLLOWUP_DEBUG_9] Creating ChatResponse with bot_reply length: {len(emotional_message)}")
        logger.critical(f"[FOLLOWUP_DEBUG_10] bot_reply ends with: '{emotional_message[-150:]}'")
        
        response = ChatResponse(
            bot_reply=emotional_message,
            risk_level_text=normalize_risk_level(nlp_result.risk_level_text),
            escalation=False,
            sources=emotional_sources,
            language=lang,
            session_id=session_key,
            show_risk_badge=show_risk_badge,
            show_disclaimer=show_disclaimer,
            disclaimer_text="If symptoms persist, please consult a healthcare provider." if show_disclaimer else None,
            analysis=analysis_data,
            context_category=context_category,
            response_time_ms=elapsed_ms,
        )
        
        return await _finalize_and_log_response(
            response=response,
            analysis_data=analysis_data,
            target_lang=target_lang,
            original_user_message=original_user_message,
            english_user_message=user_message,
            session_key=session_key,
            user_key=user_key,
            context_category=context_category,
            sources=emotional_sources,
            followup_en=None,  # Now handled by enhance_response_with_features()
            intent=nlp_result.intent,
            channel=channel,
        )

    # ============================================================
    # STEP 4: Handle INFORMATIONAL messages (with optional RAG)
    # ============================================================
    # Check latency guard: bypass RAG if already slow
    elapsed_time = time.time() - start_time
    bypass_rag = should_bypass_rag(context_category, elapsed_time)

    # Get empathetic reply from RAG system (if not bypassed)
    rag_content = ""
    sources = []
    used_contents = []
    
    # CRITICAL: Only use RAG if MATERNAL CONTEXT present
    has_maternal_context = contains_maternal_term(user_message)
    
    if not bypass_rag and has_maternal_context:
        # Only run RAG for maternal mental-health messages
        # DO NOT inject history_summary - it may contain out-of-scope messages
        rag_input = user_message
        
        try:
            reply_text, sources, used_contents = await generate_empathetic_reply(
                rag_input,
                language=lang,
                intent=nlp_result.intent,
                sentiment=nlp_result.sentiment,
                risk_level=nlp_result.risk_level_text,
                exclude_contents=list(history),
                top_k=2,  # Optimized for faster response time
                session_id=session_key,
            )
            # Trim RAG output to 2-3 sentences (v3.0 requirement)
            rag_content = trim_rag_output(reply_text, max_sentences=3)
            
            # Track used passages to reduce repetition
            for passage in used_contents:
                if passage:
                    history.append(passage.lower())
        except Exception:
            rag_content = translate_phrase("rag_missing", lang) or "I'm here to support you."
    elif not has_maternal_context:
        # No RAG for general emotional messages without maternal context
        logger.info(f"[no_maternal_rag] Skipping RAG - no pregnancy/baby context detected")
        bypass_rag = True  # Force bypass for non-maternal messages
    
    # Build INFORMATIONAL response with optional RAG content
    intro = get_informational_intro(lang)
    if rag_content:
        bot_reply = f"{intro}\n\n{rag_content}"
    else:
        # Fallback if RAG bypassed or unavailable
        bot_reply = f"{intro}\n\nPlease tell me more about what you're experiencing so I can better support you."
    
    # Context is tracked but NOT explicitly restated
    # The history_summary informs response adaptation, not direct repetition

    # Final cleanup: remove citations, sources, enforce word limit
    bot_reply = finalize_bot_reply(bot_reply, max_words=200)
    
    # CRITICAL: Strip risk levels from text
    bot_reply = _strip_risk_level_from_text(bot_reply)

    # Determine flags for UI display
    show_risk_badge = nlp_result.risk_level_text in {"MODERATE_RISK", "HIGH_RISK"}
    show_disclaimer = _should_show_disclaimer(nlp_result.intent, nlp_result.risk_level_text)
    disclaimer_text = DEFAULT_DISCLAIMER if show_disclaimer else None
    
    elapsed_ms = int((time.time() - start_time) * 1000)

    # Follow-up now handled by enhance_response_with_features() as separate field

    response = ChatResponse(
        bot_reply=bot_reply,
        risk_level_text=normalize_risk_level(nlp_result.risk_level_text),
        escalation=False,
        sources=sources,
        language=lang,
        session_id=session_key,
        show_risk_badge=show_risk_badge,
        show_disclaimer=show_disclaimer,
        disclaimer_text=disclaimer_text,
        analysis=analysis_data,
        context_category=context_category,
        response_time_ms=elapsed_ms,
    )
    return await _finalize_and_log_response(
        response=response,
        analysis_data=analysis_data,
        target_lang=target_lang,
        original_user_message=original_user_message,
        english_user_message=user_message,
        session_key=session_key,
        user_key=user_key,
        context_category=context_category,
        sources=sources,
        followup_en=None,  # Now handled by enhance_response_with_features()
        intent=nlp_result.intent,
        channel=channel,
    )


async def generate_chat_response(
    session_id: Optional[str],
    user_message: str,
    language: str = "en",
    user_id: Optional[str] = None,
    channel: str = "web",
) -> Tuple[ChatResponse, dict]:
    """Entry point for orchestrating a chat turn with memory."""
    start_time = time.time()
    
    try:
        # Preserve existing behaviour for callers that only pass user_id
        resolved_user = user_id or session_id
        return await process_chat_message(
            user_message=user_message,
            user_id=resolved_user,
            language=language,
            session_id=session_id or resolved_user,
            channel=channel,
        )
    except Exception as e:
        logger.error(f"Chat response generation failed: {e}", exc_info=True)
        
        # Create safe fallback response - NOT crisis template unless actually crisis
        target_lang = ensure_language_code(language)
        session_key = session_id or user_id or "anonymous"
        
        # Check if this is actually a crisis message
        is_actual_crisis = False
        try:
            lowered_msg = user_message.lower()
            crisis_keywords = [
                "hurt myself", "kill myself", "suicide", "dying", "end my life",
                "want to die", "better off dead", "harm myself", "take my life"
            ]
            is_actual_crisis = any(keyword in lowered_msg for keyword in crisis_keywords)
        except Exception:
            pass
        
        if is_actual_crisis:
            # Only use crisis template for actual crisis
            fallback_message = get_crisis_template("en")
            risk_level = normalize_risk_level("HIGH_RISK")
            escalation = True
        else:
            # SAFE_FALLBACK - ONLY for real exceptions (NOT intent conflicts)
            # NO risk level, NO recaps, NO RAG, NO maternal template
            SAFE_FALLBACK = {
                "en": (
                    "Something misfired on my side, love. Your feelings still matter. "
                    "You can share again whenever you're ready."
                ),
                "sw": (
                    "Kulikuwa na hitilafu upande wangu. Hisia zako bado ni muhimu. "
                    "Unaweza kuandika tena ukiwa tayari."
                ),
                "ki": (
                    "Kĩhooto kĩohe kũrĩ andũ akwa. Mawaro maku nĩ ma mũno. "
                    "Ũkaandike ũhoro ũngĩ wathiĩ nĩ wanyu."
                ),
            }
            fallback_message = SAFE_FALLBACK.get(target_lang, SAFE_FALLBACK["en"])
            risk_level = normalize_risk_level("LOW_RISK")
            escalation = False
        
        elapsed_ms = int((time.time() - start_time) * 1000)
        
        response = ChatResponse(
            bot_reply=fallback_message,
            risk_level_text=normalize_risk_level(risk_level),
            escalation=escalation,
            sources=[],
            language=target_lang,
            session_id=session_key,
            show_risk_badge=escalation,
            show_disclaimer=escalation,
            disclaimer_text=DEFAULT_DISCLAIMER if escalation else None,
            analysis={"error": str(e), "fallback_used": True},
            context_category="CRISIS" if escalation else "Other",
            response_time_ms=elapsed_ms,
        )
        
        return response, {"error": str(e), "fallback_used": True}


async def generate_structured_chat_response(
    session_id: str,
    user_text: str, 
    language: str = "en",
    channel: str = "web"
) -> StructuredChatResponse:
    """
    Generate structured chat response with comprehensive metadata.
    
    Args:
        session_id: Session identifier for conversation tracking
        user_text: User's input text
        language: Requested response language (en, sw, ki)
        channel: Communication channel ('web', 'whatsapp')
        
    Returns:
        StructuredChatResponse with message and complete metadata
    """
    start_time = time.time()
    
    # Validate language
    language = language.lower()
    if language not in ["en", "sw", "ki"]:
        language = "en"
    
    try:
        # Step 1: Translation and Crisis Detection
        user_text_en = user_text
        crisis_in_native = False
        translation_used = False
        
        if language != "en":
            user_text_en, crisis_in_native = translate_with_crisis_detection(user_text, language)
            translation_used = True
        else:
            crisis_in_native = detect_crisis_in_native_language(user_text, language)
        
        # ============================================================
        # HARD ROUTING LAYER - EXECUTES FIRST BEFORE ANYTHING ELSE
        # ============================================================
        # Step 2: Check Maternal Mental-Health Scope FIRST
        # If message has pregnancy/postpartum + emotional/activity context,
        # it's IN SCOPE for MamiCare - bypass OOS and daily-life filters
        in_maternal_scope = is_in_maternal_mental_scope(user_text_en)
        
        if not in_maternal_scope:
            # Step 2a: Out-of-Scope Filter (for messages with NO maternal context)
            # Examples: "let's go to Dubai", "teach me crypto", "who won the football match"
            if is_out_of_scope(user_text_en):
                out_of_scope_reply = get_out_of_scope_response(language)
                elapsed_ms = int((time.time() - start_time) * 1000)
                
                logger.info(f"[out_of_scope] Message has no maternal context: {user_text_en[:50]}")
                
                return StructuredChatResponse(
                    message=out_of_scope_reply,
                    metadata=ChatMetadata(
                        session_id=session_id,
                        risk_level=RiskLevel.LOW_RISK,
                        conversation_category=ConversationCategory.OUT_OF_SCOPE,
                        language=LanguageCode(language),
                        response_time_ms=elapsed_ms,
                        used_rag=False,
                        translation_used=translation_used,
                        sources=[],
                        context_summary="Out of scope - redirected to maternal health topics",
                    )
                )
            
            # Step 2b: Daily-Life Filter (for simple activities with NO maternal context)
            # Examples: "I'm hungry", "I want cake", "going to the bakery"
            is_daily_life, daily_life_reason = is_daily_life_message(user_text_en)
            if is_daily_life:
                daily_life_reply = get_daily_life_response(user_text_en, language)
                elapsed_ms = int((time.time() - start_time) * 1000)
                
                logger.info(f"[daily_life] Detected: {daily_life_reason}")
                
                return StructuredChatResponse(
                    message=daily_life_reply,
                    metadata=ChatMetadata(
                        session_id=session_id,
                        risk_level=RiskLevel.LOW_RISK,
                        conversation_category=ConversationCategory.SMALL_TALK,
                        language=LanguageCode(language),
                        response_time_ms=elapsed_ms,
                        used_rag=False,
                        translation_used=translation_used,
                        sources=[],
                        context_summary=f"Daily life activity: {daily_life_reason}",
                    )
                )
        else:
            # Message is IN SCOPE - log and continue to maternal pipeline
            logger.info(f"[maternal_scope] Message in scope - maternal mental-health context detected")
            if is_maternal_mental_context(user_text_en):
                logger.info(f"[maternal_scope] Type: explicit mental-health concern")
            elif is_maternal_with_place_or_activity(user_text_en):
                logger.info(f"[maternal_scope] Type: maternal + place/activity context")
        
        # ============================================================
        # MATERNAL MENTAL-HEALTH PIPELINE CONTINUES BELOW
        # ============================================================
        
        # Step 3: Scope Classification
        scope_classification = classify_user_input_scope(user_text_en)
        scope_intent = get_scope_intent(user_text_en)
        
        # Step 3: NLP Analysis (on English text)
        nlp_result = await analyze_text(user_text_en)
        nlp_analysis = nlp_result.model_dump()
        
        # Step 4: Check for intense distress phrases (override risk if needed)
        has_intense_distress = _contains_intense_distress_phrases(user_text_en)
        
        # Step 5: Determine Risk Level and Category
        risk_level = normalize_risk_level(nlp_result.risk_level_text)
        is_crisis = crisis_in_native or (risk_level == "HIGH_RISK")
        
        if is_crisis:
            risk_level = normalize_risk_level("HIGH_RISK")
        # Fallback logic if risk_score was expected but not present
        elif nlp_analysis.get("risk_score", 0) > 0.7:
            risk_level = normalize_risk_level("MODERATE_RISK")
        elif nlp_analysis.get("risk_score", 0) > 0.3:
            risk_level = normalize_risk_level("MODERATE_RISK")
        
        # Determine conversation category
        category = get_conversation_category(
            intent=scope_intent,
            scope_classification=scope_classification,
            is_crisis=is_crisis
        )
        
        # Step 6: Generate Response based on category
        reply_en = ""
        used_rag = False
        sources = []
        
        # Override: If intense distress detected, provide safety-aware response
        if has_intense_distress and category != "Crisis":
            reply_en = _get_safety_aware_response(user_text_en, "en")
            category = "Support"  # Treat as support conversation
            
        elif category == "Crisis":
            # Crisis handling - use existing crisis template
            reply_en = get_crisis_template(risk_level="HIGH_RISK")
            
        elif category == "OutOfScope":
            # Out-of-scope redirect
            reply_en = compose_out_of_scope_reply(
                user_message_en=user_text_en,
                detected_topics=scope_classification.detected_topics,
                language="en"
            )
            
        elif category == "SmallTalk":
            # Small talk response
            reply_en = compose_small_talk_reply(
                user_message_en=user_text_en,
                intent=scope_intent,
                language="en"
            )
            
        elif category == "Greeting":
            # Greeting response
            reply_en = get_greeting_template(language="en")
            
        elif category == "Support" or category == "Information":
            # Full emotional support with new RAG knowledge base
            feelings = nlp_analysis.get("emotions", [])
            if not feelings and nlp_analysis.get("sentiment"):
                feelings = [nlp_analysis["sentiment"]]
                
            intent = nlp_analysis.get("intent", "general_support")
            
            # Get recent conversation history
            recent_history = get_recent_interactions(session_id, limit=5)
            
            # Build advice points based on intent
            advice_points = []
            if intent in ["low_energy", "exhaustion"]:
                advice_points = [
                    "Rest when you can, even short breaks can help",
                    "Consider gentle activities that give you energy"
                ]
            elif intent in ["anxiety", "worry"]:
                advice_points = [
                    "Try some slow, deep breathing exercises", 
                    "Remember that many pregnancy worries are normal"
                ]
            
            # Query new knowledge base for natural information
            rag_snippet = ""
            knowledge_context = ""
            
            try:
                # Search authoritative sources
                knowledge_results = await query_knowledge_base(user_text_en, k=2)
                
                if knowledge_results and risk_level != "HIGH_RISK":
                    # Extract natural text from top result, keep it brief
                    top_chunk = knowledge_results[0]
                    chunk_text = top_chunk.get("text", "")
                    
                    # Take first 1-2 sentences only for natural flow
                    sentences = chunk_text.split('. ')
                    natural_info = '. '.join(sentences[:2]).strip()
                    
                    # Only use if it's substantial and relevant
                    if len(natural_info) > 50:
                        knowledge_context = natural_info
                        used_rag = True
                        sources = [f"{top_chunk.get('title', 'Health guidance')}" 
                                 for r in knowledge_results[:2]]
                    
            except Exception as e:
                logger.warning(f"Knowledge base query failed: {e}")
            
            # Compose empathetic reply with subtle knowledge integration
            reply_en = compose_empathetic_reply(
                user_message_en=user_text_en,
                intent=intent,
                feelings=feelings,
                summary=nlp_analysis.get("summary", ""),
                advice_points=advice_points,
                rag_snippet=knowledge_context,  # Subtle integration
                risk_level=risk_level,
                recent_history=recent_history,
                language="en"
            )
            
        else:
            # Default fallback
            reply_en = "Thank you for sharing. I'm here to support your emotional wellbeing during pregnancy and early parenting. How have you been feeling lately?"
        
        # Step 6: Translate response to user's language
        reply_user_lang = reply_en
        if language != "en":
            try:
                reply_user_lang = translate_from_english(reply_en, language)
            except Exception as e:
                logger.error(f"Response translation failed: {e}")
                # Keep English but add note
                if language == "sw":
                    reply_user_lang = f"{reply_en}\n\n[Nimepata tatizo kutafsiri, lakini bado ninakusaidia]"
                elif language == "ki":
                    reply_user_lang = f"{reply_en}\n\n[Ndĩ na mathĩĩna ma gũtaũra, no nĩndĩrakũdeithia]"
        
        # Step 7: Calculate response time
        response_time_ms = (time.time() - start_time) * 1000
        
        # Step 8: Create structured metadata
        metadata = ChatMetadata(
            category=category,
            mood=nlp_analysis.get("dominant_emotion") or nlp_analysis.get("sentiment"),
            intent=scope_intent if scope_intent != "maternal_support" else nlp_analysis.get("intent"),
            risk_level=normalize_risk_level(risk_level),
            language=language,
            response_time_ms=response_time_ms,
            used_rag=used_rag,
            sources=sources if sources else None,
            confidence_score=scope_classification.confidence,
            translation_used=translation_used,
            session_id=session_id
        )
        
        # Step 9: Log interaction (using existing system)
        await log_interaction(
            user_id=session_id,
            session_id=session_id,
            user_message=user_text,
            bot_reply=reply_user_lang,
            risk_level_text=risk_level,
            language=language,
            context_category=metadata.category,
            channel=channel if 'channel' in locals() else "web",
        )
        
        # Step 10: Return structured response
        logger.info(f"[RISK_LEVEL_OUT] {metadata.risk_level}")
        return StructuredChatResponse(
            message=reply_user_lang,
            raw_message_en=reply_en,
            metadata=metadata
        )
        
    except Exception as e:
        logger.error(f"Chat response generation failed: {e}")
        
        # Safe fallback response
        fallback_message = "I'm here to support you. How are you feeling today?"
        if language == "sw":
            fallback_message = "Nipo hapa kukusaidia. Unahisaje leo?"
        elif language == "ki":
            fallback_message = "Ndĩ gũkũ gũkũteithia. Ũraciiria atĩa ũmũthĩ?"
        
        fallback_metadata = ChatMetadata(
            category="Other",
            risk_level=normalize_risk_level("Unknown"),
            language=language,
            response_time_ms=(time.time() - start_time) * 1000,
            session_id=session_id
        )
        logger.info(f"[RISK_LEVEL_OUT] {fallback_metadata.risk_level}")
        return StructuredChatResponse(
            message=fallback_message,
            raw_message_en="I'm here to support you. How are you feeling today?",
            metadata=fallback_metadata
        )
