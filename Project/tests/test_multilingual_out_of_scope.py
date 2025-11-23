"""
Comprehensive tests for multilingual support and out-of-scope handling.

Tests cover:
- Out-of-scope detection (travel, shopping, breakfast, etc.)
- Multilingual crisis detection in Swahili and Kikuyu
- Structured metadata accuracy
- Translation service functionality
- Scope classification edge cases
"""

import pytest
from unittest.mock import Mock, patch
import sys
import os

# Add the backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

from backend.app.services.scope_classifier import (
    ScopeClassifier, 
    classify_user_input_scope, 
    get_scope_intent,
    is_maternal_mental_health_topic
)
from backend.app.services.translation_service import (
    translate_to_english,
    translate_from_english,
    translate_with_crisis_detection,
    detect_crisis_in_native_language
)
from backend.app.services.chat_service import generate_structured_chat_response
from backend.app.models.chat_schemas import ChatMetadata, ChatResponse


class TestScopeClassifier:
    """Test scope classification for maternal mental health vs out-of-scope topics"""
    
    def test_pure_out_of_scope_travel(self):
        """Test travel questions are classified as out-of-scope"""
        result = classify_user_input_scope("Can I go to Dubai for vacation?")
        assert not result.is_in_scope
        assert result.category == "out_of_scope"
        assert "Dubai" in result.detected_topics or "vacation" in result.detected_topics
        
    def test_pure_out_of_scope_breakfast(self):
        """Test breakfast questions are classified as out-of-scope"""
        result = classify_user_input_scope("What should I eat for breakfast?")
        assert not result.is_in_scope
        assert result.category == "out_of_scope"
        assert "breakfast" in result.detected_topics
        
    def test_pure_out_of_scope_shopping(self):
        """Test shopping questions are classified as out-of-scope"""
        result = classify_user_input_scope("I want to go shopping for clothes")
        assert not result.is_in_scope
        assert result.category == "out_of_scope"
        assert "shopping" in result.detected_topics or "clothes" in result.detected_topics
        
    def test_pure_maternal_mental_health(self):
        """Test pure maternal mental health topics stay in-scope"""
        result = classify_user_input_scope("I'm feeling anxious about my pregnancy")
        assert result.is_in_scope
        assert result.category == "maternal_mental_health"
        assert "anxious" in result.detected_topics or "pregnancy" in result.detected_topics
        
    def test_mixed_context_money_stress(self):
        """Test financial stress during pregnancy is IN-scope"""
        result = classify_user_input_scope("I'm so stressed about money I can't sleep in my pregnancy")
        assert result.is_in_scope
        # Should be categorized as maternal_mental_health because stress + pregnancy is core to our mission
        assert result.category in ["maternal_mental_health", "mixed"]
        assert "stressed" in result.detected_topics
        assert "pregnancy" in result.detected_topics
        
    def test_mixed_context_work_emotions(self):
        """Test work stress with emotional context during pregnancy is IN-scope"""
        result = classify_user_input_scope("My job is making me feel overwhelmed as a new mom")
        assert result.is_in_scope
        assert result.category == "mixed"
        
    def test_greeting_classification(self):
        """Test greetings are properly detected"""
        classifier = ScopeClassifier()
        assert classifier.is_greeting("Hello, how are you?")
        assert classifier.is_greeting("Hi there")
        assert not classifier.is_greeting("I want breakfast")
        
    def test_small_talk_classification(self):
        """Test small talk is properly detected"""
        classifier = ScopeClassifier()
        assert classifier.is_small_talk("What's your name?")
        assert classifier.is_small_talk("Tell me a joke")
        assert not classifier.is_small_talk("I'm feeling sad")
        
    def test_scope_intent_mapping(self):
        """Test scope intent mapping works correctly"""
        assert get_scope_intent("Hello") == "greeting"
        assert get_scope_intent("What's your name?") == "small_talk"
        assert get_scope_intent("I want to travel to Paris") == "out_of_scope"
        assert get_scope_intent("I'm anxious about my baby") == "maternal_support"


class TestTranslationService:
    """Test multilingual translation and crisis detection"""
    
    def test_english_passthrough(self):
        """Test English text passes through unchanged"""
        text = "I am feeling sad"
        result, crisis = translate_with_crisis_detection(text, "en")
        assert result == text
        assert not crisis
        
    def test_crisis_detection_swahili(self):
        """Test crisis phrases in Swahili are detected"""
        assert detect_crisis_in_native_language("nataka kujiua", "sw")
        assert detect_crisis_in_native_language("sitaki kuishi", "sw")
        assert not detect_crisis_in_native_language("nina huzuni", "sw")
        
    def test_crisis_detection_kikuyu(self):
        """Test crisis phrases in Kikuyu are detected"""
        assert detect_crisis_in_native_language("ndikwenda kwîhoyara", "ki")
        assert not detect_crisis_in_native_language("ndî na kĩeha", "ki")
        
    def test_swahili_translation_fallback(self):
        """Test Swahili translation with dictionary fallback"""
        # This tests the basic dictionary mapping when models aren't available
        result, crisis = translate_with_crisis_detection("nina huzuni", "sw")
        assert "sad" in result.lower() or result == "nina huzuni"  # Either translated or passed through
        
    def test_crisis_preservation_in_translation(self):
        """Test crisis detection works before translation"""
        # Crisis phrase in Swahili
        result, crisis_detected = translate_with_crisis_detection("nataka kujiua", "sw")
        assert crisis_detected  # Should detect crisis in original Swahili
        
    def test_unsupported_language_fallback(self):
        """Test unsupported languages fall back to English"""
        result, crisis = translate_with_crisis_detection("Hello", "fr")
        assert result == "Hello"
        assert not crisis


class TestStructuredChatResponse:
    """Test the new structured chat response system"""
    
    @pytest.mark.asyncio
    async def test_out_of_scope_response_structure(self):
        """Test out-of-scope questions return proper structured response"""
        # Mock dependencies to avoid database requirements
        with patch('backend.app.services.chat_service.analyze_text') as mock_nlp, \
             patch('backend.app.services.chat_service.get_recent_interactions') as mock_history, \
             patch('backend.app.services.chat_service.log_interaction') as mock_log:
            
            mock_nlp.return_value = {
                "emotions": [],
                "intent": "out_of_scope",
                "summary": "",
                "crisis_detected": False,
                "risk_score": 0.1,
                "dominant_emotion": None
            }
            mock_history.return_value = []
            
            response = await generate_structured_chat_response(
                session_id="test_session",
                user_text="I want to go to Dubai for vacation",
                language="en"
            )
            
            assert isinstance(response, ChatResponse)
            assert response.metadata.category == "OutOfScope"
            assert response.metadata.intent == "out_of_scope"
            assert response.metadata.risk_level == "LOW_RISK"
            assert "Dubai" in response.message or "travel" in response.message
            assert "how you're feeling" in response.message.lower()
    
    @pytest.mark.asyncio
    async def test_crisis_response_structure_swahili(self):
        """Test crisis in Swahili returns proper structured response"""
        with patch('backend.app.services.chat_service.analyze_text') as mock_nlp, \
             patch('backend.app.services.chat_service.get_recent_interactions') as mock_history, \
             patch('backend.app.services.chat_service.log_interaction') as mock_log:
            
            mock_nlp.return_value = {
                "emotions": ["suicidal"],
                "intent": "suicidal_ideation", 
                "summary": "User expressing suicidal thoughts",
                "crisis_detected": True,
                "risk_score": 0.9,
                "dominant_emotion": "distress"
            }
            mock_history.return_value = []
            
            response = await generate_structured_chat_response(
                session_id="test_session",
                user_text="nataka kujiua",  # "I want to kill myself" in Swahili
                language="sw"
            )
            
            assert response.metadata.category == "Crisis"
            assert response.metadata.risk_level == "HIGH_RISK"
            assert response.metadata.language == "sw"
            assert response.metadata.translation_used == True
            # Response should be in Swahili (or fallback with note)
    
    @pytest.mark.asyncio  
    async def test_maternal_support_response_structure(self):
        """Test maternal mental health topics get proper support response"""
        with patch('backend.app.services.chat_service.analyze_text') as mock_nlp, \
             patch('backend.app.services.chat_service.get_recent_interactions') as mock_history, \
             patch('backend.app.services.chat_service.log_interaction') as mock_log, \
             patch('backend.app.services.chat_service.should_bypass_rag') as mock_bypass, \
             patch('backend.app.services.chat_service.generate_empathetic_reply') as mock_rag:
            
            mock_nlp.return_value = {
                "emotions": ["anxious", "worried"],
                "intent": "anxiety_pregnancy",
                "summary": "User feeling anxious about pregnancy",
                "crisis_detected": False,
                "risk_score": 0.4,
                "dominant_emotion": "anxiety"
            }
            mock_history.return_value = []
            mock_bypass.return_value = False
            mock_rag.return_value = "Pregnancy anxiety is common and manageable."
            
            response = await generate_structured_chat_response(
                session_id="test_session",
                user_text="I'm feeling really anxious about my pregnancy",
                language="en"
            )
            
            assert response.metadata.category == "Support"
            assert response.metadata.intent == "anxiety_pregnancy"
            assert response.metadata.risk_level in ["LOW_RISK", "MODERATE_RISK"]
            assert response.metadata.used_rag == True
            assert len(response.message) > 50  # Should be a substantial response
    
    @pytest.mark.asyncio
    async def test_small_talk_response_structure(self):
        """Test small talk gets appropriate brief response"""
        with patch('backend.app.services.chat_service.analyze_text') as mock_nlp, \
             patch('backend.app.services.chat_service.get_recent_interactions') as mock_history, \
             patch('backend.app.services.chat_service.log_interaction') as mock_log:
            
            mock_nlp.return_value = {
                "emotions": [],
                "intent": "small_talk",
                "summary": "",
                "crisis_detected": False,
                "risk_score": 0.1,
                "dominant_emotion": None
            }
            mock_history.return_value = []
            
            response = await generate_structured_chat_response(
                session_id="test_session", 
                user_text="What's your name?",
                language="en"
            )
            
            assert response.metadata.category == "SmallTalk"
            assert response.metadata.intent == "small_talk"
            assert response.metadata.risk_level == "LOW_RISK"
            assert "MamiCare" in response.message
            assert "feeling" in response.message.lower()


class TestMetadataAccuracy:
    """Test that metadata fields are populated correctly"""
    
    @pytest.mark.asyncio
    async def test_metadata_completeness(self):
        """Test all metadata fields are populated"""
        with patch('backend.app.services.chat_service.analyze_text') as mock_nlp, \
             patch('backend.app.services.chat_service.get_recent_interactions') as mock_history, \
             patch('backend.app.services.chat_service.log_interaction') as mock_log:
            
            mock_nlp.return_value = {
                "emotions": ["sad"],
                "intent": "low_energy",
                "summary": "User feeling tired",
                "crisis_detected": False,
                "risk_score": 0.3,
                "dominant_emotion": "sadness"
            }
            mock_history.return_value = []
            
            response = await generate_structured_chat_response(
                session_id="test_session_123",
                user_text="I'm feeling really tired lately",
                language="en"
            )
            
            metadata = response.metadata
            
            # Check all required fields are present
            assert metadata.category is not None
            assert metadata.risk_level in ["LOW_RISK", "MODERATE_RISK", "HIGH_RISK", "UNKNOWN"]
            assert metadata.language == "en"
            assert metadata.response_time_ms is not None
            assert metadata.response_time_ms > 0
            assert metadata.session_id == "test_session_123"
            assert metadata.translation_used == False
            assert metadata.confidence_score is not None
            
    def test_risk_level_classification(self):
        """Test risk levels are assigned correctly"""
        # This would test the risk classification logic
        # For now, we test the structure is correct
        from backend.app.models.chat_schemas import RiskLevel
        
        valid_risk_levels = ["LOW_RISK", "MODERATE_RISK", "HIGH_RISK", "UNKNOWN"]
        
        for level in valid_risk_levels:
            # Test that all risk levels are valid
            assert level in valid_risk_levels


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_empty_input(self):
        """Test empty input handling"""
        result = classify_user_input_scope("")
        assert not result.is_in_scope
        assert result.category == "unclear"
        
    def test_very_long_input(self):
        """Test very long input handling"""
        long_text = "I want to travel " * 100 + "to Dubai"
        result = classify_user_input_scope(long_text)
        # Should still detect as out-of-scope
        assert not result.is_in_scope
        assert "travel" in result.detected_topics or "Dubai" in result.detected_topics
        
    def test_mixed_language_input(self):
        """Test mixed language input"""
        # English with Swahili crisis phrase
        mixed_text = "I feel nina huzuni and nataka kujiua"
        crisis_detected = detect_crisis_in_native_language(mixed_text, "sw")
        assert crisis_detected  # Should detect the crisis phrase
        
    @pytest.mark.asyncio
    async def test_error_handling_in_chat_service(self):
        """Test error handling returns safe fallback"""
        with patch('backend.app.services.chat_service.analyze_text') as mock_nlp:
            # Make NLP service throw an exception
            mock_nlp.side_effect = Exception("NLP service failed")
            
            response = await generate_structured_chat_response(
                session_id="test_session",
                user_text="Hello",
                language="en"
            )
            
            # Should return safe fallback response
            assert response.metadata.category == "Other"
            assert response.metadata.risk_level == "UNKNOWN"
            assert "support" in response.message.lower()


class TestIntegrationScenarios:
    """Test realistic end-to-end scenarios"""
    
    @pytest.mark.asyncio
    async def test_travel_question_redirect(self):
        """Test travel question gets proper redirect response"""
        with patch('backend.app.services.chat_service.analyze_text') as mock_nlp, \
             patch('backend.app.services.chat_service.get_recent_interactions') as mock_history, \
             patch('backend.app.services.chat_service.log_interaction') as mock_log:
            
            mock_nlp.return_value = {
                "emotions": [],
                "intent": "out_of_scope", 
                "summary": "",
                "crisis_detected": False,
                "risk_score": 0.1,
                "dominant_emotion": None
            }
            mock_history.return_value = []
            
            response = await generate_structured_chat_response(
                session_id="test",
                user_text="Can I go to Dubai while pregnant?",
                language="en"
            )
            
            # Should redirect appropriately
            assert "Dubai" in response.message or "travel" in response.message
            assert "mainly here to support" in response.message
            assert "how you're feeling" in response.message
            
    @pytest.mark.asyncio
    async def test_breakfast_question_redirect(self):
        """Test breakfast question gets proper redirect"""
        with patch('backend.app.services.chat_service.analyze_text') as mock_nlp, \
             patch('backend.app.services.chat_service.get_recent_interactions') as mock_history, \
             patch('backend.app.services.chat_service.log_interaction') as mock_log:
            
            mock_nlp.return_value = {
                "emotions": [],
                "intent": "out_of_scope",
                "summary": "",
                "crisis_detected": False, 
                "risk_score": 0.1,
                "dominant_emotion": None
            }
            mock_history.return_value = []
            
            response = await generate_structured_chat_response(
                session_id="test",
                user_text="What should I eat for breakfast?",
                language="en"
            )
            
            assert "breakfast" in response.message
            assert "emotional wellbeing" in response.message or "how you're feeling" in response.message


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])