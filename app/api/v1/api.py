"""API v1 router aggregation"""
from fastapi import APIRouter
from app.api.v1.endpoints import issues

api_router = APIRouter(prefix="/api/v1")

# Include all endpoint routers
api_router.include_router(issues.router)
