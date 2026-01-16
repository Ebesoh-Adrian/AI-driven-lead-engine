"""
WhatsApp Cloud API service for sending messages.
"""
import httpx
from typing import Optional

from app.core.config import settings
from app.core.logging import logger
from app.core.database import db


class WhatsAppService:
    """WhatsApp Cloud API wrapper."""

    def __init__(self):
        self.api_url = f"https://graph.facebook.com/v18.0/{settings.WHATSAPP_PHONE_NUMBER_ID}/messages"
        self.headers = {
            "Authorization": f"Bearer {settings.WHATSAPP_ACCESS_TOKEN}",
            "Content-Type": "application/json",
        }
        logger.info("WhatsApp service initialized")

    async def send_message(
        self, 
        to_phone: str, 
        message: str, 
        lead_id: Optional[str] = None
    ) -> dict:
        """
        Send a WhatsApp message.

        Args:
            to_phone: Recipient phone number (with country code, e.g., +234...)
            message: Message text
            lead_id: Associated lead ID for logging

        Returns:
            dict with success status and message_id
        """
        try:
            # Format phone number (remove + and spaces)
            formatted_phone = to_phone.replace("+", "").replace(" ", "")

            payload = {
                "messaging_product": "whatsapp",
                "to": formatted_phone,
                "type": "text",
                "text": {"body": message},
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.api_url, 
                    json=payload, 
                    headers=self.headers
                )

                if response.status_code == 200:
                    result = response.json()
                    message_id = result["messages"][0]["id"]

                    # Log to database
                    if lead_id:
                        await db.create_conversation(
                            {
                                "lead_id": lead_id,
                                "message_body": message,
                                "direction": "outbound",
                                "channel": "whatsapp",
                                "ai_generated": True,
                            }
                        )

                        await db.update_lead(
                            lead_id, 
                            {"status": "contacted", "last_contact_at": "NOW()"}
                        )

                        await db.log_activity(
                            "whatsapp_sent",
                            lead_id,
                            {"to": formatted_phone, "message": message[:50]},
                        )

                    logger.info(f"WhatsApp sent to {formatted_phone} - ID: {message_id}")

                    return {
                        "success": True,
                        "message_id": message_id,
                    }
                else:
                    error = response.json()
                    logger.error(f"WhatsApp send failed: {error}")
                    return {
                        "success": False,
                        "error": error.get("error", {}).get("message", "Unknown error"),
                    }

        except Exception as e:
            logger.error(f"Failed to send WhatsApp to {to_phone}: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    async def verify_webhook(self, mode: str, token: str, challenge: str) -> Optional[str]:
        """
        Verify WhatsApp webhook subscription.

        Args:
            mode: Verification mode
            token: Verification token
            challenge: Challenge string

        Returns:
            Challenge string if valid, None otherwise
        """
        if mode == "subscribe" and token == settings.WHATSAPP_VERIFY_TOKEN:
            logger.info("WhatsApp webhook verified")
            return challenge
        else:
            logger.warning("WhatsApp webhook verification failed")
            return None

    async def parse_incoming_message(self, webhook_data: dict) -> Optional[dict]:
        """
        Parse incoming WhatsApp webhook message.

        Args:
            webhook_data: Raw webhook payload

        Returns:
            Parsed message with from, body, timestamp
        """
        try:
            entry = webhook_data["entry"][0]
            changes = entry["changes"][0]
            value = changes["value"]

            # Check if it's a message (not status update)
            if "messages" not in value:
                return None

            message = value["messages"][0]
            
            # Only handle text messages
            if message["type"] != "text":
                logger.info(f"Ignoring non-text message: {message['type']}")
                return None

            return {
                "from": message["from"],
                "body": message["text"]["body"],
                "message_id": message["id"],
                "timestamp": message["timestamp"],
            }

        except Exception as e:
            logger.error(f"Failed to parse WhatsApp webhook: {e}")
            return None

    async def mark_as_read(self, message_id: str) -> bool:
        """Mark a message as read."""
        try:
            payload = {
                "messaging_product": "whatsapp",
                "status": "read",
                "message_id": message_id,
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.api_url, 
                    json=payload, 
                    headers=self.headers
                )

                return response.status_code == 200

        except Exception as e:
            logger.error(f"Failed to mark message as read: {e}")
            return False


# Global WhatsApp service instance
whatsapp_service = WhatsAppService()
