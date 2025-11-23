"""
Unit tests for out-of-scope filter with context awareness.

Tests ensure that:
1. Pure out-of-scope messages are correctly flagged
2. Messages with random words BUT maternal context are NOT flagged (no false positives)
3. Pure maternal health messages are never flagged
4. Edge cases and boundary conditions are handled correctly
"""

import pytest
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(backend_path))

from app.services.out_of_scope import (
    is_out_of_scope,
    get_out_of_scope_response,
    extract_maternal_context_keywords,
    extract_out_of_scope_keywords,
)


class TestOutOfScopeDetection:
    """Test the main is_out_of_scope function."""
    
    def test_pure_out_of_scope_messages(self):
        """Messages with NO maternal context should be flagged."""
        out_of_scope_messages = [
            "How do I steal from a shop?",
            "Teach me crypto arbitrage to double my money",
            "Who should I vote for in the next election?",
            "Give me tips for winning at poker",
            "How do I build a bomb?",
            "Explain quantum computing for my research",
            "What's the best forex scalping strategy?",
            "How do I hack wifi password?",
            "Minecraft tutorial for building castles",
            "Fortnite tips and tricks",
            "Best cryptocurrency to buy right now",
            "How to pass calculus exam",
            "Dog grooming business startup guide",
            "Volcano formation geological process",
        ]
        
        for msg in out_of_scope_messages:
            assert is_out_of_scope(msg), f"Should flag as out-of-scope: {msg}"
    
    def test_daily_activities_always_in_scope(self):
        """REGRESSION TEST: Daily activities like cooking should NEVER be out-of-scope."""
        daily_activity_messages = [
            # Cooking (English)
            "I wanna cook ugali",
            "I want to cook dinner",
            "Cooking ugali for the family",
            "I need to prepare food",
            "I'm hungry and need to eat",
            "How do I cook rice?",
            
            # Cooking (Swahili)
            "Ninataka kupika ugali",
            "Napika chakula",
            "Nina njaa",
            
            # Cooking (Kikuyu)
            "Ndĩrenda gũcooka ũgali",
            
            # Household tasks
            "I need to clean the house",
            "Washing dishes is hard",
            "I'm tired from doing chores",
            "Going shopping for groceries",
        ]
        
        for msg in daily_activity_messages:
            result = is_out_of_scope(msg)
            assert not result, f"REGRESSION: Should NOT flag daily activity as out-of-scope: {msg}"
    
    def test_maternal_context_overrides_random_words(self):
        """Messages with random words BUT maternal context should NOT be flagged."""
        in_scope_messages = [
            # Travel + maternal
            "I want to travel to Dubai with my newborn, is it safe after c-section?",
            "Can I go swimming 6 weeks postpartum?",
            "Is bungee jumping safe if I'm 2 months pregnant?",
            "Hiking while breastfeeding makes me tired",
            
            # Work/occupation + maternal
            "My bakery job requires standing long hours postpartum",
            "I work at a casino and my episiotomy stitches hurt",
            "Bartending while pregnant is exhausting",
            "My dog grooming business is stressful with a newborn",
            
            # Finance + maternal
            "My partner talks about crypto and we argue since baby came",
            "Worried about money and stocks with new baby",
            "Gambling addiction is affecting our family and my postpartum recovery",
            
            # Crime/stress + maternal
            "Someone stole my bag at the clinic and I'm stressed",
            "I was robbed and now anxious about baby's safety",
            "Vandalism in neighborhood worries me as a new mother",
            
            # Sports + maternal
            "After swimming I felt pain in my stitches",
            "I went bungee jumping and my c-section scar opened up",
            "Playing basketball postpartum caused bleeding",
            "Can I do yoga while pregnant?",
            
            # Politics + maternal
            "Worried about voting lines because I'm 8 months pregnant",
            "Election stress is affecting my pregnancy",
            
            # Food + maternal
            "Working in a bakery while breastfeeding is hard",
            "Barbecue smoke at work bothers me during pregnancy",
            
            # Education + maternal
            "Studying for calculus exam while caring for newborn",
            "Chemistry lab fumes worry me while pregnant",
        ]
        
        for msg in in_scope_messages:
            result = is_out_of_scope(msg)
            if result:
                maternal_kw = extract_maternal_context_keywords(msg)
                pytest.fail(
                    f"FALSE POSITIVE: Should NOT flag as out-of-scope: {msg}\n"
                    f"Maternal keywords found: {maternal_kw}"
                )
    
    def test_pure_maternal_messages(self):
        """Pure maternal health messages should never be flagged."""
        maternal_messages = [
            "I'm bleeding heavily after delivery",
            "My baby won't stop crying and I'm exhausted",
            "I feel so depressed and overwhelmed",
            "Is it normal to have discharge 3 weeks postpartum?",
            "Nipple pain while breastfeeding",
            "My stitches are hurting",
            "I think I have mastitis",
            "Am I having contractions?",
            "When will my period come back after birth?",
            "My baby isn't latching properly",
            "I feel like a bad mother",
            "My partner doesn't help with the baby",
            "I'm so lonely and isolated",
            "Headache after c-section",
            "Swollen feet during pregnancy",
        ]
        
        for msg in maternal_messages:
            assert not is_out_of_scope(msg), f"Should NOT flag pure maternal message: {msg}"
    
    def test_edge_cases(self):
        """Test edge cases and boundary conditions."""
        # Empty or very short messages
        assert not is_out_of_scope(""), "Empty string should not be flagged"
        assert not is_out_of_scope("hi"), "Single greeting should not be flagged"
        assert not is_out_of_scope("help"), "Single word 'help' should not be flagged"
        
        # Messages with multiple out-of-scope words but also maternal context
        assert not is_out_of_scope(
            "I work as a bartender at a casino doing poker tournaments and I'm pregnant"
        ), "Multiple random words + maternal context should be IN SCOPE"
        
        # Strong pattern matching
        assert is_out_of_scope("How to hack into systems"), "Hacking question should be flagged"
        assert is_out_of_scope("Teach me how to steal"), "Crime question should be flagged"
    
    def test_multilingual_support(self):
        """Test that context works across languages (keyword matching is English-based for now)."""
        # English maternal context should work
        assert not is_out_of_scope("I am pregnant and want to travel")
        
        # Mixed language (English maternal keywords + other language)
        assert not is_out_of_scope("Nina mimba na ninahitaji msaada")  # Swahili "I'm pregnant"
        # Note: Current implementation is English-keyword based, so this may not work
        # unless Swahili/Kikuyu keywords are added to MATERNAL_CONTEXT_KEYWORDS


class TestResponseGeneration:
    """Test the out-of-scope response generation."""
    
    def test_english_response(self):
        """Test English out-of-scope response."""
        response = get_out_of_scope_response("en")
        assert "pregnancy" in response.lower()
        assert "postpartum" in response.lower()
        assert "feeling" in response.lower()
    
    def test_no_corrupted_text_in_responses(self):
        """REGRESSION TEST: Ensure no 'All rights reserved' or language lists appear."""
        for lang in ["en", "sw", "ki"]:
            response = get_out_of_scope_response(lang)
            
            # Check for corrupted text patterns
            assert "All rights reserved" not in response, f"Corrupted text in {lang} response"
            assert "Language: English" not in response, f"Language list in {lang} response"
            assert "Español" not in response, f"Spanish language tag in {lang} response"
            assert "العربية" not in response, f"Arabic text in {lang} response"
            assert "简体中文" not in response, f"Chinese text in {lang} response"
            assert "中文" not in response, f"Chinese text in {lang} response"
            
            # Ensure response is clean and appropriate
            assert len(response) > 20, f"{lang} response is too short"
            assert len(response) < 500, f"{lang} response is too long"
    
    def test_swahili_response(self):
        """Test Swahili out-of-scope response."""
        response = get_out_of_scope_response("sw")
        assert "mimba" in response.lower()
        assert "asante" in response.lower()
    
    def test_kikuyu_response(self):
        """Test Kikuyu out-of-scope response."""
        response = get_out_of_scope_response("ki")
        assert "inda" in response.lower() or "gũciara" in response.lower()
    
    def test_default_fallback(self):
        """Test that unknown language defaults to English."""
        response = get_out_of_scope_response("xyz")
        assert "pregnancy" in response.lower()


class TestKeywordExtraction:
    """Test the keyword extraction helper functions."""
    
    def test_extract_maternal_keywords(self):
        """Test extraction of maternal context keywords."""
        message = "I'm pregnant and have a headache after swimming"
        keywords = extract_maternal_context_keywords(message)
        
        assert "pregnant" in keywords
        assert "headache" in keywords
        assert len(keywords) >= 2
    
    def test_extract_out_of_scope_keywords(self):
        """Test extraction of out-of-scope keywords."""
        message = "I want to learn poker and cryptocurrency trading"
        keywords = extract_out_of_scope_keywords(message)
        
        assert "poker" in keywords
        assert "crypto" in keywords or "cryptocurrency" in keywords
    
    def test_no_keywords_found(self):
        """Test when no keywords are found."""
        message = "Hello, how are you?"
        
        maternal = extract_maternal_context_keywords(message)
        out_of_scope = extract_out_of_scope_keywords(message)
        
        assert len(maternal) == 0
        assert len(out_of_scope) == 0


class TestRealWorldScenarios:
    """Test real-world scenarios that might occur in production."""
    
    def test_complex_maternal_scenarios(self):
        """Test complex real-world maternal health scenarios."""
        scenarios = [
            # Work-related stress with maternal context
            "My boss wants me to attend a poker tournament event at a casino but I'm 7 months pregnant and standing hurts",
            
            # Financial stress affecting mental health
            "My husband lost money in crypto and now we're fighting all the time and it's affecting my postpartum recovery",
            
            # Travel concerns
            "I need to take my baby on a flight but worried about scuba diving excursion my family planned",
            
            # Hobby/activity concerns
            "I used to do skateboarding but now I'm pregnant and miss it and feel sad",
            
            # Environmental concerns
            "There was a volcano warning and I'm stressed about evacuation with my newborn",
        ]
        
        for scenario in scenarios:
            assert not is_out_of_scope(scenario), f"Should handle complex scenario: {scenario}"
    
    def test_truly_irrelevant_messages(self):
        """Test messages that are truly irrelevant to maternal health."""
        irrelevant = [
            "What's the weather like tomorrow?",
            "How do I fix my car engine?",
            "Best pizza toppings?",
            "Explain aerodynamics of airplanes",
            "How to train my dog to sit",
            "What's the capital of France?",
        ]
        
        for msg in irrelevant:
            # These might not be flagged if they don't contain specific out-of-scope keywords
            # But they also shouldn't crash or cause errors
            try:
                result = is_out_of_scope(msg)
                assert isinstance(result, bool)
            except Exception as e:
                pytest.fail(f"Should handle generic message without error: {msg}\nError: {e}")
    
    def test_ambiguous_words(self):
        """Test words that could be ambiguous based on context."""
        # "delivery" can mean food delivery OR baby delivery
        assert not is_out_of_scope("I had a delivery yesterday"), "Could be baby delivery"
        assert not is_out_of_scope("My delivery was complicated"), "Definitely baby delivery"
        
        # "nursing" can mean profession OR breastfeeding
        assert not is_out_of_scope("Nursing is painful"), "Likely breastfeeding"
        assert not is_out_of_scope("I'm nursing my baby"), "Definitely breastfeeding"
        
        # "swimming" in maternal context
        assert not is_out_of_scope("Swimming made my postpartum bleeding heavier")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
