"""
Gmail API service for sending emails.
"""
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import base64
from typing import Optional

from app.core.config import settings
from app.core.logging import logger
from app.core.database import db


class GmailService:
    """Gmail API wrapper for sending emails."""

    def __init__(self):
        self.creds = None
        self.service = None
        self._initialize_service()

    def _initialize_service(self):
        """Initialize Gmail API service."""
        try:
            # Load credentials
            token_info = {
                "token": None,
                "refresh_token": settings.GMAIL_REFRESH_TOKEN,
                "token_uri": "https://oauth2.googleapis.com/token",
                "client_id": settings.GMAIL_CLIENT_ID,
                "client_secret": settings.GMAIL_CLIENT_SECRET,
            }

            self.creds = Credentials.from_authorized_user_info(token_info)

            # Refresh token if needed
            if not self.creds.valid:
                if self.creds.expired and self.creds.refresh_token:
                    self.creds.refresh(Request())

            # Build service
            self.service = build("gmail", "v1", credentials=self.creds)
            logger.info("Gmail service initialized")

        except Exception as e:
            logger.error(f"Failed to initialize Gmail service: {e}")
            raise

    async def send_email(
        self,
        to: str,
        subject: str,
        body: str,
        lead_id: Optional[str] = None,
        html: bool = False,
    ) -> dict:
        """
        Send an email via Gmail API.

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (plain text or HTML)
            lead_id: Associated lead ID for logging
            html: Whether body is HTML

        Returns:
            dict with success status and message_id
        """
        try:
            # Check blacklist
            if await db.check_blacklist(to):
                logger.warning(f"Attempted to email blacklisted address: {to}")
                return {
                    "success": False,
                    "error": "Email is blacklisted",
                }

            # Create message
            message = MIMEMultipart("alternative") if html else MIMEText(body)
            message["to"] = to
            message["from"] = settings.GMAIL_FROM_EMAIL
            message["subject"] = subject

            if html:
                part1 = MIMEText(body, "plain")
                part2 = MIMEText(body, "html")
                message.attach(part1)
                message.attach(part2)

            # Encode message
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

            # Send
            result = (
                self.service.users()
                .messages()
                .send(userId="me", body={"raw": raw})
                .execute()
            )

            message_id = result["id"]

            # Log to database
            if lead_id:
                await db.create_conversation(
                    {
                        "lead_id": lead_id,
                        "message_body": body,
                        "direction": "outbound",
                        "channel": "email",
                        "ai_generated": True,
                    }
                )

                await db.update_lead(
                    lead_id, 
                    {"status": "contacted", "last_contact_at": "NOW()"}
                )

                await db.log_activity(
                    "email_sent", 
                    lead_id, 
                    {"to": to, "subject": subject}
                )

            logger.info(f"Email sent to {to} - Message ID: {message_id}")

            return {
                "success": True,
                "message_id": message_id,
            }

        except Exception as e:
            logger.error(f"Failed to send email to {to}: {e}")
            return {
                "success": False,
                "error": str(e),
            }

    async def get_message(self, message_id: str) -> dict:
        """Retrieve a specific message."""
        try:
            message = (
                self.service.users()
                .messages()
                .get(userId="me", id=message_id, format="full")
                .execute()
            )
            return message
        except Exception as e:
            logger.error(f"Failed to get message {message_id}: {e}")
            return None

    async def parse_incoming_message(self, message_data: dict) -> dict:
        """
        Parse incoming Gmail webhook message.

        Args:
            message_data: Raw message data from webhook

        Returns:
            Parsed message with from, subject, body
        """
        try:
            headers = message_data["payload"]["headers"]
            
            # Extract headers
            from_email = next(
                (h["value"] for h in headers if h["name"].lower() == "from"), 
                None
            )
            subject = next(
                (h["value"] for h in headers if h["name"].lower() == "subject"), 
                None
            )
            
            # Extract body
            body = ""
            if "parts" in message_data["payload"]:
                for part in message_data["payload"]["parts"]:
                    if part["mimeType"] == "text/plain":
                        body = base64.urlsafe_b64decode(
                            part["body"]["data"]
                        ).decode()
                        break
            else:
                body = base64.urlsafe_b64decode(
                    message_data["payload"]["body"]["data"]
                ).decode()

            return {
                "from": from_email,
                "subject": subject,
                "body": body,
                "message_id": message_data["id"],
                "thread_id": message_data["threadId"],
            }

        except Exception as e:
            logger.error(f"Failed to parse incoming message: {e}")
            return None


# Global Gmail service instance
gmail_service = GmailService()
