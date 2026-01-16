"""
Lead management endpoints.
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional

from app.core.database import db
from app.services.ai_engine import ai_engine
from app.models.schemas import (
    LeadResponse,
    LeadCreate,
    LeadUpdate,
    AIAnalysisRequest,
    AIAnalysisResponse,
)
from app.core.logging import logger

router = APIRouter()


@router.get("", response_model=List[LeadResponse])
async def get_leads(
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(100, le=1000, description="Maximum number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
):
    """
    Get all leads with optional filtering and pagination.
    """
    try:
        leads = await db.get_leads(status=status, limit=limit, offset=offset)
        return leads
    except Exception as e:
        logger.error(f"Error fetching leads: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch leads")


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: str):
    """
    Get a specific lead by ID.
    """
    try:
        lead = await db.get_lead_by_id(lead_id)
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")
        return lead
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching lead {lead_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch lead")


@router.post("", response_model=LeadResponse)
async def create_lead(lead: LeadCreate):
    """
    Create a new lead.
    """
    try:
        lead_data = lead.model_dump()
        created_lead = await db.create_lead(lead_data)
        
        await db.log_activity(
            "lead_created",
            created_lead["id"],
            {"company": lead.company_name},
        )
        
        return created_lead
    except Exception as e:
        logger.error(f"Error creating lead: {e}")
        raise HTTPException(status_code=500, detail="Failed to create lead")


@router.patch("/{lead_id}", response_model=LeadResponse)
async def update_lead(lead_id: str, updates: LeadUpdate):
    """
    Update a lead's information.
    """
    try:
        # Check if lead exists
        existing_lead = await db.get_lead_by_id(lead_id)
        if not existing_lead:
            raise HTTPException(status_code=404, detail="Lead not found")

        # Update lead
        update_data = updates.model_dump(exclude_unset=True)
        updated_lead = await db.update_lead(lead_id, update_data)

        await db.log_activity(
            "lead_updated",
            lead_id,
            {"updates": update_data},
        )

        return updated_lead
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating lead {lead_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to update lead")


@router.post("/{lead_id}/analyze", response_model=AIAnalysisResponse)
async def analyze_lead(lead_id: str):
    """
    Analyze a lead using AI and update their score.
    """
    try:
        # Get lead
        lead = await db.get_lead_by_id(lead_id)
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")

        # Prepare analysis request
        analysis_request = AIAnalysisRequest(
            lead_id=lead_id,
            company_name=lead["company_name"],
            website_url=str(lead["website_url"]) if lead["website_url"] else "",
            website_content=lead.get("website_content", ""),
            industry=lead.get("industry"),
        )

        # Run AI analysis
        analysis = await ai_engine.analyze_lead(analysis_request)

        # Update lead with score
        await db.update_lead(
            lead_id,
            {
                "ai_score": analysis.score,
                "status": "qualified" if analysis.is_qualified else "rejected",
            },
        )

        # Generate message if qualified
        if analysis.is_qualified:
            message = await ai_engine.generate_personalized_message(
                company_name=lead["company_name"],
                website_url=str(lead["website_url"]) if lead["website_url"] else "",
                website_content=lead.get("website_content", ""),
                channel="email",
            )
            
            # Store the generated message
            await db.create_conversation(
                {
                    "lead_id": lead_id,
                    "message_body": message,
                    "direction": "outbound",
                    "channel": "email",
                    "ai_generated": True,
                    "human_reviewed": False,
                }
            )
            
            analysis.suggested_message = message

        await db.log_activity(
            "lead_analyzed",
            lead_id,
            {"score": analysis.score, "qualified": analysis.is_qualified},
        )

        return analysis

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing lead {lead_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to analyze lead")


@router.delete("/{lead_id}")
async def delete_lead(lead_id: str):
    """
    Delete a lead (soft delete by marking as rejected).
    """
    try:
        lead = await db.get_lead_by_id(lead_id)
        if not lead:
            raise HTTPException(status_code=404, detail="Lead not found")

        # Prevent deleting contacted leads
        if lead["status"] in ["contacted", "replied", "converted"]:
            raise HTTPException(
                status_code=400,
                detail="Cannot delete leads that have been contacted",
            )

        # Soft delete
        await db.update_lead(lead_id, {"status": "rejected"})

        await db.log_activity("lead_deleted", lead_id, {})

        return {"message": "Lead deleted successfully"}

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting lead {lead_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete lead")


@router.get("/{lead_id}/conversations")
async def get_lead_conversations(lead_id: str):
    """
    Get all conversations for a specific lead.
    """
    try:
        conversations = await db.get_conversations(lead_id)
        return conversations
    except Exception as e:
        logger.error(f"Error fetching conversations for {lead_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch conversations")
