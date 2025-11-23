# Context Flow Controller Integration

## Overview

The Context Flow Controller is a **refinement layer** that ensures conversational continuity without replacing the existing MamiCare architecture. It works **within** the system to improve response quality.

## What It Does

### ✅ Maintains Conversation Context
- Analyzes previous conversation history
- Ensures smooth topic transitions
- Avoids abrupt topic changes

### ✅ Prevents Repetition
- Tracks recently used opening phrases
- Detects when bot repeats user's words
- Varies empathy expressions to avoid monotony
- Prevents generic template loops

### ✅ Ensures Follow-up Questions
- Adds contextual follow-up questions when missing
- Matches questions to emotional state
- Adapts questions based on risk level

### ✅ Respects System Boundaries
- **Never interferes with crisis mode** - Crisis responses pass through unchanged
- **Never disrupts EPDS questionnaires** - Assessment flow maintained
- **Works only on chat responses** - Refinement only when appropriate

## Integration Points

### 1. Crisis Lexicon Enhancement
**File**: `backend/app/services/crisis_lexicon.py`

**Added**:
```python
"nataka kujimaliza",  # I want to end myself
"nataka kumaliza maisha yangu",  # I want to end my life  
"nitajimaliza",
```

**Impact**: Swahili crisis phrases now properly detected

### 2. Depression Follow-ups
**File**: `backend/app/services/follow_up_generator.py`

**Added**: Depression-specific follow-up questions in English, Swahili, and Kikuyu:
- "How long have you been feeling this way?"
- "Have you been able to talk to anyone about how you're feeling?"
- "Are you able to enjoy things you usually like doing?"
- "How is your sleep and appetite?"

### 3. Context Flow Controller
**File**: `backend/app/services/context_flow_controller.py` (NEW)

**Functions**:
- `should_refine_response()` - Determines if refinement is appropriate
- `refine_response()` - Applies targeted improvements
- `_detect_issues()` - Identifies repetition and generic patterns
- `_vary_opener()` - Provides varied empathy expressions
- `_ensure_followup_question()` - Adds contextual questions

### 4. Chat Service Integration
**File**: `backend/app/services/chat_service.py`

**Changes**:
- Added import: `from ..services.context_flow_controller import refine_response_for_context`
- Integrated refinement in `_finalize_and_log_response()` function
- Runs after feature enhancement, before translation
- Gets conversation history for context-aware refinement

## How It Works

### Refinement Flow

```
1. Response Generated
   ↓
2. Features Enhanced (symptoms, mood, follow-ups)
   ↓
3. Context Flow Refinement
   ├─ Get conversation history (last 5 messages)
   ├─ Detect issues (repetition, generic phrases)
   ├─ Apply refinements
   │  ├─ Vary opener if repetitive
   │  ├─ Ensure follow-up question
   │  └─ Remove user repetition
   ↓
4. Translation (if needed)
   ↓
5. Response Returned
```

### Decision Logic

**When refinement happens**:
- ✅ Context category is EMOTIONAL, INFORMATIONAL, or GREETING
- ✅ Conversation state is "chat" (not crisis or EPDS)
- ✅ Response is substantial (>50 characters)

**When refinement is skipped**:
- ❌ Crisis mode active
- ❌ EPDS questionnaire in progress
- ❌ Context category is CRISIS
- ❌ Very short responses (likely okay as-is)

## Examples

### Example 1: Avoiding Repetition

**User**: "I feel so sad and alone"

**Before**:
> I hear you. I understand that you feel sad and alone. Your feelings are valid.

**After (Refined)**:
> That sounds really hard. What's been making you feel most alone? Have you been able to talk to anyone about how you're feeling?

### Example 2: Varied Openers

**Turn 1**:
> I hear you. Let's talk about what's going on.

**Turn 2** (without refinement):
> I hear you. That must be difficult.

**Turn 2** (with refinement):
> What you're feeling makes sense. That must be difficult.

### Example 3: Adding Follow-up

**Before**:
> Depression during pregnancy is common and treatable. You're not alone.

**After (Refined)**:
> Depression during pregnancy is common and treatable. You're not alone. How long have you been feeling this way?

## Language Support

All refinements work across three languages:

### English
- Varied openers: "That sounds really hard", "I can hear how difficult this is"
- Contextual questions: "What feels most overwhelming right now?"

### Kiswahili
- Varied openers: "Nakuelewa", "Hisia zako ni halali"
- Contextual questions: "Ni nini kinachokusumbua zaidi sasa hivi?"

### Kikuyu
- Varied openers: "Nĩndĩrĩ kũũmenyerere", "Mehonania maku nĩ ma kĩhooto"
- Contextual questions: "Nĩ kĩĩ kĩragũthĩĩnia mũno rĩu?"

## Configuration

### Tracked Phrases
The controller tracks:
- Last 3 opening phrases per session (max 10 total stored)
- Last 3 follow-up questions per session
- Resets when all options exhausted

### Issue Detection Thresholds
- **Word overlap**: >60% = repetition detected
- **Recent history check**: Last 3 messages
- **Question markers**: "?", "Je,", "Ũrĩ", "What", "How", etc.

## Testing

### Crisis Safety Test
```python
# Crisis messages MUST pass through unchanged
user_msg = "nataka kujimaliza"
# ✅ Should trigger crisis template immediately
# ✅ Should NOT be refined by context flow controller
```

### Depression Follow-up Test
```python
# Depression messages should get follow-ups
user_msg = "I feel so depressed"
# ✅ Should include depression-specific follow-up
# ✅ Should not repeat user's exact words
```

### Repetition Test
```python
# Multiple turns should vary openers
# Turn 1: "I hear you."
# Turn 2: Should use different opener
# Turn 3: Should use different opener again
```

## Deployment

### Requirements
- Python 3.10+
- Existing MamiCare backend dependencies
- No new external packages needed

### Files to Sync to Mac
1. `backend/app/services/crisis_lexicon.py` (updated)
2. `backend/app/services/follow_up_generator.py` (updated)
3. `backend/app/services/context_flow_controller.py` (NEW)
4. `backend/app/services/chat_service.py` (updated)

### Restart Backend
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Monitoring

### Logs to Watch
```
[CONTEXT_FLOW] Refined response for session <id>
```

Indicates refinement was applied successfully.

### Issues to Check
```
[CONTEXT_FLOW] Refinement failed: <error>
```

Indicates refinement error (original response returned safely).

## Future Enhancements

Potential improvements:
- Track more sophisticated repetition patterns
- Use semantic similarity for better duplicate detection
- Personalize opener selection based on user preferences
- Add A/B testing for refinement effectiveness

## Credits

**Design**: Integrated conversation flow controller concept
**Implementation**: Added as non-breaking refinement layer
**Languages**: English, Kiswahili, Kikuyu support
