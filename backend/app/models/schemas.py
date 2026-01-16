"""
Pydantic models for request/response validation.
"""
from pydantic import BaseModel, EmailStr, HttpUrl, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class LeadStatus(str, Enum):
    """Lead status enum."""
    DISCOVERED = "discovered"
    QUALIFIED = "qualified"
    CONTACTED = "contacted"
    REPLIED = "replied"
    CONVERTED = "converted"
    REJECTED = "rejected"


class MessageChannel(str, Enum):
    """Message channel enum."""
    EMAIL = "email"
    WHATSAPP = "whatsapp"


class MessageDirection(str, Enum):
    """Message direction enum."""
    OUTBOUND = "outbound"
    INBOUND = "inbound"


class SentimentType(str, Enum):
    """Sentiment classification."""
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"
    HOSTILE = "hostile"


# Lead Models
class LeadBase(BaseModel):
    """Base lead model."""
    company_name: str
    website_url: Optional[HttpUrl] = None
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    industry: Optional[str] = None
    location: Optional[str] = None
    scrape_source: Optional[str] = None
    website_content: Optional[str] = None
    tags: Optional[List[str]] = []


class LeadCreate(LeadBase):
    """Model for creating a lead."""
    pass


class LeadUpdate(BaseModel):
    """Model for updating a lead."""
    status: Optional[LeadStatus] = None
    ai_score: Optional[int] = Field(None, ge=0, le=100)
    contact_email: Optional[EmailStr] = None
    contact_phone: Optional[str] = None
    tags: Optional[List[str]] = None


class LeadResponse(LeadBase):
    """Model for lead response."""
    id: str
    ai_score: Optional[int] = None
    status: LeadStatus
    created_at: datetime
    last_contact_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Conversation Models
class ConversationBase(BaseModel):
    """Base conversation model."""
    message_body: str
    direction: MessageDirection
    channel: MessageChannel
    ai_generated: bool = False
    human_reviewed: bool = False


class ConversationCreate(ConversationBase):
    """Model for creating a conversation."""
    lead_id: str


class ConversationResponse(ConversationBase):
    """Model for conversation response."""
    id: str
    lead_id: str
    sentiment: Optional[SentimentType] = None
    sent_at: datetime

    class Config:
        from_attributes = True


# AI Analysis Models
class AIAnalysisRequest(BaseModel):
    """Request for AI lead analysis."""
    lead_id: str
    company_name: str
    website_url: str
    website_content: str
    industry: Optional[str] = None


class AIAnalysisResponse(BaseModel):
    """Response from AI lead analysis."""
    score: int = Field(..., ge=0, le=100)
    is_qualified: bool
    reason: str
    suggested_message: Optional[str] = None


# Message Models
class SendEmailRequest(BaseModel):
    """Request to send an email."""
    lead_id: str
    subject: str
    body: str
    auto_approve: bool = False


class SendWhatsAppRequest(BaseModel):
    """Request to send a WhatsApp message."""
    lead_id: str
    message: str
    auto_approve: bool = False


class MessageResponse(BaseModel):
    """Response after sending a message."""
    success: bool
    message_id: Optional[str] = None
    error: Optional[str] = None


# Webhook Models
class GmailWebhookPayload(BaseModel):
    """Gmail webhook payload."""
    message_id: str
    thread_id: str
    from_email: EmailStr
    subject: str
    body: str
    timestamp: datetime


class WhatsAppWebhookPayload(BaseModel):
    """WhatsApp webhook payload."""
    from_phone: str
    message_body: str
    timestamp: datetime


# Agent Models
class AgentStatus(BaseModel):
    """Agent status information."""
    is_running: bool
    current_task: Optional[str] = None
    leads_scraped_today: int
    last_activity: Optional[datetime] = None


class AgentLogResponse(BaseModel):
    """Agent activity log."""
    id: str
    action_type: str
    lead_id: Optional[str] = None
    details: dict
    timestamp: datetime


# Analytics Models
class DashboardStats(BaseModel):
    """Dashboard statistics."""
    total_leads: int
    qualified: int
    contacted: int
    replied: int
    conversion_rate: float


class ConversionFunnel(BaseModel):
    """Conversion funnel metrics."""
    discovered: int
    qualified: int
    contacted: int
    replied: int
    converted: int
    drop_off_rates: dict


# Scraper Models
class ScraperConfig(BaseModel):
    """Scraper configuration."""
    query: str
    location: str
    max_results: int = 50
    source: str = "google_maps"  # google_maps, linkedin, yelp


class ScraperResult(BaseModel):
    """Result from scraper."""
    success: bool
    leads_found: int
    leads_created: int
    errors: List[str] = []
