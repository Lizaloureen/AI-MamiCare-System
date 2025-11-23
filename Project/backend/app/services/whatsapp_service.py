"""
WhatsApp Business Cloud API service for sending messages.

Handles outbound messaging via Meta's WhatsApp Business API, including:
- Simple text messages
- Error handling and retries
- Rate limiting awareness
- Message formatting
"""

import asyncio
from typing import Optional, Dict, Any
import httpx
from loguru import logger

from ..core.config import settings


class WhatsAppError(Exception):
    """Custom exception for WhatsApp API errors"""
    def __init__(self, message: str, status_code: Optional[int] = None, response_data: Optional[Dict] = None):
        self.status_code = status_code
        self.response_data = response_data
        super().__init__(message)


async def send_whatsapp_message(
    to_phone: str, 
    text: str,
    preview_url: bool = False,
    retry_count: int = 3
) -> Dict[str, Any]:
    """
    Send a text message via WhatsApp Business Cloud API.
    
    Args:
        to_phone: Recipient phone number (e.g., "2547xxxxxxx")
        text: Message content
        preview_url: Whether to show URL previews
        retry_count: Number of retry attempts on failure
        
    Returns:
        Dict with message ID and status
        
    Raises:
        WhatsAppError: On API errors or configuration issues
    """
    if not settings.whatsapp_access_token:
        raise WhatsAppError("WhatsApp access token not configured")
    
    if not settings.whatsapp_phone_number_id:
        raise WhatsAppError("WhatsApp phone number ID not configured")
    
    # Validate phone number format (basic check)
    if not to_phone.isdigit() or len(to_phone) < 10:
        raise WhatsAppError(f"Invalid phone number format: {to_phone}")
    
    # Truncate very long messages to stay within WhatsApp limits
    max_length = 4096  # WhatsApp's text message limit
    if len(text) > max_length:
        text = text[:max_length-3] + "..."
        logger.warning(f"Message truncated to {max_length} characters for {to_phone}")
    
    url = f"{settings.whatsapp_api_base_url}/{settings.whatsapp_phone_number_id}/messages"
    
    headers = {
        "Authorization": f"Bearer {settings.whatsapp_access_token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "messaging_product": "whatsapp",
        "to": to_phone,
        "type": "text",
        "text": {
            "preview_url": preview_url,
            "body": text
        }
    }
    
    # Retry logic with exponential backoff
    last_error = None
    for attempt in range(retry_count):
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                logger.debug(f"Sending WhatsApp message to {to_phone} (attempt {attempt + 1})")
                
                response = await client.post(url, headers=headers, json=payload)
                response_data = response.json() if response.content else {}
                
                if response.status_code == 200:
                    # Success
                    message_id = response_data.get("messages", [{}])[0].get("id", "unknown")
                    logger.info(f"WhatsApp message sent successfully to {to_phone}: {message_id}")
                    
                    return {
                        "success": True,
                        "message_id": message_id,
                        "status": "sent",
                        "to": to_phone
                    }
                
                elif response.status_code == 429:
                    # Rate limited - wait and retry
                    wait_time = 2 ** attempt  # Exponential backoff: 1s, 2s, 4s
                    logger.warning(f"WhatsApp API rate limited. Retrying in {wait_time}s...")
                    await asyncio.sleep(wait_time)
                    continue
                
                elif 400 <= response.status_code < 500:
                    # Client error - don't retry
                    error_msg = response_data.get("error", {}).get("message", "Unknown client error")
                    logger.error(f"WhatsApp API client error {response.status_code}: {error_msg}")
                    raise WhatsAppError(
                        f"WhatsApp API client error: {error_msg}",
                        status_code=response.status_code,
                        response_data=response_data
                    )
                
                else:
                    # Server error - retry
                    error_msg = response_data.get("error", {}).get("message", f"HTTP {response.status_code}")
                    logger.warning(f"WhatsApp API server error {response.status_code}: {error_msg}")
                    last_error = WhatsAppError(
                        f"WhatsApp API server error: {error_msg}",
                        status_code=response.status_code,
                        response_data=response_data
                    )
                    
                    if attempt < retry_count - 1:
                        wait_time = 2 ** attempt
                        await asyncio.sleep(wait_time)
                        continue
                    else:
                        raise last_error
        
        except httpx.TimeoutException:
            logger.warning(f"WhatsApp API timeout (attempt {attempt + 1})")
            last_error = WhatsAppError("WhatsApp API request timeout")
            if attempt < retry_count - 1:
                await asyncio.sleep(2 ** attempt)
                continue
            else:
                raise last_error
        
        except httpx.RequestError as e:
            logger.warning(f"WhatsApp API request error: {e}")
            last_error = WhatsAppError(f"WhatsApp API request error: {str(e)}")
            if attempt < retry_count - 1:
                await asyncio.sleep(2 ** attempt)
                continue
            else:
                raise last_error
    
    # Should not reach here, but just in case
    raise last_error or WhatsAppError("Unknown error sending WhatsApp message")


async def send_whatsapp_template_message(
    to_phone: str,
    template_name: str,
    language_code: str = "en_US",
    components: Optional[list] = None
) -> Dict[str, Any]:
    """
    Send a WhatsApp template message (for future use with pre-approved templates).
    
    Args:
        to_phone: Recipient phone number
        template_name: Approved template name
        language_code: Template language (e.g., "en_US", "sw", "ki")
        components: Template parameter components
        
    Returns:
        Dict with message status
    """
    if not settings.whatsapp_access_token or not settings.whatsapp_phone_number_id:
        raise WhatsAppError("WhatsApp credentials not configured")
    
    url = f"{settings.whatsapp_api_base_url}/{settings.whatsapp_phone_number_id}/messages"
    
    headers = {
        "Authorization": f"Bearer {settings.whatsapp_access_token}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "messaging_product": "whatsapp",
        "to": to_phone,
        "type": "template",
        "template": {
            "name": template_name,
            "language": {
                "code": language_code
            }
        }
    }
    
    if components:
        payload["template"]["components"] = components
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, headers=headers, json=payload)
        response_data = response.json() if response.content else {}
        
        if response.status_code == 200:
            message_id = response_data.get("messages", [{}])[0].get("id", "unknown")
            logger.info(f"WhatsApp template message sent to {to_phone}: {message_id}")
            
            return {
                "success": True,
                "message_id": message_id,
                "status": "sent",
                "to": to_phone,
                "template": template_name
            }
        else:
            error_msg = response_data.get("error", {}).get("message", f"HTTP {response.status_code}")
            logger.error(f"Failed to send WhatsApp template: {error_msg}")
            raise WhatsAppError(
                f"Template message failed: {error_msg}",
                status_code=response.status_code,
                response_data=response_data
            )


def format_crisis_message_for_whatsapp(base_message: str) -> str:
    """
    Format crisis messages for WhatsApp with appropriate emphasis.
    
    Args:
        base_message: Crisis message from chat service
        
    Returns:
        WhatsApp-formatted crisis message
    """
    # WhatsApp supports basic formatting
    if "crisis" in base_message.lower() or "emergency" in base_message.lower():
        # Add emphasis for crisis messages
        formatted = f"🚨 *IMPORTANT* 🚨\n\n{base_message}"
        
        # Add emergency contact info if not already present
        if "emergency" not in base_message.lower():
            formatted += "\n\n📞 *Emergency*: Call 999 or go to your nearest hospital immediately."
        
        return formatted
    
    return base_message


def format_out_of_scope_message_for_whatsapp(base_message: str) -> str:
    """
    Format out-of-scope messages for WhatsApp with gentle emphasis.
    
    Args:
        base_message: Out-of-scope message from response templates
        
    Returns:
        WhatsApp-formatted message with emoji and formatting
    """
    # Add gentle emoji and formatting for out-of-scope redirects
    formatted = f"💝 {base_message}"
    
    # Add helpful context
    if "travel" in base_message.lower():
        formatted += "\n\n✈️ For travel advice during pregnancy, please consult your healthcare provider."
    elif "food" in base_message.lower() or "eat" in base_message.lower():
        formatted += "\n\n🍎 For nutrition guidance, consider speaking with a nutritionist or your doctor."
    elif "shop" in base_message.lower():
        formatted += "\n\n🛍️ For baby shopping, you might find helpful lists online or from parenting resources."
    
    return formatted