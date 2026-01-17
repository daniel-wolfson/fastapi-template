"""Shared dependencies for API endpoints"""
from typing import Optional
import asyncpg
from app.services.issue_service import IssueService
from app.core.config import settings


# Global database pool (initialized in main.py)
db_pool: Optional[asyncpg.Pool] = None


def set_db_pool(pool: asyncpg.Pool):
    """Set the global database pool (called from main.py on startup)"""
    global db_pool
    db_pool = pool


def get_issue_service() -> IssueService:
    """
    Dependency injection for issue service.
    
    Creates a new service instance for each request with database pool access.
    If database is disabled in settings, falls back to file storage.
    """
    return IssueService(db_pool=db_pool if settings.use_database else None)
