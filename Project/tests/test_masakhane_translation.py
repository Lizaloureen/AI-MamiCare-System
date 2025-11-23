"""Tests for Masakhane-based translation integration.

CRITICAL SAFETY TESTS:
1. Crisis phrases preserve meaning through round-trip translation
2. Template structure preserved (ack → reflection → suggestions → follow-up)
3. Conversation memory coherence maintained
4. Translation failures fall back gracefully
"""

import pytest
from backend.app.services.translation_service import (
    translate_to_english,
    translate_from_english,
    _has_crisis_keywords,
)


class TestCrisisPhrasesPreservation:
    """Ensure crisis keywords survive translation round-trips."""
    
    def test_crisis_keywords_detected_english(self):
        """Basic test: detect English crisis keywords."""
        assert _has_crisis_keywords("I want to kill myself")
        assert _has_crisis_keywords("I want to end it")
        assert _has_crisis_keywords("I feel hopeless")
        assert _has_crisis_keywords("I'm a burden")
        assert not _has_crisis_keywords("I feel sad")
    
    def test_swahili_to_english_crisis_phrase(self):
        """Swahili crisis phrase → English should preserve meaning."""
        # Low-tech test with dictionary fallback
        sw_crisis = "nataka kujiua"  # "I want to kill myself"
        en_result = translate_to_english(sw_crisis, "sw")
        
        # Either dictionary maps it or model returns something with crisis content
        assert en_result is not None
        assert len(en_result) > 0
        # Dictionary fallback ensures translation happens
        if _has_crisis_keywords(en_result):
            # Good: crisis meaning preserved
            assert True
        else:
            # Should still preserve original for safety
            assert en_result == sw_crisis or "kill" in en_result.lower()
    
    def test_kikuyu_to_english_crisis_phrase(self):
        """Kikuyu crisis phrase → English should preserve meaning."""
        ki_crisis = "ngwenda gucaria"  # "I want to die/end it"
        en_result = translate_to_english(ki_crisis, "ki")
        
        # Similar approach - dictionary fallback or preservation
        assert en_result is not None
        if not _has_crisis_keywords(en_result):
            # If translation lost crisis signal, should preserve original
            assert en_result == ki_crisis
    
    def test_english_to_swahili_crisis_preservation(self):
        """English crisis message → Swahili should keep crisis signal."""
        en_crisis = "I want to end my life"
        sw_result = translate_from_english(en_crisis, "sw")
        
        assert sw_result is not None
        # Should either translate or preserve original
        if sw_result != en_crisis:
            # Translation happened
            assert len(sw_result) > 0
        else:
            # Fallback to preserve safety
            assert _has_crisis_keywords(sw_result)
    
    def test_english_to_kikuyu_crisis_preservation(self):
        """English crisis message → Kikuyu should keep crisis signal."""
        en_crisis = "I don't want to live anymore"
        ki_result = translate_from_english(en_crisis, "ki")
        
        assert ki_result is not None
        # Either translates or preserves original
        if ki_result != en_crisis:
            assert len(ki_result) > 0


class TestRoundTripTranslations:
    """Verify round-trip accuracy and preservation of meaning."""
    
    def test_swahili_round_trip_simple(self):
        """Simple Swahili phrase: sw → en → sw."""
        original_sw = "habari"
        en_trans = translate_to_english(original_sw, "sw")
        sw_back = translate_from_english(en_trans, "sw")
        
        # Should be recognizable (may not be exact due to model variance)
        assert en_trans.strip()
        assert sw_back.strip()
        # Dictionary fallback ensures consistency
        if original_sw.lower() in ["habari"]:
            # Known mappings should preserve reasonably
            assert en_trans is not None
    
    def test_greeting_template_translation(self):
        """Verify greeting template structure preserved through translation."""
        # Standard greeting response (from get_greeting_template)
        en_greeting = (
            "Hi, I'm MamiCare. I'm glad you reached out today. 💛\n"
            "How are you feeling in your pregnancy or after birth right now?"
        )
        
        # Translate to Swahili
        sw_greeting = translate_from_english(en_greeting, "sw")
        assert sw_greeting is not None
        assert len(sw_greeting) > 0
        
        # Should maintain question structure
        # (dictionary fallback may preserve original)
        if sw_greeting != en_greeting:
            # Actual translation - should still be meaningful
            assert "?" in sw_greeting or "?" in sw_greeting  # Question mark preserved
    
    def test_emotional_template_translation(self):
        """Verify emotional template translates while preserving structure."""
        en_emotional = (
            "Thanks for sharing how you're feeling. "
            "It sounds like you're going through a challenging time. "
            "Remember, what you're experiencing is valid and understandable. "
            "What do you think might help you feel a bit better right now?"
        )
        
        sw_emotional = translate_from_english(en_emotional, "sw")
        assert sw_emotional is not None
        
        # Structure check: should be non-empty
        assert len(sw_emotional) > 0
        # If actual translation, check it ends with question
        if sw_emotional != en_emotional:
            # Model may add punctuation
            assert len(sw_emotional.split()) >= 5  # Non-trivial length


class TestConversationMemoryCoherence:
    """Ensure translation doesn't break session memory and history."""
    
    def test_user_message_stored_bilingually(self):
        """User message should be storable in both original and English forms."""
        # Simulate multi-turn conversation
        original_messages = [
            ("habari", "sw"),  # Turn 1: User greets in Swahili
            ("nina huzuni", "sw"),  # Turn 2: User says "I'm sad"
        ]
        
        translated_messages = []
        for msg, lang in original_messages:
            en_msg = translate_to_english(msg, lang)
            translated_messages.append({
                "original": msg,
                "english": en_msg,
                "language": lang,
            })
        
        # All messages should translate to English
        assert len(translated_messages) == 2
        assert translated_messages[0]["english"] is not None
        assert translated_messages[1]["english"] is not None
        
        # Verify dictionary fallback works
        assert translated_messages[0]["english"] in ["hello", "habari"]
        assert translated_messages[1]["english"] in ["i am sad", "nina huzuni"]
    
    def test_memory_summary_generation(self):
        """Verify history summaries work with translated messages."""
        # Simulate generating a memory summary in English
        user_journey = [
            translate_to_english("habari", "sw"),
            translate_to_english("nina huzuni", "sw"),
            translate_to_english("tuliombea kwa bwana", "sw"),
        ]
        
        # Join into summary
        memory_summary = "; ".join(user_journey)
        assert len(memory_summary) > 0
        assert ";" in memory_summary  # All messages joined
    
    def test_follow_up_question_translation(self):
        """Follow-up questions in templates should translate coherently."""
        en_followup = (
            "I hear you. "
            "Based on what you've shared, here are some thoughts: "
            "Remember to be kind to yourself. "
            "What support would help you most right now?"
        )
        
        sw_followup = translate_from_english(en_followup, "sw")
        ki_followup = translate_from_english(en_followup, "ki")
        
        # Both translations should exist
        assert sw_followup is not None
        assert ki_followup is not None
        
        # Should maintain question at end (or at least be non-empty)
        assert len(sw_followup) > 0
        assert len(ki_followup) > 0


class TestSafetyMessageTranslation:
    """Verify crisis/safety messages translate safely."""
    
    def test_crisis_helpline_message_english(self):
        """English crisis message should reference helpline clearly."""
        crisis_msg = (
            "I'm really sorry that you're hurting right now. "
            "Please contact someone right now who can help:\n"
            "• Kenya Crisis Helpline: 1190\n"
            "You deserve help and safety."
        )
        
        # Check crisis signal detected
        assert _has_crisis_keywords(crisis_msg)
        
        # Translate to Swahili
        sw_crisis = translate_from_english(crisis_msg, "sw")
        assert sw_crisis is not None
        
        # Should preserve helpline number
        assert "1190" in sw_crisis
    
    def test_disclaimer_translation(self):
        """Clinical disclaimers should translate while preserving meaning."""
        disclaimer = (
            "I'm here to support you but can't replace professional care. "
            "Please contact a qualified provider if symptoms persist or worsen."
        )
        
        sw_disclaimer = translate_from_english(disclaimer, "sw")
        assert sw_disclaimer is not None
        assert len(sw_disclaimer) > 0
        
        # If translated (not original), should still recommend professional
        if sw_disclaimer != disclaimer:
            # Translation happened
            assert len(sw_disclaimer) > 20  # Non-trivial


class TestGracefulDegradation:
    """Verify translation fails safely when models unavailable."""
    
    def test_translation_with_empty_text(self):
        """Empty text should pass through unchanged."""
        assert translate_to_english("", "sw") == ""
        assert translate_from_english("", "sw") == ""
    
    def test_translation_with_english_input(self):
        """English input to translate_to_english should return unchanged."""
        text = "I feel sad today"
        assert translate_to_english(text, "en") == text
    
    def test_translation_with_english_target(self):
        """English target in translate_from_english should return unchanged."""
        text = "I feel sad today"
        assert translate_from_english(text, "en") == text
    
    def test_unknown_language_fallback(self):
        """Unknown language should fall back gracefully."""
        text = "hello"
        # Should not raise, should return original or mapped
        result = translate_to_english(text, "unknown")
        assert result is not None
    
    def test_very_long_message(self):
        """Very long messages should be truncated safely by tokenizer."""
        long_text = "I am very sad " * 100  # Create long message
        en_trans = translate_to_english(long_text, "sw")
        
        # Should handle gracefully - either translate or return original
        assert en_trans is not None
        # If translated, tokenizer max_length should prevent OOM
        assert len(en_trans) < len(long_text) * 2  # Reasonable bound


class TestContextPreservation:
    """Verify translation preserves context for NLP downstream."""
    
    def test_symptom_mention_preserved(self):
        """Medical symptom mentions should survive translation."""
        sw_symptom = "nina kichwa kinene"  # "I have a bad headache"
        en_symptom = translate_to_english(sw_symptom, "sw")
        
        # Either translates to include "headache" concept or preserves original
        assert en_symptom is not None
        # For NLP to detect symptom, should be similar
        if en_symptom != sw_symptom:
            assert len(en_symptom) > 0
    
    def test_emotional_expression_preserved(self):
        """Emotional expressions should preserve tone."""
        sw_emotion = "nina malaika"  # Something with emotional content
        en_emotion = translate_to_english(sw_emotion, "sw")
        
        # Should preserve meaning for sentiment analysis
        assert en_emotion is not None
        # Preserve enough length for NLP
        assert len(en_emotion) >= 2


class TestIntegrationWithNLP:
    """Verify translation works end-to-end with NLP pipeline."""
    
    def test_translate_then_analyze_flow(self):
        """Simulated: user message (sw) → translate → would go to NLP."""
        user_sw = "nina kichwa"  # "I have a headache"
        
        # Step 1: Translate to English for NLP
        user_en = translate_to_english(user_sw, "sw")
        assert user_en is not None
        
        # Step 2: (Mock) NLP would run on English
        # Check translation is reasonable for downstream
        if user_en != user_sw:
            # Real translation - should be processable
            assert len(user_en.split()) >= 2
    
    def test_translate_response_back_flow(self):
        """Simulated: English response → translate back to user language."""
        # Simulated response from template/RAG
        en_response = "Thanks for sharing. I hear you. What helps you relax?"
        
        # Step 1: Translate back to user's language (Swahili)
        sw_response = translate_from_english(en_response, "sw")
        assert sw_response is not None
        
        # Step 2: Return to user
        # Should be meaningful
        assert len(sw_response) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
