"""
Context Memory Service for maintaining conversation context per session.
Stores recent conversation history, risk tracking, and context for better responses.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict
import json


class ContextMemoryService:
    """
    Enhanced context storage with emotional and theme tracking.
    Implements short-term memory for better conversation continuity.
    
    Memory expires after ~8 messages to prevent over-personalization.
    Never stores medical diagnoses, personal identifiers, or crisis content.
    """
    
    # In-memory storage: session_id -> context_data
    _memory_store: Dict[str, Dict[str, Any]] = {}
    
    # Maximum number of recent turns to keep (reduced for short-term memory)
    MAX_RECENT_TURNS = 8  # Expires after 8 messages
    
    # Maximum number of stress themes to track
    MAX_STRESS_THEMES = 5
    
    @classmethod
    def get_memory(cls, session_id: str) -> Dict[str, Any]:
        """
        Retrieve enhanced context memory for a given session.
        
        Returns dict with:
            - recent_turns: List of recent conversation turns (max 8)
            - last_high_risk_at: ISO timestamp or None
            - last_intents: List of last 5 intents
            - last_language: en, sw, or ki
            - turn_count: Total number of turns
            - emotional_tone: Current emotional state (e.g., "sad", "anxious", "tired")
            - stress_themes: List of recurring stress themes (e.g., "crying_baby", "exhaustion")
            - physical_complaints: List of mild physical complaints mentioned (non-emergency)
            - postpartum_period: Boolean indicating if user mentioned postpartum
            - support_system_present: Boolean indicating if support system mentioned
        """
        if session_id not in cls._memory_store:
            # Initialize empty context with enhanced tracking
            cls._memory_store[session_id] = {
                "recent_turns": [],
                "last_high_risk_at": None,
                "last_intents": [],
                "last_language": "en",
                "turn_count": 0,
                # Enhanced memory fields
                "emotional_tone": None,
                "stress_themes": [],
                "physical_complaints": [],
                "postpartum_period": False,
                "support_system_present": False,
            }
        
        return cls._memory_store[session_id]
    
    @classmethod
    def update_memory(
        cls,
        session_id: str,
        user_text: str,
        classifier_result: Dict[str, Any],
        assistant_reply: str
    ) -> None:
        """
        Update enhanced context memory after a conversation turn.
        
        Tracks emotional tone, stress themes, and mild physical complaints
        to enable context-aware follow-ups without restating past messages.
        
        Args:
            session_id: Unique session identifier
            user_text: User's message
            classifier_result: Output from safety_classifier (dict with intent, risk_level, etc.)
            assistant_reply: The bot's response that was sent
        """
        context = cls.get_memory(session_id)
        timestamp = datetime.utcnow().isoformat()
        
        # Add user turn
        user_turn = {
            "role": "user",
            "text": user_text,
            "intent": classifier_result.get("intent", "unknown"),
            "risk_level": classifier_result.get("risk_level", "UNKNOWN"),
            "timestamp": timestamp
        }
        
        # Add assistant turn
        assistant_turn = {
            "role": "assistant",
            "text": assistant_reply,
            "intent": classifier_result.get("intent", "unknown"),
            "risk_level": classifier_result.get("risk_level", "UNKNOWN"),
            "timestamp": timestamp
        }
        
        # Append turns (keep only last MAX_RECENT_TURNS for short-term memory)
        context["recent_turns"].append(user_turn)
        context["recent_turns"].append(assistant_turn)
        
        if len(context["recent_turns"]) > cls.MAX_RECENT_TURNS:
            context["recent_turns"] = context["recent_turns"][-cls.MAX_RECENT_TURNS:]
        
        # Update emotional tone (track current dominant emotion)
        intent = classifier_result.get("intent", "unknown")
        if intent in ["sadness", "low_mood", "depression"]:
            context["emotional_tone"] = "sad"
        elif intent in ["anxiety_pregnancy", "anxiety", "worry"]:
            context["emotional_tone"] = "anxious"
        elif intent in ["low_energy", "fatigue", "tired"]:
            context["emotional_tone"] = "tired"
        elif intent in ["loneliness", "isolation"]:
            context["emotional_tone"] = "lonely"
        elif intent in ["overwhelmed", "stress"]:
            context["emotional_tone"] = "overwhelmed"
        
        # Track stress themes (NEVER store crisis content)
        risk_level = classifier_result.get("risk_level", "UNKNOWN")
        if risk_level != "HIGH_RISK":  # Don't track crisis themes
            user_lower = user_text.lower()
            
            # Detect stress themes
            if any(word in user_lower for word in ["cry", "crying", "cries", "screaming"]):
                if "crying_baby" not in context["stress_themes"]:
                    context["stress_themes"].append("crying_baby")
            
            if any(word in user_lower for word in ["tired", "exhausted", "sleep", "rest"]):
                if "exhaustion" not in context["stress_themes"]:
                    context["stress_themes"].append("exhaustion")
            
            if any(word in user_lower for word in ["partner", "husband", "relationship"]):
                if "relationship_stress" not in context["stress_themes"]:
                    context["stress_themes"].append("relationship_stress")
            
            if any(word in user_lower for word in ["alone", "lonely", "isolated", "no one"]):
                if "isolation" not in context["stress_themes"]:
                    context["stress_themes"].append("isolation")
            
            # Limit stress themes
            if len(context["stress_themes"]) > cls.MAX_STRESS_THEMES:
                context["stress_themes"] = context["stress_themes"][-cls.MAX_STRESS_THEMES:]
            
            # Track mild physical complaints (NON-EMERGENCY ONLY)
            if intent in ["headache", "fatigue", "pain", "physical_discomfort"]:
                symptom = intent
                if symptom not in context["physical_complaints"]:
                    context["physical_complaints"].append(symptom)
                # Keep only last 3 complaints
                if len(context["physical_complaints"]) > 3:
                    context["physical_complaints"] = context["physical_complaints"][-3:]
        
        # Detect postpartum period mention
        if any(word in user_text.lower() for word in ["postpartum", "after birth", "baby is", "my baby"]):
            context["postpartum_period"] = True
        
        # Detect support system presence
        if any(word in user_text.lower() for word in ["partner", "husband", "mother", "friend", "sister", "family"]):
            context["support_system_present"] = True
        
        # Update last_high_risk_at if this was a HIGH_RISK turn
        if classifier_result.get("risk_level") == "HIGH_RISK":
            context["last_high_risk_at"] = timestamp
        
        # Update last_intents (keep last 5)
        context["last_intents"].append(intent)
        if len(context["last_intents"]) > 5:
            context["last_intents"] = context["last_intents"][-5:]
        
        # Update last_language
        language = classifier_result.get("language", "en")
        if language:
            context["last_language"] = language
        
        # Increment turn count
        context["turn_count"] += 1
        
        cls._memory_store[session_id] = context
    
    @classmethod
    def clear_memory(cls, session_id: str) -> None:
        """Clear context memory for a session (e.g., when starting fresh)."""
        if session_id in cls._memory_store:
            del cls._memory_store[session_id]
    
    @classmethod
    def get_recent_intents(cls, session_id: str, limit: int = 3) -> List[str]:
        """Get the most recent intents for a session."""
        context = cls.get_memory(session_id)
        return context.get("last_intents", [])[-limit:]
    
    @classmethod
    def had_recent_high_risk(cls, session_id: str, minutes: int = 30) -> bool:
        """
        Check if there was a HIGH_RISK turn in the last N minutes.
        Useful for escalation logic.
        """
        context = cls.get_memory(session_id)
        last_high_risk = context.get("last_high_risk_at")
        
        if not last_high_risk:
            return False
        
        try:
            last_time = datetime.fromisoformat(last_high_risk)
            threshold = datetime.utcnow() - timedelta(minutes=minutes)
            return last_time > threshold
        except (ValueError, TypeError):
            return False
    
    @classmethod
    def get_turn_count(cls, session_id: str) -> int:
        """Get the number of conversation turns for a session."""
        context = cls.get_memory(session_id)
        return context.get("turn_count", 0)
    
    @classmethod
    def get_context_summary(cls, session_id: str) -> Dict[str, Any]:
        """
        Get a summary of context for shaping responses.
        
        Returns dict with:
            - emotional_tone: Current emotional state
            - recent_stress_themes: Active stress themes
            - physical_concerns: Recent mild complaints
            - postpartum: Boolean
            - has_support: Boolean
        
        Use this to adapt responses WITHOUT restating past messages.
        """
        context = cls.get_memory(session_id)
        
        return {
            "emotional_tone": context.get("emotional_tone"),
            "recent_stress_themes": context.get("stress_themes", []),
            "physical_concerns": context.get("physical_complaints", []),
            "postpartum": context.get("postpartum_period", False),
            "has_support": context.get("support_system_present", False),
            "recent_intents": context.get("last_intents", [])[-3:],  # Last 3 intents
        }
    
    @classmethod
    def should_vary_response(cls, session_id: str, current_intent: str) -> bool:
        """
        Check if response should be varied due to repetition.
        
        If same intent appears 2+ times in last 3 turns, vary the response.
        """
        context = cls.get_memory(session_id)
        recent_intents = context.get("last_intents", [])[-3:]
        
        return recent_intents.count(current_intent) >= 2
