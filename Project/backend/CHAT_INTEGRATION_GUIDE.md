# Chat Service Integration Guide

## Overview

This guide shows how to integrate the new RAG system with `backend/app/services/chat_service.py` to provide contextual, evidence-based responses with follow-up questions.

## Integration Steps

### Step 1: Update Import

Replace the old RAG import:
```python
# OLD
from backend.app.rag.search import query_knowledge_base

# NEW
from ..rag.search import query_knowledge_base
```

### Step 2: Update RAG Query Call

The new `query_knowledge_base()` has more parameters:

```python
# OLD
rag_results = await query_knowledge_base(query=message, k=3)

# NEW - Basic (same behavior as before)
rag_results = await query_knowledge_base(
    query=message,
    language=language,  # "en", "sw", or "ki"
    k=3
)

# NEW - Advanced with filtering
rag_results = await query_knowledge_base(
    query=message,
    language=language,
    k=5,
    topic="anxiety",      # Optional: filter by topic
    stage="pregnancy",    # Optional: filter by stage
    min_quality=0.7       # Optional: only high-quality sources
)
```

### Step 3: Detect Query Intent for Filtering

Add a simple intent detector to choose appropriate filters:

```python
def detect_query_intent(message: str) -> dict:
    """Detect topic and stage from user message for RAG filtering."""
    message_lower = message.lower()
    
    # Detect topic
    topic = None
    if any(word in message_lower for word in ["anxious", "anxiety", "worried", "fear"]):
        topic = "anxiety"
    elif any(word in message_lower for word in ["depressed", "depression", "sad", "hopeless"]):
        topic = "depression"
    elif any(word in message_lower for word in ["breastfeed", "nursing", "lactation", "milk"]):
        topic = "breastfeeding"
    elif any(word in message_lower for word in ["baby sick", "baby health", "infant"]):
        topic = "baby_health"
    elif any(word in message_lower for word in ["emergency", "danger", "bleeding", "severe pain"]):
        topic = "danger_signs"
    
    # Detect stage
    stage = None
    if any(word in message_lower for word in ["pregnant", "pregnancy", "prenatal"]):
        stage = "pregnancy"
    elif any(word in message_lower for word in ["postpartum", "after birth", "new mom"]):
        stage = "postpartum"
    elif any(word in message_lower for word in ["newborn", "baby", "infant"]):
        stage = "newborn"
    
    return {"topic": topic, "stage": stage}
```

### Step 4: Build Natural Response

Update the response builder to use quality-ranked results:

```python
def build_natural_response(rag_results: List[Dict], language: str) -> str:
    """Build a natural, conversational response from RAG results.
    
    Uses quality scores to prioritize WHO/CDC/NHS sources.
    """
    if not rag_results:
        return None
    
    # Take top 2-3 high-quality chunks
    top_chunks = [
        r for r in rag_results[:3]
        if r.get("quality_label") == "high" or r.get("quality_score", 0) >= 0.6
    ]
    
    if not top_chunks:
        top_chunks = rag_results[:2]  # Fallback to top 2 regardless of quality
    
    # Build natural response (combine key points)
    response_parts = []
    for chunk in top_chunks:
        content = chunk.get("content", "")
        # Take first 2-3 sentences
        sentences = content.split(". ")[:3]
        response_parts.append(". ".join(sentences))
    
    natural_response = " ".join(response_parts)
    
    # Add gentle source attribution without being verbose
    sources = set()
    for chunk in top_chunks:
        source_name = chunk.get("source", "")
        if "who" in source_name.lower():
            sources.add("WHO")
        elif "cdc" in source_name.lower():
            sources.add("CDC")
        elif "nhs" in source_name.lower():
            sources.add("NHS")
        elif "unicef" in source_name.lower():
            sources.add("UNICEF")
    
    if sources:
        source_text = {
            "en": f" (Sources: {', '.join(sources)})",
            "sw": f" (Vyanzo: {', '.join(sources)})",
            "ki": f" (Mahiũ: {', '.join(sources)})"
        }.get(language, f" (Sources: {', '.join(sources)})")
        natural_response += source_text
    
    return natural_response
```

### Step 5: Add Contextual Follow-up Questions

Create multilingual follow-up question generator:

```python
def generate_contextual_followup(
    query: str,
    rag_results: List[Dict],
    language: str
) -> List[str]:
    """Generate 1-2 contextual follow-up questions based on query and results.
    
    Returns list of follow-up questions in the specified language.
    """
    if not rag_results:
        return []
    
    # Extract topic and stage from results
    topics = set()
    stages = set()
    severities = set()
    
    for result in rag_results[:3]:
        chunk_topics = result.get("topic", [])
        if isinstance(chunk_topics, str):
            topics.add(chunk_topics)
        else:
            topics.update(chunk_topics)
        
        stages.add(result.get("stage", "multi"))
        severities.add(result.get("severity", "info"))
    
    followups = []
    
    # Topic-specific follow-ups
    if "anxiety" in topics:
        followups.extend({
            "en": [
                "Have you noticed if the anxiety is related to specific concerns?",
                "Do you have family or friends you've been able to talk with about this?"
            ],
            "sw": [
                "Je, umeona kama wasiwasi unahusiana na mambo maalum?",
                "Una familia au marafiki ambao umeweza kuzungumza nao kuhusu hili?"
            ],
            "ki": [
                "Nĩwonete kana mĩhangʼo ĩrehagĩrĩrwo nĩ maũndũ mamwe?",
                "Ũrĩ na andũ a mũciĩ kana arata ũhotaga kwaria nao ũhoro-inĩ ũcio?"
            ]
        }.get(language, []))
    
    elif "depression" in topics:
        followups.extend({
            "en": [
                "How long have you been feeling this way?",
                "Have you been able to sleep and eat regularly?"
            ],
            "sw": [
                "Umekuwa ukihisi hivi kwa muda gani?",
                "Je, umekuwa unaweza kulala na kula kwa kawaida?"
            ],
            "ki": [
                "Wĩ nĩũkoretwo ũiguaga ũguo ihinda rĩrĩkũ?",
                "Nĩũhotaga kũrara na kũrĩa wega?"
            ]
        }.get(language, []))
    
    elif "breastfeeding" in topics:
        followups.extend({
            "en": [
                "Is your baby latching on well?",
                "Are you experiencing any pain while breastfeeding?"
            ],
            "sw": [
                "Je, mtoto wako ananyonya vizuri?",
                "Je, unahisi maumivu wakati wa kunyonyesha?"
            ],
            "ki": [
                "Kaana gaku nĩkanyuuaga wega?",
                "Nĩũiguaga ruo rĩrĩa ũkũnyuithia?"
            ]
        }.get(language, []))
    
    elif "baby_health" in topics:
        followups.extend({
            "en": [
                "How old is your baby?",
                "What symptoms have you noticed?"
            ],
            "sw": [
                "Mtoto wako ana umri gani?",
                "Ni dalili gani umeziona?"
            ],
            "ki": [
                "Kaana gaku karĩ na mĩaka mĩigana?",
                "Nĩ mĩhianĩre ĩrĩkũ wonete?"
            ]
        }.get(language, []))
    
    # Default follow-ups if no specific topic matched
    if not followups:
        followups = {
            "en": [
                "Can you tell me more about your situation?",
                "How have you been feeling overall?"
            ],
            "sw": [
                "Je, unaweza kuniambia zaidi kuhusu hali yako?",
                "Umekuwa ukijisikiaje kwa ujumla?"
            ],
            "ki": [
                "Wahota kũheana ũhoro mũingĩ wa ũria ũhaana?",
                "Wĩ ũkoretwo ũiguaga atĩa?"
            ]
        }.get(language, [])
    
    # Return 1-2 random follow-ups
    import random
    return random.sample(followups, min(2, len(followups)))
```

### Step 6: Update Chat Response Generation

Integrate all components into the main chat function:

```python
async def generate_structured_chat_response(
    user_id: str,
    message: str,
    language: str = "en",
    category: Optional[str] = None
) -> Dict:
    """Generate chat response with RAG integration and follow-up questions."""
    
    # Step 1: Risk assessment (existing code)
    risk_level = assess_risk_level(message)
    
    # Step 2: HIGH_RISK bypass (existing safety-first logic)
    if risk_level == "HIGH_RISK":
        # Use existing crisis response logic
        return {
            "response": get_crisis_response(language),
            "category": "Crisis",
            "risk_level": "HIGH_RISK",
            "follow_up_questions": []  # No follow-ups for crisis
        }
    
    # Step 3: For Support/Information categories, use RAG
    if category in ["Support", "Information", None]:
        # Detect intent for filtering
        intent = detect_query_intent(message)
        
        # Query RAG with filters
        rag_results = await query_knowledge_base(
            query=message,
            language=language,
            k=5,
            topic=intent.get("topic"),
            stage=intent.get("stage"),
            min_quality=0.5  # Accept medium+ quality
        )
        
        # Build natural response
        if rag_results:
            natural_response = build_natural_response(rag_results, language)
            followup_questions = generate_contextual_followup(message, rag_results, language)
            
            return {
                "response": natural_response,
                "category": category or "Information",
                "risk_level": risk_level,
                "follow_up_questions": followup_questions,
                "sources": [
                    {
                        "title": r.get("source"),
                        "quality": r.get("quality_label"),
                        "topic": r.get("topic")
                    }
                    for r in rag_results[:3]
                ]
            }
    
    # Step 4: Fallback to existing LLM/template logic
    # (existing code for when RAG doesn't apply)
    return {
        "response": generate_template_response(message, language),
        "category": category or "General",
        "risk_level": risk_level,
        "follow_up_questions": []
    }
```

## Testing the Integration

### Test 1: Basic Query
```python
response = await generate_structured_chat_response(
    user_id="test_user",
    message="I feel anxious about my pregnancy",
    language="en"
)

# Expected:
# - response: Natural text from high-quality sources (WHO, CDC, NHS)
# - category: "Support"
# - follow_up_questions: ["Have you noticed if...", "Do you have family..."]
# - sources: [{"title": "who_mental_health", "quality": "high", ...}]
```

### Test 2: Crisis Query (Should Bypass RAG)
```python
response = await generate_structured_chat_response(
    user_id="test_user",
    message="I want to hurt myself",
    language="en"
)

# Expected:
# - response: Crisis hotline information
# - category: "Crisis"
# - risk_level: "HIGH_RISK"
# - follow_up_questions: []  (no follow-ups for crisis)
```

### Test 3: Multi-language
```python
response = await generate_structured_chat_response(
    user_id="test_user",
    message="Ninasikia hofu kuhusu uja uzito wangu",
    language="sw"
)

# Expected:
# - Swahili follow-up questions
# - Falls back to English index if sw not available
```

## Performance Optimization

### Cache Loaded Indexes
Add module-level caching to avoid reloading indexes on every request:

```python
# At module level
_rag_ready = False

async def ensure_rag_ready():
    """Ensure RAG indexes are loaded (call on startup)."""
    global _rag_ready
    if not _rag_ready:
        from ..rag.search import load_index
        load_index("en")  # Preload English
        _rag_ready = True
```

Then in `main.py` startup:
```python
@app.on_event("startup")
async def startup_event():
    # ... existing startup code ...
    await ensure_rag_ready()
```

## Monitoring & Logging

Add logging for RAG performance:

```python
import time

start_time = time.time()
rag_results = await query_knowledge_base(...)
rag_time = time.time() - start_time

logger.info(
    f"[RAG] query='{message[:50]}...' "
    f"results={len(rag_results)} "
    f"time={rag_time:.3f}s "
    f"top_quality={rag_results[0].get('quality_label') if rag_results else 'N/A'}"
)
```

## Configuration

Add to `backend/app/core/config.py`:

```python
class Settings(BaseSettings):
    # ... existing settings ...
    
    # RAG settings
    rag_enabled: bool = True
    rag_min_quality: float = 0.5
    rag_max_results: int = 5
    rag_cache_enabled: bool = True
```

## Rollback Plan

If issues occur, you can disable RAG without breaking the app:

```python
# In chat_service.py
RAG_ENABLED = settings.rag_enabled  # Default: True

if RAG_ENABLED and category in ["Support", "Information"]:
    # Use RAG
else:
    # Use existing template logic
```

## Next Steps

1. ✅ Build the index: `python -m backend.app.rag.test_build_index`
2. ⬜ Implement the integration in `chat_service.py`
3. ⬜ Test with sample queries
4. ⬜ Monitor performance in production
5. ⬜ Iterate on follow-up question templates

## Summary

This integration:
- ✅ Preserves existing safety features (crisis bypass)
- ✅ Adds evidence-based responses from trusted sources
- ✅ Provides contextual follow-up questions
- ✅ Filters results by topic/stage for relevance
- ✅ Prioritizes high-quality sources (WHO/CDC/NHS)
- ✅ Supports multi-language with fallback
- ✅ Can be toggled on/off via config
