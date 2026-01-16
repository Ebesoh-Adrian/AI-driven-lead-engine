"""
Supabase database client.
"""
from supabase import create_client, Client
from app.core.config import settings
from app.core.logging import logger


class Database:
    """Supabase database wrapper."""

    def __init__(self):
        self.client: Client = create_client(
            settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY
        )
        logger.info("Supabase client initialized")

    async def get_leads(
        self, status: str = None, limit: int = 100, offset: int = 0
    ):
        """Get leads with optional filtering."""
        query = self.client.table("leads").select("*")

        if status:
            query = query.eq("status", status)

        query = query.order("created_at", desc=True).range(offset, offset + limit - 1)

        response = query.execute()
        return response.data

    async def get_lead_by_id(self, lead_id: str):
        """Get a specific lead by ID."""
        response = (
            self.client.table("leads").select("*").eq("id", lead_id).execute()
        )
        return response.data[0] if response.data else None

    async def create_lead(self, lead_data: dict):
        """Create a new lead."""
        response = self.client.table("leads").insert(lead_data).execute()
        logger.info(f"Lead created: {lead_data.get('company_name')}")
        return response.data[0] if response.data else None

    async def update_lead(self, lead_id: str, updates: dict):
        """Update a lead."""
        response = (
            self.client.table("leads")
            .update(updates)
            .eq("id", lead_id)
            .execute()
        )
        return response.data[0] if response.data else None

    async def create_conversation(self, conversation_data: dict):
        """Create a conversation record."""
        response = self.client.table("conversations").insert(conversation_data).execute()
        return response.data[0] if response.data else None

    async def get_conversations(self, lead_id: str):
        """Get all conversations for a lead."""
        response = (
            self.client.table("conversations")
            .select("*")
            .eq("lead_id", lead_id)
            .order("sent_at", desc=True)
            .execute()
        )
        return response.data

    async def log_activity(self, action_type: str, lead_id: str = None, details: dict = None):
        """Log agent activity."""
        log_data = {
            "action_type": action_type,
            "lead_id": lead_id,
            "details": details or {},
        }
        response = self.client.table("agent_logs").insert(log_data).execute()
        return response.data[0] if response.data else None

    async def get_recent_logs(self, limit: int = 50):
        """Get recent activity logs."""
        response = (
            self.client.table("agent_logs")
            .select("*")
            .order("timestamp", desc=True)
            .limit(limit)
            .execute()
        )
        return response.data

    async def check_blacklist(self, email: str):
        """Check if an email is blacklisted."""
        response = (
            self.client.table("blacklist")
            .select("*")
            .eq("email", email)
            .execute()
        )
        return len(response.data) > 0

    async def add_to_blacklist(self, email: str, reason: str):
        """Add an email to the blacklist."""
        data = {"email": email, "reason": reason}
        response = self.client.table("blacklist").insert(data).execute()
        logger.warning(f"Email blacklisted: {email} - Reason: {reason}")
        return response.data[0] if response.data else None

    async def get_stats(self):
        """Get dashboard statistics."""
        total_leads = len(self.client.table("leads").select("id").execute().data)
        qualified = len(
            self.client.table("leads").select("id").eq("status", "qualified").execute().data
        )
        contacted = len(
            self.client.table("leads").select("id").eq("status", "contacted").execute().data
        )
        replied = len(
            self.client.table("leads").select("id").eq("status", "replied").execute().data
        )

        return {
            "total_leads": total_leads,
            "qualified": qualified,
            "contacted": contacted,
            "replied": replied,
            "conversion_rate": round((replied / contacted * 100) if contacted > 0 else 0, 2),
        }


# Global database instance
db = Database()
