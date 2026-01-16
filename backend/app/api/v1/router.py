"""
Main API router that aggregates all endpoint routers.
"""
from fastapi import APIRouter

from app.api.v1.endpoints import leads, messages, analytics, agent, webhooks

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(
    leads.router,
    prefix="/leads",
    tags=["leads"]
)

api_router.include_router(
    messages.router,
    prefix="/messages",
    tags=["messages"]
)

api_router.include_router(
    analytics.router,
    prefix="/analytics",
    tags=["analytics"]
)

api_router.include_router(
    agent.router,
    prefix="/agent",
    tags=["agent"]
)

api_router.include_router(
    webhooks.router,
    prefix="/webhooks",
    tags=["webhooks"]
)
