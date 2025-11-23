"""
Personalized Follow-up Question Generator

Generates context-aware follow-up questions based on:
- Previous conversation topics
- Detected concerns or risks
- Time-sensitive maternal health milestones

Non-breaking addition - enriches responses without changing core flow.
"""

from typing import List, Dict, Optional
from datetime import datetime, timedelta
import random


class FollowUpGenerator:
    """Generate personalized follow-up questions."""
    
    def __init__(self):
        # Track question themes to avoid repetition
        self.recent_themes = {}
    
    def generate_follow_up(
        self,
        session_id: str,
        context: Dict,
        language: str = "en"
    ) -> Optional[str]:
        """
        Generate a contextual follow-up question.
        
        Args:
            session_id: User's session ID
            context: Dict with conversation context (sentiment, risk_level, recent_topics, etc.)
            language: Language code (en, sw, ki)
            
        Returns:
            Follow-up question string or None
        """
        lang = language.lower() if language in ["en", "sw", "ki"] else "en"
        
        # Extract context signals
        sentiment = context.get("sentiment", "neutral")
        risk_level = context.get("risk_level", "none")
        recent_topics = context.get("recent_topics", [])
        days_postpartum = context.get("days_postpartum")
        
        # Priority 1: High-risk follow-ups
        if risk_level in ["high", "critical"]:
            return self._get_safety_check_question(lang)
        
        # Priority 2: Negative sentiment follow-ups
        if sentiment in ["negative", "very_negative"]:
            return self._get_emotional_support_question(lang, context)
        
        # Priority 3: Topic-specific follow-ups
        for topic in recent_topics:
            question = self._get_topic_follow_up(topic, lang, context)
            if question:
                return question
        
        # Priority 4: Milestone-based follow-ups
        if days_postpartum is not None:
            question = self._get_milestone_question(days_postpartum, lang)
            if question:
                return question
        
        # Priority 5: General wellness check
        return self._get_general_wellness_question(lang)
    
    def _get_safety_check_question(self, language: str) -> str:
        """Follow-up for high-risk situations."""
        questions = {
            "en": [
                "Are you in a safe place right now?",
                "Is there someone with you who can help?",
                "Have you been able to contact your healthcare provider?",
            ],
            "sw": [
                "Je, uko mahali salama sasa hivi?",
                "Je, kuna mtu pamoja nawe anayeweza kukusaidia?",
                "Je, umeweza kuwasiliana na mtoa huduma ya afya?",
            ],
            "ki": [
                "Ũrĩ handũ harĩa hagitĩre rĩu?",
                "Nĩ kũrĩ mũndũ ũrĩ nawe ũngĩkũteithia?",
            ],
        }
        return random.choice(questions.get(language, questions["en"]))
    
    def _get_emotional_support_question(self, language: str, context: Dict) -> str:
        """Follow-up for emotional distress."""
        # Check if already asked emotional questions recently
        last_emotional = context.get("last_emotional_check")
        if last_emotional and (datetime.utcnow() - last_emotional) < timedelta(hours=2):
            return None
        
        questions = {
            "en": [
                "Would it help to talk about what's making you feel this way?",
                "Do you have someone you can talk to about how you're feeling?",
                "What would make you feel a little better right now?",
                "Is there something specific that's worrying you most?",
            ],
            "sw": [
                "Je, itasaidia kuzungumza kuhusu kinachokufanya ujisikie hivyo?",
                "Je, una mtu ambaye unaweza kuzungumza naye kuhusu jinsi unavyojisikia?",
                "Ni nini kinachoweza kukufanya ujisikie vizuri kidogo sasa hivi?",
            ],
            "ki": [
                "Nĩkũngĩteithia kwaria ũhoro wa ũrĩa ũrakũma ũigue ũguo?",
                "Ũrĩ na mũndũ ũngĩaria nake ũhoro wa ũrĩa ũraigua?",
            ],
        }
        return random.choice(questions.get(language, questions["en"]))
    
    def _get_topic_follow_up(self, topic: str, language: str, context: Dict) -> Optional[str]:
        """Generate follow-up based on conversation topic."""
        topic_lower = topic.lower()
        
        # Depression/mental health follow-ups
        if any(word in topic_lower for word in ["depress", "sad", "low", "down", "hopeless", "huzuni", "sikitiko"]):
            questions = {
                "en": [
                    "How long have you been feeling this way?",
                    "Have you been able to talk to anyone about how you're feeling?",
                    "Are you able to enjoy things you usually like doing?",
                    "How is your sleep and appetite?",
                    "Do you have support from family or friends?",
                ],
                "sw": [
                    "Umekuwa ukijisikia hivyo kwa muda gani?",
                    "Je, umeweza kuzungumza na mtu yeyote kuhusu jinsi unavyojisikia?",
                    "Je, unaweza kufurahia mambo ambayo kwa kawaida unapenda kufanya?",
                    "Usingizi na hamu yako ya kula iko vipi?",
                    "Je, una msaada kutoka kwa familia au marafiki?",
                ],
                "ki": [
                    "Wĩigua ũguo ihinda rĩrĩkũ?",
                    "Ũkorire kwaria na mũndũ ũhoro wa ũrĩa ũraigua?",
                    "Nĩwahota gũkenia na maũndũ ũrĩa ũtũire wendaga gwĩka?",
                    "Toro waku na kũrĩa gwaku kũrĩ atĩa?",
                ],
            }
            return random.choice(questions.get(language, questions["en"]))
        
        # Breastfeeding follow-ups
        if any(word in topic_lower for word in ["breastfeed", "breast", "latch", "milk", "ziwa", "kunyonyesha"]):
            questions = {
                "en": [
                    "How many times is baby feeding per day?",
                    "Are you getting any rest between feedings?",
                    "Is baby having at least 6 wet diapers a day?",
                ],
                "sw": [
                    "Mtoto ananyonya mara ngapi kwa siku?",
                    "Je, unapata pumziko kati ya kunyonyesha?",
                    "Je, mtoto ana nepi zilizolowa angalau 6 kwa siku?",
                ],
                "ki": [
                    "Kaana kananyua maita maigana kwa mũthenya?",
                    "Ũrapumzika gatagatĩ ka ihinda rĩa kunyithania?",
                ],
            }
            return random.choice(questions.get(language, questions["en"]))
        
        # Sleep follow-ups
        if any(word in topic_lower for word in ["sleep", "tired", "exhaust", "kulala", "uchovu"]):
            questions = {
                "en": [
                    "When was the last time you slept for more than 3 hours?",
                    "Is there anyone who could watch baby while you rest?",
                    "Are you sleeping when baby sleeps during the day?",
                ],
                "sw": [
                    "Ni lini mara ya mwisho ulilala zaidi ya masaa 3?",
                    "Je, kuna mtu anayeweza kuangalia mtoto ukipumzika?",
                    "Je, unalala mtoto anapokwa analala mchana?",
                ],
                "ki": [
                    "Nĩ rĩ wakomire mahinda ma ithaa ithatũ kana makĩria?",
                    "Nĩ kũrĩ mũndũ ũngĩrora kaana ũgĩkĩhurũka?",
                ],
            }
            return random.choice(questions.get(language, questions["en"]))
        
        # Pain/discomfort follow-ups
        if any(word in topic_lower for word in ["pain", "hurt", "sore", "ache", "uchungu", "kũrũrũka"]):
            questions = {
                "en": [
                    "On a scale of 1-10, how bad is the pain?",
                    "Is the pain getting better, worse, or staying the same?",
                    "Have you taken any pain medication?",
                ],
                "sw": [
                    "Kwa kipimo cha 1-10, uchungu ni mbaya kiasi gani?",
                    "Je, uchungu unazidi, unapungua, au unabaki sawa?",
                    "Je, umechukua dawa yoyote ya kupunguza uchungu?",
                ],
                "ki": [
                    "Kũringana na kĩgerekanyo kĩa 1-10, kũrũrũka nĩ gũtũ atĩa?",
                    "Kũrũrũka nĩkũranyiihia, kũrakĩria, kana gũtũraga o ũguo?",
                ],
            }
            return random.choice(questions.get(language, questions["en"]))
        
        # Bleeding follow-ups
        if any(word in topic_lower for word in ["bleed", "blood", "discharge", "damu", "kutokwa"]):
            questions = {
                "en": [
                    "How many pads are you going through per day?",
                    "What color is the bleeding - bright red, dark red, or brown?",
                    "Do you notice any clots? If yes, how large?",
                ],
                "sw": [
                    "Unatumia pad ngapi kwa siku?",
                    "Damu ni rangi gani - nyekundu ngʼaa, nyekundu ya giza, au kahawia?",
                    "Je, unaona clots? Kama ndiyo, ni kubwa kiasi gani?",
                ],
                "ki": [
                    "Ũratũmĩra pad igana kwa mũthenya?",
                    "Thakame ĩrĩ rangi ũrĩkũ - ĩtune mũno, ĩtune nduru, kana ya ngoikoni?",
                ],
            }
            return random.choice(questions.get(language, questions["en"]))
        
        # Baby health follow-ups
        if any(word in topic_lower for word in ["baby", "infant", "newborn", "mtoto", "kaana"]):
            questions = {
                "en": [
                    "How is baby's feeding going today?",
                    "Is baby having regular wet and dirty diapers?",
                    "Have you noticed anything different about baby?",
                ],
                "sw": [
                    "Je, mtoto anakula vipi leo?",
                    "Je, mtoto ana nepi zilizolowa na chafu mara kwa mara?",
                    "Je, umegundua kitu chochote tofauti kuhusu mtoto?",
                ],
                "ki": [
                    "Kaana kanagĩa atĩa ũmũthĩ?",
                    "Kaana karĩ na taaka nduru na thũku mahinda mothe?",
                ],
            }
            return random.choice(questions.get(language, questions["en"]))
        
        return None
    
    def _get_milestone_question(self, days_postpartum: int, language: str) -> Optional[str]:
        """Get milestone-based questions."""
        questions = {
            "en": {},
            "sw": {},
            "ki": {},
        }
        
        # First week - critical period
        if 0 <= days_postpartum <= 7:
            questions["en"] = [
                "Have you had your first postpartum check-up yet?",
                "Is your bleeding staying manageable?",
                "How is baby's weight - have they been weighed since birth?",
            ]
            questions["sw"] = [
                "Je, umefanya uchunguzi wako wa kwanza baada ya kuzaa?",
                "Je, damu yako inabaki katika viwango vya kawaida?",
                "Uzito wa mtoto uko vipi - wamepimwa tangu kuzaliwa?",
            ]
        
        # 2-6 weeks - adjustment period
        elif 8 <= days_postpartum <= 42:
            questions["en"] = [
                "How are you feeling emotionally these days?",
                "Are you getting enough support at home?",
                "Have you thought about family planning options?",
            ]
            questions["sw"] = [
                "Unajisikiaje kihisia siku hizi?",
                "Je, unapata msaada wa kutosha nyumbani?",
                "Je, umefikiria kuhusu chaguzi za kupanga uzazi?",
            ]
        
        # 6 weeks - typical check-up time
        elif 42 <= days_postpartum <= 49:
            questions["en"] = [
                "Have you scheduled your 6-week postpartum check-up?",
                "How is your recovery going overall?",
            ]
            questions["sw"] = [
                "Je, umepanga uchunguzi wako wa wiki 6 baada ya kuzaa?",
                "Uponyaji wako unakwenda vipi kwa ujumla?",
            ]
        
        if language in questions and questions[language]:
            return random.choice(questions[language])
        
        return None
    
    def _get_general_wellness_question(self, language: str) -> str:
        """General wellness check-in questions."""
        questions = {
            "en": [
                "How are you feeling today overall?",
                "Is there anything else on your mind that you'd like to talk about?",
                "What's been the hardest part of your day today?",
                "What's one thing that would make today easier for you?",
            ],
            "sw": [
                "Unajisikiaje kwa ujumla leo?",
                "Je, kuna kitu kingine kinachokusumbua ambacho ungependa kuzungumzia?",
                "Ni sehemu gani imekuwa ngumu zaidi leo?",
            ],
            "ki": [
                "Ũraigua atĩa ũmũthĩ?",
                "Nĩ kũrĩ ũndũ ũngĩ ũrĩ na gũtũũro ũngĩenda kwaria ũhoro wakuo?",
            ],
        }
        return random.choice(questions.get(language, questions["en"]))
    
    def should_include_follow_up(
        self,
        context: Dict,
        response_length: int
    ) -> bool:
        """
        Determine if a follow-up question should be added.
        
        Args:
            context: Conversation context
            response_length: Length of main response
            
        Returns:
            True if follow-up should be included
        """
        # Don't add follow-up if response is already long
        if response_length > 800:
            return False
        
        # Don't add for out-of-scope
        if context.get("context_category") == "OUT_OF_SCOPE":
            return False
        
        # Always add for high-risk
        if context.get("risk_level") in ["high", "critical"]:
            return True
        
        # Add for negative sentiment
        if context.get("sentiment") in ["negative", "very_negative"]:
            return True
        
        # Add for moderate risk (depression, anxiety, etc.)
        if context.get("risk_level") in ["moderate", "MODERATE_RISK"]:
            return True
        
        # Add randomly for other cases (50% chance)
        return random.random() < 0.5
