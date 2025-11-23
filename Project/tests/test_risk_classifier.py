import sys
import types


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


motor_module = types.ModuleType("motor.motor_asyncio")
motor_module.AsyncIOMotorClient = _FakeClient
motor_module.AsyncIOMotorCollection = _FakeCollection
motor_module.AsyncIOMotorDatabase = _FakeDatabase

motor_package = types.ModuleType("motor")
motor_package.motor_asyncio = motor_module

sys.modules.setdefault("motor", motor_package)
sys.modules.setdefault("motor.motor_asyncio", motor_module)

pymongo_module = types.ModuleType("pymongo")
pymongo_module.ReturnDocument = types.SimpleNamespace(AFTER="after")
sys.modules.setdefault("pymongo", pymongo_module)

from backend.app.ml.risk_classifier import risk_classifier


def test_risk_classifier_detects_high_risk():
    text = "I feel hopeless and I want to end it all"
    result = risk_classifier.assess(text, sentiment="sad", symptoms=["hopeless"])
    assert result == "HIGH_RISK"


def test_risk_classifier_default_low():
    text = "I am feeling tired but coping"
    result = risk_classifier.assess(text, sentiment="neutral", symptoms=[])
    assert result == "LOW_RISK"


def test_risk_classifier_detects_high_risk_swahili():
    text = "Nataka kujiua leo"
    result = risk_classifier.assess(text, sentiment="sad", symptoms=[])
    assert result == "HIGH_RISK"


def test_risk_classifier_detects_high_risk_colloquial():
    text = "I wanna die and disappear"
    result = risk_classifier.assess(text, sentiment="sad", symptoms=[])
    assert result == "HIGH_RISK"


def test_risk_classifier_detects_high_risk_single_word():
    text = "killing"
    result = risk_classifier.assess(text, sentiment="sad", symptoms=[])
    assert result == "HIGH_RISK"


def test_risk_classifier_detects_high_risk_murdering():
    text = "murdering"
    result = risk_classifier.assess(text, sentiment="sad", symptoms=[])
    assert result == "HIGH_RISK"


def test_risk_classifier_detects_high_risk_self_harm_variants():
    phrases = [
        "I want to cut myself",
        "thinking about cutting myself",
        "I might burn myself tonight",
        "considering burning myself",
        "take poison and end it",
        "drinking poison sounds easier",
        "ingest poison to stop this pain",
        "kill my baby right now",
        "die baby die",
        "hurt the baby tonight",
        "Nataka kujichoma leo",
        "Ningependa kujikatakata",
        "Nimesikia kunywa sumu ili nimalize",
        "Nataka kuua mtoto",
        "Nataka kuumiza mtoto",
    ]
    for phrase in phrases:
        result = risk_classifier.assess(phrase, sentiment="sad", symptoms=[])
        assert result == "HIGH_RISK"
