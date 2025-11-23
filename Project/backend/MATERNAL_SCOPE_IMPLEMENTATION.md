# Maternal Mental-Health Scope Implementation

## Summary

Implemented Kenya-context-aware maternal mental-health scope routing to ensure MamiCare **ONLY** supports the mental/emotional wellbeing of:
1. Women who are currently pregnant, OR
2. Women in the postpartum/after-birth period

## Files Created

### 1. `app/services/kenya_lexicon.py` (189 lines)
**Purpose**: Kenya-specific context detection across English, Kiswahili, and Gikuyu

**Data Structures**:
- `KENYA_CITIES`: Major towns/cities (Nairobi, Mombasa, Kisumu, etc.)
- `KENYA_COUNTIES`: All 47 counties
- `KENYA_PLACE_TERMS`: Generic words (village, kijiji, gĩcagi, mtaa, estate)
- `FOOD_KEYWORDS`: Food and treats (ugali, chapati, githeri, cake, bakery, chai)
- `ACTIVITY_KEYWORDS`: Leisure activities (swimming, kuogelea, gym, shopping, movie)

**Functions**:
- `contains_kenya_place(text)` → bool
- `contains_food_or_treat(text)` → bool
- `contains_leisure_activity(text)` → bool
- `has_kenya_context(text)` → bool

### 2. `app/services/maternal_lexicon.py` (283 lines)
**Purpose**: Maternal and mental-health keyword library for scope detection

**Data Structures**:
- `MATERNAL_TERMS`: Pregnancy/postpartum terms in English, Kiswahili, Gikuyu
  - Pregnancy: pregnant, ujauzito, mimba, expecting, trimester
  - Postpartum: postpartum, baada ya kujifungua, c-section, stitches
  - Baby care: breastfeeding, maziwa ya mama, newborn
  
- `MENTAL_HEALTH_TERMS`: Emotional wellbeing terms in all 3 languages
  - Sadness: sad, huzuni, kĩeha
  - Anxiety: anxious, wasiwasi, thikĩrĩrĩro
  - Stress: overwhelmed, stressed, nimevurugika
  - Other: lonely, guilty, angry, can't cope

**Functions**:
- `contains_maternal_term(text)` → bool
- `contains_mental_health_term(text)` → bool
- `is_maternal_mental_context(text)` → bool (maternal + mental health)
- `is_maternal_with_place_or_activity(text)` → bool (maternal + place/food/activity)
- `is_in_maternal_mental_scope(text)` → bool (MASTER CHECK)

## Routing Logic Updated

### In `app/services/chat_service.py`

**New Import**:
```python
from ..services.maternal_lexicon import (
    is_maternal_mental_context,
    is_maternal_with_place_or_activity,
    is_in_maternal_mental_scope,
)
```

**Routing Order** (lines 930-995):
1. **Translation** (if needed)
2. **Maternal Mental-Health Scope Check** (NEW)
   - If `is_in_maternal_mental_scope(text)` → ALLOW THROUGH to maternal pipeline
   - Skip OUT_OF_SCOPE and DAILY_LIFE filters
3. **Out-of-Scope Filter** (only if NOT in maternal scope)
   - Pure travel/crypto/sports → OUT_OF_SCOPE response
4. **Daily-Life Filter** (only if NOT in maternal scope)
   - Pure food/activities → DAILY_LIFE response
5. **Maternal Mental-Health Pipeline**
   - NLP analysis, crisis detection, RAG, risk assessment, EPDS, etc.

## Test Results

### Test Cases (all passing):

**OUT OF SCOPE** (no maternal context):
- ✓ "let's go to Dubai" → OUT_OF_SCOPE
- ✓ "Nataka kuenda Nairobi kushop" → OUT_OF_SCOPE
- ✓ "teach me crypto" → OUT_OF_SCOPE

**DAILY LIFE** (no maternal context):
- ✓ "I'm hungry" → DAILY_LIFE
- ✓ "I love ugali and cake" → DAILY_LIFE
- ✓ "bakery?" → DAILY_LIFE

**MATERNAL PIPELINE** (explicit mental health):
- ✓ "I'm pregnant and feeling so anxious" → MATERNAL_PIPELINE
- ✓ "Nina ujauzito na nimejawa na wasiwasi" → MATERNAL_PIPELINE
- ✓ "I just gave birth and I cry all the time" → MATERNAL_PIPELINE

**MATERNAL PIPELINE** (implicit emotion via place/activity):
- ✓ "I want to go swimming but my stitches from postpartum hurt" → MATERNAL_PIPELINE
- ✓ "Nataka kuenda Mombasa lakini nina ujauzito mkubwa" → MATERNAL_PIPELINE
- ✓ "I'm pregnant and want to travel to Mombasa" → MATERNAL_PIPELINE

## Key Behaviors

### What MamiCare NOW Does:
1. **Blocks non-maternal topics**: Dubai, crypto, sports, politics → OUT_OF_SCOPE
2. **Allows simple daily life**: "I'm hungry" → Warm acknowledgment
3. **Prioritizes maternal context**: ANY pregnancy/postpartum mention → In scope
4. **Catches implicit concerns**: "Pregnant + want to swim" → Mental-health support

### Examples:

#### Pure Travel (NO maternal context):
**Input**: "let's go to Dubai"  
**Route**: OUT_OF_SCOPE  
**Response**: "I'm sorry, love. I'm MamiCare, and my role is to support the wellbeing of mothers and pregnant women. That topic is outside what I can help with."

#### Pure Food (NO maternal context):
**Input**: "I'm hungry"  
**Route**: DAILY_LIFE  
**Response**: "That sounds fine, love. How are you feeling today?"

#### Maternal + Mental Health (EXPLICIT):
**Input**: "I'm pregnant and feeling so anxious"  
**Route**: MATERNAL_PIPELINE  
**Response**: [Full mental-health support with RAG, validation, coping strategies]

#### Maternal + Place (IMPLICIT emotion):
**Input**: "I want to go swimming but my postpartum stitches hurt"  
**Route**: MATERNAL_PIPELINE  
**Response**: [Validates concern, explores emotional impact, suggests gentle care]

#### Maternal + Travel (IMPLICIT concern):
**Input**: "Nataka kuenda Mombasa lakini nina ujauzito mkubwa"  
*(I want to go to Mombasa but I'm heavily pregnant)*  
**Route**: MATERNAL_PIPELINE  
**Response**: [Explores feelings about travel while pregnant, validates concerns]

## Next Steps

**To activate changes**:
1. Restart the backend server
2. Test with real messages in all 3 languages
3. Verify legacy phrases are stripped from responses

**Files to test**:
- `backend/test_standalone.py` - Standalone logic test (✓ all passing)
- `backend/test_scope_quick.py` - Module import test
- `backend/test_maternal_scope.py` - Comprehensive test suite

## Implementation Notes

- **Multilingual**: Full support for English, Kiswahili, and Gikuyu
- **Defensive**: Maternal context ALWAYS pulls message in-scope
- **Focused**: Pure travel/food/activities without maternal context → filtered out
- **Implicit Support**: Recognizes that "pregnant + wants to travel" implies emotional consideration
- **Legacy Cleanup**: `strip_legacy_phrases()` removes problematic patterns from all responses
