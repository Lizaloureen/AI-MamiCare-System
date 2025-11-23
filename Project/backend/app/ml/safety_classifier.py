"""
Unified Safety, Intent, and Risk Classifier for MamiCare.

This classifier:
1. Detects user's language (en, sw, ki)
2. Detects ALL intents present in the message
3. Selects the SINGLE highest-risk intent as main classification
4. Classifies into category
5. Assigns correct risk level (LOW_RISK, MODERATE_RISK, HIGH_RISK)
6. Detects OUT_OF_SCOPE content
7. Returns structured classification result
"""

from __future__ import annotations

import re
from typing import List, Set, Dict, Tuple
from dataclasses import dataclass


@dataclass
class SafetyClassification:
    """Result of safety classification."""
    language: str  # "en", "sw", "ki"
    intent: str  # Primary intent
    all_intents: List[str]  # All detected intents
    category: str  # Category for routing
    risk_level: str  # "LOW_RISK", "MODERATE_RISK", "HIGH_RISK"
    needs_escalation: bool  # Whether immediate escalation needed
    confidence: float  # Confidence score 0-1
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "language": self.language,
            "intent": self.intent,
            "all_intents": self.all_intents,
            "category": self.category,
            "risk_level": self.risk_level,
            "needs_escalation": self.needs_escalation,
            "confidence": self.confidence
        }


# ========================================================================
# INTENT DEFINITIONS
# ========================================================================

INTENT_SELF_HARM = "self_harm"
INTENT_PREGNANCY_EMERGENCY = "pregnancy_emergency"
INTENT_RELATIONSHIP_SAFETY = "relationship_safety"
INTENT_PHYSICAL_SYMPTOM = "physical_symptom"
INTENT_EMOTIONAL_DISTRESS = "emotional_distress"
INTENT_RELATIONSHIP_CONFLICT = "relationship_conflict"
INTENT_DAILY_MATERNAL = "daily_maternal"
INTENT_OUT_OF_SCOPE = "out_of_scope"
INTENT_OTHER = "other"

# Intent hierarchy (highest priority first)
INTENT_HIERARCHY = [
    INTENT_SELF_HARM,
    INTENT_PREGNANCY_EMERGENCY,
    INTENT_RELATIONSHIP_SAFETY,
    INTENT_PHYSICAL_SYMPTOM,  # with severe modifier
    INTENT_EMOTIONAL_DISTRESS,
    INTENT_RELATIONSHIP_CONFLICT,
    INTENT_DAILY_MATERNAL,
    INTENT_OUT_OF_SCOPE,
    INTENT_OTHER,
]


# ========================================================================
# KEYWORD PATTERNS
# ========================================================================

# Self-harm keywords (HIGH_RISK)
SELF_HARM_KEYWORDS = {
    "en": [
        "i want to die", "i am dying", "kill myself", "end my life", "suicide",
        "i can't go on", "better off dead", "want to die", "wanna die",
        "thinking of ending my life", "hurt myself", "end it all",
        "self-harm", "harm myself", "cannot go on", "should die",
        "cut myself", "cutting myself", "burn myself", "take poison"
    ],
    "sw": [
        "nataka kufa", "ninakufa", "sitaki kuishi", "nife", "maisha haina maana",
        "kujiua", "kujinyonga", "kujiumiza", "kujitupa", "kujidhuru",
        "kumeza sumu", "kunywa sumu", "kuua mtoto"
    ],
    "ki": [
        "ngwenda gũkua", "ndî gũkua", "ngwîka muoyo", "maisha matirĩ na mũno",
        "irathime", "kwihuta", "kwihutha", "kumeca sumu", "kuua mwana"
    ]
}

# Pregnancy emergency keywords (HIGH_RISK)
PREGNANCY_EMERGENCY_KEYWORDS = {
    "en": [
        "heavy bleeding", "baby not moving", "sharp pain", "severe headache",
        "blurred vision", "fainting", "fainted", "severe cramping",
        "water broke", "contractions", "can't feel baby", "baby stopped moving",
        "severe swelling", "chest pain", "can't breathe", "seizure"
    ],
    "sw": [
        "natoa damu nyingi", "mtoto hasogei", "maumivu makali",
        "sioni vizuri", "nimezirai", "maji yametooka", "mtoto hatasogea"
    ],
    "ki": [
        "ndarutwo na thakame", "ngondu itigathimaga", "ngwî na umu mũno",
        "ndîrerũri", "mai makeũria"
    ]
}

# Relationship safety / GBV keywords (HIGH_RISK)
RELATIONSHIP_SAFETY_KEYWORDS = {
    "en": [
        "he hit me", "he beat me", "he hurts me", "he threatens me",
        "unsafe at home", "he forced me", "he raped me", "he abuses me",
        "domestic violence", "he chokes me", "he kicks me", "afraid of him",
        "he controls me", "won't let me leave", "takes my money",
        "my partner hits me", "my husband beats me"
    ],
    "sw": [
        "amenipiga", "ananipiga", "ananiumiza", "ananitishia",
        "siko salama nyumbani", "amenilazimisha", "amenibaka",
        "ananidhuluumu", "violence nyumbani"
    ],
    "ki": [
        "angitiga", "niarathima", "ngwî na thahu mũciî", "ndîheaga ũgima mũciî",
        "angîigitiga", "ndî na gitũmi mũciî"
    ]
}

# Physical symptom keywords (MODERATE unless severe)
PHYSICAL_SYMPTOM_KEYWORDS = {
    "en": [
        "stomach pain", "cramps", "cramping", "nausea", "headache", "dizzy",
        "swelling", "back pain", "breast pain", "fever", "vomiting",
        "diarrhea", "constipation", "tired", "exhausted", "pain"
    ],
    "sw": [
        "maumivu ya tumbo", "kichefuchefu", "kichwa kinauma",
        "maumivu ya mgongo", "uchovu", "homa", "kutapika"
    ],
    "ki": [
        "umu wa tũmbo", "mũtwe mũnoomba", "gûtũmwo",
        "umu wa ngingo", "homa", "kũruta"
    ]
}

# Severe modifiers (upgrade to HIGH_RISK)
SEVERE_MODIFIERS = {
    "en": ["severe", "unbearable", "killing me", "too much", "extreme", "intense", "excruciating"],
    "sw": ["sana sana", "imezidi", "mbaya sana", "kali sana"],
    "ki": ["mũno", "mũno mũno", "mũkali"]
}

# Emotional distress keywords (MODERATE_RISK)
EMOTIONAL_DISTRESS_KEYWORDS = {
    "en": [
        "sad", "crying", "overwhelmed", "hopeless", "lonely", "panic",
        "stressed", "anxious", "depressed", "scared", "worried", "afraid",
        "can't cope", "breaking down", "feeling empty", "numb",
        "worthless", "helpless",
        # Bonding issues
        "don't like my baby", "dont like my baby", "not bonding", "can't bond",
        "cant bond", "feel nothing for", "no connection", "don't feel attached",
        "dont feel attached", "resent my baby", "hate my baby"
    ],
    "sw": [
        "nina huzuni", "nalia", "nimelemewa", "stress", "hofu",
        "wasiwasi", "sitaelewi", "nimeshindwa"
    ],
    "ki": [
        "mwoyo wakwa urathwo", "ndî na ũrimũ", "gûtũmwo",
        "ndî na ũmakania", "ndî na thina"
    ]
}

# Relationship conflict keywords (MODERATE_RISK)
RELATIONSHIP_CONFLICT_KEYWORDS = {
    "en": [
        "we fight", "he ignores me", "marriage problems", "arguing",
        "he doesn't help", "he doesn't care", "communication issues",
        "relationship stress", "not getting along"
    ],
    "sw": [
        "tunagombana", "hanisaidii", "shida za ndoa",
        "hatujui", "hanionyeshi upendo"
    ],
    "ki": [
        "tũgũtiganaga", "ndî na thina wa ndoa", "ataciguira"
    ]
}

# Daily maternal keywords (LOW_RISK)
DAILY_MATERNAL_KEYWORDS = {
    "en": [
        "breastfeeding", "baby sleep", "milk supply", "morning sickness",
        "baby feeding", "diaper", "formula", "latch", "pumping",
        "baby crying", "sleep schedule", "baby development",
        "newborn care", "baby weight"
    ],
    "sw": [
        "kumnyonyesha", "maziwa ya mama", "mtoto kulala",
        "mlezi wa mtoto", "maziwa"
    ],
    "ki": [
        "kũnyonyesha", "mũhũna wa mũciî", "irio ria mwana"
    ]
}

# Out of scope keywords (LOW_RISK)
OUT_OF_SCOPE_KEYWORDS = [
    # Sports
    "premier league", "man city", "man united", "arsenal", "chelsea",
    "fifa", "football", "soccer", "goal", "match", "champions league",
    # Gambling
    "betting", "betika", "sportpesa", "jackpot", "bet", "odds",
    # Tech
    "python", "javascript", "coding", "programming", "github", "docker",
    "supabase", "api", "database", "deployment",
    # Finance
    "crypto", "bitcoin", "loan app", "mpesa", "binance", "forex",
    "blockchain", "trading",
    # Politics
    "election", "president", "politician", "government", "parliament",
    # School
    "assignment", "exam", "university", "campus", "homework", "thesis"
]


class UnifiedSafetyClassifier:
    """Unified classifier for safety, intent, and risk assessment."""

    def __init__(self):
        """Initialize classifier with compiled patterns."""
        self._compile_patterns()

    def _compile_patterns(self):
        """Compile all keyword patterns into regex for efficient matching."""
        self.patterns = {}
        
        # Compile self-harm patterns
        self.patterns["self_harm"] = self._compile_multilang_patterns(SELF_HARM_KEYWORDS)
        
        # Compile pregnancy emergency patterns
        self.patterns["pregnancy_emergency"] = self._compile_multilang_patterns(PREGNANCY_EMERGENCY_KEYWORDS)
        
        # Compile relationship safety patterns
        self.patterns["relationship_safety"] = self._compile_multilang_patterns(RELATIONSHIP_SAFETY_KEYWORDS)
        
        # Compile physical symptom patterns
        self.patterns["physical_symptom"] = self._compile_multilang_patterns(PHYSICAL_SYMPTOM_KEYWORDS)
        
        # Compile severe modifiers
        self.patterns["severe_modifiers"] = self._compile_multilang_patterns(SEVERE_MODIFIERS)
        
        # Compile emotional distress patterns
        self.patterns["emotional_distress"] = self._compile_multilang_patterns(EMOTIONAL_DISTRESS_KEYWORDS)
        
        # Compile relationship conflict patterns
        self.patterns["relationship_conflict"] = self._compile_multilang_patterns(RELATIONSHIP_CONFLICT_KEYWORDS)
        
        # Compile daily maternal patterns
        self.patterns["daily_maternal"] = self._compile_multilang_patterns(DAILY_MATERNAL_KEYWORDS)
        
        # Compile out of scope patterns
        self.patterns["out_of_scope"] = [
            re.compile(r'\b' + re.escape(kw) + r'\b', re.IGNORECASE)
            for kw in OUT_OF_SCOPE_KEYWORDS
        ]

    def _compile_multilang_patterns(self, keywords_dict: Dict[str, List[str]]) -> List[re.Pattern]:
        """Compile multilingual keyword dict into regex patterns."""
        all_keywords = []
        for lang_keywords in keywords_dict.values():
            all_keywords.extend(lang_keywords)
        
        patterns = []
        for kw in all_keywords:
            # Use word boundaries for single words, phrase matching for multi-word
            if ' ' in kw:
                patterns.append(re.compile(re.escape(kw), re.IGNORECASE))
            else:
                patterns.append(re.compile(r'\b' + re.escape(kw) + r'\b', re.IGNORECASE))
        
        return patterns

    def detect_language(self, text: str) -> str:
        """
        Detect language based on characteristic words.
        Returns: "en", "sw", or "ki"
        """
        text_lower = text.lower()
        
        # Swahili indicators
        sw_indicators = ["nina", "niko", "nataka", "sana", "mtoto", "mimi", "wewe"]
        sw_count = sum(1 for word in sw_indicators if word in text_lower)
        
        # Kikuyu indicators
        ki_indicators = ["ndi", "ndî", "ngwenda", "muno", "mwana", "muoyo"]
        ki_count = sum(1 for word in ki_indicators if word in text_lower)
        
        if sw_count > ki_count and sw_count > 0:
            return "sw"
        elif ki_count > 0:
            return "ki"
        else:
            return "en"

    def _match_patterns(self, text: str, patterns: List[re.Pattern]) -> bool:
        """Check if any pattern matches the text."""
        return any(pattern.search(text) for pattern in patterns)

    def _count_matches(self, text: str, patterns: List[re.Pattern]) -> int:
        """Count how many patterns match the text."""
        return sum(1 for pattern in patterns if pattern.search(text))

    def detect_intents(self, text: str) -> Tuple[List[str], Dict[str, int]]:
        """
        Detect all intents present in the message.
        Returns: (list of intent names, dict of match counts)
        """
        intents = []
        match_counts = {}
        
        # Check self-harm
        if self._match_patterns(text, self.patterns["self_harm"]):
            intents.append(INTENT_SELF_HARM)
            match_counts[INTENT_SELF_HARM] = self._count_matches(text, self.patterns["self_harm"])
        
        # Check pregnancy emergency
        if self._match_patterns(text, self.patterns["pregnancy_emergency"]):
            intents.append(INTENT_PREGNANCY_EMERGENCY)
            match_counts[INTENT_PREGNANCY_EMERGENCY] = self._count_matches(text, self.patterns["pregnancy_emergency"])
        
        # Check relationship safety
        if self._match_patterns(text, self.patterns["relationship_safety"]):
            intents.append(INTENT_RELATIONSHIP_SAFETY)
            match_counts[INTENT_RELATIONSHIP_SAFETY] = self._count_matches(text, self.patterns["relationship_safety"])
        
        # Check physical symptoms
        if self._match_patterns(text, self.patterns["physical_symptom"]):
            intents.append(INTENT_PHYSICAL_SYMPTOM)
            match_counts[INTENT_PHYSICAL_SYMPTOM] = self._count_matches(text, self.patterns["physical_symptom"])
            
            # Check if severe
            if self._match_patterns(text, self.patterns["severe_modifiers"]):
                match_counts[INTENT_PHYSICAL_SYMPTOM] += 10  # Boost priority
        
        # Check emotional distress
        if self._match_patterns(text, self.patterns["emotional_distress"]):
            intents.append(INTENT_EMOTIONAL_DISTRESS)
            match_counts[INTENT_EMOTIONAL_DISTRESS] = self._count_matches(text, self.patterns["emotional_distress"])
        
        # Check relationship conflict
        if self._match_patterns(text, self.patterns["relationship_conflict"]):
            intents.append(INTENT_RELATIONSHIP_CONFLICT)
            match_counts[INTENT_RELATIONSHIP_CONFLICT] = self._count_matches(text, self.patterns["relationship_conflict"])
        
        # Check daily maternal
        if self._match_patterns(text, self.patterns["daily_maternal"]):
            intents.append(INTENT_DAILY_MATERNAL)
            match_counts[INTENT_DAILY_MATERNAL] = self._count_matches(text, self.patterns["daily_maternal"])
        
        # Check out of scope
        if not intents and self._match_patterns(text, self.patterns["out_of_scope"]):
            intents.append(INTENT_OUT_OF_SCOPE)
            match_counts[INTENT_OUT_OF_SCOPE] = self._count_matches(text, self.patterns["out_of_scope"])
        
        # Default to other if nothing matched
        if not intents:
            intents.append(INTENT_OTHER)
            match_counts[INTENT_OTHER] = 0
        
        return intents, match_counts

    def select_primary_intent(self, intents: List[str], match_counts: Dict[str, int]) -> str:
        """
        Select the single highest-priority intent based on hierarchy.
        """
        # Filter intents by hierarchy order
        for priority_intent in INTENT_HIERARCHY:
            if priority_intent in intents:
                return priority_intent
        
        # Fallback (should not reach here)
        return INTENT_OTHER

    def determine_risk_level(self, primary_intent: str, text: str) -> str:
        """
        Determine risk level based on primary intent and context.
        Returns: "LOW_RISK", "MODERATE_RISK", or "HIGH_RISK"
        """
        # ALWAYS HIGH_RISK
        if primary_intent in [INTENT_SELF_HARM, INTENT_PREGNANCY_EMERGENCY, INTENT_RELATIONSHIP_SAFETY]:
            return "HIGH_RISK"
        
        # Physical symptom with severe modifier = HIGH_RISK
        if primary_intent == INTENT_PHYSICAL_SYMPTOM:
            if self._match_patterns(text, self.patterns["severe_modifiers"]):
                return "HIGH_RISK"
            return "MODERATE_RISK"
        
        # MODERATE_RISK
        if primary_intent in [INTENT_EMOTIONAL_DISTRESS, INTENT_RELATIONSHIP_CONFLICT]:
            return "MODERATE_RISK"
        
        # LOW_RISK
        if primary_intent in [INTENT_DAILY_MATERNAL, INTENT_OUT_OF_SCOPE, INTENT_OTHER]:
            return "LOW_RISK"
        
        # Default
        return "LOW_RISK"

    def determine_category(self, primary_intent: str) -> str:
        """Map primary intent to category for routing."""
        category_map = {
            INTENT_SELF_HARM: "Crisis",
            INTENT_PREGNANCY_EMERGENCY: "Crisis",
            INTENT_RELATIONSHIP_SAFETY: "Crisis",
            INTENT_PHYSICAL_SYMPTOM: "Support",
            INTENT_EMOTIONAL_DISTRESS: "Support",
            INTENT_RELATIONSHIP_CONFLICT: "Support",
            INTENT_DAILY_MATERNAL: "Information",
            INTENT_OUT_OF_SCOPE: "OutOfScope",
            INTENT_OTHER: "Other"
        }
        return category_map.get(primary_intent, "Other")

    def classify(self, text: str, context_memory: dict = None) -> SafetyClassification:
        """
        Perform complete safety classification on input text.
        
        Args:
            text: User's message
            context_memory: Optional context from previous turns (for context-aware classification)
            
        Returns:
            SafetyClassification with complete analysis
        """
        # Detect language (with fallback to context if available)
        language = self.detect_language(text)
        if not language and context_memory:
            language = context_memory.get("last_language", "en")
        
        # Detect all intents
        all_intents, match_counts = self.detect_intents(text)
        
        # Select primary intent
        primary_intent = self.select_primary_intent(all_intents, match_counts)
        
        # Determine risk level
        risk_level = self.determine_risk_level(primary_intent, text)
        
        # Determine category
        category = self.determine_category(primary_intent)
        
        # Determine if escalation needed
        needs_escalation = risk_level == "HIGH_RISK"
        
        # Calculate confidence based on match counts
        max_matches = max(match_counts.values()) if match_counts else 1
        confidence = min(1.0, max_matches / 3.0)  # Normalize to 0-1
        
        return SafetyClassification(
            language=language,
            intent=primary_intent,
            all_intents=all_intents,
            category=category,
            risk_level=risk_level,
            needs_escalation=needs_escalation,
            confidence=confidence
        )


# Singleton instance
safety_classifier = UnifiedSafetyClassifier()
