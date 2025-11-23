# Intent Classification System

## Overview

The MamiCare intent classifier routes user messages into three categories:

1. **MATERNAL_MENTAL** - Pregnancy/postpartum + emotional strain → Full maternal mental-health pipeline
2. **DAILY_LIFE** - Light neutral tasks/preferences → Simple warm responses (no RAG/medical framing)
3. **OUT_OF_SCOPE** - Travel/crypto/politics/random topics → Polite deflection

## Architecture

### Core Routing Logic

```python
from app.services.intent_classifier import classify_intent

intent = classify_intent("my baby cried all night and I feel overwhelmed")
# Returns: "MATERNAL_MENTAL"
```

### Routing Order (Priority)

1. **Maternal Mental-Health Scope** (FIRST - takes absolute priority)
   - If message contains maternal terms (baby, child, pregnancy) + mental health indicators
   - Route: `MATERNAL_MENTAL` → Full pipeline
   - Example: "my child is hungry and it's giving me a headache"

2. **Out-of-Scope Filter** (no maternal context)
   - Travel, crypto, politics, sports, random knowledge
   - Route: `OUT_OF_SCOPE` → Polite deflection
   - Example: "I want to go to Dubai"

3. **Daily-Life Filter** (no maternal context)
   - Simple food requests, preferences, light activities
   - Route: `DAILY_LIFE` → Simple warm response
   - Example: "where can I buy milk"

4. **Safe Fallback**
   - If ambiguous, default to `MATERNAL_MENTAL` (cautious approach)

## Dataset

**Location**: `data/maternal_intent_training_500.jsonl`

**Generation**:
```bash
cd backend
python scripts/generate_maternal_intent_dataset.py
```

**Format**:
```json
{
  "text": "My baby cried all night and now I feel so overwhelmed",
  "intent": "MATERNAL_MENTAL",
  "category": "postpartum_overwhelm",
  "lang": "en"
}
```

**Distribution**:
- MATERNAL_MENTAL: ~370 examples (en/sw/ki)
- DAILY_LIFE: ~100 examples (en/sw/ki)
- OUT_OF_SCOPE: ~40 examples (en/sw/ki)

## Testing

**Run full test suite**:
```bash
cd backend
python tests/test_intent_routing_dataset.py
```

**Expected Results**:
- Overall accuracy: >95%
- Critical test cases: 100%
- MATERNAL_MENTAL: >95%
- DAILY_LIFE: >95%
- OUT_OF_SCOPE: >90%

**Critical Test Cases**:
```python
# All must pass
assert classify_intent("I want to go to Dubai") == "OUT_OF_SCOPE"
assert classify_intent("where can I buy milk") == "DAILY_LIFE"
assert classify_intent("my child is hungry and it's giving me a headache") == "MATERNAL_MENTAL"
assert classify_intent("my baby is crying and I'm overwhelmed") == "MATERNAL_MENTAL"
assert classify_intent("bakery?") == "DAILY_LIFE"
assert classify_intent("Tell me about bitcoin") == "OUT_OF_SCOPE"
```

## Integration with Chat Service

The intent classifier is already integrated into `chat_service.py` via the hard routing layer:

```python
# In process_chat_message() and generate_structured_chat_response()
in_maternal_scope = is_in_maternal_mental_scope(user_text_en)

if not in_maternal_scope:
    # Out-of-scope filter
    if is_out_of_scope(user_text_en):
        return out_of_scope_reply(lang)  # EXIT
    
    # Daily-life filter
    if is_daily_life_message(user_text_en):
        return daily_life_reply(lang)  # EXIT
else:
    # Maternal mental-health pipeline continues...
```

## Guardrails

### 1. Maternal Context Always Wins
- **Rule**: Any message with baby/child/pregnancy + emotional strain = `MATERNAL_MENTAL`
- **Example**: "I want milk because my baby is crying" → `MATERNAL_MENTAL` (NOT daily-life)
- **Reason**: Even if message mentions food/places, maternal mental-health takes priority

### 2. No False Negatives for Maternal Messages
- **Rule**: Better to treat ambiguous message as maternal than miss a cry for help
- **Fallback**: Unknown messages default to `MATERNAL_MENTAL`
- **Example**: "I feel so alone" → `MATERNAL_MENTAL` (safe default)

### 3. Clear Out-of-Scope Deflection
- **Rule**: Travel/crypto/politics with NO maternal context = `OUT_OF_SCOPE`
- **Response**: "I'm MamiCare, and my role is to support mothers and pregnant women. That topic is outside what I can help with."
- **Example**: "Tell me about bitcoin" → `OUT_OF_SCOPE`

### 4. Daily-Life Simplicity
- **Rule**: Food/chores with NO maternal context = `DAILY_LIFE`
- **Response**: "That sounds fine, love. How are you feeling today?"
- **Example**: "I want cake at the bakery" → `DAILY_LIFE`

## Keyword Coverage

### Maternal Terms (3 languages)
- **English**: baby, child, newborn, toddler, infant, pregnant, pregnancy, breastfeeding, postpartum
- **Kiswahili**: mtoto, mwana, mimba, mjamzito, kunyonyesha, baada ya kuzaa
- **Gikuyu**: mwana, ciana, mwanangu, mimba, kũrũgamĩrĩra kaana

### Mental Health Terms
- **Emotional**: overwhelmed, anxious, depressed, sad, lonely, hopeless, scared, crying
- **Physical Stress**: headache, tired, exhausted, fatigue, giving me a headache
- **Kiswahili**: wasiwasi, huzuni, uchovu, maumivu ya kichwa
- **Gikuyu**: mĩĩciria mĩĩngi, kũrĩra, hinya

### Daily-Life Keywords
- **Food**: cake, bakery, milk, tea, bread, ugali, chapati, maandazi, cooking
- **Activities**: walking, swimming, movie, reading, kutembea, kũtembega
- **Preferences**: like, prefer, enjoy, ninapenda, ngwenda

### Out-of-Scope Keywords
- **Travel**: dubai, paris, mombasa, vacation, likizo, marafiki tu
- **Finance**: bitcoin, crypto, forex, gũtonga, nyũmba cia gũtonga
- **Politics**: vote, election, parliament, chama, kampeni, nifanyie kampeni
- **Tech**: quantum physics, blockchain, machine learning
- **Sports**: football, basketball, ps5, gaming

## Maintenance

### When to Regenerate Dataset

Regenerate the dataset when you:
1. Add new maternal/mental-health terms to `maternal_lexicon.py`
2. Add new daily-life keywords to `daily_life_classifier.py`
3. Add new out-of-scope keywords to `out_of_scope.py`
4. Discover new edge cases in production

**Steps**:
```bash
cd backend

# 1. Update lexicons/keywords in service files
# (Edit maternal_lexicon.py, daily_life_classifier.py, out_of_scope.py)

# 2. Regenerate dataset
python scripts/generate_maternal_intent_dataset.py

# 3. Rerun tests
python tests/test_intent_routing_dataset.py

# 4. Check accuracy - must be >95% overall
```

### Adding New Intent Categories

If you need to add a fourth category (e.g., "CRISIS"):

1. Update `IntentType` in `intent_classifier.py`:
   ```python
   IntentType = Literal["MATERNAL_MENTAL", "DAILY_LIFE", "OUT_OF_SCOPE", "CRISIS"]
   ```

2. Add routing logic in `classify_intent()`:
   ```python
   # Step 0: Crisis detection (takes absolute priority)
   if is_crisis(text):
       return "CRISIS"
   ```

3. Update dataset generator:
   - Add crisis examples to `generate_maternal_intent_dataset.py`
   - Add target counts for crisis category

4. Update tests:
   - Add crisis test cases to `test_intent_routing_dataset.py`

## Files

- `app/services/intent_classifier.py` - Main classifier logic
- `app/services/maternal_lexicon.py` - Maternal mental-health terms
- `app/services/kenya_lexicon.py` - Kenya-specific context (places, food, activities)
- `app/services/out_of_scope.py` - Out-of-scope detection and responses
- `app/services/daily_life_classifier.py` - Daily-life detection and responses
- `scripts/generate_maternal_intent_dataset.py` - Dataset generator
- `tests/test_intent_routing_dataset.py` - Full test suite
- `data/maternal_intent_training_500.jsonl` - Generated dataset

## Performance

**Current Accuracy** (510 examples):
- Overall: 96.7%
- MATERNAL_MENTAL: 96.2%
- DAILY_LIFE: 100%
- OUT_OF_SCOPE: 92.5%

**Critical Cases**: 100% (6/6 pass)

## Example Interactions

### Maternal Mental-Health
```
User: "my child is hungry and it's giving me a headache"
Intent: MATERNAL_MENTAL
Response: [Full maternal mental-health pipeline with RAG, coping strategies, validation]
```

### Daily-Life
```
User: "where can I buy milk"
Intent: DAILY_LIFE
Response: "That sounds fine, love. How are you feeling today?"
```

### Out-of-Scope
```
User: "I want to go to Dubai"
Intent: OUT_OF_SCOPE
Response: "I'm sorry, love. I'm MamiCare, and my role is to support mothers and pregnant women. That topic is outside what I can help with."
```

### Maternal Context Overrides
```
User: "I want milk because my baby won't stop crying and I'm overwhelmed"
Intent: MATERNAL_MENTAL (NOT daily-life, even though "milk" is mentioned)
Response: [Full maternal mental-health pipeline]
```
