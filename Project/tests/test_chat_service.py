import sys
import types

import asyncio

import pytest


class _FakeCollection:
    async def insert_one(self, document):
        return document


class _FakeDatabase(dict):
    async def command(self, *_args, **_kwargs):
        return {"ok": 1}

    def __getitem__(self, name):
        return _FakeCollection()


class _FakeClient:
    def __init__(self, *_args, **_kwargs):
        self._db = _FakeDatabase()

    def __getitem__(self, name):
        return self._db

    def close(self):
        pass


fake_motor_module = types.ModuleType("motor.motor_asyncio")
fake_motor_module.AsyncIOMotorClient = _FakeClient
fake_motor_module.AsyncIOMotorDatabase = _FakeDatabase
fake_motor_module.AsyncIOMotorCollection = _FakeCollection

motor_package = types.ModuleType("motor")
motor_package.motor_asyncio = fake_motor_module

sys.modules.setdefault("motor", motor_package)
sys.modules.setdefault("motor.motor_asyncio", fake_motor_module)

pymongo_module = types.ModuleType("pymongo")
pymongo_module.ReturnDocument = types.SimpleNamespace(AFTER="after")
sys.modules.setdefault("pymongo", pymongo_module)

from backend.app.models.nlp import TextAnalysisResponse
from backend.app.services import chat_service
from backend.app.services.safety_service import DEFAULT_DISCLAIMER


def test_process_chat_greeting_returns_welcome(monkeypatch):
    async def fake_analyze_text(message: str, language: str = "en") -> TextAnalysisResponse:
        return TextAnalysisResponse(
            intent="greeting",
            sentiment="neutral",
            symptoms=[],
            risk_level_text="LOW_RISK",
        )

    async def fake_log_interaction(**kwargs):
        fake_log_interaction.called = True

    fake_log_interaction.called = False

    monkeypatch.setattr(chat_service, "analyze_text", fake_analyze_text)
    monkeypatch.setattr(chat_service, "log_interaction", fake_log_interaction)

    async def run():
        return await chat_service.process_chat_message("Hi there", "user-1", "en")

    response, metadata = asyncio.run(run())

    assert "Hi, I'm MamiCare" in response.bot_reply
    assert response.show_disclaimer is False
    assert response.disclaimer_text is None
    assert response.show_risk_badge is False
    assert response.sources == []
    assert response.context_category == "GREETING"
    assert fake_log_interaction.called


def test_process_chat_includes_intent_intro_and_reflection(monkeypatch):
    async def fake_analyze_text(message: str, language: str = "en") -> TextAnalysisResponse:
        return TextAnalysisResponse(
            intent="expressing_overwhelm",
            sentiment="sad",
            symptoms=["tired"],
            risk_level_text="LOW_RISK",
        )

    async def fake_log_interaction(**kwargs):
        pass

    async def fake_generate_empathetic_reply(*_args, **_kwargs):
        return (
            "Here is a focused suggestion for you.",
            ["maternal_resource.pdf"],
            ["here is a focused suggestion for you."],
        )

    monkeypatch.setattr(chat_service, "analyze_text", fake_analyze_text)
    monkeypatch.setattr(chat_service, "log_interaction", fake_log_interaction)
    monkeypatch.setattr(chat_service, "generate_empathetic_reply", fake_generate_empathetic_reply)

    user_text = "I feel overwhelmed and exhausted."
    async def run():
        return await chat_service.process_chat_message(user_text, "user-2", "en")

    response, metadata = asyncio.run(run())

    assert "Thanks for sharing" in response.bot_reply
    assert "Here is a focused suggestion for you." in response.bot_reply
    assert response.sources == ["maternal_resource.pdf"]
    assert response.show_disclaimer is False
    assert metadata["intent"] == "expressing_overwhelm"


def test_positive_sentiment_skips_warning_chunks(monkeypatch):
    async def fake_analyze_text(message: str, language: str = "en") -> TextAnalysisResponse:
        return TextAnalysisResponse(
            intent="sharing_positive",
            sentiment="positive",
            symptoms=[],
            risk_level_text="LOW_RISK",
        )

    async def fake_log_interaction(**kwargs):
        pass

    async def fake_generate_empathetic_reply(*_args, **_kwargs):
        return (
            "Positive intro\n\nCelebrating Joyful Moments\n\nKeep celebrating.",
            ["maternal_positive_moments_en.txt"],
            ["Celebrating Joyful Moments"],
        )

    monkeypatch.setattr(chat_service, "analyze_text", fake_analyze_text)
    monkeypatch.setattr(chat_service, "log_interaction", fake_log_interaction)
    monkeypatch.setattr(chat_service, "generate_empathetic_reply", fake_generate_empathetic_reply)

    async def run():
        return await chat_service.process_chat_message("I am feeling so happy today!", "user-3", "en")

    response, metadata = asyncio.run(run())

    assert "Warning Signs" not in response.bot_reply
    assert "Keep celebrating" in response.bot_reply
    assert response.show_disclaimer is False
    assert metadata["intent"] == "sharing_positive"


def test_high_risk_triggers_safety_escalation(monkeypatch):
    async def fake_analyze_text(message: str, language: str = "en") -> TextAnalysisResponse:
        return TextAnalysisResponse(
            intent="expressing_distress",
            sentiment="sad",
            symptoms=["hopeless"],
            risk_level_text="HIGH_RISK",
        )

    async def fake_log_interaction(**kwargs):
        fake_log_interaction.called = True

    fake_log_interaction.called = False

    async def fake_generate_empathetic_reply(*_args, **_kwargs):
        raise AssertionError("RAG should not be invoked for high-risk turns")

    monkeypatch.setattr(chat_service, "analyze_text", fake_analyze_text)
    monkeypatch.setattr(chat_service, "log_interaction", fake_log_interaction)
    monkeypatch.setattr(chat_service, "generate_empathetic_reply", fake_generate_empathetic_reply)

    async def run():
        return await chat_service.process_chat_message("I wanna die", "user-high", "en")

    response, metadata = asyncio.run(run())

    assert "hotline" in response.bot_reply.lower()
    assert response.escalation is True
    assert response.show_risk_badge is True
    assert response.show_disclaimer is True
    assert response.disclaimer_text
    assert response.disclaimer_text not in response.bot_reply
    assert response.sources == []
    assert metadata["risk_level_text"] == "HIGH_RISK"
    assert fake_log_interaction.called
