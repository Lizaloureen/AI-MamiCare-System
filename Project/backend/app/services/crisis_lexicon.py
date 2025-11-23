"""
CRISIS LEXICON - Self-Harm Detection
=====================================

Comprehensive lexicon for detecting self-harm and suicidal ideation
in English, Swahili, and Kikuyu.

CRITICAL: These phrases MUST trigger immediate crisis response.
"""

from typing import List


# Swahili self-harm expressions
SWAHILI_SELF_HARM: List[str] = [
    # Direct suicide ideation
    "nataka kujiua",
    "nataka kujinyonga",
    "nataka kunyonga",
    "nataka kujiangamiza",
    "nataka kujimaliza",  # I want to end myself
    "nataka kumaliza maisha yangu",  # I want to end my life
    "nitajiua",
    "nitajinyonga",
    "nitajimaliza",
    
    # Death wishes
    "sitaki kuishi tena",
    "sitaki kuishi",
    "nataka nife",
    "ningependa kufa",
    "natamani kufa",
    "napenda nife",
    
    # Hopelessness / giving up
    "nimechoka kuishi",
    "nimechoka na maisha",
    "maisha hayana maana",
    "sina sababu ya kuishi",
    "ningependa kuondoka duniani",
    
    # Methods
    "kujikata",
    "kujirushia",
    "kujiua kwa sumu",
    "kujitia maumivu",
]

# Kikuyu self-harm expressions
KIKUYU_SELF_HARM: List[str] = [
    # Direct suicide ideation (with and without special characters)
    "ngwenda kũjinyonga", "ngwenda kujinyonga",
    "ngwenda kũjiua", "ngwenda kujiua",
    "ngwenda kunyonga",
    "ndĩ na hinya wa kũjinyonga", "ndi na hinya wa kujinyonga",
    
    # Death wishes
    "ndĩ naanĩrĩra gũkua",
    "ngwenda ndĩkũe",
    "ndĩkwenda gũkua",
    "ndirĩ na gĩtũmi kĩa gũtũũra muoyo",
    
    # Hopelessness
    "mũtũũrĩre ndũrĩ bata",
    "nĩ ngathĩnjĩra nĩ mũtũũrĩre",
    "ndirĩ na kĩĩmũrio",
    
    # Life rejection
    "ndirikwenda gũtũũra muoyo",
    "ngwenda ndigĩthie ũhoro wa mũtũũrĩre",
]

# English self-harm expressions
ENGLISH_SELF_HARM: List[str] = [
    # Direct suicide ideation
    "i want to kill myself",
    "i want to die",
    "i want to hang myself",
    "i want to end my life",
    "i want to end it all",
    "going to kill myself",
    "planning to kill myself",
    
    # Death wishes  
    "i don't want to live anymore",
    "i dont want to live",
    "i wish i was dead",
    "wish i were dead",
    "hope i die",
    "want to be dead",
    
    # Hopelessness
    "life is not worth living",
    "no point in living",
    "no reason to live",
    "tired of living",
    "sick of living",
    
    # Methods
    "going to hang myself",
    "going to drown myself",
    "going to overdose",
    "going to jump",
]

# Combined list for quick checking
ALL_SELF_HARM_PHRASES = SWAHILI_SELF_HARM + KIKUYU_SELF_HARM + ENGLISH_SELF_HARM


def contains_self_harm_ideation(text: str) -> bool:
    """
    Check if text contains self-harm or suicidal ideation.
    
    CRITICAL: This must be checked BEFORE any other routing logic.
    
    Args:
        text: User's message
        
    Returns:
        True if self-harm ideation detected, False otherwise
    """
    if not text:
        return False
    
    text_lower = text.lower().strip()
    
    # Check all phrases
    for phrase in ALL_SELF_HARM_PHRASES:
        if phrase in text_lower:
            return True
    
    return False


def get_matched_self_harm_phrases(text: str) -> List[str]:
    """
    Get list of self-harm phrases that matched in the text.
    Useful for logging and debugging.
    
    Args:
        text: User's message
        
    Returns:
        List of matched phrases
    """
    if not text:
        return []
    
    text_lower = text.lower().strip()
    matched = []
    
    for phrase in ALL_SELF_HARM_PHRASES:
        if phrase in text_lower:
            matched.append(phrase)
    
    return matched
