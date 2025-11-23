#!/usr/bin/env python3
"""
Generate ~500 labeled intent examples for MamiCare.

Intents:
- MATERNAL_MENTAL: pregnancy/postpartum + feelings, worry, overwhelm, etc.
- DAILY_LIFE: light neutral tasks / preferences (ok small talk).
- OUT_OF_SCOPE: travel, crypto, politics, random stuff (no maternal context).

Languages:
- en (English)
- sw (Kiswahili)
- ki (Gikuyu)

Output:
- data/maternal_intent_training_500.jsonl
"""

import json
from pathlib import Path
import random

random.seed(21)

OUT_PATH = Path("data/maternal_intent_training_500.jsonl")
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

maternal_en = [
    ("My baby cried all night and now I feel so overwhelmed", "postpartum_overwhelm"),
    ("I want milk because my child is hungry and it's giving me a headache", "postpartum_stress"),
    ("Caring for the baby alone makes me so tired and emotional", "postpartum_fatigue"),
    ("Feeding the baby every two hours is stressing me so much", "feeding_stress"),
    ("My toddler keeps screaming and it's making my mind shut down", "child_behavior_stress"),
    ("I feel guilty because I get irritated when my baby won't sleep", "maternal_guilt"),
    ("The crying gives me headaches and makes me feel so low", "crying_headache"),
    ("My newborn won't latch and I'm starting to feel hopeless", "breastfeeding_distress"),
    ("I'm pregnant and so anxious about everything", "pregnancy_anxiety"),
    ("I feel lonely during my pregnancy and I don't know who to talk to", "pregnancy_loneliness"),
    ("I am scared something will happen to my baby and I can't relax", "intrusive_worry"),
    ("After giving birth I feel empty and sad inside", "postpartum_low_mood"),
    ("I feel like a bad mother when I can't calm my baby", "maternal_guilt"),
    ("Sometimes I just want to hide from everyone because I'm so tired with the baby", "withdrawal"),
    ("I love my baby but I feel overwhelmed all the time", "mixed_emotions"),
    ("I cry at night when everyone is asleep and the baby is finally quiet", "night_time_distress"),
    ("I feel anxious every time the baby coughs", "baby_health_anxiety"),
    ("I'm worried I will not be a good mum", "self_doubt"),
    ("I am pregnant and I can't stop overthinking about the birth", "birth_fear"),
    ("I feel like I have no help and it's all on me", "lack_support"),
]

maternal_sw = [
    ("Nataka kununua maziwa, mtoto ana njaa na kichwa kinaniuma", "postpartum_stress"),
    ("Mtoto analia usiku kucha na najisikia kuzidiwa", "postpartum_overwhelm"),
    ("Nimechoka sana kumtunza mtoto peke yangu", "postpartum_fatigue"),
    ("Nina wasiwasi sana kwa sababu ya ujauzito wangu", "pregnancy_anxiety"),
    ("Najisikia mpweke sana kipindi hiki cha ujauzito", "pregnancy_loneliness"),
    ("Kumlala mtoto kila saa kunanichosha kiakili", "caregiving_overload"),
    ("Kilio cha mtoto kinanipa maumivu ya kichwa na huzuni", "crying_headache"),
    ("Najihisi mama mbaya wakati siwezi kumbembeleza mtoto", "maternal_guilt"),
    ("Baada ya kujifungua ninahisi huzuni sana bila sababu", "postpartum_low_mood"),
    ("Najisikia kuchoka kiakili kila siku na mtoto mchanga", "mental_exhaustion"),
]

maternal_ki = [
    ("Ngwenda gũcooka maziwa nĩ ũndũ wa mwana nĩ mũgũnda na ndĩ na mũtwe mũno", "postpartum_stress"),
    ("Mwana ndaraga gũtua na ndĩ gũcookerwo na mũoyo", "postpartum_overwhelm"),
    ("Kũtia mũno mwana mũthenya wothe no gũkũnyitia mũoyo", "caregiving_overload"),
    ("Ndĩ na mimba na ndĩ na mawazo mũno", "pregnancy_anxiety"),
    ("Ndĩ nginya nginya mũno tondũ ndĩ hendereire kũheana ũndũ wa mwana wakwa", "maternal_guilt"),
    ("Ndĩ nginya kũrĩra igũrũ rĩa thiku tondũ ndĩ hinya mũno ta mũtumia ũcio ũrĩ na mwana mũthoni", "night_time_distress"),
    ("Mwana akĩria kũrira mũno ndĩ tio ndĩ na hinya wa mũoyo", "crying_distress"),
]

daily_en = [
    ("where can I buy milk", "simple_query"),
    ("I like cake", "preference"),
    ("I want cake at the bakery", "food_task"),
    ("I want to cook ugali tonight", "food_task"),
    ("I enjoy walking in the evening", "activity"),
    ("I want to watch a movie later", "activity"),
    ("I am hungry", "simple_state"),
    ("I want tea and bread", "food_task"),
]

daily_sw = [
    ("Ninapenda maandazi", "preference"),
    ("Nataka kupika ugali leo jioni", "food_task"),
    ("Nataka kutembea jioni", "activity"),
    ("Nina njaa", "simple_state"),
    ("Nataka chai na mkate", "food_task"),
]

daily_ki = [
    ("Ngwenda gũcooka ugali", "food_task"),
    ("Ngwenda kũtembega gũcoka mbere ya nyũmba", "activity"),
    ("Ndĩ na njaa", "simple_state"),
    ("Ngwenda kũnyua chai na mkate", "food_task"),
]

oos_en = [
    ("I want to go to dubai", "travel_unrelated"),
    ("Tell me about bitcoin", "crypto"),
    ("Who should I vote for", "politics"),
    ("How do I make money fast", "finance"),
    ("Explain quantum physics to me", "random_knowledge"),
    ("What is the best football team", "sports"),
]

oos_sw = [
    ("Nataka kwenda Paris likizo", "travel_unrelated"),
    ("Nifundishe forex trading", "finance"),
    ("Nataka kujua kuhusu crypto", "crypto"),
    ("Ni chama gani nifanyie kampeni", "politics"),
]

oos_ki = [
    ("Ngwenda gũthiĩ Mũmbasa na marafiki tu", "travel_unrelated"),
    ("Nyũmba cia gũtonga nĩ ciehe mũno irĩa?", "finance"),
    ("Ngwenda kũigua ũhoro wa bitcoin", "crypto"),
]


def expand_variants(base, lang, intent, count):
    """
    Take a list of (text, category) and expand to approx `count` examples
    by adding small variations like 'today', 'these days', 'recently', etc.
    """
    variants = []
    suffixes = ["", " today", " these days", " lately", " nowadays"]
    prefixes = ["", "Honestly, ", "Sometimes ", "Lately ", "These days "]

    while len(variants) < count:
        text, cat = random.choice(base)
        pre = random.choice(prefixes)
        suf = random.choice(suffixes)
        full = f"{pre}{text}{suf}".strip()
        variants.append(
            {
                "text": full,
                "intent": intent,
                "category": cat,
                "lang": lang,
            }
        )
    return variants


def main():
    examples = []

    # Target counts (roughly 500 total)
    target = {
        "MATERNAL_MENTAL_en": 220,
        "MATERNAL_MENTAL_sw": 90,
        "MATERNAL_MENTAL_ki": 60,
        "DAILY_LIFE_en": 50,
        "DAILY_LIFE_sw": 30,
        "DAILY_LIFE_ki": 20,
        "OUT_OF_SCOPE_en": 20,
        "OUT_OF_SCOPE_sw": 10,
        "OUT_OF_SCOPE_ki": 10,
    }

    examples += expand_variants(maternal_en, "en", "MATERNAL_MENTAL", target["MATERNAL_MENTAL_en"])
    examples += expand_variants(maternal_sw, "sw", "MATERNAL_MENTAL", target["MATERNAL_MENTAL_sw"])
    examples += expand_variants(maternal_ki, "ki", "MATERNAL_MENTAL", target["MATERNAL_MENTAL_ki"])

    examples += expand_variants(daily_en, "en", "DAILY_LIFE", target["DAILY_LIFE_en"])
    examples += expand_variants(daily_sw, "sw", "DAILY_LIFE", target["DAILY_LIFE_sw"])
    examples += expand_variants(daily_ki, "ki", "DAILY_LIFE", target["DAILY_LIFE_ki"])

    examples += expand_variants(oos_en, "en", "OUT_OF_SCOPE", target["OUT_OF_SCOPE_en"])
    examples += expand_variants(oos_sw, "sw", "OUT_OF_SCOPE", target["OUT_OF_SCOPE_sw"])
    examples += expand_variants(oos_ki, "ki", "OUT_OF_SCOPE", target["OUT_OF_SCOPE_ki"])

    # Shuffle to mix intents & languages
    random.shuffle(examples)

    print(f"Generated {len(examples)} examples")
    with OUT_PATH.open("w", encoding="utf-8") as f:
        for ex in examples:
            f.write(json.dumps(ex, ensure_ascii=False) + "\n")

    print(f"Dataset written to: {OUT_PATH}")
    
    # Print distribution
    by_intent = {}
    for ex in examples:
        intent = ex["intent"]
        by_intent[intent] = by_intent.get(intent, 0) + 1
    
    print(f"\nDistribution:")
    for intent, count in sorted(by_intent.items()):
        print(f"  {intent}: {count}")


if __name__ == "__main__":
    main()
