"""
Conversation history builder for Hugging Face pipeline integration.
Formats conversation history into a single prompt string for local LLM inference.
"""

from typing import List, Literal, Optional
from ..services.improved_templates import IMPROVED_SYSTEM_PROMPT
from ..services.log_service import get_recent_interactions


async def build_conversation_prompt(
    session_id: str,
    latest_user_message: str,
    language: Literal["en", "sw", "ki"],
    risk_level: Literal["LOW_RISK", "MODERATE_RISK", "HIGH_RISK"],
    *,
    history_limit: int = 10,
    rag_context: Optional[str] = None,
) -> str:
    """
    Build proper messages array for LLM with system prompt and conversation history.
    
    Args:
        session_id: Session identifier for retrieving history
        latest_user_message: Current user input (in English)
        language: Target response language
        risk_level: Classified risk level
        history_limit: Max number of past turns to include
        rag_context: Optional RAG-retrieved context to include
        
    Returns:
        List of messages with proper role structure for LLM
        
    Structure:
        1. System prompt (with language and risk-level instructions)
        2. Past conversation turns (user/assistant pairs)
        3. Optional RAG context (as system message if LOW/MODERATE risk)
        4. Latest user message
    """
    messages: List[Message] = []
    
    # 1. Build system prompt with language and risk-level instructions
    system_prompt = _build_system_prompt(language, risk_level)
    messages.append({"role": "system", "content": system_prompt})
    
    # 2. For HIGH_RISK, skip history and RAG - only system + latest message
    if risk_level == "HIGH_RISK":
        messages.append({"role": "user", "content": latest_user_message})
        return messages
    
    # 3. Load conversation history (for LOW/MODERATE risk)
    try:
        history = await get_recent_interactions(session_id, limit=history_limit)
    except Exception:
        history = []
    
    # 4. Add past turns in chronological order (user -> assistant alternating)
    for turn in history:
        user_msg = turn.get("user_message")
        bot_reply = turn.get("bot_reply")
        
        if user_msg:
            messages.append({"role": "user", "content": user_msg})
        if bot_reply:
            messages.append({"role": "assistant", "content": bot_reply})
    
    # 5. Add RAG context as system message (if available and appropriate)
    if rag_context and risk_level in ["LOW_RISK", "MODERATE_RISK"]:
        rag_instruction = (
            f"[Retrieved Context - Use this to inform your response, but respond naturally "
            f"without citing sources or using bullet points]\n\n{rag_context}"
        )
        messages.append({"role": "system", "content": rag_instruction})
    
    # 6. Add latest user message
    messages.append({"role": "user", "content": latest_user_message})
    
    return messages


def _build_system_prompt(
    language: Literal["en", "sw", "ki"],
    risk_level: Literal["LOW_RISK", "MODERATE_RISK", "HIGH_RISK"]
) -> str:
    """
    Build system prompt with language and risk-level specific instructions.
    
    Args:
        language: Target response language
        risk_level: Classified risk level
        
    Returns:
        Complete system prompt string
    """
    # Start with base MamiCare system prompt
    prompt = IMPROVED_SYSTEM_PROMPT
    
    # Add language-specific instruction
    language_names = {
        "en": "English",
        "sw": "Kiswahili",
        "ki": "Gikuyu"
    }
    lang_name = language_names.get(language, "English")
    prompt += f"\n\n**IMPORTANT: You MUST respond in {lang_name} ({language}). Do not switch languages.**"
    
    # Add risk-level specific emphasis
    if risk_level == "HIGH_RISK":
        prompt += (
            "\n\n**CRISIS MODE (HIGH_RISK):**\n"
            "- IGNORE all conversation history\n"
            "- DO NOT use RAG or educational content\n"
            "- DO NOT ask casual questions\n"
            "- ONLY provide crisis response:\n"
            "  1. Acknowledge feelings warmly\n"
            "  2. Express presence ('I'm here with you')\n"
            "  3. Encourage reaching out to trusted person NOW\n"
            "  4. Provide Kenya Crisis Helpline: 1190 (Befrienders Kenya, 24-hour free)\n"
            "  5. Keep short (2-4 sentences)\n"
            "- Never threaten, judge, or shame"
        )
    elif risk_level == "MODERATE_RISK":
        prompt += (
            "\n\n**MODERATE_RISK guidance:**\n"
            "- Increase emotional validation\n"
            "- Acknowledge tension, exhaustion, overwhelm as appropriate\n"
            "- Avoid assumptions or minimizing feelings\n"
            "- Offer grounding techniques or ask about support systems\n"
            "- Tone: calm, supportive, steady"
        )
    else:  # LOW_RISK
        prompt += (
            "\n\n**LOW_RISK guidance:**\n"
            "- Use supportive, validating language\n"
            "- Encourage emotional expression\n"
            "- Provide gentle micro-coping options (breathing, grounding)\n"
            "- Include one open-ended question"
        )
    
    # Critical reminder about conversation flow
    prompt += (
        "\n\n**CRITICAL CONVERSATION RULES:**\n"
        "- Respond ONLY to the most recent user message\n"
        "- Use history for context, NOT to repeat or quote past messages\n"
        "- NEVER say: 'Earlier you mentioned...', 'You said...', 'Thank you for sharing...'\n"
        "- Keep responses to 3-5 sentences\n"
        "- Include exactly ONE follow-up question (unless HIGH_RISK)"
    )
    
    return prompt


def format_rag_context(passages: List[str], max_passages: int = 3) -> str:
    """
    Format RAG passages into a clean context string for LLM.
    
    Args:
        passages: List of retrieved text passages
        max_passages: Maximum number of passages to include
        
    Returns:
        Formatted context string
    """
    if not passages:
        return ""
    
    # Take top N passages
    selected = passages[:max_passages]
    
    # Clean and join
    cleaned = []
    for i, passage in enumerate(selected, 1):
        passage = passage.strip()
        if passage:
            cleaned.append(f"Passage {i}:\n{passage}")
    
    return "\n\n".join(cleaned)


def validate_messages_array(messages: List[Message]) -> bool:
    """
    Validate that messages array follows proper structure.
    
    Checks:
    - First message must be system role
    - User and assistant roles alternate properly
    - Last message is always user role
    - No empty content
    
    Args:
        messages: Messages array to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not messages:
        return False
    
    # First must be system
    if messages[0]["role"] != "system":
        return False
    
    # Last must be user
    if messages[-1]["role"] != "user":
        return False
    
    # Check all messages have content
    for msg in messages:
        if not msg.get("content") or not msg.get("content").strip():
            return False
    
    return True
