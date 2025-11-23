import pytest

from backend.app.i18n import ensure_language_code, translate_phrase


def test_ensure_language_code_defaults_to_english():
    assert ensure_language_code(None) == "en"
    assert ensure_language_code("de") == "en"


def test_translate_phrase_falls_back_to_english():
    phrase = translate_phrase("welcome_message", "sw")
    assert "MamiCare" in phrase
    default_phrase = translate_phrase("nonexistent", "sw")
    assert default_phrase == ""
