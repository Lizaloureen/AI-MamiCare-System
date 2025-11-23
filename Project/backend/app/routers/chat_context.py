"""
Chat endpoint with context memory and LLM integration.
Uses rule-based classifier for safety, LLM for empathetic responses.
"""

import json
import os
from pathlib import Path
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional

from ..services.context_memory_service import ContextMemoryService
from ..ml.safety_classifier import safety_classifier


router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatRequest(BaseModel):
    session_id: str
    text: str
    user_id: Optional[str] = None


class ChatResponse(BaseModel):
    session_id: str
    bot_reply: str
    follow_up: str
    language: str
    intent: str
    category: str
    risk_level: str
    needs_escalation: bool
    confidence: float


@router.post("/ask", response_model=ChatResponse)
async def chat_ask(req: ChatRequest):
    """
    Main chat endpoint with context memory and LLM integration.
    
    Flow:
    1. Get context memory for session
    2. Run rule-based classifier (determines risk/intent/category)
    3. Call LLM with classifier result + context for empathetic reply
    4. Update context memory
    5. Return structured response
    """
    if not req.text or not req.text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message text cannot be empty"
        )
    
    # 1. Get context memory
    context_memory = ContextMemoryService.get_memory(req.session_id)
    
    # 2. Rule-based classifier (authoritative for safety)
    classification = safety_classifier.classify(req.text, context_memory=context_memory)
    cls_dict = classification.to_dict()
    
    # 3. Call LLM for safe_reply + follow_up
    safe_reply, follow_up = await generate_llm_response(
        current_message=req.text,
        classifier_result=cls_dict,
        context_memory=context_memory
    )
    
    # 4. Update context memory
    ContextMemoryService.update_memory(
        session_id=req.session_id,
        user_text=req.text,
        classifier_result=cls_dict,
        assistant_reply=safe_reply
    )
    
    # 5. Return structured response
    return ChatResponse(
        session_id=req.session_id,
        bot_reply=safe_reply,
        follow_up=follow_up,
        language=classification.language,
        intent=classification.intent,
        category=classification.category,
        risk_level=classification.risk_level,
        needs_escalation=classification.needs_escalation,
        confidence=classification.confidence
    )


async def generate_llm_response(
    current_message: str,
    classifier_result: dict,
    context_memory: dict
) -> tuple[str, str]:
    """
    Generate empathetic response using rule-based templates.
    No LLM required - uses intelligent template selection based on classifier output.
    
    Args:
        current_message: User's message
        classifier_result: Output from safety classifier
        context_memory: Conversation context
        
    Returns:
        (safe_reply, follow_up) tuple
    """
    # Use rule-based response generator (no LLM needed)
    return generate_contextual_response(
        classifier_result=classifier_result,
        context_memory=context_memory
    )


def generate_contextual_response(
    classifier_result: dict,
    context_memory: dict
) -> tuple[str, str]:
    """
    Generate context-aware empathetic responses using rule-based templates.
    No LLM required - uses classifier output + context to select appropriate responses.
    
    Args:
        classifier_result: Output from safety classifier
        context_memory: Conversation context
        
    Returns:
        (safe_reply, follow_up) tuple
    """
    risk_level = classifier_result.get("risk_level", "LOW_RISK")
    language = classifier_result.get("language", "en")
    intent = classifier_result.get("intent", "other")
    category = classifier_result.get("category", "Other")
    
    # Check context for patterns
    turn_count = context_memory.get("turn_count", 0)
    last_intents = context_memory.get("last_intents", [])
    had_recent_crisis = context_memory.get("last_high_risk_at") is not None
    
    # Intent-specific responses by risk level and language
    responses = get_response_templates(language)
    
    # Select response based on intent and risk
    if risk_level == "HIGH_RISK":
        # Crisis responses - no follow-up
        if intent == "self_harm":
            return responses["high_risk"]["self_harm"], ""
        elif intent == "pregnancy_emergency":
            return responses["high_risk"]["pregnancy_emergency"], ""
        elif intent == "relationship_safety":
            return responses["high_risk"]["relationship_safety"], ""
        else:
            return responses["high_risk"]["general"], ""
    
    elif risk_level == "MODERATE_RISK":
        # Moderate risk - with gentle follow-up
        if intent == "emotional_distress":
            reply = responses["moderate_risk"]["emotional_distress"]
            follow_up = responses["follow_ups"]["emotional"]
        elif intent == "physical_symptom":
            reply = responses["moderate_risk"]["physical_symptom"]
            follow_up = responses["follow_ups"]["physical"]
        elif intent == "relationship_conflict":
            reply = responses["moderate_risk"]["relationship_conflict"]
            follow_up = responses["follow_ups"]["relationship"]
        else:
            reply = responses["moderate_risk"]["general"]
            follow_up = responses["follow_ups"]["general"]
        
        # Avoid repetitive follow-ups
        if turn_count > 3 and len(set(last_intents[-3:])) == 1:
            follow_up = responses["follow_ups"]["varied"]
        
        return reply, follow_up
    
    else:  # LOW_RISK
        # Low risk - informational and supportive
        if intent == "daily_maternal":
            reply = responses["low_risk"]["daily_maternal"]
            follow_up = responses["follow_ups"]["daily"]
        elif intent == "out_of_scope":
            reply = responses["low_risk"]["out_of_scope"]
            follow_up = responses["follow_ups"]["refocus"]
        elif had_recent_crisis and turn_count > 5:
            # Acknowledge improvement after crisis
            reply = responses["low_risk"]["recovery_check"]
            follow_up = responses["follow_ups"]["support"]
        else:
            reply = responses["low_risk"]["general"]
            follow_up = responses["follow_ups"]["general"]
        
        return reply, follow_up


def get_response_templates(language: str) -> dict:
    """Get response templates for the specified language."""
    
    if language == "sw":  # Swahili
        return {
            "high_risk": {
                "self_harm": "Ninafahamu hali yako ni ngumu sana. Tafadhali wasiliana na mtaalamu wa afya au mtu unayemwamini haraka iwezekanavyo. Unaweza pia kupiga simu 1190 (Befrienders Kenya) kwa msaada wa dharura. Maisha yako yana thamani.",
                "pregnancy_emergency": "Hii inasikika kama hali ya dharura. Tafadhali nenda hospitali au kliniki haraka iwezekanavyo. Ikiwa una maumivu makali, damu nyingi, au homa kali, hii ni dharura. Piga simu 1190 au nenda hospitali sasa.",
                "relationship_safety": "Usalama wako ni muhimu sana. Tafadhali wasiliana na mtu unayemwamini au piga simu 1195 (Gender Violence Recovery Centre) kwa msaada. Unastahili kuwa salama.",
                "general": "Ninafahamu hali yako ni ngumu. Tafadhali wasiliana na mtaalamu wa afya au mtu unayemwamini haraka. Piga 1190 kwa msaada wa dharura."
            },
            "moderate_risk": {
                "emotional_distress": "Ninaelewa unajisikia msongo wa mawazo. Ni kawaida kuhisi hivyo wakati wa ujauzito au baada ya kuzaa. Je, umezungumza na mtu kuhusu hili? Mtaalamu wa afya anaweza kusaidia.",
                "physical_symptom": "Ninafahamu haya dalili yanakusumbua. Ingawa siwezi kutoa diagnosis, ni muhimu kuonekana na daktari ikiwa hali inazidi au inakuwa mbaya zaidi.",
                "relationship_conflict": "Mahusiano yanaweza kuwa magumu, hasa wakati wa ujauzito au baada ya kuzaa. Je, kuna mtu ambaye unaweza kuzungumza naye—rafiki, familia, au mshauri?",
                "general": "Ninaelewa hii ni vigumu. Ni muhimu kuzungumza na mtu unayemwamini au mtaalamu wa afya, hasa ikiwa hali inazidi."
            },
            "low_risk": {
                "daily_maternal": "Asante kwa kuuliza. Ingawa siwezi kutoa ushauri wa kimatibabu, naweza kukusaidia kuelewa zaidi. Je, ungependa kujua zaidi kuhusu jambo hili?",
                "out_of_scope": "Ninaelewa, lakini MamiCare inalenga kusaidia na maswali ya afya ya mama, ujauzito, na utunzaji wa mtoto. Je, una swali lolote kuhusu haya mada?",
                "recovery_check": "Ninaona mambo yanavyoonekana kuwa bora kidogo leo. Ni furaha kusikia hivyo. Je, kuna kitu kingine unachohitaji msaada nako?",
                "general": "Asante kwa kushiriki. Niko hapa kukusaidia. Je, ungependa kuniambia zaidi?"
            },
            "follow_ups": {
                "emotional": "Unajisikiaje leo?",
                "physical": "Dalili hizi zimekuwa zinaendelea kwa muda gani?",
                "relationship": "Je, kuna mtu mwingine anayejua unachopitia?",
                "daily": "Kuna swali lolote lingine unalo?",
                "refocus": "Je, kuna jambo lolote kuhusu ujauzito au utunzaji wa mtoto ungependa kuzungumza nalo?",
                "support": "Je, kuna kitu kingine kinachokusumbua?",
                "varied": "Ni nini kingine kinachokuhuzunisha?",
                "general": "Je, ungependa kuniambia zaidi?"
            }
        }
    
    elif language == "ki":  # Kikuyu
        return {
            "high_risk": {
                "self_harm": "Nĩndamenya ũrĩa gũkũrema. Tafadhali rĩria mũrathimi kana mũndũ ũrĩa wĩhokete o rĩ. Ũngĩhota gũtuurania 1190 kũgĩa ũteithio. Muoyo waku nĩ wa bata mũno.",
                "pregnancy_emergency": "Ũndũ ũyũ woneka ta ũhoro wa narua. Tafadhali thii hospitali kana kliniki o rĩu. Ũngĩkorwo ũrĩ na rũrũrũ rũnene, thakame nyingĩ, kana homa nene, ũndũ ũcio nĩ wa narua. Tuur 1190 kana thii hospitali rĩu.",
                "relationship_safety": "Ũtikiri waku nĩ wa bata mũno. Tafadhali rĩria mũndũ ũrĩa wĩhokete kana tuur 1195 kũgĩa ũteithio. Ũbatarire gũtikara ũrĩ na ũtikiri.",
                "general": "Nĩndamenya ũrĩa gũtũmu. Tafadhali rĩria mũrathimi kana mũndũ ũrĩa wĩhokete o rĩ. Tuur 1190 kũgĩa ũteithio wa narua."
            },
            "moderate_risk": {
                "emotional_distress": "Nĩndamenya ũrĩa wĩ na mathina. Nĩ ũndũ wa kĩhooto kũigua ũguo rĩrĩa ũrĩ na nda kana warĩkia gũciara. Nĩwaririe na mũndũ ũhoro ũcio? Mũrathimi no akũteithie.",
                "physical_symptom": "Nĩndamenya mĩimbo ĩyo ĩrakũthĩĩnia. O na gũtuĩka ndingĩhota gũkũhe ũmenyo, nĩ wega kwona daktari ũngĩkorwo ũhoro ũcio ũgĩthiĩ na mbere kana ũkagĩa mũũru makĩria.",
                "relationship_conflict": "Mĩgwatanĩre no ĩtuĩke ya ũndũ mũritũ, nakĩo kĩrĩa ũrĩ na nda kana warĩkia gũciara. Nĩ kũrĩ mũndũ ũngĩaria nake—mũrata, mũndũ wa nyũmba, kana mũheani-kĩrĩra?",
                "general": "Nĩndamenya ũrĩa gũtũmu. Nĩ wega kwaria na mũndũ ũrĩa wĩhokete kana mũrathimi, kana makĩria ũngĩkorwo ũhoro ũcio ũgĩthiĩ na mbere."
            },
            "low_risk": {
                "daily_maternal": "Nĩ ngwenda gũteithia. O na gũtuĩka ndingĩhota gũkũhe ũtaaro wa ũgima, no nyonge gũkũmenya ũhoro. Nĩ ũngĩenda kũmenya ũhoro ũngĩ ũhoro-inĩ ũcio?",
                "out_of_scope": "Nĩndamenya, no MamiCare ĩmenyagĩrĩra gũteithia na ciũria cia ũgima wa nyina, kũgĩa na nda, na kũrera mwana. Nĩ ũrĩ na kĩũria kĩa ũhoro ũcio?",
                "recovery_check": "Nĩndona maũndũ moneka marĩ mega gũkĩra mbere ũmũthĩ. Nĩ gũkena kũigua ũguo. Nĩ kũrĩ kĩndũ kĩngĩ ũbataire ũteithio nakĩo?",
                "general": "Nĩ ngwenda gũteithia. Nĩ ũngĩenda kwĩra ũhoro ũngĩ?"
            },
            "follow_ups": {
                "emotional": "Nĩ wĩ atĩa ũmũthĩ?",
                "physical": "Mĩimbo ĩyo ĩkoretwo ĩgĩthiĩ na mbere kwa ihinda rĩa atĩa?",
                "relationship": "Nĩ kũrĩ mũndũ ũngĩ ũmenyete ũrĩa ũkĩhĩtũka?",
                "daily": "Nĩ kũrĩ kĩũria kĩngĩ ũrĩ nakĩo?",
                "refocus": "Nĩ kũrĩ ũndũ wa ũhoro wa kũgĩa na nda kana kũrera mwana ũngĩenda kwaria ũhoro wakĩo?",
                "support": "Nĩ kũrĩ kĩndũ kĩngĩ kĩrakũthĩĩnia?",
                "varied": "Nĩ kĩĩ kĩngĩ kĩrakũhinyĩrĩria?",
                "general": "Nĩ ũngĩenda kwĩra ũhoro ũngĩ?"
            }
        }
    
    else:  # English (default)
        return {
            "high_risk": {
                "self_harm": "I can hear how difficult things are for you right now. Please reach out to a healthcare provider or someone you trust as soon as possible. You can also call 1190 (Befrienders Kenya) for immediate support. Your life matters.",
                "pregnancy_emergency": "This sounds like an emergency situation. Please go to a hospital or clinic immediately. If you're experiencing severe pain, heavy bleeding, or high fever, this is urgent. Call 1190 or go to a hospital now.",
                "relationship_safety": "Your safety is the most important thing. Please reach out to someone you trust or call 1195 (Gender Violence Recovery Centre) for support. You deserve to be safe.",
                "general": "I can hear how difficult this is. Please reach out to a healthcare provider or someone you trust right away. Call 1190 for emergency support."
            },
            "moderate_risk": {
                "emotional_distress": "I understand you're feeling overwhelmed. It's normal to feel this way during pregnancy or after giving birth. Have you talked to anyone about this? A healthcare provider can help.",
                "physical_symptom": "I understand these symptoms are concerning you. While I can't provide a diagnosis, it's important to see a doctor if this continues or gets worse.",
                "relationship_conflict": "Relationships can be challenging, especially during pregnancy or after childbirth. Is there someone you can talk to—a friend, family member, or counselor?",
                "general": "I understand this is difficult. It's important to talk with someone you trust or a healthcare provider, especially if things persist."
            },
            "low_risk": {
                "daily_maternal": "Thank you for asking. While I can't give medical advice, I'm here to help you understand more. Would you like to know more about this topic?",
                "out_of_scope": "I understand, but MamiCare focuses on helping with maternal health, pregnancy, and childcare questions. Do you have any questions about these topics?",
                "recovery_check": "I notice things seem a bit better today. That's good to hear. Is there anything else you need support with?",
                "general": "Thank you for sharing. I'm here to support you. Would you like to tell me more?"
            },
            "follow_ups": {
                "emotional": "How are you feeling today?",
                "physical": "How long have these symptoms been going on?",
                "relationship": "Does anyone else know what you're going through?",
                "daily": "Is there anything else you'd like to know?",
                "refocus": "Is there anything about pregnancy or childcare you'd like to talk about?",
                "support": "Is there something else that's worrying you?",
                "varied": "What else has been on your mind?",
                "general": "Would you like to tell me more?"
            }
        }
