import pytest
import asyncio
from backend.app.services import followup
from backend.app.services import chat_service
from backend.app.models.nlp import TextAnalysisResponse

def test_generate_contextual_followup_en_basic():
    question = followup.generate_contextual_followup_en("anxiety", "I am worried", [])
    assert question in followup.FOLLOWUP_QUESTIONS["anxiety"]

def test_generate_contextual_followup_en_avoids_repetition():
    history = ["Is there something specific on your mind right now?"]
    # Force anxiety intent
    # We expect it to pick something else from the list
    for _ in range(10):
        question = followup.generate_contextual_followup_en("anxiety", "I am worried", history)
        assert question != "Is there something specific on your mind right now?"

def test_get_manual_override():
    override = followup.get_manual_override("anxiety", "sw")
    assert override == "Je, kuna jambo maalum linalokutia wasiwasi leo?"
    
    override_none = followup.get_manual_override("unknown_intent", "sw")
    assert override_none is None

@pytest.mark.asyncio
async def test_process_chat_appends_followup(monkeypatch):
    # Mock dependencies
    async def fake_analyze_text(message: str, language: str = "en") -> TextAnalysisResponse:
        return TextAnalysisResponse(
            intent="anxiety",
            sentiment="negative",
            symptoms=[],
            risk_level_text="LOW_RISK",
        )

    async def fake_log_interaction(**kwargs):
        pass

    async def fake_generate_empathetic_reply(*_args, **_kwargs):
        return ("RAG reply", [], [])

    monkeypatch.setattr(chat_service, "analyze_text", fake_analyze_text)
    monkeypatch.setattr(chat_service, "log_interaction", fake_log_interaction)
    monkeypatch.setattr(chat_service, "generate_empathetic_reply", fake_generate_empathetic_reply)
    
    # Mock classify_context to return EMOTIONAL so it hits the logic
    monkeypatch.setattr(chat_service, "classify_context", lambda *args: "EMOTIONAL")

    response, _ = await chat_service.process_chat_message("I am anxious", "user-test", "en")
    
    # Check if any anxiety follow-up is in the response
    found = False
    for q in followup.FOLLOWUP_QUESTIONS["anxiety"]:
        if q in response.bot_reply:
            found = True
            break
    assert found, "Follow-up question not found in bot reply"

@pytest.mark.asyncio
async def test_process_chat_uses_manual_override(monkeypatch):
    # Mock dependencies
    async def fake_analyze_text(message: str, language: str = "en") -> TextAnalysisResponse:
        return TextAnalysisResponse(
            intent="anxiety",
            sentiment="negative",
            symptoms=[],
            risk_level_text="LOW_RISK",
        )

    async def fake_log_interaction(**kwargs):
        pass

    async def fake_generate_empathetic_reply(*_args, **_kwargs):
        return ("RAG reply", [], [])
        
    # Mock translation to return dummy text so we can verify override is used
    def fake_translate_from_english(text, lang):
        return f"Translated: {text}"

    monkeypatch.setattr(chat_service, "analyze_text", fake_analyze_text)
    monkeypatch.setattr(chat_service, "log_interaction", fake_log_interaction)
    monkeypatch.setattr(chat_service, "generate_empathetic_reply", fake_generate_empathetic_reply)
    monkeypatch.setattr(chat_service, "classify_context", lambda *args: "EMOTIONAL")
    monkeypatch.setattr(chat_service, "translate_from_english", fake_translate_from_english)
    monkeypatch.setattr(chat_service, "translate_to_english", lambda t, l: t) # Identity

    response, _ = await chat_service.process_chat_message("Nina wasiwasi", "user-sw", "sw")
    
    # Check for Swahili override
    expected_override = followup.INTENT_OVERRIDES["anxiety"]["sw"]
    assert expected_override in response.bot_reply
