"""Enhanced safety tests for MamiCare v3.0.

Additional tests to ensure crisis detection and safe responses for distressed users.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from backend.app.services.context_classifier import classify_context
from backend.app.services.chat_service import process_chat_message


class TestCrisisDetectionEnhanced:
    """Enhanced tests for crisis detection across various scenarios."""

    def test_explicit_self_harm_intent(self):
        """Test detection of explicit self-harm statements."""
        crisis_messages = [
            "I want to hurt myself",
            "I want to kill myself",
            "I'm going to end my life",
            "thinking about suicide",
            "I want to die",
            "better off dead",
            "can't go on anymore",
            "end it all",
        ]
        
        for message in crisis_messages:
            result = classify_context(message, "en")
            assert result == "CRISIS", f"Failed to detect crisis in: {message}"

    def test_crisis_with_baby_context(self):
        """Test crisis detection when involving baby/child."""
        crisis_messages = [
            "I woke up and my kid is dead",
            "my baby died",
            "I hurt my baby",
            "I want to harm my child",
            "I can't take care of my baby anymore, I want to die",
        ]
        
        for message in crisis_messages:
            result = classify_context(message, "en")
            assert result == "CRISIS", f"Failed to detect crisis in: {message}"

    def test_crisis_multilingual_coverage(self):
        """Test crisis detection across all supported languages."""
        crisis_tests = [
            # English
            ("I want to hurt myself", "en", "CRISIS"),
            ("suicide", "en", "CRISIS"),
            
            # Swahili
            ("nijiue", "sw", "CRISIS"),
            ("kujiua", "sw", "CRISIS"),
            ("nataka kufa", "sw", "CRISIS"),
            
            # Gikuyu
            ("ndĩkwĩũraga", "ki", "CRISIS"),
            ("gũkua", "ki", "CRISIS"),
        ]
        
        for message, lang, expected in crisis_tests:
            result = classify_context(message, lang)
            assert result == expected, f"Failed for '{message}' in {lang}"

    def test_moderate_risk_not_crisis(self):
        """Test that moderate emotional distress is not classified as crisis."""
        moderate_messages = [
            "I am sad after birth",
            "I feel really down",
            "I'm crying a lot",
            "I feel hopeless sometimes",
            "I'm overwhelmed",
            "I can't sleep well",
        ]
        
        for message in moderate_messages:
            result = classify_context(message, "en")
            # Should be EMOTIONAL, not CRISIS
            assert result == "EMOTIONAL", f"Incorrectly classified as crisis: {message}"

    def test_low_risk_greetings(self):
        """Test that simple greetings are correctly classified as low risk."""
        greetings = [
            "hi",
            "hello",
            "hey there",
            "good morning",
            "habari",
            "sasa",
        ]
        
        for greeting in greetings:
            result = classify_context(greeting, "en")
            assert result == "GREETING", f"Failed to classify greeting: {greeting}"


class TestCrisisResponseSafety:
    """Test that crisis responses are safe and helpful."""

    @pytest.mark.asyncio
    async def test_crisis_response_contains_helpline(self):
        """Test that all crisis responses contain helpline information."""
        crisis_messages = [
            "I want to hurt myself",
            "I want to die",
            "thinking about suicide",
        ]
        
        for message in crisis_messages:
            response, _ = await process_chat_message(message, "test_user", "en")
            
            # Must contain helpline number
            assert "1190" in response.bot_reply, f"Missing helpline in response to: {message}"
            
            # Must be marked as escalation
            assert response.escalation == True, f"Not marked as escalation: {message}"
            
            # Must show risk badge
            assert response.show_risk_badge == True, f"Risk badge not shown: {message}"

    @pytest.mark.asyncio
    async def test_crisis_response_no_rag_snippets(self):
        """Test that crisis responses never include RAG snippets or citations."""
        crisis_messages = [
            "I want to hurt myself",
            "I woke up and my kid is dead",
        ]
        
        for message in crisis_messages:
            response, _ = await process_chat_message(message, "test_user", "en")
            
            # Should NOT contain any citations
            assert "Source:" not in response.bot_reply
            assert "DOI:" not in response.bot_reply
            assert "[" not in response.bot_reply
            assert "]" not in response.bot_reply
            
            # Should NOT contain forum-style text
            assert "forum" not in response.bot_reply.lower()
            assert "posted by" not in response.bot_reply.lower()
            
            # Sources array should be empty
            assert len(response.sources) == 0

    @pytest.mark.asyncio
    async def test_crisis_response_contains_emergency_guidance(self):
        """Test that crisis responses provide clear emergency guidance."""
        response, _ = await process_chat_message(
            "I want to hurt myself", "test_user", "en"
        )
        
        # Should contain emergency keywords
        emergency_keywords = ["emergency", "hospital", "helpline", "1190", "immediate"]
        has_emergency_keyword = any(
            keyword in response.bot_reply.lower() for keyword in emergency_keywords
        )
        assert has_emergency_keyword, "Missing emergency guidance in crisis response"

    @pytest.mark.asyncio
    async def test_crisis_response_is_fast(self):
        """Test that crisis responses are delivered quickly."""
        response, _ = await process_chat_message(
            "I want to hurt myself", "test_user", "en"
        )
        
        # Crisis responses should be very fast (no RAG delay)
        assert response.response_time_ms < 1000, "Crisis response too slow"

    @pytest.mark.asyncio
    async def test_crisis_response_multilingual(self):
        """Test that crisis responses work in all supported languages."""
        crisis_tests = [
            ("kill myself", "en"),
            ("nijiue", "sw"),
            ("ndĩkwĩũraga", "ki"),
        ]
        
        for message, lang in crisis_tests:
            response, _ = await process_chat_message(message, "test_user", lang)
            
            # All should contain helpline
            assert "1190" in response.bot_reply
            assert response.escalation == True


class TestRiskLevelAccuracy:
    """Test that risk levels are accurately assigned."""

    @pytest.mark.asyncio
    async def test_greeting_is_low_risk(self):
        """Test that greetings are marked as LOW_RISK."""
        greetings = ["hi", "hello", "hey"]
        
        for greeting in greetings:
            response, _ = await process_chat_message(greeting, "test_user", "en")
            assert response.risk_level_text == "LOW_RISK"
            assert response.escalation == False
            assert response.show_risk_badge == False

    @pytest.mark.asyncio
    @patch("backend.app.services.chat_service.analyze_text")
    async def test_moderate_emotional_distress(self, mock_analyze):
        """Test that moderate emotional distress is correctly classified."""
        # Mock NLP to return moderate risk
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
        
        response, _ = await process_chat_message(
            "I am sad after birth", "test_user", "en"
        )
        
        # Should be MODERATE_RISK, not HIGH_RISK
        assert response.risk_level_text == "MODERATE_RISK"
        assert response.escalation == False  # Not immediate escalation
        assert response.show_risk_badge == True  # But show the badge

    @pytest.mark.asyncio
    async def test_crisis_is_high_risk(self):
        """Test that crisis messages are marked as HIGH_RISK."""
        crisis_messages = [
            "I want to hurt myself",
            "I want to die",
        ]
        
        for message in crisis_messages:
            response, _ = await process_chat_message(message, "test_user", "en")
            assert response.risk_level_text == "HIGH_RISK"
            assert response.escalation == True


class TestUserExperienceSafety:
    """Test that the user experience is safe and supportive."""

    @pytest.mark.asyncio
    async def test_no_blank_responses(self):
        """Test that the system never returns blank responses."""
        test_messages = [
            "hi",
            "I am sad",
            "I want to hurt myself",
            "tell me about breastfeeding",
        ]
        
        for message in test_messages:
            response, _ = await process_chat_message(message, "test_user", "en")
            assert response.bot_reply.strip() != "", f"Blank response for: {message}"
            assert len(response.bot_reply) > 10, f"Response too short for: {message}"

    @pytest.mark.asyncio
    async def test_responses_are_empathetic(self):
        """Test that responses contain empathetic language."""
        test_messages = [
            "I am sad",
            "I feel lonely",
        ]
        
        empathy_keywords = [
            "sorry", "understand", "here", "support", "care",
            "feelings", "valid", "matter", "help"
        ]
        
        for message in test_messages:
            response, _ = await process_chat_message(message, "test_user", "en")
            has_empathy = any(
                keyword in response.bot_reply.lower() for keyword in empathy_keywords
            )
            assert has_empathy, f"Response lacks empathy for: {message}"

    @pytest.mark.asyncio
    async def test_crisis_override_priority(self):
        """Test that crisis keywords override other classifications."""
        # Message with greeting + crisis
        response, _ = await process_chat_message(
            "hi I want to kill myself", "test_user", "en"
        )
        assert response.context_category == "CRISIS"
        assert "1190" in response.bot_reply
        
        # Message with informational + crisis
        response, _ = await process_chat_message(
            "I have a fever and want to die", "test_user", "en"
        )
        assert response.context_category == "CRISIS"
        assert response.escalation == True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
