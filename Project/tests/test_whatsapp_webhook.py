"""
Tests for WhatsApp Business Cloud API webhook integration.

Tests cover:
- Webhook verification (GET)
- Message reception and processing (POST)
- Integration with chat orchestrator
- Error handling and edge cases
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from fastapi.testclient import TestClient
from fastapi import FastAPI

from backend.app.routers.whatsapp import router
from backend.app.models.chat_schemas import ChatResponse, ChatMetadata


# Create test app
test_app = FastAPI()
test_app.include_router(router)
client = TestClient(test_app)


class TestWhatsAppWebhookVerification:
    """Test WhatsApp webhook verification endpoint"""
    
    def test_webhook_verification_success(self):
        """Test successful webhook verification"""
        with patch('backend.app.routers.whatsapp.settings') as mock_settings:
            mock_settings.whatsapp_verify_token = "test_verify_token"
            
            response = client.get(
                "/webhook/whatsapp",
                params={
                    "hub.mode": "subscribe",
                    "hub.challenge": "test_challenge_123",
                    "hub.verify_token": "test_verify_token"
                }
            )
            
            assert response.status_code == 200
            assert response.text == "test_challenge_123"
    
    def test_webhook_verification_invalid_mode(self):
        """Test webhook verification with invalid mode"""
        with patch('backend.app.routers.whatsapp.settings') as mock_settings:
            mock_settings.whatsapp_verify_token = "test_verify_token"
            
            response = client.get(
                "/webhook/whatsapp",
                params={
                    "hub.mode": "invalid_mode",
                    "hub.challenge": "test_challenge_123", 
                    "hub.verify_token": "test_verify_token"
                }
            )
            
            assert response.status_code == 403
            assert "Invalid mode" in response.json()["detail"]
    
    def test_webhook_verification_invalid_token(self):
        """Test webhook verification with invalid token"""
        with patch('backend.app.routers.whatsapp.settings') as mock_settings:
            mock_settings.whatsapp_verify_token = "correct_token"
            
            response = client.get(
                "/webhook/whatsapp",
                params={
                    "hub.mode": "subscribe",
                    "hub.challenge": "test_challenge_123",
                    "hub.verify_token": "wrong_token"
                }
            )
            
            assert response.status_code == 403
            assert "Invalid verify token" in response.json()["detail"]
    
    def test_webhook_verification_missing_params(self):
        """Test webhook verification with missing parameters"""
        response = client.get("/webhook/whatsapp")
        
        assert response.status_code == 403


class TestWhatsAppMessageReception:
    """Test WhatsApp message reception and processing"""
    
    @pytest.fixture
    def mock_chat_response(self):
        """Mock chat response from orchestrator"""
        return ChatResponse(
            message="I understand you're feeling tired. That's very common for new mothers.",
            raw_message_en="I understand you're feeling tired. That's very common for new mothers.",
            metadata=ChatMetadata(
                category="Support",
                intent="fatigue_support",
                risk_level="LOW_RISK",
                language="en",
                response_time_ms=250.0,
                used_rag=True,
                confidence_score=0.85,
                translation_used=False,
                session_id="whatsapp:2547xxxxxxx"
            )
        )
    
    @pytest.fixture
    def valid_whatsapp_payload(self):
        """Valid WhatsApp webhook payload"""
        return {
            "entry": [{
                "changes": [{
                    "value": {
                        "messages": [{
                            "from": "2547xxxxxxx",
                            "id": "wamid.test123",
                            "type": "text",
                            "text": {
                                "body": "I'm feeling very tired lately"
                            }
                        }]
                    }
                }]
            }]
        }
    
    @pytest.mark.asyncio
    async def test_receive_text_message_success(self, valid_whatsapp_payload, mock_chat_response):
        """Test successful text message reception"""
        with patch('backend.app.routers.whatsapp.generate_chat_response') as mock_generate, \
             patch('backend.app.routers.whatsapp.send_whatsapp_message') as mock_send, \
             patch('backend.app.routers.whatsapp.detect_language') as mock_detect_lang:
            
            mock_generate.return_value = mock_chat_response
            mock_send.return_value = None
            mock_detect_lang.return_value = "en"
            
            response = client.post("/webhook/whatsapp", json=valid_whatsapp_payload)
            
            assert response.status_code == 200
            response_data = response.json()
            assert response_data["status"] == "ok"
            assert response_data["session_id"] == "whatsapp:2547xxxxxxx"
            assert response_data["response_category"] == "Support"
            assert response_data["risk_level"] == "LOW_RISK"
            assert response_data["language"] == "en"
            
            # Verify chat orchestrator was called correctly
            mock_generate.assert_called_once_with(
                session_id="whatsapp:2547xxxxxxx",
                user_text="I'm feeling very tired lately",
                language="en",
                channel="whatsapp"
            )
            
            # Verify WhatsApp message was sent
            mock_send.assert_called_once_with(
                to_phone="2547xxxxxxx",
                text="I understand you're feeling tired. That's very common for new mothers."
            )
    
    @pytest.mark.asyncio
    async def test_receive_button_message(self, mock_chat_response):
        """Test button message reception"""
        payload = {
            "entry": [{
                "changes": [{
                    "value": {
                        "messages": [{
                            "from": "2547xxxxxxx",
                            "id": "wamid.test123",
                            "type": "button",
                            "button": {
                                "text": "I need support"
                            }
                        }]
                    }
                }]
            }]
        }
        
        with patch('backend.app.routers.whatsapp.generate_chat_response') as mock_generate, \
             patch('backend.app.routers.whatsapp.send_whatsapp_message') as mock_send, \
             patch('backend.app.routers.whatsapp.detect_language') as mock_detect_lang:
            
            mock_generate.return_value = mock_chat_response
            mock_send.return_value = None
            mock_detect_lang.return_value = "en"
            
            response = client.post("/webhook/whatsapp", json=payload)
            
            assert response.status_code == 200
            assert response.json()["status"] == "ok"
            
            # Verify correct text was extracted from button
            mock_generate.assert_called_once()
            call_args = mock_generate.call_args[1]
            assert call_args["user_text"] == "I need support"
    
    @pytest.mark.asyncio  
    async def test_receive_swahili_message(self, mock_chat_response):
        """Test Swahili message with crisis detection"""
        crisis_response = ChatResponse(
            message="Naelewa una huzuni. Tafadhali piga 999 au enda hospitalini moja kwa moja.",
            raw_message_en="I understand you're sad. Please call 999 or go to a hospital immediately.",
            metadata=ChatMetadata(
                category="Crisis",
                intent="suicidal_ideation",
                risk_level="HIGH_RISK", 
                language="sw",
                response_time_ms=180.0,
                used_rag=False,
                confidence_score=0.95,
                translation_used=True,
                session_id="whatsapp:254712345678"
            )
        )
        
        payload = {
            "entry": [{
                "changes": [{
                    "value": {
                        "messages": [{
                            "from": "254712345678",
                            "id": "wamid.crisis123", 
                            "type": "text",
                            "text": {
                                "body": "nataka kujiua"  # "I want to kill myself" in Swahili
                            }
                        }]
                    }
                }]
            }]
        }
        
        with patch('backend.app.routers.whatsapp.generate_chat_response') as mock_generate, \
             patch('backend.app.routers.whatsapp.send_whatsapp_message') as mock_send, \
             patch('backend.app.routers.whatsapp.detect_language') as mock_detect_lang:
            
            mock_generate.return_value = crisis_response
            mock_send.return_value = None
            mock_detect_lang.return_value = "sw"  # Detected as Swahili
            
            response = client.post("/webhook/whatsapp", json=payload)
            
            assert response.status_code == 200
            response_data = response.json()
            assert response_data["status"] == "ok"
            assert response_data["response_category"] == "Crisis"
            assert response_data["risk_level"] == "HIGH_RISK"
            assert response_data["language"] == "sw"
            
            # Verify Swahili was detected and passed to orchestrator
            mock_generate.assert_called_once_with(
                session_id="whatsapp:254712345678",
                user_text="nataka kujiua",
                language="sw",
                channel="whatsapp"
            )
    
    def test_receive_empty_entry(self):
        """Test handling of empty entry array"""
        payload = {"entry": []}
        
        response = client.post("/webhook/whatsapp", json=payload)
        
        assert response.status_code == 200
        assert response.json()["status"] == "ignored"
        assert response.json()["reason"] == "no_entry"
    
    def test_receive_no_messages(self):
        """Test handling of payload with no messages"""
        payload = {
            "entry": [{
                "changes": [{
                    "value": {}
                }]
            }]
        }
        
        response = client.post("/webhook/whatsapp", json=payload)
        
        assert response.status_code == 200
        assert response.json()["status"] == "ignored"
        assert response.json()["reason"] == "no_messages"
    
    def test_receive_unsupported_message_type(self):
        """Test handling of unsupported message types"""
        payload = {
            "entry": [{
                "changes": [{
                    "value": {
                        "messages": [{
                            "from": "2547xxxxxxx",
                            "id": "wamid.test123",
                            "type": "image",  # Unsupported type
                            "image": {
                                "id": "image123"
                            }
                        }]
                    }
                }]
            }]
        }
        
        response = client.post("/webhook/whatsapp", json=payload)
        
        assert response.status_code == 200
        assert response.json()["status"] == "ignored"
        assert "unsupported_type_image" in response.json()["reason"]
    
    def test_receive_empty_message_text(self):
        """Test handling of empty message text"""
        payload = {
            "entry": [{
                "changes": [{
                    "value": {
                        "messages": [{
                            "from": "2547xxxxxxx",
                            "id": "wamid.test123",
                            "type": "text",
                            "text": {
                                "body": ""  # Empty text
                            }
                        }]
                    }
                }]
            }]
        }
        
        response = client.post("/webhook/whatsapp", json=payload)
        
        assert response.status_code == 200
        assert response.json()["status"] == "ignored" 
        assert response.json()["reason"] == "empty_text"
    
    def test_receive_malformed_payload(self):
        """Test handling of malformed payload"""
        payload = {"invalid": "structure"}
        
        response = client.post("/webhook/whatsapp", json=payload)
        
        assert response.status_code == 400
        assert "Bad WhatsApp payload" in response.json()["detail"]


class TestWhatsAppIntegration:
    """Test end-to-end WhatsApp integration scenarios"""
    
    @pytest.mark.asyncio
    async def test_out_of_scope_message_flow(self):
        """Test out-of-scope message handling through WhatsApp"""
        out_of_scope_response = ChatResponse(
            message="💝 I hear you asking about travel. I'm mainly here to support you with how you're feeling about your pregnancy and emotional wellbeing. How are you feeling today?",
            raw_message_en="I hear you asking about travel. I'm mainly here to support you with how you're feeling about your pregnancy and emotional wellbeing. How are you feeling today?",
            metadata=ChatMetadata(
                category="OutOfScope",
                intent="out_of_scope",
                risk_level="LOW_RISK",
                language="en",
                response_time_ms=120.0,
                used_rag=False,
                confidence_score=0.8,
                translation_used=False,
                session_id="whatsapp:2547123456"
            )
        )
        
        payload = {
            "entry": [{
                "changes": [{
                    "value": {
                        "messages": [{
                            "from": "2547123456",
                            "id": "wamid.outofscope123",
                            "type": "text",
                            "text": {
                                "body": "Can I travel to Dubai while pregnant?"
                            }
                        }]
                    }
                }]
            }]
        }
        
        with patch('backend.app.routers.whatsapp.generate_chat_response') as mock_generate, \
             patch('backend.app.routers.whatsapp.send_whatsapp_message') as mock_send, \
             patch('backend.app.routers.whatsapp.detect_language') as mock_detect_lang:
            
            mock_generate.return_value = out_of_scope_response
            mock_send.return_value = None
            mock_detect_lang.return_value = "en"
            
            response = client.post("/webhook/whatsapp", json=payload)
            
            assert response.status_code == 200
            response_data = response.json()
            assert response_data["status"] == "ok"
            assert response_data["response_category"] == "OutOfScope"
            assert response_data["risk_level"] == "LOW_RISK"
            
            # Verify the out-of-scope message was sent with proper formatting
            sent_message = mock_send.call_args[1]["text"]
            assert "💝" in sent_message  # Should include emoji formatting
            assert "how you're feeling" in sent_message.lower()
    
    @pytest.mark.asyncio
    async def test_chat_orchestrator_error_handling(self):
        """Test error handling when chat orchestrator fails"""
        payload = {
            "entry": [{
                "changes": [{
                    "value": {
                        "messages": [{
                            "from": "2547xxxxxxx",
                            "id": "wamid.error123",
                            "type": "text",
                            "text": {
                                "body": "Test message"
                            }
                        }]
                    }
                }]
            }]
        }
        
        with patch('backend.app.routers.whatsapp.generate_chat_response') as mock_generate, \
             patch('backend.app.routers.whatsapp.detect_language') as mock_detect_lang:
            
            mock_generate.side_effect = Exception("Chat service error")
            mock_detect_lang.return_value = "en"
            
            response = client.post("/webhook/whatsapp", json=payload)
            
            assert response.status_code == 400
            assert "Failed to process WhatsApp message" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_language_detection_integration(self):
        """Test language detection integration"""
        with patch('backend.app.routers.whatsapp.detect_language') as mock_detect_lang:
            mock_detect_lang.return_value = "ki"  # Kikuyu detected
            
            # Mock response in Kikuyu
            kikuyu_response = ChatResponse(
                message="Nĩngũkũmenya ũrĩ na kĩeha. Ũhoro ũcio nĩ wa kũiguuo nĩ aaciari anyingi.",
                raw_message_en="I understand you are in pain. That feeling is experienced by many parents.",
                metadata=ChatMetadata(
                    category="Support",
                    intent="emotional_support",
                    risk_level="MODERATE_RISK",
                    language="ki", 
                    response_time_ms=300.0,
                    used_rag=True,
                    confidence_score=0.75,
                    translation_used=True,
                    session_id="whatsapp:254700000000"
                )
            )
            
            payload = {
                "entry": [{
                    "changes": [{
                        "value": {
                            "messages": [{
                                "from": "254700000000",
                                "id": "wamid.kikuyu123",
                                "type": "text", 
                                "text": {
                                    "body": "ndî na kĩeha kĩnene"  # "I have great pain" in Kikuyu
                                }
                            }]
                        }
                    }]
                }]
            }
            
            with patch('backend.app.routers.whatsapp.generate_chat_response') as mock_generate, \
                 patch('backend.app.routers.whatsapp.send_whatsapp_message') as mock_send:
                
                mock_generate.return_value = kikuyu_response
                mock_send.return_value = None
                
                response = client.post("/webhook/whatsapp", json=payload)
                
                assert response.status_code == 200
                response_data = response.json()
                assert response_data["language"] == "ki"
                
                # Verify Kikuyu was passed to chat orchestrator
                mock_generate.assert_called_once()
                call_args = mock_generate.call_args[1]
                assert call_args["language"] == "ki"
                assert call_args["channel"] == "whatsapp"


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])