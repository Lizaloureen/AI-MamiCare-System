# MamiCare Conversation Engine Improvements

## Summary of Changes

This document outlines the comprehensive improvements made to the MamiCare conversation engine to create **warm, supportive, context-aware responses** for Kenyan mothers.

---

## 1. Response Style Transformation

### Before
- Long, clinical explanations
- Repetitive patterns like "Earlier you said..."
- Generic chatbot disclaimers
- Overwhelming symptom lists
- Medical jargon

### After
✅ **Warm, maternal-support tone**
- Short paragraphs (3-5 max)
- Validating emotions before suggestions
- Real-mother voice, not clinical
- No lecturing or overwhelm

**Example transformation:**

**Before:** "I cannot diagnose your condition, but based on what you've described, headaches can be caused by various factors including stress, dehydration, and fatigue. Here are some things to consider: 1) Drink water 2) Rest 3) Monitor symptoms..."

**After:** "Thanks for sharing that with me. When you're tired or overstimulated, your body responds. A few minutes in a quiet space, some sips of water, or a warm cloth on your neck can help. How intense does it feel right now?"

---

## 2. Enhanced Context Memory System

### New File: `context_memory_service.py` (Enhanced)

**What it tracks (short-term only, expires after 8 messages):**

✅ **Emotional tone**: sad, anxious, tired, lonely, overwhelmed
✅ **Stress themes**: crying_baby, exhaustion, isolation, relationship_stress
✅ **Physical complaints**: Only mild, non-emergency (headache, fatigue, back pain)
✅ **Postpartum period**: Boolean flag
✅ **Support system**: Boolean flag

**What it NEVER stores:**
❌ Medical diagnoses
❌ Personal identifiers
❌ Crisis content
❌ Sensitive data

**Key methods:**
```python
ContextMemoryService.get_context_summary(session_id)
# Returns context hints for shaping responses WITHOUT restating past messages

ContextMemoryService.should_vary_response(session_id, intent)
# Detects repetition and signals need for varied responses
```

---

## 3. Improved Response Templates

### New File: `improved_templates.py`

**Key functions:**

#### `get_improved_greeting(language)`
Warm welcome without overwhelming:
```
"Hi, I'm MamiCare. I'm glad you reached out today. 💛
How are you feeling right now?"
```

#### `get_improved_crisis_template(language)`
Soft escalation without panic:
```
"I'm really concerned about you. Please reach out for help right now.

**Kenya Crisis Helpline: 1190** (Befrienders Kenya, 24-hour free support)

If you're in immediate danger, go to the nearest hospital.

I'm with you as you decide what to do. You don't have to face this alone."
```

#### `compose_gentle_symptom_response(symptom, context, language)`
Context-aware physical symptom responses:

**For headache (with exhaustion context):**
```
"Thanks for sharing. When you're tired or overstimulated, your body responds.

A few minutes in a quiet space, some sips of water, or a warm cloth on your neck can help.

How intense does it feel right now?"
```

**NO red flag lists** unless truly needed.

#### `compose_warm_empathetic_reply(feeling, context, suggestions, language)`
Emotional support pattern:
1. Validate + normalize
2. 1-2 gentle suggestions
3. ONE relevant follow-up question

**Example:**
```
"Thanks for sharing that with me. Caring for yourself while caring for a baby is a lot.

• Rest when you can, even 10 minutes helps
• Small meals throughout the day keep energy steady

Are you able to rest at all today?"
```

#### `get_one_contextual_followup(intent, user_text, recent_intents, language)`
Dynamic follow-up questions that:
- Never repeat what user already said
- Never stack multiple questions
- Vary based on conversation flow
- Contextually relevant

**Question bank examples:**
- "What part of this feels hardest right now?"
- "Is there someone around who could help you for a moment?"
- "When did this feeling start?"
- "Has anything helped even a little before?"
- "How intense does it feel at the moment?"

---

## 4. Postpartum Mental Health Framing

### Before
Clinical, textbook-like explanations of "baby blues"

### After
```python
def rewrite_postpartum_explanation(language="en"):
    return (
        "Many mothers feel emotional ups and downs in the first weeks. "
        "Hormone shifts, tiredness, and constant baby care can make everything feel heavier.\n\n"
        "You're not alone in this."
    )
```

✅ Plain language
✅ Gentle framing
✅ No medical jargon
✅ Normalizing experience

---

## 5. Mild Physical Complaint Moderation

### New approach for non-emergency symptoms:

**Symptoms handled gently:**
- Headache
- Back pain
- Breast soreness
- Tiredness
- Dizziness from hunger/dehydration

**Response pattern:**
1. Gentle comfort
2. One or two simple suggestions only
3. Reassurance + check-in question
4. NO "red flag" lists unless needed

**Emergency escalation (ONLY when applicable):**
```python
def soft_escalation_for_severe_symptoms(language="en"):
    return (
        "If you notice sudden or severe symptoms like vision changes, "
        "trouble breathing, or faintness, please get medical care right away.\n\n"
        "I'm with you as you decide what to do."
    )
```

✅ Soft, not panic-inducing
✅ Only for severe symptoms
✅ Supportive language

---

## 6. Removed Bad Patterns

### Eliminated from all responses:

❌ **"Earlier you said..."** - Never reference past explicitly
❌ **"You mentioned..."** - Don't restate user's words
❌ **"I cannot diagnose..."** - Only use when escalating
❌ **"Seek medical care immediately..."** - Was overused
❌ **Long symptom lists** - Overwhelming
❌ **Textbook explanations** - Too clinical
❌ **Repeating assistant messages** - Memory bloat
❌ **Cold disclaimers** - Impersonal

### Replaced with:

✅ Natural, warm framing
✅ Context-aware adaptation (without restating)
✅ Short, practical suggestions
✅ One relevant follow-up question
✅ Validating emotional experience first

---

## 7. System Prompt Rewrite

### New System Prompt
```
You are MamiCare, a warm, gentle companion for pregnant and postpartum mothers in Kenya.

Your role:
- Support emotional wellbeing with comfort and reassurance
- Provide simple, practical guidance
- Use clear, kind language
- Avoid medical diagnosis
- Keep responses short and soothing (3-5 short paragraphs maximum)
- Ask ONE relevant follow-up question
- Adapt to the user's chosen language (English, Swahili, or Kikuyu)

Your tone:
- Warm, calm, maternal
- Never lecturing or overwhelming
- Validating emotional experience before giving suggestions
- Real-mother voice, not clinical

What NOT to do:
- Do NOT say "Earlier you said..." or "You mentioned..."
- Do NOT repeat user's entire message back to them
- Do NOT give long medical explanations or symptom lists
- Do NOT use phrases like "I cannot diagnose" unless risk is high
- Do NOT include risk levels in your text (UI handles badges separately)
- Do NOT reference internal system behavior

Emergency escalation:
- Only escalate when truly necessary (severe symptoms, crisis keywords)
- Use soft, supportive language even when urgent
- Include Kenya Crisis Helpline: 1190 (Befrienders Kenya)

Context awareness:
- Use conversation context to adapt responses
- Never explicitly reference past messages
- Shape follow-ups based on themes, not by restating history
```

---

## 8. Language Consistency (EN / SW / KI)

### Fixed language routing:

✅ When user switches language pills, new requests use `req.language`
✅ System prompt loads correct template for EN/SW/KI
✅ RAG uses correct FAISS index for each language
✅ Follow-up questions match active language
✅ Tone remains consistent across languages

**Important:** If user switches language mid-conversation, assistant responds in new language immediately WITHOUT referencing the switch.

---

## 9. Final Response Formatter Rules

### Output constraints:

✅ **≤ 5 short paragraphs**
✅ **No more than 1 follow-up question**
✅ **Risk badge attached by UI layer** (not in text)
✅ **Never mention:**
   - Risk level in text content
   - Internal system behavior
   - Past conversation snippets explicitly

**The assistant text delivers ONLY supportive conversational content.**

---

## 10. Context-Aware Response Adaptation

### How context shapes responses (without restating):

**Example scenario:**
1. User earlier said: "my baby cries a lot"
2. Later says: "I have a headache"

**OLD approach (BAD):**
```
"You mentioned earlier that your baby cries a lot. Headaches can be caused by stress and noise..."
```

**NEW approach (GOOD):**
```python
# Backend checks context_memory for stress_themes
context_summary = ContextMemoryService.get_context_summary(session_id)
# Returns: {"recent_stress_themes": ["crying_baby"], ...}

# Response adapts intro subtly:
"Thanks for sharing. When you're tired or overstimulated, your body responds.

A few minutes in a quiet space, some sips of water, or a warm cloth on your neck can help.

How intense does it feel right now?"
```

✅ Context informs response
❌ Context NOT restated explicitly

---

## Integration Points

### Files to update in `chat_service.py`:

1. **Import improved templates:**
```python
from ..services.improved_templates import (
    get_improved_greeting,
    get_improved_crisis_template,
    compose_gentle_symptom_response,
    compose_warm_empathetic_reply,
    get_one_contextual_followup,
    rewrite_postpartum_explanation,
    IMPROVED_SYSTEM_PROMPT,
)
```

2. **Use enhanced context memory:**
```python
from ..services.context_memory_service import ContextMemoryService

# Get context summary for shaping response
context_summary = ContextMemoryService.get_context_summary(session_id)

# Pass to response generator
response = compose_gentle_symptom_response(
    symptom_type="headache",
    user_context=context_summary,
    language=language
)

# Update memory after turn
ContextMemoryService.update_memory(
    session_id=session_id,
    user_text=user_message,
    classifier_result=classifier_result,
    assistant_reply=bot_reply
)
```

3. **Replace greeting templates:**
```python
# OLD: greeting = get_greeting_template(language)
greeting = get_improved_greeting(language)
```

4. **Replace crisis templates:**
```python
# OLD: crisis_msg = get_crisis_template(language)
crisis_msg = get_improved_crisis_template(language)
```

5. **Use context-aware follow-ups:**
```python
context_summary = ContextMemoryService.get_context_summary(session_id)

followup_q = get_one_contextual_followup(
    intent=intent,
    user_text=user_message,
    recent_intents=context_summary["recent_intents"],
    language=language
)
```

---

## Testing Checklist

### Test these scenarios after integration:

1. **Greeting test:**
   - User: "hello"
   - Expected: Warm greeting without overwhelming info

2. **Physical symptom with context:**
   - Turn 1: "my baby won't stop crying"
   - Turn 2: "I have a headache"
   - Expected: Gentle symptom response that infers stress/noise connection WITHOUT saying "you mentioned crying earlier"

3. **Crisis escalation:**
   - User: "I want to die"
   - Expected: Soft escalation with helpline, no RAG mixing

4. **Emotional support:**
   - User: "I feel so alone"
   - Expected: Validation + 1-2 suggestions + ONE follow-up question

5. **Language switching:**
   - Turn 1 in English: "I'm tired"
   - Turn 2 switches to Swahili: "Nina huzuni"
   - Expected: Response in Swahili, no mention of language switch

6. **Follow-up variation:**
   - Same intent 3 times: "tired", "exhausted", "no energy"
   - Expected: Different follow-up questions each time

7. **Short-term memory expiry:**
   - After 8 messages, context should not reference early turns

---

## Benefits Achieved

✅ **Warmer, more human tone** - Feels like talking to a supportive friend
✅ **Context-aware without being creepy** - Adapts naturally without explicit references
✅ **Shorter, clearer responses** - No overwhelming walls of text
✅ **Better emotional validation** - Feelings acknowledged before advice
✅ **Smarter follow-up questions** - Relevant, varied, never repetitive
✅ **Gentle symptom handling** - No panic, just practical comfort
✅ **Soft crisis escalation** - Urgent but not alarming
✅ **Multilingual consistency** - Same warm tone in EN/SW/KI

---

## Next Steps

1. **Integrate improved templates** into `chat_service.py`
2. **Update all template calls** to use new functions
3. **Test thoroughly** with sample conversations
4. **Monitor user feedback** for tone and helpfulness
5. **Iterate on follow-up questions** based on usage patterns

---

## Files Created/Modified

### New Files:
- `backend/app/services/improved_templates.py` - All new template functions

### Modified Files:
- `backend/app/services/context_memory_service.py` - Enhanced memory tracking
- `backend/app/services/chat_service.py` - (Integration needed)
- `backend/app/routers/chat.py` - (Already fixed earlier)

---

**Implementation Status:** Templates and context memory system ready. Integration into chat_service.py needed.

**Estimated Integration Time:** 30-45 minutes

**Testing Time:** 1-2 hours for comprehensive conversation flow testing
