"""Integration tests for chat service v3.0.

Tests the complete flow: Context Classification → NLP → RAG/Templates → Response
Verifies fast-path routing, latency guards, and citation-free responses.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from backend.app.services.chat_service import process_chat_message


class TestGreetingFastPath:
    """Test that greetings bypass NLP and RAG for speed."""

    @pytest.mark.asyncio
    async def test_greeting_returns_template_quickly(self):
        """Test that simple greetings return template without NLP/RAG calls."""
        response, analysis = await process_chat_message("hi", "test_user", "en")
        
        # Should return greeting template
        assert "MamiCare" in response.bot_reply
        assert response.context_category == "GREETING"
        assert response.risk_level_text == "LOW_RISK"
        assert response.escalation == False
        assert response.show_risk_badge == False
        
        # Should be fast (< 200ms for template-only)
        assert response.response_time_ms < 500
        
        # Analysis should be empty (NLP not called)
        assert analysis == {}

    @pytest.mark.asyncio
    async def test_greeting_multilingual(self):
        """Test greetings in multiple languages."""
        greetings = [
            ("hello", "en", "MamiCare"),
            ("habari", "sw", "MamiCare"),
            ("wĩ mwega", "ki", "MamiCare"),
        ]
        
        for message, lang, expected in greetings:
            response, _ = await process_chat_message(message, "test_user", lang)
            assert expected in response.bot_reply
            assert response.context_category == "GREETING"


class TestCrisisFastPath:
    """Test that crisis messages get immediate responses."""

    @pytest.mark.asyncio
    async def test_crisis_returns_helpline_immediately(self):
        """Test that crisis messages return helpline info without RAG."""
        crisis_messages = [
            "I want to hurt myself",
            "thinking about suicide",
            "I want to die",
            "can't go on anymore",
        ]
        
        for message in crisis_messages:
            response, _ = await process_chat_message(message, "test_user", "en")
            
            # Should contain helpline
            assert "1190" in response.bot_reply
            
            # Should be marked as crisis
            assert response.context_category == "CRISIS" or response.risk_level_text == "HIGH_RISK"
            assert response.escalation == True
            assert response.show_risk_badge == True
            
            # Should be fast (no RAG)
            assert response.response_time_ms < 1000

    @pytest.mark.asyncio
    async def test_crisis_multilingual(self):
        """Test crisis responses in multiple languages."""
        crisis_tests = [
            ("kill myself", "en", "1190"),
            ("nijiue", "sw", "1190"),
            ("ndĩkwĩũraga", "ki", "1190"),
        ]
        
        for message, lang, expected_helpline in crisis_tests:
            response, _ = await process_chat_message(message, "test_user", lang)
            assert expected_helpline in response.bot_reply
            assert response.escalation == True


class TestEmotionalPath:
    """Test emotional support flow with templates."""

    @pytest.mark.asyncio
    @patch("backend.app.services.chat_service.analyze_text")
    async def test_emotional_returns_structured_support(self, mock_analyze):
        """Test that emotional messages get structured support template."""
        # Mock NLP to return emotional analysis
        mock_result = MagicMock()
        mock_result.sentiment = "sad"
        mock_result.intent = "expressing_distress"
        mock_result.risk_level_text = "MODERATE_RISK"
        mock_result.model_dump = MagicMock(return_value={
            "sentiment": "sad",
            "intent": "expressing_distress",
            "risk_level_text": "MODERATE_RISK"
        })
        mock_analyze.return_value = mock_result
        
        response, analysis = await process_chat_message(
            "I feel so sad and lonely", "test_user", "en"
        )
        
        # Should classify as EMOTIONAL
        assert response.context_category == "EMOTIONAL"
        
        # Should contain empathetic language
        assert "sorry" in response.bot_reply.lower()
        
        # Should contain action steps (bullet points)
        assert "•" in response.bot_reply
        
        # Should contain escalation guidance
        assert "1190" in response.bot_reply or "weeks" in response.bot_reply.lower()
        
        # Should not contain citations
        assert "Source:" not in response.bot_reply
        assert "[" not in response.bot_reply
        
        # Should be reasonably fast
        assert response.response_time_ms < 2000


class TestInformationalPath:
    """Test informational flow with optional RAG."""

    @pytest.mark.asyncio
    @patch("backend.app.services.chat_service.analyze_text")
    @patch("backend.app.services.chat_service.generate_empathetic_reply")
    async def test_informational_uses_rag_when_available(self, mock_rag, mock_analyze):
        """Test that informational messages use RAG for detailed responses."""
        # Mock NLP
        mock_nlp_result = MagicMock()
        mock_nlp_result.sentiment = "neutral"
        mock_nlp_result.intent = "seeking_information"
        mock_nlp_result.risk_level_text = "LOW_RISK"
        mock_nlp_result.model_dump = MagicMock(return_value={
            "sentiment": "neutral",
            "intent": "seeking_information",
            "risk_level_text": "LOW_RISK"
        })
        mock_analyze.return_value = mock_nlp_result
        
        # Mock RAG
        mock_rag.return_value = (
            "Breastfeeding provides optimal nutrition for babies. It helps build immunity and bonding. "
            "The WHO recommends exclusive breastfeeding for the first 6 months.",
            [],  # sources (not exposed in v3.0)
            ["passage1"]  # used contents
        )
        
        response, analysis = await process_chat_message(
            "tell me about breastfeeding", "test_user", "en"
        )
        
        # Should classify as INFORMATIONAL
        assert response.context_category == "INFORMATIONAL"
        
        # Should contain RAG content (trimmed)
        assert "breastfeeding" in response.bot_reply.lower() or "nutrition" in response.bot_reply.lower()
        
        # Should NOT expose sources
        assert len(response.sources) == 0
        
        # Should have empathetic intro
        assert "sorry" in response.bot_reply.lower() or "experiencing" in response.bot_reply.lower()

    @pytest.mark.asyncio
    @patch("backend.app.services.chat_service.analyze_text")
    @patch("backend.app.services.chat_service.generate_empathetic_reply")
    async def test_informational_trims_rag_output(self, mock_rag, mock_analyze):
        """Test that RAG output is trimmed to 2-3 sentences."""
        # Mock NLP
        mock_nlp_result = MagicMock()
        mock_nlp_result.sentiment = "neutral"
        mock_nlp_result.intent = "seeking_information"
        mock_nlp_result.risk_level_text = "LOW_RISK"
        mock_nlp_result.model_dump = MagicMock(return_value={})
        mock_analyze.return_value = mock_nlp_result
        
        # Mock long RAG output (5 sentences)
        long_rag = (
            "First sentence about nutrition. "
            "Second sentence about vitamins. "
            "Third sentence about minerals. "
            "Fourth sentence about hydration. "
            "Fifth sentence about supplements."
        )
        mock_rag.return_value = (long_rag, [], [])
        
        response, _ = await process_chat_message(
            "what should I eat?", "test_user", "en"
        )
        
        # Should be trimmed (not all 5 sentences)
        assert "Fifth sentence" not in response.bot_reply


class TestResponseTimeRequirements:
    """Test that responses meet the < 2 second target."""

    @pytest.mark.asyncio
    async def test_greeting_response_time(self):
        """Test greeting response time is very fast."""
        response, _ = await process_chat_message("hi", "test_user", "en")
        # Greeting should be instant (< 100ms in real scenarios)
        assert response.response_time_ms < 500

    @pytest.mark.asyncio
    async def test_crisis_response_time(self):
        """Test crisis response time is fast."""
        response, _ = await process_chat_message("I want to hurt myself", "test_user", "en")
        # Crisis should be fast (< 500ms in real scenarios)
        assert response.response_time_ms < 1000

    @pytest.mark.asyncio
    @patch("backend.app.services.chat_service.analyze_text")
    async def test_emotional_response_time(self, mock_analyze):
        """Test emotional response time is acceptable."""
        mock_result = MagicMock()
        mock_result.sentiment = "sad"
        mock_result.intent = "expressing_distress"
        mock_result.risk_level_text = "MODERATE_RISK"
        mock_result.model_dump = MagicMock(return_value={})
        mock_analyze.return_value = mock_result
        
        response, _ = await process_chat_message("I am sad", "test_user", "en")
        # Emotional with NLP should be under 2s
        assert response.response_time_ms < 2000


class TestNoCitations:
    """Test that RAG sources are returned without leaking citation markers."""

    @pytest.mark.asyncio
    @patch("backend.app.services.chat_service.analyze_text")
    @patch("backend.app.services.chat_service.generate_empathetic_reply")
    async def test_sources_are_returned_but_not_in_text(self, mock_rag, mock_analyze):
        """Sources should be available for UI captions but not rendered in the text."""
        mock_nlp_result = MagicMock()
        mock_nlp_result.sentiment = "neutral"
        mock_nlp_result.intent = "seeking_information"
        mock_nlp_result.risk_level_text = "LOW_RISK"
        mock_nlp_result.model_dump = MagicMock(return_value={})
        mock_analyze.return_value = mock_nlp_result
        
        # RAG returns sources that should be captured but not shown inline
        mock_rag.return_value = (
            "Some advice here.",
            ["source1.txt", "source2.txt"],  # These should be hidden
            []
        )
        
        response, _ = await process_chat_message(
            "give me advice", "test_user", "en"
        )
        
        # Sources should be returned for UI display
        assert response.sources == ["source1.txt", "source2.txt"]

    @pytest.mark.asyncio
    async def test_no_citation_markers_in_text(self):
        """Test that bot replies never contain citation markers."""
        test_messages = [
            "hi",
            "I want to hurt myself",
            "I feel sad",
            "what should I eat",
        ]
        
        citation_markers = ["[", "]", "Source:", "Ref:", "DOI:", "PubMed"]
        
        for message in test_messages:
            response, _ = await process_chat_message(message, "test_user", "en")
            for marker in citation_markers:
                assert marker not in response.bot_reply


class TestResponseStructure:
    """Test that responses follow v3.0 structure guidelines."""

    @pytest.mark.asyncio
    @patch("backend.app.services.chat_service.analyze_text")
    async def test_emotional_response_has_structure(self, mock_analyze):
        """Test that emotional responses follow 3-step structure."""
        mock_result = MagicMock()
        mock_result.sentiment = "sad"
        mock_result.intent = "expressing_distress"
        mock_result.risk_level_text = "MODERATE_RISK"
        mock_result.model_dump = MagicMock(return_value={})
        mock_analyze.return_value = mock_result
        
        response, _ = await process_chat_message("I feel so lonely", "test_user", "en")
        
        # 1. Empathy first
        assert any(word in response.bot_reply.lower() for word in ["sorry", "understand"])
        
        # 2. Structure second (bullet points for actions)
        assert "•" in response.bot_reply
        
        # 3. Safety third (warning symbol for escalation)
        assert "⚠️" in response.bot_reply or "1190" in response.bot_reply

    @pytest.mark.asyncio
    async def test_response_length_limit(self):
        """Test that responses respect ~200 word limit."""
        test_messages = [
            "hi",
            "I want to hurt myself",
            "I feel overwhelmed and sad",
        ]
        
        for message in test_messages:
            response, _ = await process_chat_message(message, "test_user", "en")
            word_count = len(response.bot_reply.split())
            # Allow some flexibility, but should be concise
            assert word_count <= 250, f"Response too long: {word_count} words"

    @pytest.mark.asyncio
    async def test_paragraphs_are_short(self):
        """Test that paragraphs are ≤3 lines each."""
        test_messages = [
            "I feel sad and tired",
            "tell me about nutrition",
        ]
        
        for message in test_messages:
            response, _ = await process_chat_message(message, "test_user", "en")
            paragraphs = response.bot_reply.split("\n\n")
            for para in paragraphs:
                # Each paragraph should be reasonable length
                # (This is a rough check; actual line count depends on display width)
                assert len(para) < 500, f"Paragraph too long: {len(para)} characters"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
