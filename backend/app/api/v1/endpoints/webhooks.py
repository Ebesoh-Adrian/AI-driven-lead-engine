"""
Webhook endpoints for Gmail and WhatsApp.
"""
from fastapi import APIRouter, HTTPException, Request, Query
from typing import Optional

from app.core.database import db
from app.services.gmail_service import gmail_service
from app.services.whatsapp_service import whatsapp_service
from app.services.ai_engine import ai_engine
from app.core.logging import logger

router = APIRouter()


@router.post("/gmail")
async def gmail_webhook(request: Request):
    """
    Handle incoming Gmail push notifications.
    Gmail uses Cloud Pub/Sub to send notifications.
    """
    try:
        # Parse the Pub/Sub message
        body = await request.json()
        
        if "message" not in body:
            logger.warning("Invalid Gmail webhook payload")
            return {"status": "ignored"}

        # Decode the message
        import base64
        import json
        
        pubsub_message = body["message"]
        data = base64.b64decode(pubsub_message["data"]).decode()
        notification = json.loads(data)

        # Get the actual message
        history_id = notification.get("historyId")
        
        # In production, you'd:
        # 1. Use history_id to fetch new messages
        # 2. Parse the message to find the lead
        # 3. Analyze sentiment
        # 4. Update lead status
        
        logger.info(f"Gmail webhook received for history: {history_id}")

        # For now, just acknowledge
        return {"status": "processed", "history_id": history_id}

    except Exception as e:
        logger.error(f"Gmail webhook error: {e}")
        raise HTTPException(status_code=500, detail="Webhook processing failed")


@router.get("/gmail/callback")
async def gmail_oauth_callback(
    code: Optional[str] = Query(None),
    error: Optional[str] = Query(None),
):
    """
    OAuth callback for Gmail authentication.
    This is where users land after granting Gmail permissions.
    """
    try:
        if error:
            logger.error(f"Gmail OAuth error: {error}")
            return {"error": error, "message": "Authorization failed"}

        if not code:
            raise HTTPException(status_code=400, detail="No authorization code provided")

        # Exchange code for tokens
        # In production, implement full OAuth flow here
        # 1. Exchange code for access_token and refresh_token
        # 2. Store refresh_token securely
        # 3. Redirect to dashboard

        logger.info("Gmail OAuth callback received")
        
        return {
            "message": "Gmail connected successfully",
            "next_step": "Store the refresh_token in your .env file",
        }

    except Exception as e:
        logger.error(f"Gmail callback error: {e}")
        raise HTTPException(status_code=500, detail="OAuth callback failed")


@router.get("/whatsapp")
async def whatsapp_webhook_verify(
    hub_mode: str = Query(..., alias="hub.mode"),
    hub_token: str = Query(..., alias="hub.verify_token"),
    hub_challenge: str = Query(..., alias="hub.challenge"),
):
    """
    Verify WhatsApp webhook subscription.
    WhatsApp will call this endpoint to verify your webhook URL.
    """
    try:
        challenge = await whatsapp_service.verify_webhook(
            mode=hub_mode,
            token=hub_token,
            challenge=hub_challenge,
        )

        if challenge:
            return int(challenge)
        else:
            raise HTTPException(status_code=403, detail="Verification failed")

    except Exception as e:
        logger.error(f"WhatsApp verification error: {e}")
        raise HTTPException(status_code=500, detail="Verification failed")


@router.post("/whatsapp")
async def whatsapp_webhook(request: Request):
    """
    Handle incoming WhatsApp messages.
    """
    try:
        body = await request.json()

        # Check if this is a status update or actual message
        if not body.get("entry"):
            return {"status": "ignored"}

        # Parse the message
        parsed = await whatsapp_service.parse_incoming_message(body)
        
        if not parsed:
            return {"status": "ignored"}  # Not a text message or invalid

        # Find the lead by phone number
        from_phone = parsed["from"]
        
        lead_result = db.client.table("leads") \
            .select("*") \
            .eq("contact_phone", from_phone) \
            .execute()

        if not lead_result.data:
            logger.warning(f"Received WhatsApp from unknown number: {from_phone}")
            return {"status": "unknown_sender"}

        lead = lead_result.data[0]

        # Analyze sentiment
        sentiment = await ai_engine.analyze_sentiment(parsed["body"])

        # Store the conversation
        await db.create_conversation({
            "lead_id": lead["id"],
            "message_body": parsed["body"],
            "direction": "inbound",
            "channel": "whatsapp",
            "sentiment": sentiment,
        })

        # Update lead status
        new_status = "replied"
        if sentiment == "hostile":
            new_status = "rejected"
            await db.add_to_blacklist(
                lead.get("contact_email", from_phone),
                "Hostile response via WhatsApp"
            )

        await db.update_lead(lead["id"], {"status": new_status})

        # Log activity
        await db.log_activity(
            "whatsapp_received",
            lead["id"],
            {"from": from_phone, "sentiment": sentiment},
        )

        # Mark as read
        await whatsapp_service.mark_as_read(parsed["message_id"])

        # Decide if AI should respond
        conversations = await db.get_conversations(lead["id"])
        decision = await ai_engine.should_respond(
            parsed["body"],
            [{"direction": c["direction"], "body": c["message_body"]} for c in conversations[-3:]]
        )

        if decision["should_respond"] and decision["confidence"] > 0.7:
            # Auto-respond
            await whatsapp_service.send_message(
                to_phone=from_phone,
                message=decision["suggested_response"],
                lead_id=lead["id"],
            )
            logger.info(f"Auto-responded to {from_phone}")
        else:
            # Notify human for review
            logger.info(f"Human review needed for {from_phone}: {decision['reason']}")

        return {"status": "processed"}

    except Exception as e:
        logger.error(f"WhatsApp webhook error: {e}")
        # Don't raise exception - WhatsApp expects 200 OK
        return {"status": "error", "message": str(e)}


@router.post("/test-webhook")
async def test_webhook(
    channel: str,
    lead_id: str,
    message: str,
):
    """
    Test webhook processing without actually receiving a webhook.
    Useful for development and testing.
    """
    try:
        lead = await db.get_lead_by_id(lead_id)
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")

        # Simulate incoming message
        sentiment = await ai_engine.analyze_sentiment(message)

        await db.create_conversation({
            "lead_id": lead_id,
            "message_body": message,
            "direction": "inbound",
            "channel": channel,
            "sentiment": sentiment,
        })

        await db.update_lead(lead_id, {"status": "replied"})

        return {
            "message": "Test webhook processed",
            "sentiment": sentiment,
            "lead_status": "replied",
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Test webhook error: {e}")
        raise HTTPException(status_code=500, detail="Test failed")
