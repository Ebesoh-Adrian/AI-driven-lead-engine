"""
Message sending endpoints (Email & WhatsApp).
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List

from app.core.database import db
from app.services.gmail_service import gmail_service
from app.services.whatsapp_service import whatsapp_service
from app.models.schemas import (
    SendEmailRequest,
    SendWhatsAppRequest,
    MessageResponse,
    ConversationResponse,
)
from app.core.logging import logger
from app.core.config import settings

router = APIRouter()


@router.post("/send-email", response_model=MessageResponse)
async def send_email(
    request: SendEmailRequest,
    background_tasks: BackgroundTasks,
):
    """
    Send an email to a lead.
    """
    try:
        # Get lead
        lead = await db.get_lead_by_id(request.lead_id)
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")

        if not lead.get("contact_email"):
            raise HTTPException(status_code=400, detail="Lead has no email address")

        # Check blacklist
        if await db.check_blacklist(lead["contact_email"]):
            raise HTTPException(status_code=400, detail="Email is blacklisted")

        # Rate limiting check (implement in production)
        # if not await check_rate_limit("email", settings.RATE_LIMIT_EMAILS_PER_HOUR):
        #     raise HTTPException(status_code=429, detail="Rate limit exceeded")

        # Send email
        result = await gmail_service.send_email(
            to=lead["contact_email"],
            subject=request.subject,
            body=request.body,
            lead_id=request.lead_id,
        )

        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error", "Failed to send"))

        return MessageResponse(
            success=True,
            message_id=result.get("message_id"),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending email: {e}")
        raise HTTPException(status_code=500, detail="Failed to send email")


@router.post("/send-whatsapp", response_model=MessageResponse)
async def send_whatsapp(request: SendWhatsAppRequest):
    """
    Send a WhatsApp message to a lead.
    """
    try:
        # Get lead
        lead = await db.get_lead_by_id(request.lead_id)
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")

        if not lead.get("contact_phone"):
            raise HTTPException(status_code=400, detail="Lead has no phone number")

        # Rate limiting check
        # if not await check_rate_limit("whatsapp", settings.RATE_LIMIT_WHATSAPP_PER_HOUR):
        #     raise HTTPException(status_code=429, detail="Rate limit exceeded")

        # Send WhatsApp
        result = await whatsapp_service.send_message(
            to_phone=lead["contact_phone"],
            message=request.message,
            lead_id=request.lead_id,
        )

        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error", "Failed to send"))

        return MessageResponse(
            success=True,
            message_id=result.get("message_id"),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending WhatsApp: {e}")
        raise HTTPException(status_code=500, detail="Failed to send WhatsApp")


@router.get("/conversations/{lead_id}", response_model=List[ConversationResponse])
async def get_conversations(lead_id: str):
    """
    Get all conversations for a lead.
    """
    try:
        conversations = await db.get_conversations(lead_id)
        return conversations
    except Exception as e:
        logger.error(f"Error fetching conversations: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch conversations")


@router.post("/bulk-send-email")
async def bulk_send_email(
    lead_ids: List[str],
    subject: str,
    body: str,
    background_tasks: BackgroundTasks,
):
    """
    Send emails to multiple leads (queued as background task).
    """
    try:
        sent_count = 0
        failed_count = 0
        errors = []

        for lead_id in lead_ids:
            try:
                lead = await db.get_lead_by_id(lead_id)
                if not lead or not lead.get("contact_email"):
                    failed_count += 1
                    errors.append(f"{lead_id}: No email")
                    continue

                # Check blacklist
                if await db.check_blacklist(lead["contact_email"]):
                    failed_count += 1
                    errors.append(f"{lead_id}: Blacklisted")
                    continue

                # Queue the send
                result = await gmail_service.send_email(
                    to=lead["contact_email"],
                    subject=subject,
                    body=body,
                    lead_id=lead_id,
                )

                if result["success"]:
                    sent_count += 1
                else:
                    failed_count += 1
                    errors.append(f"{lead_id}: {result.get('error', 'Unknown')}")

            except Exception as e:
                failed_count += 1
                errors.append(f"{lead_id}: {str(e)}")

        return {
            "sent": sent_count,
            "failed": failed_count,
            "errors": errors[:10],  # Return first 10 errors
        }

    except Exception as e:
        logger.error(f"Bulk email error: {e}")
        raise HTTPException(status_code=500, detail="Bulk send failed")


@router.post("/{lead_id}/blacklist")
async def blacklist_lead(lead_id: str, reason: str):
    """
    Add a lead's email to the blacklist.
    """
    try:
        lead = await db.get_lead_by_id(lead_id)
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")

        if not lead.get("contact_email"):
            raise HTTPException(status_code=400, detail="Lead has no email")

        await db.add_to_blacklist(lead["contact_email"], reason)
        await db.update_lead(lead_id, {"status": "rejected"})

        return {"message": "Lead blacklisted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error blacklisting lead: {e}")
        raise HTTPException(status_code=500, detail="Failed to blacklist")
