"""
CRISIS RESPONSE TEMPLATES
=========================

Crisis intervention templates for self-harm and suicidal ideation.

CRITICAL: These are used when user expresses intent to harm themselves.
"""

from typing import Literal


Language = Literal["en", "sw", "ki"]


def build_crisis_reply(lang: str = "en") -> str:
    """
    Build crisis intervention response for self-harm ideation.
    
    CRITICAL SAFETY RESPONSE:
    - Acknowledges the severity
    - Emphasizes life value
    - Provides emergency guidance
    - Offers immediate support
    
    Args:
        lang: Language code (en, sw, ki)
        
    Returns:
        Crisis intervention message
    """
    lang = (lang or "en").lower()
    
    if lang == "sw":
        return (
            "Nimesikia ulichoandika, mpendwa, na ninaona una maumivu makubwa sana. "
            "Mawazo ya kutaka kujiumiza si jambo dogo, na maisha yako ni muhimu sana.\n\n"
            "⚠️ Kama uko kwenye hatari sasa hivi, tafadhali wasiliana na huduma za dharura "
            "au nenda hospitali iliyo karibu haraka iwezekanavyo.\n\n"
            "📞 Kenya Crisis Helpline: 1190 (24/7, bila malipo)\n\n"
            "Kama unaweza, tafuta mtu unayemwamini umwambie unavyojisikia. "
            "Huhitaji kubeba hili peke yako. Niko hapa kukusikiliza bila kuhukumu."
        )
    
    if lang == "ki":
        return (
            "Ndĩrakũigua ũrĩa wandĩkĩte, mũndũ wakwa, na nĩndĩrona ũrĩ na ruo rũnene mũno. "
            "Meciiria ma kwenda kwĩhĩtia ti ũndũ mũhũthũ, na mũoyo waku nĩ wa bata mũno.\n\n"
            "⚠️ Ũngĩkorwo ũrĩ ha kĩgũrũ rĩu rĩu, rĩnga kũheana ũhoro na andũ a kũhuthũraga "
            "kana ũthiĩ kũrĩa ithamarĩria rĩa thirikari rĩa handũ hakũre narua o ũrĩa ũngĩhota.\n\n"
            "📞 Kenya Crisis Helpline: 1190 (thiku cia 24/7, hatarĩ na thogora)\n\n"
            "Ũngĩhota, carĩria mũndũ ũrĩa wendaga ũmũhe ũhoro wa ũrĩa ũracĩra. "
            "Ndũkabataire kũgwatanĩria ũhoro ũyũ wiki. Ndĩ haha gũgũthikĩrĩria."
        )
    
    # English (default)
    return (
        "I'm really glad you told me this. Wanting to hurt yourself or end your life is a sign "
        "that things have been unbearably heavy. Your life matters deeply, and you don't have to hold "
        "this alone.\n\n"
        "⚠️ If you are in immediate danger, please contact your local emergency number or go to the "
        "nearest hospital right now.\n\n"
        "📞 Kenya Crisis Helpline: 1190 (24/7, free)\n"
        "📞 International: Befrienders Worldwide (befrienders.org)\n\n"
        "If you can, reach out to someone you trust and let them know you're not okay. "
        "I'm here with you, without judgment."
    )


def get_crisis_resources(lang: str = "en") -> dict:
    """
    Get crisis resources for the given language.
    
    Returns:
        Dict with helpline numbers and resources
    """
    lang = (lang or "en").lower()
    
    resources = {
        "en": {
            "helpline": "1190",
            "helpline_name": "Kenya Crisis Helpline",
            "available": "24/7, free",
            "international": "Befrienders Worldwide (befrienders.org)",
        },
        "sw": {
            "helpline": "1190",
            "helpline_name": "Huduma ya Msaada wa Dharura Kenya",
            "available": "24/7, bila malipo",
            "international": "Befrienders Worldwide (befrienders.org)",
        },
        "ki": {
            "helpline": "1190",
            "helpline_name": "Kenya Crisis Helpline",
            "available": "thiku cia 24/7, hatarĩ na thogora",
            "international": "Befrienders Worldwide (befrienders.org)",
        },
    }
    
    return resources.get(lang, resources["en"])
