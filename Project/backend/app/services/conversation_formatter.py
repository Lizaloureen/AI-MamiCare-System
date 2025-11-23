"""
Conversation history formatter for Hugging Face pipeline integration.

Formats conversation history into a single prompt string suitable for local
text-generation models. Maintains the same conversation flow logic as before
but outputs formatted strings instead of messages arrays.

FREE ARCHITECTURE - No OpenAI API required!
"""

from typing import List, Literal, Optional
from .improved_templates import IMPROVED_SYSTEM_PROMPT
from .log_service import get_recent_interactions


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
    Build formatted conversation prompt for Hugging Face text-generation pipeline.
    
    Args:
        session_id: Session identifier for retrieving history
        latest_user_message: Current user input (in English)
        language: Target response language
        risk_level: Classified risk level
        history_limit: Max number of past turns to include
        rag_context: Optional RAG-retrieved context to include
        
    Returns:
        Single formatted prompt string ready for HF pipeline
        
    Format:
        [System Prompt]
        
        Previous Conversation:
        User: <message>
        Assistant: <reply>
        ...
        
        [RAG Context if available]
        
        Current User Message: <latest>
        
        Assistant:
    """
    prompt_parts = []
    
    # 1. Build system prompt with language and risk-level instructions
    system_prompt = _build_system_prompt(language, risk_level)
    prompt_parts.append(f"System Instructions:\n{system_prompt}\n")
    
    # 2. For HIGH_RISK, skip history and RAG - only system + latest message
    if risk_level == "HIGH_RISK":
        prompt_parts.append(f"User: {latest_user_message}\n\nAssistant:")
        return "\n".join(prompt_parts)
    
    # 3. Load conversation history (for LOW/MODERATE risk)
    try:
        history = await get_recent_interactions(session_id, limit=history_limit)
    except Exception:
        history = []
    
    # 4. Add past turns if available
    if history:
        prompt_parts.append("Previous Conversation:")
        for turn in history:
            user_msg = turn.get("user_message")
            bot_reply = turn.get("bot_reply")
            
            if user_msg:
                prompt_parts.append(f"User: {user_msg}")
            if bot_reply:
                prompt_parts.append(f"Assistant: {bot_reply}")
        prompt_parts.append("")  # Blank line separator
    
    # 5. Add RAG context if available and appropriate
    if rag_context and risk_level in ["LOW_RISK", "MODERATE_RISK"]:
        prompt_parts.append(
            f"[Retrieved Context - Use this to inform your response naturally, "
            f"without citing sources or using bullet points]\n{rag_context}\n"
        )
    
    # 6. Add latest user message and prompt for assistant
    prompt_parts.append(f"User: {latest_user_message}\n\nAssistant:")
    
    return "\n".join(prompt_parts)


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
            "  2. Provide emergency helpline (Kenya 1190)\n"
            "  3. Encourage immediate professional help\n"
            "- Keep response to 3-5 sentences maximum"
        )
    elif risk_level == "MODERATE_RISK":
        prompt += (
            "\n\n**MODERATE RISK:**\n"
            "- Balance empathy with gentle guidance\n"
            "- Acknowledge distress without alarm\n"
            "- Suggest coping strategies from RAG context if available\n"
            "- Mention professional support options calmly\n"
            "- 3-5 sentences maximum"
        )
    else:  # LOW_RISK
        prompt += (
            "\n\n**STANDARD SUPPORT (LOW_RISK):**\n"
            "- Warm, conversational tone\n"
            "- Use conversation history for context (but NEVER repeat user's exact words)\n"
            "- Integrate RAG context naturally\n"
            "- 3-5 sentences maximum\n"
            "- One gentle follow-up question if appropriate"
        )
    
    return prompt


def format_rag_context_for_prompt(passages: List[str]) -> str:
    """
    Format RAG passages into a clean context string for prompt injection.
    
    Args:
        passages: List of retrieved RAG passages
        
    Returns:
        Formatted context string
    """
    if not passages:
        return ""
    
    # Remove duplicates while preserving order
    seen = set()
    unique_passages = []
    for p in passages:
        if p and p not in seen:
            seen.add(p)
            unique_passages.append(p)
    
    if not unique_passages:
        return ""
    
    # Format as numbered context items
    formatted = ["Retrieved Information:"]
    for i, passage in enumerate(unique_passages[:3], 1):  # Limit to top 3
        # Clean up passage (remove extra whitespace)
        clean_passage = " ".join(passage.split())
        formatted.append(f"{i}. {clean_passage}")
    
    return "\n".join(formatted)


def get_conversation_summary(session_id: str, limit: int = 5) -> str:
    """
    Get a brief summary of recent conversation for context (synchronous helper).
    
    Args:
        session_id: Session identifier
        limit: Number of recent turns to summarize
        
    Returns:
        Brief summary string or empty if no history
    """
    try:
        import asyncio
        history = asyncio.run(get_recent_interactions(session_id, limit=limit))
        if not history:
            return ""
        
        summary_parts = []
        for turn in history[-3:]:  # Last 3 turns max
            user_msg = turn.get("user_message", "")
            if user_msg:
                # Truncate to first 50 chars
                truncated = user_msg[:50] + "..." if len(user_msg) > 50 else user_msg
                summary_parts.append(f"- User mentioned: {truncated}")
        
        return "\n".join(summary_parts) if summary_parts else ""
    except Exception:
        return ""
