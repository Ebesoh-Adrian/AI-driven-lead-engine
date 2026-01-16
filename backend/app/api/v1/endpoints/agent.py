"""
Agent control endpoints for managing the scraper.
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Optional

from app.core.database import db
from app.models.schemas import AgentStatus, AgentLogResponse, ScraperConfig, ScraperResult
from app.core.logging import logger
import asyncio

router = APIRouter()

# Global agent state (in production, use Redis or database)
agent_state = {
    "is_running": False,
    "current_task": None,
    "task_handle": None,
}


@router.get("/status", response_model=AgentStatus)
async def get_agent_status():
    """
    Get current agent status.
    """
    try:
        # Count leads scraped today
        from datetime import datetime
        today = datetime.now().date()
        
        logs_today = db.client.table("agent_logs") \
            .select("id") \
            .eq("action_type", "scrape_completed") \
            .gte("timestamp", today.isoformat()) \
            .execute() \
            .data

        # Get last activity
        last_log = db.client.table("agent_logs") \
            .select("timestamp") \
            .order("timestamp", desc=True) \
            .limit(1) \
            .execute() \
            .data

        return AgentStatus(
            is_running=agent_state["is_running"],
            current_task=agent_state["current_task"],
            leads_scraped_today=len(logs_today),
            last_activity=last_log[0]["timestamp"] if last_log else None,
        )

    except Exception as e:
        logger.error(f"Error getting agent status: {e}")
        raise HTTPException(status_code=500, detail="Failed to get status")


@router.post("/start")
async def start_agent(
    config: ScraperConfig,
    background_tasks: BackgroundTasks,
):
    """
    Start the scraping agent with given configuration.
    """
    try:
        if agent_state["is_running"]:
            raise HTTPException(status_code=400, detail="Agent is already running")

        # Update state
        agent_state["is_running"] = True
        agent_state["current_task"] = f"Scraping {config.query} in {config.location}"

        # Log start
        await db.log_activity(
            "agent_started",
            None,
            {"config": config.model_dump()},
        )

        # Add scraping task to background
        background_tasks.add_task(run_scraper, config)

        return {
            "message": "Agent started successfully",
            "config": config.model_dump(),
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error starting agent: {e}")
        agent_state["is_running"] = False
        agent_state["current_task"] = None
        raise HTTPException(status_code=500, detail="Failed to start agent")


@router.post("/stop")
async def stop_agent():
    """
    Stop the scraping agent.
    """
    try:
        if not agent_state["is_running"]:
            raise HTTPException(status_code=400, detail="Agent is not running")

        # Update state
        agent_state["is_running"] = False
        agent_state["current_task"] = None

        # Cancel task if it exists
        if agent_state["task_handle"]:
            agent_state["task_handle"].cancel()
            agent_state["task_handle"] = None

        # Log stop
        await db.log_activity("agent_stopped", None, {})

        return {"message": "Agent stopped successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error stopping agent: {e}")
        raise HTTPException(status_code=500, detail="Failed to stop agent")


@router.get("/logs")
async def get_agent_logs(limit: int = 50):
    """
    Get recent agent activity logs.
    """
    try:
        logs = await db.get_recent_logs(limit=limit)
        return {"logs": logs}
    except Exception as e:
        logger.error(f"Error fetching logs: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch logs")


@router.post("/test-scrape")
async def test_scrape(query: str, location: str, max_results: int = 5):
    """
    Run a quick test scrape to verify configuration.
    """
    try:
        # Import scraper (would be in separate module)
        # from scraper.lead_hunter import LeadHunter
        # hunter = LeadHunter()
        # results = await hunter.scrape_google_maps(query, location, max_results)
        
        # For now, return mock response
        return {
            "success": True,
            "message": f"Test scrape would search for '{query}' in '{location}'",
            "note": "Import actual scraper module to run real test",
        }

    except Exception as e:
        logger.error(f"Error in test scrape: {e}")
        raise HTTPException(status_code=500, detail="Test scrape failed")


async def run_scraper(config: ScraperConfig):
    """
    Background task to run the scraper.
    This should import and execute the actual scraper module.
    """
    try:
        logger.info(f"Starting scraper: {config.query} in {config.location}")
        
        # This is where you'd import and run your scraper
        # from scraper.lead_hunter import LeadHunter
        # hunter = LeadHunter()
        # results = await hunter.scrape_google_maps(
        #     config.query, 
        #     config.location, 
        #     config.max_results
        # )

        # Simulate scraping for now
        await asyncio.sleep(5)
        
        # Update state
        agent_state["is_running"] = False
        agent_state["current_task"] = None

        # Log completion
        await db.log_activity(
            "scrape_completed",
            None,
            {
                "query": config.query,
                "location": config.location,
                "leads_found": 0,  # Would be len(results)
            },
        )

        logger.info("Scraper completed successfully")

    except Exception as e:
        logger.error(f"Scraper error: {e}")
        agent_state["is_running"] = False
        agent_state["current_task"] = None
        
        await db.log_activity(
            "scrape_failed",
            None,
            {"error": str(e)},
        )


@router.post("/manual-trigger")
async def manual_trigger(
    action: str,
    lead_id: Optional[str] = None,
):
    """
    Manually trigger agent actions (for testing/debugging).
    
    Actions:
    - analyze_lead: Re-run AI analysis on a lead
    - generate_message: Generate new message for a lead
    - validate_email: Check if email is valid
    """
    try:
        if action == "analyze_lead" and lead_id:
            from app.services.ai_engine import ai_engine
            
            lead = await db.get_lead_by_id(lead_id)
            if not lead:
                raise HTTPException(status_code=404, detail="Lead not found")

            analysis = await ai_engine.analyze_lead({
                "lead_id": lead_id,
                "company_name": lead["company_name"],
                "website_url": str(lead["website_url"]) if lead["website_url"] else "",
                "website_content": lead.get("website_content", ""),
            })

            return {"action": action, "result": analysis}

        elif action == "generate_message" and lead_id:
            from app.services.ai_engine import ai_engine
            
            lead = await db.get_lead_by_id(lead_id)
            if not lead:
                raise HTTPException(status_code=404, detail="Lead not found")

            message = await ai_engine.generate_personalized_message(
                company_name=lead["company_name"],
                website_url=str(lead["website_url"]) if lead["website_url"] else "",
                website_content=lead.get("website_content", ""),
            )

            return {"action": action, "message": message}

        else:
            raise HTTPException(status_code=400, detail="Invalid action or missing lead_id")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Manual trigger error: {e}")
        raise HTTPException(status_code=500, detail="Action failed")
