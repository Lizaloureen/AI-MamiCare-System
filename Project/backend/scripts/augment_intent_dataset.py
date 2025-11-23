#!/usr/bin/env python3
"""
Generate enriched intent training samples from lightweight templates.

This script expands the manual intent corpus with diverse phrasings that cover
medical escalation, physical discomfort, relationship stress, self-care
planning, and community-support scenarios in English, Swahili, and Kikuyu.

Usage:
    python backend/scripts/augment_intent_dataset.py

The script writes the augmented samples to
`backend/app/data/raw/manual_intent_expanded.json`, overwriting the file with a
stable, deterministically generated payload. Run it whenever you need to refresh
the curated dataset before `python -m backend.app.data.process_datasets`.
"""

from __future__ import annotations

import json
from itertools import product
from pathlib import Path
from typing import Dict, Iterable, List

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "app" / "data" / "raw"
OUTPUT_FILE = RAW_DIR / "manual_intent_expanded.json"


def build_phrases() -> List[Dict[str, str]]:
    """Return a list of intent-labelled phrases built from templates."""

    phrases: List[Dict[str, str]] = []

    def add(items: Iterable[str], intent: str) -> None:
        for text in items:
            cleaned = text.strip()
            if len(cleaned) >= 12:
                phrases.append({"text": cleaned, "intent": intent})

    # Medical support / escalating symptoms.
    symptoms = [
        "blood pressure keeps spiking",
        "vision is blurring and the headache feels severe",
        "stitches feel hot and swollen",
        "chest feels tight and heavy",
        "breathing feels shallow when the panic hits",
    ]
    timing = ["right now", "tonight", "before morning", "before clinic hours", "before it gets worse"]
    english_medical = [
        f"My {symptom}; should I call my doctor {time}?"
        for symptom, time in product(symptoms, timing)
    ]
    sw_medical = [
        "Ninahitaji kuongea na daktari kuhusu maumivu yanayoongezeka kila usiku, nifanye nini sasa?",
        "Nina hofu shinikizo la damu linaongezeka; niwasiliane na daktari kabla ya kesho?",
        "Makovu yangu yanaonekana kuvimba; ni ishara ya hatari?",
        "Kifua changu kinabana sana, je ninahitaji matibabu ya haraka?",
        "Nimechoka kimaisha na ninajiuliza kama dawa zinafaa kuanza mara moja.",
    ]
    ki_medical = [
        "Ndiri na mutwe ucio ukigua muciara; ndigwate daktari witu mbere ya ruciini?",
        "Mwiri wakwa ukomete kugurura na gikovi; niki githia na mugo ka hari?",
        "Ndina mathira makuhota na maũndũ ma muturire; ndirirwo nĩ mugo?",
        "Ngwenda gukuheana wendo wa muirigu na mugo; ndikwenda kũhe mũiganu ũrĩtathimire.",
    ]
    add(english_medical + sw_medical + ki_medical, "seeking_medical_support")

    # Physical discomfort coping.
    discomfort_templates = [
        "My {body_part} throbs whenever I {activity}; what gentle relief can I try?",
        "I keep waking with {symptom}; can you help me plan a soothing routine?",
        "Nahitaji mbinu ya haraka ya kupunguza {sw_symptom} nikiwa nyumbani.",
        "Ndina {ki_symptom} na ndingwenda utongoria wa guthondeka meci ya kuthithia.",
    ]
    body_parts = ["back", "neck", "wrists", "hips"]
    activities = ["breastfeed", "rock the baby", "stand up", "carry the baby carrier"]
    symptom_map = [
        {"symptom": "nausea", "sw_symptom": "maumivu ya tumbo", "ki_symptom": "magũ ma thumbu"},
        {"symptom": "dizziness", "sw_symptom": "kizunguzungu", "ki_symptom": "kũgegania"},
        {"symptom": "cramps", "sw_symptom": "mashambulizi ya misuli", "ki_symptom": "mĩeti ya mũtugo"},
    ]

    discomfort_phrases: List[str] = []
    for template in discomfort_templates:
        if "{body_part}" in template:
            for part, act in product(body_parts, activities):
                discomfort_phrases.append(template.format(body_part=part, activity=act))
        elif "{symptom}" in template:
            for mapping in symptom_map:
                discomfort_phrases.append(template.format(**mapping))
    add(discomfort_phrases, "coping_physical_discomfort")

    # Relationship stress.
    relationships = [
        "My partner thinks I am overreacting; how can I explain the mental load I carry?",
        "Najisikia kutengwa na marafiki, nitawaombaje msaada bila kuona aibu?",
        "Ndikwenda kugweta andu a mucii maithurano ma kumenya hinya wa mwaki wakwa.",
        "I want a calm script to talk with my mother about respecting the baby's routine.",
        "We keep arguing about night feeds; can you help us share tasks fairly?",
    ]
    add(relationships, "managing_relationships")

    # Self-care planning.
    reset_windows = ["three-minute", "five-minute", "ten-minute"]
    self_care = [
        "I am craving a simple self-care plan that fits between feeds and naps; where do I start?",
        "Naomba orodha ya mbinu rahisi za kujihudumia wiki hii bila kutumia pesa nyingi.",
        "Ndikaria meci mitano ya kugitungata niguo ndirangarirwo ni roho ya uheani.",
    ]
    self_care.extend(
        f"What {window} reset can I try when the house feels chaotic?"
        for window in reset_windows
    )
    add(self_care, "planning_self_care")

    # Community / social support.
    community = [
        "Who in my community offers mother-baby circles I can join this month?",
        "Ninatafuta vikundi vya akina mama mtandaoni vinavyosaidia bila kunihukumu.",
        "Ndiri na njĩra iria ingathie ndũthahe andũ a kanitha matigũheana gũthondeka ita.",
        "Are there hotlines or doulas near me who understand postpartum anxiety?",
        "My neighbor offered help; how do I clearly ask for what would lighten my load?",
    ]
    add(community, "seeking_community_support")

    return phrases


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    samples = build_phrases()
    OUTPUT_FILE.write_text(json.dumps(samples, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(samples)} samples to {OUTPUT_FILE.relative_to(PROJECT_ROOT.parent)}")


if __name__ == "__main__":
    main()
