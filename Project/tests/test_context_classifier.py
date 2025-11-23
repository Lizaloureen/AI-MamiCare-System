"""Tests for context classifier module (v3.0).

Tests the lightweight message classifier that routes messages to appropriate
response paths (GREETING, CRISIS, EMOTIONAL, INFORMATIONAL).
"""

import pytest

from backend.app.services.context_classifier import classify_context, should_bypass_rag


class TestContextClassifier:
    """Test suite for context classification logic."""

    def test_greeting_english_short(self):
        """Test short English greetings."""
        assert classify_context("hi", "en") == "GREETING"
        assert classify_context("hello", "en") == "GREETING"
        assert classify_context("hey there", "en") == "GREETING"
        assert classify_context("good morning", "en") == "GREETING"

    def test_greeting_swahili_short(self):
        """Test short Swahili greetings."""
        assert classify_context("habari", "sw") == "GREETING"
        assert classify_context("sasa", "sw") == "GREETING"
        assert classify_context("mambo", "sw") == "GREETING"

    def test_greeting_gikuyu_short(self):
        """Test short Gikuyu greetings."""
        assert classify_context("wĩ mwega", "ki") == "GREETING"
        assert classify_context("nĩ wĩ mwega", "ki") == "GREETING"

    def test_greeting_too_long_not_classified_as_greeting(self):
        """Test that longer messages with greetings are not classified as GREETING."""
        # More than 3 words should not be GREETING (unless very short words)
        message = "hello I am feeling really sad today"
        # This should be EMOTIONAL due to "sad" keyword
        assert classify_context(message, "en") == "EMOTIONAL"

    def test_crisis_english(self):
        """Test crisis keywords in English."""
        assert classify_context("I want to hurt myself", "en") == "CRISIS"
        assert classify_context("thinking about suicide", "en") == "CRISIS"
        assert classify_context("I am dying", "en") == "CRISIS"
        assert classify_context("end my life", "en") == "CRISIS"
        assert classify_context("better off dead", "en") == "CRISIS"
        assert classify_context("can't go on", "en") == "CRISIS"

    def test_crisis_swahili(self):
        """Test crisis keywords in Swahili."""
        assert classify_context("nijiue", "sw") == "CRISIS"
        assert classify_context("kujiua", "sw") == "CRISIS"
        assert classify_context("hatuwezi kuendelea", "sw") == "CRISIS"

    def test_crisis_gikuyu(self):
        """Test crisis keywords in Gikuyu."""
        assert classify_context("ndĩkwĩũraga", "ki") == "CRISIS"
        assert classify_context("gũkua", "ki") == "CRISIS"

    def test_emotional_english(self):
        """Test emotional keywords in English."""
        assert classify_context("I feel so sad", "en") == "EMOTIONAL"
        assert classify_context("I am tired", "en") == "EMOTIONAL"
        assert classify_context("feeling lonely", "en") == "EMOTIONAL"
        assert classify_context("I'm worried", "en") == "EMOTIONAL"
        assert classify_context("scared about birth", "en") == "EMOTIONAL"
        assert classify_context("I feel depressed", "en") == "EMOTIONAL"
        assert classify_context("crying a lot", "en") == "EMOTIONAL"
        assert classify_context("overwhelmed", "en") == "EMOTIONAL"
        assert classify_context("I feel hopeless", "en") == "EMOTIONAL"
        assert classify_context("can't sleep", "en") == "EMOTIONAL"

    def test_emotional_swahili(self):
        """Test emotional keywords in Swahili."""
        assert classify_context("nina huzuni", "sw") == "EMOTIONAL"
        assert classify_context("uchovu mwingi", "sw") == "EMOTIONAL"
        assert classify_context("nina wasiwasi", "sw") == "EMOTIONAL"
        assert classify_context("hofu", "sw") == "EMOTIONAL"

    def test_emotional_gikuyu(self):
        """Test emotional keywords in Gikuyu."""
        assert classify_context("ndĩ kĩeha", "ki") == "EMOTIONAL"
        assert classify_context("ũgũtũka", "ki") == "EMOTIONAL"
        assert classify_context("kĩgĩtĩ", "ki") == "EMOTIONAL"

    def test_emotional_with_pain(self):
        """Test that physical discomfort with emotion is EMOTIONAL."""
        assert classify_context("I'm in pain and scared", "en") == "EMOTIONAL"
        assert classify_context("headache and feeling sad", "en") == "EMOTIONAL"

    def test_informational_english(self):
        """Test informational/medical queries in English."""
        assert classify_context("I have a fever", "en") == "INFORMATIONAL"
        assert classify_context("headache", "en") == "INFORMATIONAL"
        assert classify_context("what should I eat?", "en") == "INFORMATIONAL"
        assert classify_context("tell me about breastfeeding", "en") == "INFORMATIONAL"
        assert classify_context("advice on baby care", "en") == "INFORMATIONAL"
        assert classify_context("bleeding after birth", "en") == "INFORMATIONAL"
        assert classify_context("high temperature", "en") == "INFORMATIONAL"

    def test_informational_swahili(self):
        """Test informational queries in Swahili."""
        assert classify_context("nina homa", "sw") == "INFORMATIONAL"
        assert classify_context("kichwa kinauma", "sw") == "INFORMATIONAL"
        assert classify_context("niambie kuhusu", "sw") == "INFORMATIONAL"

    def test_informational_gikuyu(self):
        """Test informational queries in Gikuyu."""
        assert classify_context("ndĩ ũrũaru", "ki") == "INFORMATIONAL"
        assert classify_context("mũtwe", "ki") == "INFORMATIONAL"

    def test_default_to_informational(self):
        """Test that unmatched messages default to INFORMATIONAL."""
        assert classify_context("random neutral statement", "en") == "INFORMATIONAL"
        assert classify_context("talking about the weather", "en") == "INFORMATIONAL"

    def test_crisis_overrides_other_categories(self):
        """Test that crisis keywords take highest priority."""
        # Even if message has greeting words, crisis should win
        assert classify_context("hi I want to kill myself", "en") == "CRISIS"
        # Even with emotional words
        assert classify_context("I am sad and want to end my life", "en") == "CRISIS"


class TestLatencyGuard:
    """Test suite for RAG bypass logic."""

    def test_bypass_rag_for_greeting(self):
        """Test that GREETING always bypasses RAG."""
        assert should_bypass_rag("GREETING", 0.0) == True
        assert should_bypass_rag("GREETING", 0.5) == True
        assert should_bypass_rag("GREETING", 2.0) == True

    def test_bypass_rag_for_crisis(self):
        """Test that CRISIS always bypasses RAG."""
        assert should_bypass_rag("CRISIS", 0.0) == True
        assert should_bypass_rag("CRISIS", 0.5) == True
        assert should_bypass_rag("CRISIS", 2.0) == True

    def test_no_bypass_for_emotional_when_fast(self):
        """Test that EMOTIONAL uses RAG when processing is fast."""
        assert should_bypass_rag("EMOTIONAL", 0.0) == False
        assert should_bypass_rag("EMOTIONAL", 0.5) == False
        assert should_bypass_rag("EMOTIONAL", 0.9) == False

    def test_bypass_for_emotional_when_slow(self):
        """Test that EMOTIONAL bypasses RAG when processing is slow."""
        assert should_bypass_rag("EMOTIONAL", 1.1) == True
        assert should_bypass_rag("EMOTIONAL", 2.0) == True

    def test_no_bypass_for_informational_when_fast(self):
        """Test that INFORMATIONAL uses RAG when processing is fast."""
        assert should_bypass_rag("INFORMATIONAL", 0.0) == False
        assert should_bypass_rag("INFORMATIONAL", 0.5) == False
        assert should_bypass_rag("INFORMATIONAL", 0.9) == False

    def test_bypass_for_informational_when_slow(self):
        """Test that INFORMATIONAL bypasses RAG when processing is slow."""
        assert should_bypass_rag("INFORMATIONAL", 1.1) == True
        assert should_bypass_rag("INFORMATIONAL", 2.0) == True


class TestEdgeCases:
    """Test edge cases and boundary conditions."""

    def test_empty_string(self):
        """Test classification of empty string."""
        # Should default to INFORMATIONAL
        assert classify_context("", "en") == "INFORMATIONAL"

    def test_whitespace_only(self):
        """Test classification of whitespace."""
        assert classify_context("   ", "en") == "INFORMATIONAL"

    def test_case_insensitivity(self):
        """Test that classification is case-insensitive."""
        assert classify_context("HI", "en") == "GREETING"
        assert classify_context("HELLO", "en") == "GREETING"
        assert classify_context("I WANT TO HURT MYSELF", "en") == "CRISIS"
        assert classify_context("I AM SAD", "en") == "EMOTIONAL"

    def test_multilingual_mixed_input(self):
        """Test classification with mixed language input."""
        # English crisis keyword should be detected even if language is sw
        assert classify_context("kill myself", "sw") == "CRISIS"
        # Swahili greeting should be detected with en language code
        assert classify_context("habari", "en") == "GREETING"

    def test_punctuation_ignored(self):
        """Test that punctuation doesn't affect classification."""
        assert classify_context("hi!", "en") == "GREETING"
        assert classify_context("I'm sad...", "en") == "EMOTIONAL"
        assert classify_context("fever?", "en") == "INFORMATIONAL"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
