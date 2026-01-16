"""
Analytics and statistics endpoints.
"""
from fastapi import APIRouter, HTTPException
from datetime import datetime, timedelta

from app.core.database import db
from app.models.schemas import DashboardStats, ConversionFunnel
from app.core.logging import logger

router = APIRouter()


@router.get("/stats", response_model=DashboardStats)
async def get_stats():
    """
    Get dashboard statistics.
    """
    try:
        stats = await db.get_stats()
        return stats
    except Exception as e:
        logger.error(f"Error fetching stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch statistics")


@router.get("/conversion-funnel", response_model=ConversionFunnel)
async def get_conversion_funnel():
    """
    Get conversion funnel metrics showing drop-off at each stage.
    """
    try:
        # Get counts at each stage
        discovered = len(
            db.client.table("leads")
            .select("id")
            .execute()
            .data
        )
        
        qualified = len(
            db.client.table("leads")
            .select("id")
            .in_("status", ["qualified", "contacted", "replied", "converted"])
            .execute()
            .data
        )
        
        contacted = len(
            db.client.table("leads")
            .select("id")
            .in_("status", ["contacted", "replied", "converted"])
            .execute()
            .data
        )
        
        replied = len(
            db.client.table("leads")
            .select("id")
            .in_("status", ["replied", "converted"])
            .execute()
            .data
        )
        
        converted = len(
            db.client.table("leads")
            .select("id")
            .eq("status", "converted")
            .execute()
            .data
        )

        # Calculate drop-off rates
        drop_off_rates = {
            "discovered_to_qualified": round(
                ((discovered - qualified) / discovered * 100) if discovered > 0 else 0, 
                2
            ),
            "qualified_to_contacted": round(
                ((qualified - contacted) / qualified * 100) if qualified > 0 else 0, 
                2
            ),
            "contacted_to_replied": round(
                ((contacted - replied) / contacted * 100) if contacted > 0 else 0, 
                2
            ),
            "replied_to_converted": round(
                ((replied - converted) / replied * 100) if replied > 0 else 0, 
                2
            ),
        }

        return ConversionFunnel(
            discovered=discovered,
            qualified=qualified,
            contacted=contacted,
            replied=replied,
            converted=converted,
            drop_off_rates=drop_off_rates,
        )

    except Exception as e:
        logger.error(f"Error fetching conversion funnel: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch funnel data")


@router.get("/activity-timeline")
async def get_activity_timeline(days: int = 7):
    """
    Get activity timeline for the past N days.
    """
    try:
        cutoff_date = datetime.now() - timedelta(days=days)
        
        logs = db.client.table("agent_logs") \
            .select("action_type, timestamp") \
            .gte("timestamp", cutoff_date.isoformat()) \
            .order("timestamp", desc=False) \
            .execute() \
            .data

        # Group by day and action type
        timeline = {}
        for log in logs:
            date = log["timestamp"][:10]  # YYYY-MM-DD
            action = log["action_type"]
            
            if date not in timeline:
                timeline[date] = {}
            
            if action not in timeline[date]:
                timeline[date][action] = 0
            
            timeline[date][action] += 1

        return {"timeline": timeline}

    except Exception as e:
        logger.error(f"Error fetching activity timeline: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch timeline")


@router.get("/response-rates")
async def get_response_rates():
    """
    Calculate response rates by channel and time period.
    """
    try:
        # Get all contacted leads
        contacted_leads = db.client.table("leads") \
            .select("id, status, created_at, last_contact_at") \
            .in_("status", ["contacted", "replied", "converted"]) \
            .execute() \
            .data

        # Get conversations grouped by channel
        email_sent = len(
            db.client.table("conversations")
            .select("id")
            .eq("channel", "email")
            .eq("direction", "outbound")
            .execute()
            .data
        )
        
        email_replied = len(
            db.client.table("conversations")
            .select("id")
            .eq("channel", "email")
            .eq("direction", "inbound")
            .execute()
            .data
        )

        whatsapp_sent = len(
            db.client.table("conversations")
            .select("id")
            .eq("channel", "whatsapp")
            .eq("direction", "outbound")
            .execute()
            .data
        )
        
        whatsapp_replied = len(
            db.client.table("conversations")
            .select("id")
            .eq("channel", "whatsapp")
            .eq("direction", "inbound")
            .execute()
            .data
        )

        return {
            "email": {
                "sent": email_sent,
                "replied": email_replied,
                "rate": round((email_replied / email_sent * 100) if email_sent > 0 else 0, 2),
            },
            "whatsapp": {
                "sent": whatsapp_sent,
                "replied": whatsapp_replied,
                "rate": round((whatsapp_replied / whatsapp_sent * 100) if whatsapp_sent > 0 else 0, 2),
            },
            "overall": {
                "sent": email_sent + whatsapp_sent,
                "replied": email_replied + whatsapp_replied,
                "rate": round(
                    ((email_replied + whatsapp_replied) / (email_sent + whatsapp_sent) * 100) 
                    if (email_sent + whatsapp_sent) > 0 else 0, 
                    2
                ),
            },
        }

    except Exception as e:
        logger.error(f"Error calculating response rates: {e}")
        raise HTTPException(status_code=500, detail="Failed to calculate rates")


@router.get("/top-performing-messages")
async def get_top_performing_messages(limit: int = 10):
    """
    Get messages with highest response rates.
    """
    try:
        # Get all outbound messages with their lead IDs
        outbound_messages = db.client.table("conversations") \
            .select("id, lead_id, message_body, channel, sent_at") \
            .eq("direction", "outbound") \
            .eq("ai_generated", True) \
            .order("sent_at", desc=True) \
            .limit(100) \
            .execute() \
            .data

        # For each message, check if the lead replied
        message_performance = []
        for msg in outbound_messages:
            # Check for replies from this lead after this message
            replies = db.client.table("conversations") \
                .select("id") \
                .eq("lead_id", msg["lead_id"]) \
                .eq("direction", "inbound") \
                .gte("sent_at", msg["sent_at"]) \
                .execute() \
                .data

            message_performance.append({
                "message": msg["message_body"][:100] + "...",
                "channel": msg["channel"],
                "got_reply": len(replies) > 0,
                "sent_at": msg["sent_at"],
            })

        # Sort by reply success
        message_performance.sort(key=lambda x: x["got_reply"], reverse=True)

        return {"top_messages": message_performance[:limit]}

    except Exception as e:
        logger.error(f"Error fetching top messages: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch top messages")
