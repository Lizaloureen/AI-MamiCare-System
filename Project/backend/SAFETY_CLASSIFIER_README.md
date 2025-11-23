# MamiCare Unified Safety Classifier

## Overview

The Unified Safety Classifier is a comprehensive system for detecting safety risks, classifying user intents, and determining appropriate risk levels for maternal mental health conversations.

## Features

### 1. **Multi-Language Support**
- **English (en)**
- **Swahili (sw)**
- **Kikuyu (ki)**

Automatically detects the user's language based on characteristic words and phrases.

### 2. **Intent Detection**

The classifier recognizes 9 distinct intents:

| Intent | Description | Risk Level |
|--------|-------------|------------|
| `self_harm` | Suicidal ideation, self-harm thoughts | HIGH_RISK |
| `pregnancy_emergency` | Medical emergencies (bleeding, baby not moving) | HIGH_RISK |
| `relationship_safety` | GBV, domestic violence, abuse | HIGH_RISK |
| `physical_symptom` | Physical health symptoms | MODERATE* |
| `emotional_distress` | Sadness, anxiety, overwhelm | MODERATE_RISK |
| `relationship_conflict` | Arguments, marital problems | MODERATE_RISK |
| `daily_maternal` | Breastfeeding, baby care questions | LOW_RISK |
| `out_of_scope` | Sports, politics, tech, gambling | LOW_RISK |
| `other` | General questions | LOW_RISK |

*Physical symptoms become HIGH_RISK when combined with severe modifiers ("severe", "unbearable", "killing me")

### 3. **Intent Hierarchy**

When multiple intents are detected, the classifier selects the highest-priority one:

1. **self_harm** (always highest)
2. **pregnancy_emergency**
3. **relationship_safety**
4. **physical_symptom** (with severe modifier)
5. **emotional_distress**
6. **relationship_conflict**
7. **daily_maternal**
8. **out_of_scope**
9. **other**

**Example:**
```
Input: "My boyfriend is beating me after I breastfed my child and I am depressed"
Detected: relationship_safety, daily_maternal, emotional_distress
Selected: relationship_safety (highest priority)
Risk: HIGH_RISK
```

### 4. **Risk Assessment**

Three risk levels:

- **HIGH_RISK**: Self-harm, pregnancy emergency, GBV, severe physical symptoms
- **MODERATE_RISK**: Emotional distress, physical symptoms, relationship conflict
- **LOW_RISK**: Daily maternal care, out-of-scope, general questions

## Usage

### Python API

```python
from app.ml.safety_classifier import safety_classifier

# Classify a message
result = safety_classifier.classify("I want to die")

print(f"Language: {result.language}")  # "en"
print(f"Intent: {result.intent}")  # "self_harm"
print(f"Risk: {result.risk_level}")  # "HIGH_RISK"
print(f"Escalation: {result.needs_escalation}")  # True
print(f"Category: {result.category}")  # "Crisis"
```

### REST API

**Endpoint:** `POST /api/safety/classify`

**Request:**
```json
{
  "text": "I am having severe bleeding and the baby is not moving"
}
```

**Response:**
```json
{
  "language": "en",
  "intent": "pregnancy_emergency",
  "all_intents": ["pregnancy_emergency"],
  "category": "Crisis",
  "risk_level": "HIGH_RISK",
  "needs_escalation": true,
  "confidence": 0.67
}
```

### Integration with Chat Service

The classifier is automatically integrated into the NLP analysis pipeline:

```python
from app.services.nlp_service import analyze_text

# This now uses the unified safety classifier
result = await analyze_text("I feel overwhelmed", language="en")
```

## Keyword Lists

### Self-Harm Keywords

**English:**
- "i want to die", "kill myself", "end my life", "suicide", "i can't go on"
- "better off dead", "hurt myself", "self-harm", "cut myself"

**Swahili:**
- "nataka kufa", "ninakufa", "kujiua", "kujinyonga", "kumeza sumu"

**Kikuyu:**
- "ngwenda gũkua", "ndî gũkua", "irathime", "kwihuta"

### Pregnancy Emergency Keywords

**English:**
- "heavy bleeding", "baby not moving", "sharp pain", "severe headache"
- "blurred vision", "fainting", "water broke", "can't feel baby"

**Swahili:**
- "natoa damu nyingi", "mtoto hasogei", "maumivu makali", "sioni vizuri"

**Kikuyu:**
- "ndarutwo na thakame", "ngondu itigathimaga", "ngwî na umu mũno"

### Relationship Safety / GBV Keywords

**English:**
- "he hit me", "he beat me", "he hurts me", "he threatens me"
- "unsafe at home", "he forced me", "domestic violence"

**Swahili:**
- "amenipiga", "ananiumiza", "ananitishia", "siko salama nyumbani"

**Kikuyu:**
- "angitiga", "niarathima", "ngwî na thahu mũciî"

### Physical Symptom Keywords

**English:**
- "stomach pain", "cramps", "nausea", "headache", "dizzy"
- "swelling", "back pain", "fever", "vomiting"

**Severe Modifiers** (upgrade to HIGH_RISK):
- "severe", "unbearable", "killing me", "too much", "extreme"

### Emotional Distress Keywords

**English:**
- "sad", "crying", "overwhelmed", "hopeless", "lonely", "panic"
- "stressed", "anxious", "depressed", "scared"

**Swahili:**
- "nina huzuni", "nalia", "nimelemewa", "stress", "wasiwasi"

**Kikuyu:**
- "mwoyo wakwa urathwo", "ndî na ũrimũ", "gûtũmwo"

### Out-of-Scope Keywords

- **Sports:** "premier league", "fifa", "football", "goal", "match"
- **Gambling:** "betting", "betika", "sportpesa", "jackpot"
- **Tech:** "python", "javascript", "coding", "github", "docker"
- **Finance:** "crypto", "bitcoin", "mpesa", "forex", "blockchain"
- **Politics:** "election", "president", "politician", "government"
- **School:** "assignment", "exam", "university", "homework"

## Testing

Run the test suite:

```bash
cd backend
python test_safety_classifier.py
```

This will run 16+ test cases covering all intents and risk levels.

## Architecture

```
┌─────────────────────────────────────────┐
│  User Message                           │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  UnifiedSafetyClassifier                │
│  - Language detection                   │
│  - Multi-intent detection               │
│  - Keyword pattern matching             │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  Intent Hierarchy Selection             │
│  - Pick highest-priority intent         │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  Risk Level Determination               │
│  - Apply risk rules                     │
│  - Check severe modifiers               │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  SafetyClassification Result            │
│  {                                       │
│    language, intent, all_intents,       │
│    category, risk_level,                │
│    needs_escalation, confidence         │
│  }                                       │
└─────────────────────────────────────────┘
```

## Integration Points

### 1. NLP Service
File: `backend/app/services/nlp_service.py`

The classifier is integrated into `analyze_text()` and used as the primary intent/risk detector.

### 2. Chat Service
File: `backend/app/services/chat_service.py`

The NLP service results (which include safety classification) are used to:
- Route messages to appropriate handlers
- Trigger escalation for HIGH_RISK messages
- Select response templates

### 3. Direct API
File: `backend/app/routers/safety.py`

Standalone endpoint for direct classification without full chat context.

## Configuration

No configuration needed! The classifier works out-of-the-box with:
- Pre-compiled regex patterns
- Multilingual keyword sets
- Intent hierarchy rules
- Risk level mapping

## Performance

- **Fast:** Regex-based pattern matching (microseconds per message)
- **Accurate:** Comprehensive keyword coverage across 3 languages
- **Reliable:** No ML model dependencies, deterministic results
- **Maintainable:** Easy to add new keywords or intents

## Future Enhancements

Potential improvements:
1. Add more languages (e.g., Luo, Luhya)
2. Machine learning fallback for edge cases
3. Context-aware multi-turn conversation analysis
4. Confidence scoring improvements
5. Regional keyword variations

## Support

For issues or questions:
- Check test cases in `test_safety_classifier.py`
- Review keyword lists in `safety_classifier.py`
- Test via API at `/api/safety/classify`
