"""Utility helpers to normalise multilingual input for heuristic models."""

from __future__ import annotations

from typing import Dict

REPLACEMENTS: Dict[str, str] = {
    # Swahili
    "nimechoka": "tired",
    "nimechoshwa": "tired",
    "nimehuzunika": "sad",
    "nimekata tamaa": "hopeless",
    "siwezi kulala": "can't sleep",
    "kulala": "sleep",
    "nalia": "crying",
    "nimekuwa nikilia": "crying",
    "nina hofu": "scared",
    "ninaogopa": "scared",
    "nina wasiwasi": "anxious",
    "nimechanganyikiwa": "overwhelmed",
    "nimevunjika moyo": "hopeless",
    "ninataka kujiua": "kill myself",
    "kujidhuru": "self-harm",
    "sitaki kuishi": "don't want to live",
    # Kikuyu (Gikuyu)
    "ndîrîa": "sad",
    "ndîkuga": "can't sleep",
    "ndîkorwo ndî": "i am",
    "ndîgûthîtwo": "worried",
    "ndîhûgûra": "scared",
    "ndîceka": "laugh",
    "ndînyûmba": "crying",
    "ndîhota": "can't cope",
    "ndînyonokire": "hopeless",
    "ndîna mawîrîa": "overwhelmed",
    "ndîruga gûtî": "no longer",
    "ngwenda kûgîcokia": "kill myself",
    "ngwenda kûrora na kwîra": "end it all",
}


def normalise_text(text: str) -> str:
    """Replace known multilingual phrases with English equivalents for heuristics."""
    lowered = text.lower()
    for phrase, replacement in REPLACEMENTS.items():
        if phrase in lowered:
            lowered = lowered.replace(phrase, replacement)
    return lowered
