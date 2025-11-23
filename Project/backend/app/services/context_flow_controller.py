"""
Context Flow Controller for MamiCare

Ensures conversation continuity by:
1. Following previous conversation context smoothly
2. Avoiding repetition of user statements or bot responses
3. Using the user's language (en/sw/ki)
4. Adding ONE relevant follow-up question
5. Matching the risk level already decided by the classifier
6. Never interrupting EPDS or crisis mode
7. Staying short, warm, and emotionally aligned
8. Never contradicting existing crisis rules
9. Avoiding generic templates that create loops

This is a refinement layer that works WITHIN the existing system,
not a replacement for it.
"""

import logging
from typing import Dict, List, Optional
import random

logger = logging.getLogger(__name__)


class ContextFlowController:
    """Refines responses to maintain conversational flow and avoid repetition."""
    
    def __init__(self):
        # Track recently used phrases to avoid repetition
        self.recent_openers = {}  # session_id -> list of openers
        self.recent_questions = {}  # session_id -> list of questions
        
    def should_refine_response(
        self,
        conversation_state: str,
        context_category: str,
        response_text: str
    ) -> bool:
        """
        Determine if response needs refinement.
        
        Args:
            conversation_state: crisis, epds, or chat
            context_category: CRISIS, GREETING, EMOTIONAL, etc.
            response_text: Current bot response
            
        Returns:
            True if response should be refined
        """
        # Never interfere with crisis or EPDS
        if conversation_state in ["crisis", "epds"]:
            return False
            
        if context_category == "CRISIS":
            return False
            
        # Refine if response is very short (likely generic)
        if len(response_text) < 50:
            return False
            
        # Refine chat responses
        if conversation_state == "chat":
            return True
            
        return False
    
    def refine_response(
        self,
        response_text: str,
        user_message: str,
        conversation_history: List[Dict],
        session_id: str,
        language: str = "en",
        risk_level: str = "LOW_RISK",
        sentiment: str = "neutral"
    ) -> str:
        """
        Refine a response to avoid repetition and maintain context.
        
        Args:
            response_text: Original bot response
            user_message: User's current message
            conversation_history: Previous messages
            session_id: Session identifier
            language: Language code (en/sw/ki)
            risk_level: Risk classification
            sentiment: Emotional sentiment
            
        Returns:
            Refined response text
        """
        # Don't refine if no history
        if not conversation_history or len(conversation_history) < 2:
            return response_text
            
        # Check for problematic patterns
        issues = self._detect_issues(response_text, user_message, conversation_history)
        
        # If no issues, return as-is
        if not issues:
            return response_text
            
        # Apply refinements based on detected issues
        refined = response_text
        
        if "repeats_user" in issues:
            refined = self._remove_user_repetition(refined, user_message)
            
        if "generic_opener" in issues:
            refined = self._vary_opener(refined, session_id, language, sentiment)
            
        if "no_followup" in issues:
            refined = self._ensure_followup_question(refined, user_message, language, sentiment)
            
        return refined
    
    def _detect_issues(
        self,
        response_text: str,
        user_message: str,
        conversation_history: List[Dict]
    ) -> List[str]:
        """
        Detect problematic patterns in response.
        
        Returns:
            List of issue codes
        """
        issues = []
        response_lower = response_text.lower()
        user_lower = user_message.lower()
        
        # Check if response repeats user's words
        user_words = set(user_lower.split())
        response_words = set(response_lower.split())
        overlap = len(user_words & response_words) / max(len(user_words), 1)
        
        if overlap > 0.6:  # More than 60% word overlap
            issues.append("repeats_user")
        
        # Check for generic openers
        generic_openers = [
            "i hear you",
            "i understand",
            "thank you for sharing",
            "ninakusikiliza",
            "naelewa",
            "asante kwa kushiriki",
        ]
        
        if any(response_lower.startswith(opener) for opener in generic_openers):
            # Check if we used this recently
            recent_responses = [msg.get("bot_reply", "") for msg in conversation_history[-3:]]
            if any(any(r.lower().startswith(opener) for opener in generic_openers) for r in recent_responses):
                issues.append("generic_opener")
        
        # Check if response has a follow-up question
        question_markers = ["?", "Je,", "Ũrĩ", "What", "How", "When", "Where", "Why"]
        if not any(marker in response_text for marker in question_markers):
            issues.append("no_followup")
        
        return issues
    
    def _remove_user_repetition(self, response_text: str, user_message: str) -> str:
        """
        Remove sections that repeat the user's words.
        
        This is a simple heuristic - in production you'd want more sophisticated NLP.
        """
        # For now, just return the response - this would need more context
        # to safely remove repetition without breaking the message
        return response_text
    
    def _vary_opener(
        self,
        response_text: str,
        session_id: str,
        language: str,
        sentiment: str
    ) -> str:
        """
        Replace generic opener with varied empathy phrases.
        """
        # Track recent openers for this session
        if session_id not in self.recent_openers:
            self.recent_openers[session_id] = []
        
        # Define varied openers by language and sentiment
        openers = self._get_varied_openers(language, sentiment)
        
        # Filter out recently used openers
        recent = set(self.recent_openers[session_id][-3:])
        available = [o for o in openers if o not in recent]
        
        if not available:
            available = openers  # Reset if all used
        
        # Choose a new opener
        new_opener = random.choice(available)
        
        # Track usage
        self.recent_openers[session_id].append(new_opener)
        if len(self.recent_openers[session_id]) > 10:
            self.recent_openers[session_id].pop(0)
        
        # Replace the opener (simple replacement of first sentence)
        sentences = response_text.split(". ", 1)
        if len(sentences) > 1:
            return f"{new_opener}. {sentences[1]}"
        else:
            return f"{new_opener}. {response_text}"
    
    def _get_varied_openers(self, language: str, sentiment: str) -> List[str]:
        """Get varied empathy openers based on language and sentiment."""
        
        if language == "sw":
            if sentiment in ["negative", "very_negative"]:
                return [
                    "Nakuelewa",
                    "Hisia zako ni halali",
                    "Nimesikia unachosema",
                    "Pole sana kwa hilo",
                    "Ni rahisi kuelewa hisia hizo",
                ]
            else:
                return [
                    "Asante kwa kunishirikisha",
                    "Nimekusikia",
                    "Naelewa",
                    "Nashukuru kwa kuzungumza nami",
                ]
        
        elif language == "ki":
            if sentiment in ["negative", "very_negative"]:
                return [
                    "Nĩndĩrĩ kũũmenyerere",
                    "Mehonania maku nĩ ma kĩhooto",
                    "Nĩnjiguĩte ũrĩa ũroiga",
                    "Nĩndakena ũnjarĩirie",
                ]
            else:
                return [
                    "Nĩwega wa kũnyarĩria",
                    "Nĩnjiguĩte",
                    "Nĩndĩrĩ kũũmenyerere",
                ]
        
        else:  # English
            if sentiment in ["negative", "very_negative"]:
                return [
                    "That sounds really hard",
                    "What you're feeling makes sense",
                    "I can hear how difficult this is",
                    "Those feelings are completely valid",
                    "It's okay to feel this way",
                ]
            else:
                return [
                    "Thank you for sharing that with me",
                    "I appreciate you opening up",
                    "I'm listening",
                    "I'm here with you",
                ]
    
    def _ensure_followup_question(
        self,
        response_text: str,
        user_message: str,
        language: str,
        sentiment: str
    ) -> str:
        """
        Add a follow-up question if none exists.
        """
        # Get contextual questions
        questions = self._get_contextual_questions(user_message, language, sentiment)
        
        if not questions:
            return response_text
        
        # Add a question
        question = random.choice(questions)
        
        # Ensure proper spacing
        if not response_text.endswith((".", "?", "!")):
            response_text += "."
        
        return f"{response_text} {question}"
    
    def _get_contextual_questions(
        self,
        user_message: str,
        language: str,
        sentiment: str
    ) -> List[str]:
        """Get contextual follow-up questions."""
        
        user_lower = user_message.lower()
        
        # Emotional distress questions
        if sentiment in ["negative", "very_negative"]:
            if language == "sw":
                return [
                    "Ni nini kinachokusumbua zaidi sasa hivi?",
                    "Je, una mtu ambaye unaweza kuzungumza naye?",
                    "Ni nini kinachoweza kukufanya ujisikie vizuri kidogo?",
                    "Umekuwa ukihisi hivi kwa muda gani?",
                ]
            elif language == "ki":
                return [
                    "Nĩ kĩĩ kĩragũthĩĩnia mũno rĩu?",
                    "Ũrĩ na mũndũ ũngĩaria nake?",
                    "Nĩ kĩĩ kĩngĩgũtũma wĩigue wega hanini?",
                ]
            else:  # English
                return [
                    "What feels most overwhelming right now?",
                    "Is there someone you can talk to about this?",
                    "What might help you feel even a little better?",
                    "How long have you been feeling this way?",
                ]
        
        # General wellness questions
        if language == "sw":
            return [
                "Je, kuna kitu kingine kinachokusumbua?",
                "Ni nini kingine ungependa tuzungumzie?",
                "Unajisikiaje kwa ujumla leo?",
            ]
        elif language == "ki":
            return [
                "Nĩ kũrĩ kĩndũ kĩngĩ kĩragũthĩĩnia?",
                "Nĩ kĩĩ kĩngĩ ũngĩenda twarie?",
            ]
        else:  # English
            return [
                "Is there anything else on your mind?",
                "What else would you like to talk about?",
                "How are you feeling overall today?",
            ]
    
    def clear_session_memory(self, session_id: str):
        """Clear tracking data for a session."""
        self.recent_openers.pop(session_id, None)
        self.recent_questions.pop(session_id, None)


# Singleton instance
_context_flow_controller = ContextFlowController()


def refine_response_for_context(
    response_text: str,
    user_message: str,
    conversation_history: List[Dict],
    session_id: str,
    conversation_state: str = "chat",
    context_category: str = "EMOTIONAL",
    language: str = "en",
    risk_level: str = "LOW_RISK",
    sentiment: str = "neutral"
) -> str:
    """
    Refine a response to maintain conversational flow and avoid repetition.
    
    This is a light-touch refinement that:
    - Checks if refinement is appropriate (not crisis/EPDS)
    - Detects problematic patterns (repetition, generic openers)
    - Applies targeted fixes
    
    Args:
        response_text: Original bot response
        user_message: User's current message
        conversation_history: Previous messages
        session_id: Session identifier
        conversation_state: crisis, epds, or chat
        context_category: CRISIS, GREETING, EMOTIONAL, etc.
        language: Language code (en/sw/ki)
        risk_level: Risk classification
        sentiment: Emotional sentiment
        
    Returns:
        Refined response text (or original if no refinement needed)
    """
    # Check if refinement is appropriate
    if not _context_flow_controller.should_refine_response(
        conversation_state, context_category, response_text
    ):
        return response_text
    
    # Apply refinements
    try:
        refined = _context_flow_controller.refine_response(
            response_text=response_text,
            user_message=user_message,
            conversation_history=conversation_history,
            session_id=session_id,
            language=language,
            risk_level=risk_level,
            sentiment=sentiment
        )
        
        logger.info(f"[CONTEXT_FLOW] Refined response for session {session_id}")
        return refined
        
    except Exception as e:
        logger.warning(f"[CONTEXT_FLOW] Refinement failed: {e}")
        return response_text
