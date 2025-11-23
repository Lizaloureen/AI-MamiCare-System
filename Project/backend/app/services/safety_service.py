"""Generate crisis escalation messaging."""

from __future__ import annotations

from typing import Dict

from ..i18n import ensure_language_code, translate_phrase

DEFAULT_DISCLAIMER = (
    "I'm here to support you but can't replace professional care. "
    "Please contact a qualified provider if symptoms persist or worsen."
)


def generate_crisis_response(language: str = "en") -> str:
    """Generate a dedicated crisis/emergency response message (multilingual).
    
    Used when HIGH_RISK is detected (self-harm, suicide ideation, etc.).
    """
    lang = ensure_language_code(language)
    
    responses = {
        "en": (
            "I'm really sorry that you're hurting right now. What you're describing sounds very serious, "
            "and you don't have to face it alone.\n\n"
            "➡️ Please contact someone right now who can help keep you safe:\n"
            "• **Kenya**: Call or text 1190 (Befrienders Kenya 24-hour helpline)\n"
            "• **Anywhere**: If you ever feel in immediate danger, go to the nearest emergency department "
            "or call local emergency services.\n\n"
            "While we wait for professional help, take one slow breath. Look around the room and notice:\n"
            "• One thing you can see\n"
            "• One thing you can touch\n"
            "• One sound you can hear\n\n"
            "You've done a brave thing by reaching out. You deserve help and safety."
        ),
        "sw": (
            "Pole sana kwa jinsi unavyohisi sasa. Hii ni hali nzito, na hauko peke yako.\n\n"
            "➡️ Tafadhali piga simu au tuma ujumbe kwa **1190** (Befrienders Kenya) sasa hivi.\n"
            "Ukihisi upo hatarini sana, nenda hospitali iliyo karibu au piga huduma ya dharura.\n\n"
            "Hebu tuvute pumzi moja polepole. Angalia kitu kimoja unachokiona, kitu kimoja unachoweza "
            "kugusa, na sauti moja unayosikia.\n\n"
            "Umefanya jambo la ujasiri kwa kushiriki nami. Unastahili msaada na usalama."
        ),
        "ki": (
            "Ndî wega mûno ûrî kûgûa ûgûtûkûma ũguo. Maûndû ma ûgîa aya nî ma thîna mûno, "
            "na ndwî mûndû waku mûno guoko-inî.\n\n"
            "➡️ Wîgûrûkîe kana ûgîa **1190** (Befrienders Kenya) rîu rîa.\n"
            "Rîrîa ûmenyaga thîna mûtwe-inî, ũrûgamîrîe gûtûkana na nyapî kana thîîni wa nyûmba ya ûthoni.\n\n"
            "Tûtîkanîre tûhote kûpûmûa kîmu. Ona:\n"
            "• Kîndû kîmwe kîrîa ûgîona\n"
            "• Kîndû kîmwe kîrîa ûgûtûma\n"
            "• Mûgambo ũmwe ûgûtûîka\n\n"
            "Ûgûtûmîa ûhoro ũyũ nî ũhoro wa ûgîkûyû mûno. Ûmenyererwo wa msaada na usalama."
        ),
    }
    return responses.get(lang, responses["en"])


def generate_safety_message(language: str) -> Dict[str, str]:
    """Generate a safety message with escalation details (multilingual)."""
    lang = ensure_language_code(language)
    crisis_response = generate_crisis_response(lang)
    
    return {
        "message": crisis_response,
        "resources": "",  # Crisis response includes resources inline
        "disclaimer": translate_phrase("safety_disclaimer", lang) or DEFAULT_DISCLAIMER,
    }
