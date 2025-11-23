"""Retrieval-augmented response generation."""

from __future__ import annotations

import asyncio
from datetime import datetime
from pathlib import Path
import re
from typing import Iterable, List, Optional, Sequence, Tuple

from huggingface_hub import HfApi
from loguru import logger
from transformers import Pipeline, pipeline

from ..core.config import settings
from ..db.mongo import get_collection
from ..i18n import ensure_language_code, translate_phrase
from ..rag.index_store import search


def _load_verified_guidance() -> str:
    documents_dir = Path(settings.data_dir) / "documents"
    guidance_file = documents_dir / "who_mental_health_postnatal_overview.txt"
    if not guidance_file.exists():
        return ""

    try:
        overview = guidance_file.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeDecodeError) as exc:
        logger.debug("Unable to read WHO guidance file: %s", exc)
        return ""

    if not overview:
        return ""

    sentences = re.split(r"(?<=[.!?])\s+", overview)
    return " ".join(sentences[:2]).strip()


WHO_SNIPPET = _load_verified_guidance()

POSITIVE_INTENTS = {"sharing_positive", "sharing_strength"}
SADNESS_KEYWORDS = {
    "sad",
    "sadness",
    "stressed",
    "stress",
    "anxious",
    "anxiety",
    "overwhelmed",
    "depressed",
    "depressing",
    "am sick",
    "sick",
    "ill",
    "hurt",
    "exhausted",
    "tired",
}
FALLBACK_INTRO = "I'm really glad you reached out. Let's take a breath and explore this together."
CLINICAL_ALERT_LINE = (
    "If any of these signs appear or you feel unsafe, please contact a doctor, emergency number, "
    "or trusted helpline right away."
)
MAX_TIPS = 4

# Patterns to remove from RAG text
SANITIZE_PATTERNS = [
    "next review due",
    "latest version last updated",
    "peer reviewed by",
    "ask, share, connect",
    "browse discussions",
    "google scholar",
    "pubmed",
    "doi",
    "©",
    "copyright",
    "forum",
    "sources:",
    "mrcgp",
    "http://",
    "https://",
    "www.",
    "next review",
    "last updated by dr",
    "dr. ",
    "professor ",
    # MamiCare prohibited phrases
    "thanks for sharing",
    "thank you for sharing",
    "thank you for opening up",
    "you mentioned",
    "you said",
    "you told me",
    "earlier you",
    "you shared",
]

EMPATHY_SENTIMENT_LINES = {
    "sad": "I hear you—that heaviness is real.",
    "fearful": "That sounds really difficult.",
    "angry": "It's okay to feel frustrated when things are hard.",
    "joy": "I love hearing these brighter moments.",
    "positive": "That's wonderful to hear.",
    "neutral": "",  # No generic empathy for neutral
}

INTENT_EMPATHY_OVERRIDES = {
    "expressing_overwhelm": "That sounds really exhausting. Let's slow things down together.",
    "seeking_practical_support": "You're doing so much; let's find a few practical steps that feel doable.",
    "seeking_medical_support": "I hear your concern—let's walk through safe options together.",
    "sharing_positive": "It's lovely to celebrate this with you.",
    "sharing_strength": "Your strength really shines through here.",
    "expressing_distress": "I'm really sorry things feel this intense. You’re not alone in this.",
}

_empathy_pipeline: Optional[Pipeline] = None
_empathy_model_candidates: List[str] = []


def _should_skip_metadata(
    metadata: dict,
    intent: str | None,
    sentiment: str | None,
    risk_level: str | None,
) -> bool:
    content = metadata.get("content", "")
    source = metadata.get("source", "")
    lowered = content.lower()
    source_lower = source.lower()

    if risk_level in {"HIGH_RISK"}:
        if "positive_moments" in source_lower or "celebrating" in lowered or "joyful" in lowered:
            return True
        return False

    if risk_level in {"MODERATE_RISK"}:
        if "positive_moments" in source_lower or "celebrating" in lowered:
            return True

    if sentiment in {"positive", "joyful"} or (intent and intent in POSITIVE_INTENTS):
        if "warning signs" in lowered or "emergency" in lowered:
            return True

    if intent == "seeking_practical_support":
        if "practical" not in lowered and "support" not in lowered and "task" not in lowered:
            return False
    return False


def _unique_by_source(
    candidates: Sequence[Tuple[float, dict]],
    limit: int,
) -> List[dict]:
    chosen: List[dict] = []
    seen_sources: set[str] = set()
    for _, metadata in candidates:
        source = metadata.get("source", "")
        if source in seen_sources:
            continue
        seen_sources.add(source)
        chosen.append(metadata)
        if len(chosen) >= limit:
            break
    return chosen


def _condense_passage(text: str, limit: int = 280) -> str:
    normalized = re.sub(r"\s+", " ", text).strip()
    if len(normalized) <= limit:
        return normalized

    sentences = re.split(r"(?<=[.!?])\s+", normalized)
    condensed = ""
    for sentence in sentences:
        candidate = f"{condensed} {sentence}".strip()
        if not candidate:
            continue
        if len(candidate) > limit:
            break
        condensed = candidate

    if not condensed:
        condensed = normalized[:limit].rsplit(" ", 1)[0]
    return f"{condensed.strip()}..."


def sanitize_rag_text(text: str) -> str:
    """Remove citations, metadata, and unwanted content from RAG text.
    
    Removes:
    - Review dates and version info
    - Citations (DOIs, PubMed, Google Scholar)
    - Forum/website promos
    - URLs and copyright notices
    - Medical credentials and author names
    
    CRITICAL SAFETY: Filters out crisis content that should never appear in RAG.
    """
    if not text:
        return ""
    
    # CRITICAL SAFETY GUARD: Block any crisis/bereavement content from RAG
    crisis_keywords = [
        "kid is dead", "child is dead", "baby died", "baby is dead",
        "want to die", "kill myself", "end my life", "suicide",
        "hurt myself", "harm myself", "want to hurt"
    ]
    text_lower = text.lower()
    for keyword in crisis_keywords:
        if keyword in text_lower:
            # Return empty - this content should NEVER appear in RAG responses
            return ""
    
    lines = text.split("\n")
    cleaned_lines = []
    
    for line in lines:
        line_lower = line.lower()
        
        # Skip lines containing any sanitize patterns
        skip_line = False
        for pattern in SANITIZE_PATTERNS:
            if pattern in line_lower:
                skip_line = True
                break
        
        if skip_line:
            continue
        
        # Skip lines that look like citations or metadata
        if re.match(r"^\d{1,2}\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)", line):
            continue
        if "|" in line and ("updated" in line_lower or "review" in line_lower):
            continue
        
        cleaned_lines.append(line)
    
    # Join and clean up spacing
    result = " ".join(cleaned_lines)
    result = re.sub(r"\s+", " ", result)
    result = re.sub(r"\s*\.\s*\.\s*\.", ".", result)  # Remove ellipsis artifacts
    result = re.sub(r"[\s.]+$", ".", result)  # Clean trailing spaces/dots
    
    # CRITICAL: Remove prohibited phrases (case-insensitive)
    # These violate MamiCare conversation guidelines
    prohibited_phrases = [
        r"thanks?\s+for\s+sharing(\s+that(\s+with\s+me)?)?",
        r"thank\s+you\s+for\s+(sharing|opening\s+up)",
        r"you\s+(mentioned|said|told\s+me|shared)",
        r"earlier\s+you",
    ]
    for pattern in prohibited_phrases:
        result = re.sub(pattern, "", result, flags=re.IGNORECASE)
    
    # Remove empathy phrases from RAG text (we add our own empathy line separately)
    # This prevents duplication like "I hear you. I hear you—that heaviness is real."
    # Use literal strings first for exact matches
    result = result.replace("I hear you—that heaviness is real.", "")
    result = result.replace("I hear you-that heaviness is real.", "")  # ASCII dash variant
    result = result.replace("That sounds really difficult.", "")
    result = result.replace("That sounds difficult.", "")
    
    # Then use patterns for variations
    empathy_patterns = [
        r"I\s+hear\s+you[\s—\-,:.;]+[^.]{0,50}\.",  # Broader "I hear you..." pattern
        r"I'm\s+here(\s+for\s+you)?[,\.]?\s*",
        r"What\s+you're\s+feeling\s+is\s+(real|valid)[,\.]?\s*",
    ]
    for pattern in empathy_patterns:
        result = re.sub(pattern, "", result, flags=re.IGNORECASE)
    
    # Clean up any double spaces or orphaned punctuation
    result = re.sub(r"\s+", " ", result)
    result = re.sub(r"\s*\.\s*", ". ", result)
    result = re.sub(r"^\.\s*", "", result)  # Remove leading dots
    
    return result.strip()


def deduplicate_bullets(lines: List[str]) -> List[str]:
    seen: set[str] = set()
    deduped: List[str] = []
    for line in lines:
        cleaned = line.strip()
        if not cleaned:
            continue
        key = re.sub(r"[^a-z0-9]+", " ", cleaned.lower()).strip()
        if not key or key in seen:
            continue
        seen.add(key)
        deduped.append(cleaned)
    return deduped


def _tips_from_passages(passages: List[str]) -> List[str]:
    tips: List[str] = []
    for passage in passages:
        # Sanitize passage FIRST to remove prohibited/empathy phrases
        passage = sanitize_rag_text(passage)
        if not passage:
            continue
        
        cleaned = re.sub(r"^[\-\u2022�?�\s]+", "", passage.strip())
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        if not cleaned:
            continue
        if not cleaned.endswith("."):
            cleaned = f"{cleaned}."
        tips.append(cleaned)
        if len(tips) >= MAX_TIPS * 2:
            break
    return deduplicate_bullets(tips)[:MAX_TIPS]


def _select_empathy_line(intent: str | None, sentiment: str | None) -> str:
    if intent and intent in INTENT_EMPATHY_OVERRIDES:
        return INTENT_EMPATHY_OVERRIDES[intent]
    if sentiment:
        lowered = sentiment.lower()
        if lowered in EMPATHY_SENTIMENT_LINES:
            return EMPATHY_SENTIMENT_LINES[lowered]
    return "It makes sense that you're feeling this way. Let's take the next step together."


def get_supportive_answer(
    query: str,
    language: str,
    *,
    intent: str | None = None,
    sentiment: str | None = None,
    risk_level: str | None = None,
    exclude_contents: Iterable[str] | None = None,
    top_k: int = 3,
) -> Tuple[str, List[str], List[str]]:
    lang = ensure_language_code(language)
    # Optimized: reduced search window for faster results
    results = search(query, language=lang, top_k=top_k + 1)
    if not results:
        return translate_phrase("rag_missing", lang), [], []

    exclude_lower = {content.lower() for content in (exclude_contents or [])}

    filtered = []
    for distance, metadata in results:
        content_lower = metadata["content"].lower()
        if content_lower in exclude_lower:
            continue
        if _should_skip_metadata(metadata, intent, sentiment, risk_level):
            continue
        filtered.append((distance, metadata))

    if not filtered:
        filtered = [
            (distance, metadata)
            for distance, metadata in results
            if metadata["content"].lower() not in exclude_lower
        ] or results

    selected_metadata = _unique_by_source(filtered, top_k)
    if not selected_metadata:
        selected_metadata = [metadata for _, metadata in filtered[:top_k]]

    # Sanitize passages before processing
    passages: List[str] = [sanitize_rag_text(metadata["content"]) for metadata in selected_metadata]
    passages = [p for p in passages if p]  # Remove empty results
    
    summaries: List[str] = [_condense_passage(content) for content in passages]
    sources: List[str] = []  # v3.0: Never expose sources

    allow_positive_intro = (
        (sentiment == "positive" or intent in POSITIVE_INTENTS)
        and risk_level not in {"HIGH_RISK", "MODERATE_RISK"}
    )

    intro_key = "rag_positive_intro" if allow_positive_intro else "rag_intro"
    intro = translate_phrase(intro_key, lang)

    bullet_lines = [f"- {summary}" for summary in summaries[:2] if summary]
    combined = "\n".join(bullet_lines) if bullet_lines else "\n\n".join(summaries[:2])

    outro = None
    if allow_positive_intro:
        outro = translate_phrase("rag_positive_outro", lang)

    segments = [segment for segment in (intro, combined, outro) if segment]

    reply = "\n\n".join(segments)
    return sanitize_rag_text(reply), sources, passages[:top_k]


def _normalize_user_text(user_text: str) -> str:
    return re.sub(r"\s+", " ", (user_text or "").strip()).lower()


async def _fetch_cached_reply(normalized_text: str, language: str) -> dict | None:
    collection = get_collection("enriched_responses")
    return await collection.find_one({"normalized_text": normalized_text, "language": language})


async def _store_cached_reply(
    normalized_text: str,
    language: str,
    reply_text: str,
    sources: List[str],
    passages: List[str],
) -> None:
    collection = get_collection("enriched_responses")
    payload = {
        "normalized_text": normalized_text,
        "language": language,
        "reply": reply_text,
        "sources": list(sources),
        "passages": list(passages),
        "updated_at": datetime.utcnow(),
    }
    await collection.update_one(
        {"normalized_text": normalized_text, "language": language},
        {"$set": payload, "$setOnInsert": {"created_at": datetime.utcnow()}},
        upsert=True,
    )


def _user_triggers_sadness(user_text: str) -> bool:
    normalized = user_text.lower()
    return any(keyword in normalized for keyword in SADNESS_KEYWORDS)


def _discover_alternative_models(limit: int = 3) -> List[str]:
    try:
        api = HfApi()
        models = api.list_models(filter="pipeline_tag:conversational", sort="downloads", limit=limit * 4)
    except Exception as exc:
        logger.debug("Unable to query Hugging Face for empathy models: %s", exc)
        return []

    candidates: List[str] = []
    for model in models:
        identifier = model.modelId.lower()
        if any(term in identifier for term in ("empathy", "maternal", "care", "support")):
            candidates.append(model.modelId)
        if len(candidates) >= limit:
            break
    return candidates


def _get_empathy_model_candidates() -> List[str]:
    if _empathy_model_candidates:
        return _empathy_model_candidates
    base_candidates = [settings.empathy_model_name]
    base_candidates.extend(_discover_alternative_models())
    seen: set[str] = set()
    for candidate in base_candidates:
        if candidate and candidate not in seen:
            _empathy_model_candidates.append(candidate)
            seen.add(candidate)
    return _empathy_model_candidates


def _acquire_empathy_pipeline() -> Optional[Pipeline]:
    global _empathy_pipeline
    if _empathy_pipeline is not None:
        return _empathy_pipeline
    for model_name in _get_empathy_model_candidates():
        try:
            _empathy_pipeline = pipeline(
                "text-generation",
                model=model_name,
                framework="pt",
                device=-1,
                max_new_tokens=settings.empathy_max_new_tokens,
                return_full_text=False,
                do_sample=True,
                top_p=0.9,
                temperature=0.75,
            )
            return _empathy_pipeline
        except Exception as exc:
            logger.debug("Unable to load empathy model %s: %s", model_name, exc)
            _empathy_pipeline = None
    return None


def _compose_empathy_prompt(user_text: str, reply_text: str, language: str) -> str:
    trimmed_reply = reply_text.strip()
    trimmed_user = user_text.strip()
    if len(trimmed_reply) > 400:
        trimmed_reply = f"{trimmed_reply[:400].rsplit(' ', 1)[0]}..."
    if len(trimmed_user) > 240:
        trimmed_user = f"{trimmed_user[:240].rsplit(' ', 1)[0]}..."
    return (
        f"You are an empathetic maternal mental health assistant responding in {language}. "
        f"The user said: \"{trimmed_user}\". "
        f"Please rephrase the factual guidance: \"{trimmed_reply}\" so it feels warm, conversational, and natural."
    )


async def _rewrite_with_empathy_model(user_text: str, reply_text: str, language: str) -> str | None:
    if not reply_text or language != "en":
        return None
    pipeline_runner = _acquire_empathy_pipeline()
    if pipeline_runner is None:
        return None

    prompt = _compose_empathy_prompt(user_text, reply_text, language)
    try:
        generated = await asyncio.to_thread(pipeline_runner, prompt)
    except Exception as exc:
        logger.debug("Empathy pipeline failed: %s", exc)
        return None

    if isinstance(generated, list) and generated:
        candidate = generated[0]
        text = candidate.get("generated_text") or candidate.get("text") or ""
    elif isinstance(generated, dict):
        text = generated.get("generated_text") or generated.get("text") or ""
    else:
        text = str(generated)

    return text.strip() or None


async def _compose_empathic_message(
    user_text: str,
    reply_text: str,
    language: str,
    *,
    tips: List[str],
    intent: str | None,
    sentiment: str | None,
    risk_level: str | None,
    session_id: str | None = None,
) -> str:
    """Compose a warm, conversational response following MamiCare guidelines.
    
    NEW: Optionally uses conversation history for better context awareness.
    
    Guidelines:
    - 3-5 sentences maximum
    - Validate feelings first
    - Provide gentle guidance (no bullet points - conversational flow)
    - NO "Thank you for opening up" or "You mentioned..."
    - NO repeating user's message back to them
    - Keep warm, human, present
    - Use conversation history for context (if available) but never echo
    
    Structure:
    1. Validation/empathy (1 sentence)
    2. Gentle guidance from RAG (2-3 sentences)
    3. Optional soft warning for moderate/high risk (1 sentence)
    """
    empathy_line = _select_empathy_line(intent, sentiment)
    sadness_triggered = _user_triggers_sadness(user_text)

    segments: List[str] = []
    
    # Add empathy for distressing situations (but keep it brief)
    if empathy_line and (sadness_triggered or risk_level in {"MODERATE_RISK", "HIGH_RISK"}):
        segments.append(empathy_line)

    # Convert tips to conversational sentences (NOT bullet points)
    if tips:
        # Take top 2-3 tips and make them conversational
        conversational_guidance = ". ".join(tips[:3])
        if conversational_guidance:
            segments.append(conversational_guidance + ".")
    elif reply_text:
        # If no tips, use sanitized RAG text as fallback
        sanitized = sanitize_rag_text(reply_text)
        if sanitized:
            # Limit to 2-3 sentences
            sentences = sanitized.split(". ")
            limited = ". ".join(sentences[:3])
            if limited and not limited.endswith("."):
                limited += "."
            segments.append(limited)

    # Add soft warning for moderate/high risk (no emoji, gentle tone)
    if risk_level in {"MODERATE_RISK", "HIGH_RISK"}:
        warning_phrases = {
            "en": "If things feel too heavy, please reach out to a healthcare provider or someone you trust.",
            "sw": "Ikiwa mambo yanazidi kuwa mazito, tafadhali wasiliana na mtaalamu wa afya au mtu unayemwamini.",
            "ki": "Ũngĩona atĩ ũhoro nĩ mũrĩtu mũno, thaayũ ũgerere mũtaari wa ũgima kana mũndũ waku wa kĩru.",
        }
        segments.append(warning_phrases.get(language, warning_phrases["en"]))

    # Fallback if nothing generated
    if not segments:
        fallback_phrases = {
            "en": "I'm here to support you. Could you tell me more about what you're experiencing?",
            "sw": "Niko hapa kukusaidia. Je, unaweza kunieleza zaidi juu ya unachohisi?",
            "ki": "Ndĩ haha gũkũteithia. Nĩũngĩhota kũnjĩra ũhoro ũrĩa ũracĩra?",
        }
        segments.append(fallback_phrases.get(language, fallback_phrases["en"]))
    
    # Join with spaces (conversational flow, not bullet points)
    return " ".join(segment for segment in segments if segment)


async def generate_empathetic_reply(
    user_text: str,
    language: str = "en",
    *,
    intent: str | None = None,
    sentiment: str | None = None,
    risk_level: str | None = None,
    exclude_contents: Iterable[str] | None = None,
    top_k: int = 3,
    session_id: str | None = None,
) -> Tuple[str, List[str], List[str]]:
    lang = ensure_language_code(language)
    normalized_text = _normalize_user_text(user_text)
    cached = None
    if normalized_text:
        cached = await _fetch_cached_reply(normalized_text, lang)
    if cached and cached.get("reply"):
        return cached["reply"], cached.get("sources", []), cached.get("passages", [])

    reply_text, sources, passages = get_supportive_answer(
        user_text,
        language=lang,
        intent=intent,
        sentiment=sentiment,
        risk_level=risk_level,
        exclude_contents=exclude_contents,
        top_k=top_k,
    )

    tips = _tips_from_passages(passages)
    final_reply = await _compose_empathic_message(
        user_text,
        reply_text,
        lang,
        tips=tips,
        intent=intent,
        sentiment=sentiment,
        risk_level=risk_level,
        session_id=session_id,
    )
    
    # Clean up encoding issues (Â characters from malformed unicode)
    if final_reply:
        final_reply = final_reply.replace('\u00c2', ' ').replace('Â', ' ')
    
    if normalized_text:
        await _store_cached_reply(normalized_text, lang, final_reply, sources, passages)

    return final_reply, sources, passages
