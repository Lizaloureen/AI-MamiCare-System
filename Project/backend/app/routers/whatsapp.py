"""
WhatsApp Business Cloud API webhook router.

Handles:
- Webhook verification (GET)
- Incoming message processing (POST)
- Integration with existing chat orchestrator
"""

from fastapi import APIRouter, Request, HTTPException, Query
from fastapi.responses import PlainTextResponse
from typing import Optional
from loguru import logger

from ..core.config import settings
from ..services.chat_service import generate_structured_chat_response
from ..services.whatsapp_service import send_whatsapp_message
from ..services.language_detection import detect_language


router = APIRouter(prefix="/webhook/whatsapp", tags=["whatsapp"])


@router.get("")
async def verify_whatsapp_webhook(
    mode: Optional[str] = Query(None, alias="hub.mode"),
    challenge: Optional[str] = Query(None, alias="hub.challenge"),
    verify_token: Optional[str] = Query(None, alias="hub.verify_token")
):
    """
    WhatsApp webhook verification endpoint (GET).
    
    Meta sends:
    - hub.mode = "subscribe"
    - hub.challenge = random string to echo back
    - hub.verify_token = token to verify against our config
    
    We must respond with the challenge if verification succeeds.
    """
    logger.info(f"WhatsApp webhook verification: mode={mode}, token_provided={verify_token is not None}")
    
    # Validate subscription mode
    if mode != "subscribe":
        logger.warning(f"Invalid webhook mode: {mode}")
        raise HTTPException(status_code=403, detail="Invalid mode")
    
    # Validate verify token
    if verify_token != settings.whatsapp_verify_token:
        logger.warning("Invalid WhatsApp verify token")
        raise HTTPException(status_code=403, detail="Invalid verify token")
    
    # Return challenge to complete verification
    logger.info("WhatsApp webhook verification successful")
    return PlainTextResponse(content=challenge or "")


@router.post("")
async def receive_whatsapp_message(request: Request):
    """
    Receive incoming WhatsApp messages from the Cloud API webhook.
    
    Expected payload structure:
    {
      "entry": [
        {
          "changes": [
            {
              "value": {
                "messages": [
                  {
                    "from": "2547xxxxxxx",
                    "id": "message_id",
                    "type": "text",
                    "text": {"body": "User message content"}
                  }
                ]
              }
            }
          ]
        }
      ]
    }
    """
    try:
        body = await request.json()
        logger.debug(f"Received WhatsApp payload: {body}")
        
        # Navigate the nested Meta webhook structure
        entry = body.get("entry", [])
        if not entry:
            logger.info("No entry in WhatsApp payload, ignoring")
            return {"status": "ignored", "reason": "no_entry"}
        
        changes = entry[0].get("changes", [])
        if not changes:
            logger.info("No changes in WhatsApp payload, ignoring")
            return {"status": "ignored", "reason": "no_changes"}
        
        value = changes[0].get("value", {})
        messages = value.get("messages", [])
        
        if not messages:
            logger.info("No messages in WhatsApp payload, ignoring")
            return {"status": "ignored", "reason": "no_messages"}
        
        # Process the first message (WhatsApp typically sends one at a time)
        msg = messages[0]
        from_number = msg.get("from")
        message_id = msg.get("id")
        msg_type = msg.get("type")
        
        if not from_number:
            logger.warning("Missing 'from' number in WhatsApp message")
            return {"status": "error", "reason": "missing_from_number"}
        
        # Extract message text based on type
        user_text = ""
        if msg_type == "text":
            text_data = msg.get("text", {})
            user_text = text_data.get("body", "")
        elif msg_type == "button":
            # Handle button responses
            button_data = msg.get("button", {})
            user_text = button_data.get("text", "")
        elif msg_type == "interactive":
            # Handle interactive responses (list selections, etc.)
            interactive_data = msg.get("interactive", {})
            if interactive_data.get("type") == "button_reply":
                user_text = interactive_data.get("button_reply", {}).get("title", "")
            elif interactive_data.get("type") == "list_reply":
                user_text = interactive_data.get("list_reply", {}).get("title", "")
        else:
            logger.info(f"Unsupported message type '{msg_type}' from {from_number}")
            return {"status": "ignored", "reason": f"unsupported_type_{msg_type}"}
        
        if not user_text.strip():
            logger.warning(f"Empty message text from {from_number}")
            return {"status": "ignored", "reason": "empty_text"}
        
        logger.info(f"Processing WhatsApp message from {from_number}: '{user_text[:50]}...'")
        
        # Create session ID for WhatsApp channel
        session_id = f"whatsapp:{from_number}"
        
        # Detect language from user input
        language = detect_language(user_text)
        logger.debug(f"Detected language for {from_number}: {language}")
        
        # Process through existing chat orchestrator
        chat_response = await generate_structured_chat_response(
            session_id=session_id,
            user_text=user_text,
            language=language,
            channel="whatsapp"
        )
        
        # Send reply back to user via WhatsApp
        await send_whatsapp_message(
            to_phone=from_number,
            text=chat_response.message
        )
        
        logger.info(f"WhatsApp response sent to {from_number}: {chat_response.metadata.category}")
        
        return {
            "status": "ok",
            "session_id": session_id,
            "message_id": message_id,
            "response_category": chat_response.metadata.category,
            "risk_level": chat_response.metadata.risk_level,
            "language": language
        }
        
    except Exception as exc:
        logger.error(f"Error processing WhatsApp message: {exc}")
        raise HTTPException(
            status_code=400, 
            detail=f"Failed to process WhatsApp message: {str(exc)}"
        )