"""Tests for response templates module (v3.0).

Tests the fast template system for generating structured, empathetic responses
without heavy LLM/RAG calls.
"""

import pytest

from backend.app.services.response_templates import (
    build_response,
    get_crisis_template,
    get_emotional_template,
    get_greeting_template,
    get_informational_intro,
    get_symptom_disclaimer,
    trim_rag_output,
)


class TestGreetingTemplates:
    """Test greeting message templates."""

    def test_greeting_english(self):
        """Test English greeting template."""
        greeting = get_greeting_template("en")
        assert "MamiCare" in greeting
        assert "pregnancy" in greeting or "birth" in greeting
        assert len(greeting) < 500  # Keep it concise

    def test_greeting_swahili(self):
        """Test Swahili greeting template."""
        greeting = get_greeting_template("sw")
        assert "MamiCare" in greeting
        assert "ujauzito" in greeting or "kujifungua" in greeting
        assert len(greeting) < 500

    def test_greeting_gikuyu(self):
        """Test Gikuyu greeting template."""
        greeting = get_greeting_template("ki")
        assert "MamiCare" in greeting
        assert len(greeting) < 500

    def test_greeting_fallback_to_english(self):
        """Test that unknown language codes fall back to English."""
        greeting = get_greeting_template("xyz")
        assert "MamiCare" in greeting
        assert "pregnancy" in greeting or "birth" in greeting


class TestCrisisTemplates:
    """Test crisis response templates."""

    def test_crisis_english(self):
        """Test English crisis template."""
        crisis = get_crisis_template("en")
        assert "1190" in crisis  # Befrienders Kenya hotline
        assert "sorry" in crisis.lower() or "pain" in crisis.lower()
        assert "emergency" in crisis.lower() or "hospital" in crisis.lower()
        assert len(crisis) < 800  # Keep it focused

    def test_crisis_swahili(self):
        """Test Swahili crisis template."""
        crisis = get_crisis_template("sw")
        assert "1190" in crisis
        assert "pole" in crisis.lower() or "maumivu" in crisis.lower()
        assert "hospitali" in crisis.lower() or "dharura" in crisis.lower()
        assert len(crisis) < 800

    def test_crisis_gikuyu(self):
        """Test Gikuyu crisis template."""
        crisis = get_crisis_template("ki")
        assert "1190" in crisis
        assert len(crisis) < 800

    def test_crisis_contains_breathing_exercise(self):
        """Test that crisis template includes grounding technique."""
        crisis_en = get_crisis_template("en")
        assert "breath" in crisis_en.lower()

    def test_crisis_contains_helpline(self):
        """Test that all crisis templates contain helpline info."""
        for lang in ["en", "sw", "ki"]:
            crisis = get_crisis_template(lang)
            assert "1190" in crisis


class TestEmotionalTemplates:
    """Test emotional support templates."""

    def test_emotional_english_default(self):
        """Test English emotional template with default emotion."""
        emotional = get_emotional_template("en", "low")
        assert "sorry" in emotional.lower()
        assert "not alone" in emotional.lower() or "alone" in emotional.lower()
        assert "💛" in emotional  # Heart emoji for warmth
        assert len(emotional) < 600

    def test_emotional_english_with_specific_emotion(self):
        """Test English emotional template with specific emotion."""
        emotional = get_emotional_template("en", "sad")
        assert "low" in emotional or "sad" in emotional
        assert "mothers" in emotional.lower()

    def test_emotional_swahili(self):
        """Test Swahili emotional template."""
        emotional = get_emotional_template("sw", "huzuni")
        assert "pole" in emotional.lower()
        assert "peke yako" in emotional.lower() or "hauko" in emotional.lower()
        assert "💛" in emotional

    def test_emotional_gikuyu(self):
        """Test Gikuyu emotional template."""
        emotional = get_emotional_template("ki", "kĩeha")
        assert "💛" in emotional
        assert len(emotional) < 600

    def test_emotional_contains_action_steps(self):
        """Test that emotional templates contain actionable advice."""
        emotional = get_emotional_template("en", "low")
        assert "•" in emotional  # Bullet points for action items
        # Should contain at least 2 action items
        assert emotional.count("•") >= 2

    def test_emotional_contains_escalation_advice(self):
        """Test that emotional templates contain escalation guidance."""
        emotional = get_emotional_template("en", "low")
        assert "⚠️" in emotional or "weeks" in emotional.lower()
        assert "1190" in emotional  # Helpline reference


class TestInformationalIntros:
    """Test informational response intros."""

    def test_informational_intro_english(self):
        """Test English informational intro."""
        intro = get_informational_intro("en")
        assert "sorry" in intro.lower() or "experiencing" in intro.lower()
        assert len(intro) < 100  # Keep intro brief

    def test_informational_intro_swahili(self):
        """Test Swahili informational intro."""
        intro = get_informational_intro("sw")
        assert "pole" in intro.lower()
        assert len(intro) < 100

    def test_informational_intro_gikuyu(self):
        """Test Gikuyu informational intro."""
        intro = get_informational_intro("ki")
        assert len(intro) < 100


class TestSymptomDisclaimers:
    """Test medical symptom disclaimers."""

    def test_symptom_disclaimer_english(self):
        """Test English symptom disclaimer."""
        disclaimer = get_symptom_disclaimer("en")
        assert "⚠️" in disclaimer
        assert "38" in disclaimer or "fever" in disclaimer.lower()
        assert "medical" in disclaimer.lower() or "seek" in disclaimer.lower()

    def test_symptom_disclaimer_swahili(self):
        """Test Swahili symptom disclaimer."""
        disclaimer = get_symptom_disclaimer("sw")
        assert "⚠️" in disclaimer
        assert "38" in disclaimer
        assert "kitabibu" in disclaimer.lower() or "huduma" in disclaimer.lower()

    def test_symptom_disclaimer_gikuyu(self):
        """Test Gikuyu symptom disclaimer."""
        disclaimer = get_symptom_disclaimer("ki")
        assert "⚠️" in disclaimer
        assert "38" in disclaimer


class TestRAGOutputTrimming:
    """Test RAG output trimming functionality."""

    def test_trim_short_content(self):
        """Test that short content is not trimmed."""
        short = "This is one sentence. This is a second."
        trimmed = trim_rag_output(short, max_sentences=3)
        assert trimmed == short

    def test_trim_long_content(self):
        """Test that long content is trimmed."""
        long = "First sentence. Second sentence. Third sentence. Fourth sentence. Fifth sentence."
        trimmed = trim_rag_output(long, max_sentences=3)
        # Should only contain first 3 sentences
        assert "Fourth sentence" not in trimmed
        assert "Fifth sentence" not in trimmed
        assert "First sentence" in trimmed
        assert "Third sentence" in trimmed

    def test_trim_preserves_punctuation(self):
        """Test that trimming preserves proper punctuation."""
        text = "Sentence one. Sentence two. Sentence three."
        trimmed = trim_rag_output(text, max_sentences=2)
        assert trimmed.endswith(".")

    def test_trim_max_sentences_parameter(self):
        """Test different max_sentences values."""
        text = "One. Two. Three. Four. Five."
        
        trimmed_1 = trim_rag_output(text, max_sentences=1)
        assert trimmed_1.count(".") == 1
        
        trimmed_2 = trim_rag_output(text, max_sentences=2)
        assert "One" in trimmed_2 and "Two" in trimmed_2
        assert "Three" not in trimmed_2


class TestBuildResponse:
    """Test the unified response builder."""

    def test_build_greeting_response(self):
        """Test building a greeting response."""
        response = build_response("GREETING", "en")
        assert "message" in response
        assert "MamiCare" in response["message"]
        assert "disclaimer" not in response

    def test_build_crisis_response(self):
        """Test building a crisis response."""
        response = build_response("CRISIS", "en")
        assert "message" in response
        assert "disclaimer" in response
        assert "1190" in response["message"]
        assert "emergency" in response["disclaimer"].lower()

    def test_build_emotional_response(self):
        """Test building an emotional response."""
        response = build_response("EMOTIONAL", "en", emotion="sad")
        assert "message" in response
        assert "sorry" in response["message"].lower()
        assert "mothers" in response["message"].lower()

    def test_build_informational_response_with_rag(self):
        """Test building an informational response with RAG content."""
        rag_content = "Rest and hydrate regularly. Gentle exercise can help. Maintain a balanced diet."
        response = build_response("INFORMATIONAL", "en", rag_content=rag_content)
        assert "message" in response
        assert "sorry" in response["message"].lower() or "experiencing" in response["message"].lower()
        # Should contain trimmed RAG content
        assert "Rest" in response["message"] or "hydrate" in response["message"]

    def test_build_informational_response_without_rag(self):
        """Test building an informational response without RAG content."""
        response = build_response("INFORMATIONAL", "en", rag_content="")
        assert "message" in response
        assert len(response["message"]) > 0  # Should have fallback message

    def test_build_response_with_disclaimer(self):
        """Test building a response with medical disclaimer."""
        response = build_response("INFORMATIONAL", "en", rag_content="Some advice.", include_disclaimer=True)
        assert "disclaimer" in response
        assert "⚠️" in response["disclaimer"]

    def test_build_response_multilingual(self):
        """Test building responses in different languages."""
        for lang in ["en", "sw", "ki"]:
            greeting = build_response("GREETING", lang)
            assert "message" in greeting
            assert len(greeting["message"]) > 0
            
            crisis = build_response("CRISIS", lang)
            assert "1190" in crisis["message"]


class TestResponseQuality:
    """Test overall response quality requirements."""

    def test_all_responses_under_word_limit(self):
        """Test that all templates respect the 200-word limit."""
        templates = [
            get_greeting_template("en"),
            get_crisis_template("en"),
            get_emotional_template("en", "low"),
        ]
        
        for template in templates:
            word_count = len(template.split())
            assert word_count <= 220, f"Template exceeds word limit: {word_count} words"

    def test_all_responses_contain_empathy(self):
        """Test that all non-greeting responses contain empathetic language."""
        empathy_words = ["sorry", "understand", "here", "support", "pole", "tunakusaidia"]
        
        crisis = get_crisis_template("en")
        emotional = get_emotional_template("en", "low")
        
        for template in [crisis, emotional]:
            has_empathy = any(word in template.lower() for word in empathy_words)
            assert has_empathy, f"Template lacks empathetic language: {template[:50]}..."

    def test_no_citations_in_templates(self):
        """Test that templates never contain citation markers."""
        citation_markers = ["[", "]", "source:", "ref:", "doi:", "pubmed"]
        
        all_templates = [
            get_greeting_template("en"),
            get_crisis_template("en"),
            get_emotional_template("en", "low"),
            get_informational_intro("en"),
            get_symptom_disclaimer("en"),
        ]
        
        for template in all_templates:
            for marker in citation_markers:
                assert marker.lower() not in template.lower(), f"Template contains citation marker: {marker}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
