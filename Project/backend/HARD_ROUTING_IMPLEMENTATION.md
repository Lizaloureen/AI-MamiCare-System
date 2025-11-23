# Hard Routing Layer Implementation Complete

## Changes Made

### 1. Added Hard Routing Layer at TOP of `process_chat_message()`

**Location**: `backend/app/services/chat_service.py`, lines 330-445

**Flow** (executes BEFORE any NLP, RAG, or memory retrieval):

```
1. Translate to English (if needed)

2. CHECK MATERNAL MENTAL-HEALTH SCOPE FIRST
   - is_in_maternal_mental_scope(message)?
   - If YES → Log and CONTINUE to maternal pipeline
   - If NO → Check OOS and daily-life filters below

3. OUT-OF-SCOPE FILTER (only if NOT in maternal scope)
   - is_out_of_scope(message)?
   - If YES → Return fixed response immediately (NO RAG, NO recap, NO memory)
   - Response: "I'm sorry, love. I'm MamiCare, and my role is to support..."

4. DAILY-LIFE FILTER (only if NOT in maternal scope)
   - is_daily_life_message(message)?
   - If YES → Return fixed response immediately (NO RAG, NO recap, NO memory)
   - Response: "That sounds fine, love. How are you feeling today?"

5. MATERNAL MENTAL-HEALTH PIPELINE
   - Only messages that are:
     * Pregnancy/postpartum + emotion (explicit)
     * Pregnancy/postpartum + place/activity (implicit)
     * Neutral check-ins (hello, how are you)
   - Full NLP analysis, RAG, crisis detection, risk assessment
```

### 2. Legacy Phrase Stripping

**Already in place**: `finalize_bot_reply()` calls `strip_legacy_phrases()` (line 170)

**Removes**:
- "I'm sorry you're experiencing this."
- "Earlier you shared:"
- "Earlier you shared"
- "Does that still feel the same today?"
- "Speak to a GP"
- "Non-urgent advice"
- "Water after meals"

### 3. Memory/Recap Handling

**History summary** is used internally for RAG context but NOT shown in responses.

**Out-of-scope and daily-life paths** bypass all memory retrieval and return immediately.

## Test Results

### Routing Layer Verification (all passing):

```
'let's go to Dubai'
  -> OUT_OF_SCOPE (no maternal context)

'teach me about crypto'
  -> OUT_OF_SCOPE (no maternal context)

'I'm hungry'
  -> DAILY_LIFE (daily_life: hungry)

'bakery?'
  -> DAILY_LIFE (daily_life: bake, bakery)

'I want cake'
  -> DAILY_LIFE (daily_life: cake)

'I'm pregnant and feeling anxious'
  -> MATERNAL_PIPELINE (explicit mental-health concern)

'Nina ujauzito na nimejawa na wasiwasi'
  -> MATERNAL_PIPELINE (explicit mental-health concern)

'I just gave birth and I cry all the time'
  -> MATERNAL_PIPELINE (explicit mental-health concern)

'I want to go swimming but my postpartum stitches hurt'
  -> MATERNAL_PIPELINE (maternal + place/activity)

'Nataka kuenda Mombasa lakini nina ujauzito mkubwa'
  -> MATERNAL_PIPELINE (maternal + place/activity)

'I'm pregnant and want to travel'
  -> MATERNAL_PIPELINE (maternal + place/activity)

'hello'
  -> MATERNAL_PIPELINE (neutral message, allowed through)

'how are you'
  -> MATERNAL_PIPELINE (neutral message, allowed through)
```

## Expected Behavior After Restart

### Out-of-Scope (No RAG, No Recap, No Legacy Phrases)
**Input**: "I want to go to Dubai"  
**Output**: "I'm sorry, love. I'm MamiCare, and my role is to support the wellbeing of mothers and pregnant women. That topic is outside what I can help with."

- ✅ Fixed response
- ✅ No RAG content
- ✅ No "I'm sorry you're experiencing this"
- ✅ No "Earlier you shared"
- ✅ No Mayo/NHS citations

### Daily-Life (No RAG, No Recap, No Medical Framing)
**Input**: "I'm hungry"  
**Output**: "That sounds fine, love. How are you feeling today?"

- ✅ Simple warm response
- ✅ No RAG content
- ✅ No depression/postpartum framing
- ✅ No "I'm sorry you're experiencing this"

**Input**: "bakery?"  
**Output**: "That sounds fine, love. How are you feeling today?"

- ✅ Same simple response
- ✅ No longer routed to postpartum depression RAG

### Maternal Mental-Health (Full Pipeline)
**Input**: "I'm pregnant and anxious"  
**Output**: [Empathetic validation + practical suggestions + RAG snippet + follow-up]

- ✅ Full NLP analysis
- ✅ RAG retrieval for maternal anxiety
- ✅ Risk assessment
- ✅ Crisis detection
- ✅ Legacy phrases stripped from final response

**Input**: "I want to go swimming but my postpartum stitches hurt"  
**Output**: [Validates concern + explores feelings + gentle advice + follow-up]

- ✅ Recognized as maternal context (postpartum + activity)
- ✅ NOT filtered as out-of-scope
- ✅ Full support with emotional validation

## Files Modified

1. **`backend/app/services/chat_service.py`**
   - Added hard routing layer at top of `process_chat_message()`
   - Imports `is_in_maternal_mental_scope`, `is_maternal_mental_context`, `is_maternal_with_place_or_activity`
   - Routing executes BEFORE any expensive operations
   - Legacy phrase stripping already in place via `finalize_bot_reply()`

2. **`backend/app/services/kenya_lexicon.py`** (created earlier)
   - Kenya-specific context detection

3. **`backend/app/services/maternal_lexicon.py`** (created earlier)
   - Maternal mental-health scope detection

4. **`backend/app/services/out_of_scope.py`** (rewritten earlier)
   - Clean 194-line implementation
   - Fixed responses (no variations)
   - `strip_legacy_phrases()` function

5. **`backend/app/services/daily_life_classifier.py`** (updated earlier)
   - Fixed response format
   - Added "hungry" keyword

## Next Steps

1. **Restart the backend server** to activate the changes
2. **Test with real messages**:
   - "I want to go to Dubai" → Should get OUT_OF_SCOPE response
   - "I'm hungry" → Should get DAILY_LIFE response
   - "I'm pregnant and anxious" → Should get full maternal support
3. **Verify NO legacy phrases** appear in any responses
4. **Verify NO RAG/recap** for out-of-scope and daily-life messages

## Architecture Summary

```
API Request
  ↓
generate_chat_response()
  ↓
process_chat_message()
  ↓
[HARD ROUTING LAYER - EXECUTES FIRST]
  ├─→ Maternal scope? → CONTINUE to pipeline
  ├─→ Out-of-scope? → RETURN immediately (fixed response)
  ├─→ Daily-life? → RETURN immediately (fixed response)
  └─→ CONTINUE to maternal pipeline
      ↓
[MATERNAL MENTAL-HEALTH PIPELINE]
  ├─→ Context classification
  ├─→ Crisis detection
  ├─→ NLP analysis
  ├─→ RAG retrieval
  ├─→ Risk assessment
  ├─→ Template composition
  └─→ finalize_bot_reply() → strip_legacy_phrases()
```

## Key Guarantees

1. **Maternal scope ALWAYS takes priority**
   - Any pregnancy/postpartum context → Never blocked
   - Implicit concerns (maternal + place/activity) → Supported

2. **Out-of-scope messages blocked EARLY**
   - No expensive NLP/RAG operations
   - No memory retrieval
   - Fixed response only

3. **Daily-life messages handled GENTLY**
   - No medical framing
   - No RAG about depression
   - Simple warm acknowledgment

4. **Legacy phrases REMOVED**
   - Stripped from ALL responses
   - Safety net in finalize_bot_reply()
