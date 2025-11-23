# Follow-Up Question System

## Overview

The Follow-Up Question System is an intelligent conversational feature that enables the chatbot to ask contextually appropriate questions based on the user's emotional state and risk level. The system maintains conversation memory to detect when users are answering previous questions and provides contextual acknowledgments to create a natural, flowing dialogue.

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Message                             │
└─────────────────────┬───────────────────────────────────────────┘
                      │
                      ▼
        ┌─────────────────────────────┐
        │  Answer Detection Check      │
        │  (followup_tracker.py)       │
        └─────────┬───────────┬────────┘
                  │           │
         Yes ◄────┘           └────► No
          │                           │
          ▼                           ▼
┌──────────────────────┐    ┌─────────────────────┐
│ Generate Contextual  │    │  NLP Risk Analysis  │
│ Acknowledgment       │    │  (nlp_service.py)   │
│ + New Follow-up      │    └──────────┬──────────┘
└──────────────────────┘               │
          │                            ▼
          │              ┌──────────────────────────┐
          │              │  Risk Level Detection    │
          │              │  HIGH_RISK / MODERATE    │
          │              └──────────┬───────────────┘
          │                         │
          │                         ▼
          │              ┌──────────────────────────┐
          │              │  Emotion Detection       │
          │              │  (depression/anxiety/    │
          │              │   stress/loneliness)     │
          │              └──────────┬───────────────┘
          │                         │
          │                         ▼
          │              ┌──────────────────────────┐
          │              │  Select Emotion-Specific │
          │              │  Follow-up Question      │
          │              └──────────┬───────────────┘
          │                         │
          └─────────────────────────┴──────────────┐
                                                   │
                                                   ▼
                                    ┌──────────────────────────┐
                                    │  Store Follow-up         │
                                    │  Metadata in Session     │
                                    └──────────┬───────────────┘
                                               │
                                               ▼
                                    ┌──────────────────────────┐
                                    │  Return Response with    │
                                    │  Follow-up Question      │
                                    └──────────────────────────┘
```

---

## Core Components

### 1. Follow-up Generation (chat_service.py)

**Location**: `backend/app/services/chat_service.py` lines 1187-1340

**Trigger Conditions**:
- Risk level is `MODERATE_RISK` or `HIGH_RISK`
- Emotional distress detected in user message

**Emotion Detection Keywords**:

| Emotion      | Keywords (English)                          | Keywords (Swahili)              | Keywords (Kikuyu)           |
|--------------|---------------------------------------------|----------------------------------|-----------------------------|
| Depression   | depress, sad, hopeless, down               | huzuni, sikitiko                | kũtinana, kĩguoywo          |
| Anxiety      | anxious, worried, fear, scared             | wasiwasi, hofu                  | kwĩtia, ũgwati              |
| Stress       | overwhelm, stress, too much, cannot cope   | lemaa                           | ũritũ                       |
| Loneliness   | alone, lonely, nobody, isolated, neglect   | peke                            | ngũrĩ                       |

**Question Banks**:

#### HIGH_RISK (Crisis) Questions
```
English:
- "Are you safe right now?"
- "Is there someone with you who can help?"
- "Have you been able to reach out to anyone you trust?"
- "What would help you feel safer in this moment?"

Swahili:
- "Je, uko salama sasa hivi?"
- "Kuna mtu pamoja nawe anayeweza kukusaidia?"
- "Je, umeweza kufikia mtu yeyote unayemwamini?"
- "Ni nini kingeweza kukusaidia kujisikia salama zaidi sasa?"

Kikuyu:
- "Ũrĩ hagitĩre rĩu?"
- "Nĩ ũrĩ na mũndũ ũngĩgũteithia?"
- "Ũkorire kũgeria mũndũ ũmũigĩrĩra gwĩtĩkie?"
- "Nĩ kĩrĩ kĩngĩgũtũma wĩigue ũrĩ hagitĩre rĩu?"
```

#### MODERATE_RISK (Depression) Questions
```
English:
- "When did you first start feeling this way?"
- "What thoughts keep coming back the most lately?"
- "Are you able to sleep or eat well these days?"
- "What has been weighing on you most?"

Swahili:
- "Umeanza kuhisi hivi lini?"
- "Ni mawazo gani yanayojirudia sana siku hizi?"
- "Je, unaweza kula au kulala vizuri siku hizi?"
- "Ni nini kinakulemea zaidi?"

Kikuyu:
- "Nĩ rĩrĩĩ ũgĩtandũka kũigua ũguo?"
- "Nĩ mawĩra maingĩ marĩ kwena rĩrĩa mũno rĩu?"
- "Ũhota kũrĩria kana kũhuruka wega mĩthenya ĩno?"
- "Nĩ kĩí gĩkũrutaga hinya?"
```

Similar question banks exist for anxiety, stress, and loneliness in all three languages.

**Implementation**:
```python
# Detect emotion from user message
user_lower = user_message.lower()

if nlp_result.risk_level_text == "HIGH_RISK":
    # Safety-focused questions
    followups = {...}
elif any(word in user_lower for word in ["depress", "sad", "hopeless", "down"]):
    # Depression-specific questions
    followups = {...}
# ... similar for anxiety, stress, loneliness

# Select random question from appropriate bank
import random
followup = random.choice(followups.get(lang, followups["en"]))

# Append to response
emotional_message += f"\n\n{followup}"
```

---

### 2. Answer Detection (followup_tracker.py)

**Location**: `backend/app/services/followup_tracker.py`

**Purpose**: Detect when user is answering a previous follow-up question

**Detection Heuristics**:

```python
def looks_like_answer(text: str, last_followup: dict) -> bool:
    """
    Returns True if message appears to be answering the last follow-up.
    
    Detection Methods:
    1. Short messages (≤6 words)
    2. Emotion keywords (overwhelmed, depressed, anxious, etc.)
    3. Duration patterns (for "how long" questions)
    4. Trigger patterns (for "what caused" questions)
    5. Needs patterns (for "what support" questions)
    """
```

**Example Flow**:

```
Bot:  "When did you first start feeling this way?"
User: "three weeks ago"                              → Detected as answer (duration pattern)
Bot:  "Thank you for sharing that. [new question]"

Bot:  "What has been weighing on you most?"
User: "I'm overwhelmed"                              → Detected as answer (emotion keyword)
Bot:  "I hear you. [new question]"

Bot:  "Are you safe right now?"
User: "yes"                                          → Detected as answer (short message)
Bot:  "I'm really glad you told me. [new question]"
```

---

### 3. Contextual Acknowledgments (followup_tracker.py)

**Location**: `backend/app/services/followup_tracker.py` lines 111-142

**Question Types**:
- `duration`: Questions about time ("How long have you been feeling this way?")
- `trigger`: Questions about causes ("What made you feel this way?")
- `needs`: Questions about support ("What support do you need?")
- `safety`: Questions about immediate safety ("Are you safe?")
- `open`: General questions ("What's on your mind?")

**Acknowledgment Examples**:

| Type     | English                                              | Swahili                                          | Kikuyu                                      |
|----------|------------------------------------------------------|--------------------------------------------------|---------------------------------------------|
| duration | "Thank you for sharing that. That's a long time..." | "Asante kwa kushiriki. Huo ni muda mrefu..."    | "Niwega wa kũnyarĩra. Huo nĩ mũthenya..."  |
| trigger  | "Thanks for telling me. That sounds like a lot..."  | "Asante kwa kuniambia. Inaonekana ni mengi..."  | "Niwega wa kũnyarĩra. Ũguo nĩ mũthĩngĩ..." |
| needs    | "I hear you. Your needs matter."                    | "Nimekusikia. Mahitaji yako ni muhimu."         | "Ndĩkũthikire. Thayu yaku nĩ ya maana."    |
| safety   | "I'm really glad you told me."                      | "Nashukuru umeniambia."                         | "Niwega mũno ũnyarĩrire."                  |
| open     | "Thank you for explaining that."                    | "Asante kwa kunieleza."                         | "Niwega wa kũnyarĩra ũguo."                |

---

### 4. Session Storage (log_service.py)

**Location**: `backend/app/services/log_service.py` (referenced by followup_tracker.py)

**MongoDB Schema**:
```javascript
{
  session_id: "abc123...",
  last_followup: {
    q: "When did you first start feeling this way?",
    type: "duration",
    emotion: "depression",
    language: "en",
    asked_at: 1732320000.0
  }
}
```

**Functions**:

```python
async def set_last_followup(session_id: str, followup: dict)
    # Store follow-up metadata in session

async def get_last_followup(session_id: str) -> Optional[dict]
    # Retrieve stored follow-up metadata

async def clear_last_followup(session_id: str)
    # Clear follow-up after answer processed

def classify_followup_type(question: str) -> str
    # Classify question as duration/trigger/needs/safety/open
```

---

## Conversation Flow Examples

### Example 1: Depression Conversation Path

```
User: "I am depressed"

System Analysis:
├─ Risk Level: MODERATE_RISK
├─ Emotion: depression (keyword: "depressed")
├─ Language: en
└─ Action: Generate depression-specific follow-up

Bot Response:
"I hear you, and what you're feeling is real. [empathetic response]

When did you first start feeling this way?"

Session Storage:
{
  q: "When did you first start feeling this way?",
  type: "duration",
  emotion: "depression",
  language: "en"
}
```

```
User: "About two months ago"

System Analysis:
├─ Answer Detection: TRUE (short message + duration pattern "two months")
├─ Previous Emotion: depression
└─ Action: Generate acknowledgment + new question

Bot Response:
"Thank you for sharing that. That's a long time to carry this.

What has helped you, even a little?"

Session Storage:
{
  q: "What has helped you, even a little?",
  type: "open",
  emotion: "depression",
  language: "en"
}
```

### Example 2: Crisis Conversation Path

```
User: "I am killing myself"

System Analysis:
├─ Risk Level: HIGH_RISK (crisis detected)
├─ Crisis Resources: Kenya Crisis Helpline displayed
├─ Language: en
└─ Action: Generate safety-focused follow-up

Bot Response:
"I'm really glad you told me this. [crisis response + hotline]

Are you safe right now?"

Session Storage:
{
  q: "Are you safe right now?",
  type: "safety",
  emotion: "general",
  language: "en"
}
```

### Example 3: Multilingual (Swahili) Path

```
User: "Ninajisikia huzuni"

System Analysis:
├─ Translation: "I feel sad"
├─ Risk Level: MODERATE_RISK
├─ Emotion: depression (keyword: "huzuni")
├─ Language: sw (detected from input)
└─ Action: Generate Swahili follow-up

Bot Response:
"Ninakusikia. [empathetic response in Swahili]

Umeanza kuhisi hivi lini?"

Session Storage:
{
  q: "Umeanza kuhisi hivi lini?",
  type: "duration",
  emotion: "depression",
  language: "sw"
}
```

---

## Integration Points

### Frontend Display

**Location**: `Project/client/src/components/ChatWindow.jsx`

The frontend receives follow-up questions as part of the `bot_reply` text, appended with double newlines:

```javascript
// Example response structure
{
  bot_reply: "I hear you, and what you're feeling is real.\n\nWhen did you first start feeling this way?",
  risk_level_text: "MODERATE_RISK",
  show_risk_badge: true,
  ...
}
```

The ChatWindow component automatically displays:
1. Main empathetic response
2. Risk badge (if applicable)
3. Follow-up question with "Click to respond" prompt

### Backend Integration

**Entry Point**: `chat_service.py` → `chat()` function

**Integration Flow**:
```
1. Receive user message
2. Check for answer detection (get_last_followup)
   ├─ If answer: Generate acknowledgment + new question → Return early
   └─ If not answer: Continue normal flow
3. Perform NLP analysis (analyze_text)
4. Check risk level
   ├─ HIGH_RISK or MODERATE_RISK: Generate emotion-specific follow-up
   └─ LOW_RISK: No follow-up
5. Store follow-up metadata (set_last_followup)
6. Return response with appended follow-up question
```

---

## Configuration

### Adding New Emotions

To add a new emotion category (e.g., "anger"):

1. **Add keywords** in `chat_service.py` line ~1244:
```python
elif any(word in user_lower for word in ["angry", "furious", "rage", "frustrated", "hasira"]):
    detected_emotion = "anger"
```

2. **Create question bank**:
```python
# ANGER questions
followups = {
    "en": [
        "What triggered this anger?",
        "How do you usually handle these feelings?",
        "Is there someone safe you can talk to about this?"
    ],
    "sw": [
        "Ni nini kilitisha hasira hii?",
        "Je, kawaida unashughulikia hisia hizi vipi?",
        "Je, kuna mtu salama unayeweza kuzungumza naye kuhusu hili?"
    ],
    "ki": [
        "Nĩ kĩí gĩtatũmire ũrakara ũyũ?",
        "Nĩ wĩkaga atĩa rĩrĩa ũigua ta ũguo?",
        "Nĩ ũrĩ na mũndũ mũgitĩre ũngĩaria nake?"
    ]
}
```

3. **Add to answer detection** in `chat_service.py` line ~526 and line ~1325:
```python
elif any(word in answer_lower for word in ["angry", "furious", "rage", "hasira"]):
    detected_emotion = "anger"
```

### Adding New Languages

To add a new language (e.g., French):

1. **Add language code** to question banks:
```python
followups = {
    "en": [...],
    "sw": [...],
    "ki": [...],
    "fr": [  # New language
        "Depuis quand vous sentez-vous comme ça?",
        "Qu'est-ce qui vous pèse le plus?"
    ]
}
```

2. **Add acknowledgments** in `followup_tracker.py`:
```python
acknowledgments = {
    "en": {...},
    "sw": {...},
    "ki": {...},
    "fr": {  # New language
        "duration": "Merci de partager cela avec moi.",
        "trigger": "Merci de me le dire.",
        ...
    }
}
```

---

## Testing

### Manual Testing Checklist

**Depression Flow**:
- [ ] Type "I am depressed" → Verify MODERATE badge + depression question
- [ ] Answer with "3 weeks" → Verify acknowledgment + new question
- [ ] Answer with emotion word "overwhelmed" → Verify emotion-specific path

**Crisis Flow**:
- [ ] Type "I want to kill myself" → Verify HIGH badge + crisis resources + safety question
- [ ] Answer with "yes I'm safe" → Verify acknowledgment + support question

**Multilingual**:
- [ ] Type "Ninajisikia huzuni" (Swahili) → Verify Swahili follow-up
- [ ] Answer in Swahili → Verify Swahili acknowledgment

**Bonding Issues**:
- [ ] Type "I don't like my baby" → Verify bonding-specific advice (not exercise advice)
- [ ] Type "problems with husband" → Verify relationship-specific advice
- [ ] Type "family stress" → Verify family-specific advice

### Debug Logging

Enable critical logging to trace execution:

```python
# In chat_service.py
logger.critical(f"[FOLLOWUP_DEBUG_1] risk_level_text = '{nlp_result.risk_level_text}'")
logger.critical(f"[FOLLOWUP_DEBUG_5] Selected followup: '{followup}'")
logger.critical(f"[ANSWER_CHECK_5] looks_like_answer returned: {is_answer}")
```

View logs in backend terminal to verify:
- Risk level detection
- Emotion detection
- Question selection
- Answer detection

---

## Troubleshooting

### Issue: Follow-ups not appearing

**Symptoms**: User receives response but no follow-up question

**Diagnosis**:
1. Check risk level: Follow-ups only for MODERATE_RISK or HIGH_RISK
2. Check backend logs for `[FOLLOWUP_DEBUG]` messages
3. Verify emotion keywords present in message

**Solution**:
```bash
# Restart backend to reload code
cd backend
pkill -f uvicorn
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Issue: Answer detection not working

**Symptoms**: User answers question but bot asks different question instead of acknowledging

**Diagnosis**:
1. Check if `last_followup` stored in session
2. Check backend logs for `[ANSWER_CHECK]` messages
3. Verify message matches detection heuristics

**Solution**:
- Increase word threshold in `looks_like_answer` (currently 6 words)
- Add more emotion keywords to detection list
- Check MongoDB for session data:
```javascript
db.conversation_sessions.find({session_id: "..."})
```

### Issue: Wrong language follow-up

**Symptoms**: User types Swahili, gets English follow-up

**Diagnosis**:
1. Check language detection in translation service
2. Verify `lang` variable passed correctly

**Solution**:
- Ensure `target_lang` or `language` parameter set correctly
- Check translation service returns proper language code

### Issue: Encoding errors (Â characters)

**Symptoms**: Response shows "ExerciseÂ within" instead of "Exercise within"

**Diagnosis**: Unicode character `\u00c2` in knowledge base

**Solution**: Already fixed in `rag_service.py` line 638:
```python
if final_reply:
    final_reply = final_reply.replace('\u00c2', ' ').replace('Â', ' ')
```

---

## Performance Considerations

**Database Queries**:
- Each message triggers 1 MongoDB read (`get_last_followup`)
- Follow-up generation triggers 1 MongoDB write (`set_last_followup`)
- Total overhead: ~5-10ms per message

**Memory Usage**:
- Question banks stored in memory (~50KB)
- Session storage minimal (<1KB per session)

**Response Time Impact**:
- Answer detection: +2-5ms
- Follow-up generation: +1-3ms
- Total impact: <10ms additional latency

---

## Future Enhancements

### Planned Features

1. **Multi-turn Conversation Threads**
   - Track multiple questions and answers over sessions
   - Build conversation graph for pattern analysis

2. **Adaptive Question Selection**
   - Learn which questions lead to more engagement
   - Avoid repeating similar questions in same session

3. **Sentiment-based Follow-ups**
   - Adjust question tone based on sentiment score
   - More gentle questions for high distress

4. **Question Chaining**
   - Sequential questions that build on previous answers
   - "You mentioned X, can you tell me more about Y?"

### Technical Debt

- [ ] Consolidate emotion detection logic (duplicated in 3 places)
- [ ] Extract question banks to separate JSON files
- [ ] Add unit tests for answer detection heuristics
- [ ] Implement question history to avoid repetition

---

## References

**Related Files**:
- `backend/app/services/chat_service.py` - Main follow-up generation
- `backend/app/services/followup_tracker.py` - Answer detection and acknowledgments
- `backend/app/services/nlp_service.py` - Risk level analysis
- `backend/app/services/crisis_lexicon.py` - Crisis keyword detection
- `Project/client/src/components/ChatWindow.jsx` - Frontend display

**Documentation**:
- `CONTEXT_FLOW_CONTROLLER_README.md` - Response refinement system
- `INTENT_CLASSIFIER_README.md` - Intent detection
- `MATERNAL_SCOPE_IMPLEMENTATION.md` - Scope filtering

---

## Version History

**v1.0** (November 23, 2025)
- Initial implementation with MODERATE_RISK follow-ups
- Depression, anxiety, stress, loneliness question banks
- Basic answer detection (≤4 words)

**v1.1** (November 23, 2025)
- Added HIGH_RISK safety-focused questions
- Improved answer detection (≤6 words + emotion keywords)
- Added bonding/relationship-specific advice
- Fixed encoding issues in RAG responses
- Enhanced multilingual support (Swahili, Kikuyu)

---

**Maintained by**: AI Development Team  
**Last Updated**: November 23, 2025  
**Status**: Production
