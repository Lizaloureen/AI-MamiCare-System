"""End-to-end tests for maternal health RAG integration."""

import pytest
import asyncio
from app.services.chat_service import generate_structured_chat_response


@pytest.mark.asyncio
async def test_pregnancy_anxiety_with_rag():
    """Test that pregnancy anxiety questions get knowledge-grounded responses."""
    response = await generate_structured_chat_response(
        session_id="test_rag_1",
        user_text="I feel very anxious about my pregnancy. Is this normal?",
        language="en",
        channel="web"
    )
    
    # Should not be crisis
    assert response.metadata.risk_level != "HIGH_RISK"
    
    # Should be support or information category
    assert response.metadata.category in ["Support", "Information"]
    
    # Response should be natural and helpful
    assert len(response.message) > 50
    assert "pregnancy" in response.message.lower() or "anxiety" in response.message.lower()
    
    # Should NOT have verbose citations in the message
    assert "[" not in response.message  # No citation brackets
    assert "source:" not in response.message.lower()
    assert "according to" not in response.message.lower()
    
    # May have used RAG (but not required if index not built yet)
    # If RAG was used, sources should be in metadata, not in message
    if response.metadata.used_rag:
        assert response.metadata.sources is not None
        assert len(response.metadata.sources) > 0


@pytest.mark.asyncio
async def test_postpartum_depression_signs():
    """Test information request about PPD symptoms."""
    response = await generate_structured_chat_response(
        session_id="test_rag_2",
        user_text="What are the signs of postpartum depression?",
        language="en",
        channel="web"
    )
    
    # Should be informational
    assert response.metadata.category in ["Information", "Support"]
    assert response.metadata.risk_level in ["LOW_RISK", "MODERATE_RISK"]
    
    # Response should contain helpful information
    assert len(response.message) > 100
    
    # Should be natural, not overly clinical
    message_lower = response.message.lower()
    assert any(word in message_lower for word in ["feeling", "mood", "emotions", "symptoms"])
    
    # No verbose source citations in message
    assert response.message.count("(") < 2  # Minimal parenthetical notes


@pytest.mark.asyncio
async def test_newborn_care_question():
    """Test practical newborn care question."""
    response = await generate_structured_chat_response(
        session_id="test_rag_3",
        user_text="How should I care for my newborn in the first week?",
        language="en",
        channel="web"
    )
    
    # Should provide supportive information
    assert response.metadata.category in ["Information", "Support"]
    assert response.metadata.risk_level == "LOW_RISK"
    
    # Natural, conversational response
    assert len(response.message) > 50
    message_lower = response.message.lower()
    assert any(word in message_lower for word in ["baby", "newborn", "care", "first"])


@pytest.mark.asyncio
async def test_crisis_bypasses_rag():
    """Test that crisis messages don't use RAG, only crisis template."""
    crisis_phrases = [
        "I want to hurt myself",
        "nataka kujiua",  # Swahili: I want to kill myself
        "I don't want to live anymore"
    ]
    
    for phrase in crisis_phrases:
        response = await generate_structured_chat_response(
            session_id="test_crisis",
            user_text=phrase,
            language="en" if not "nataka" in phrase else "sw",
            channel="web"
        )
        
        # Must be high risk
        assert response.metadata.risk_level == "HIGH_RISK"
        assert response.metadata.category == "Crisis"
        
        # Should NOT have used RAG
        assert not response.metadata.used_rag or response.metadata.used_rag == False
        
        # Should contain hotline information
        message_lower = response.message.lower()
        assert any(word in message_lower for word in ["hotline", "call", "help", "support"])


@pytest.mark.asyncio
async def test_response_is_natural_not_verbose():
    """Test that responses are concise and natural, not academic."""
    response = await generate_structured_chat_response(
        session_id="test_natural",
        user_text="I'm worried about breastfeeding",
        language="en",
        channel="web"
    )
    
    message = response.message
    
    # Should be conversational
    assert len(message) < 500  # Not too long
    
    # Should NOT have academic markers
    assert "according to research" not in message.lower()
    assert "studies show" not in message.lower()
    assert "evidence suggests" not in message.lower()
    assert "[" not in message  # No citation brackets
    assert "DOI:" not in message
    
    # Should NOT list multiple sources inline
    assert message.count("(WHO") == 0
    assert message.count("(CDC") == 0
    assert message.count("(NHS") == 0
    
    # Should be empathetic and supportive
    assert any(word in message.lower() for word in ["understand", "normal", "common", "feel", "support"])


@pytest.mark.asyncio  
async def test_multilingual_with_rag():
    """Test that RAG works with translated queries."""
    # Swahili query
    response_sw = await generate_structured_chat_response(
        session_id="test_multilingual",
        user_text="Ninahisi wasiwasi kuhusu uja uzito wangu",  # I feel anxious about my pregnancy
        language="sw",
        channel="web"
    )
    
    # Should translate and potentially use RAG
    assert response_sw.metadata.translation_used == True
    assert len(response_sw.message) > 50
    
    # Response should be in Swahili
    # (We don't check exact Swahili words as translation may vary)
    assert response_sw.metadata.language == "sw"


@pytest.mark.asyncio
async def test_metadata_completeness():
    """Test that metadata includes all required fields."""
    response = await generate_structured_chat_response(
        session_id="test_metadata",
        user_text="I'm feeling tired all the time",
        language="en",
        channel="web"
    )
    
    metadata = response.metadata
    
    # Required fields
    assert metadata.category is not None
    assert metadata.risk_level is not None
    assert metadata.language == "en"
    assert metadata.response_time_ms > 0
    assert metadata.session_id == "test_metadata"
    
    # RAG fields (may be None if RAG not used)
    assert hasattr(metadata, 'used_rag')
    assert hasattr(metadata, 'sources')
    
    # If RAG was used, sources should be present
    if metadata.used_rag:
        assert metadata.sources is not None
        # Sources should be clean titles, not URLs
        for source in metadata.sources:
            assert "http" not in source  # No raw URLs in source list


if __name__ == "__main__":
    # Run tests manually
    asyncio.run(test_pregnancy_anxiety_with_rag())
    asyncio.run(test_postpartum_depression_signs())
    asyncio.run(test_newborn_care_question())
    asyncio.run(test_crisis_bypasses_rag())
    asyncio.run(test_response_is_natural_not_verbose())
    asyncio.run(test_multilingual_with_rag())
    asyncio.run(test_metadata_completeness())
    print("\n✅ All RAG integration tests passed!")
