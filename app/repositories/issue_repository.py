"""Data access layer for issues - Repository Pattern with async PostgreSQL support"""
from typing import List, Optional
from datetime import datetime
import asyncpg

from app.storage import load_data, save_data
from app.core.config import settings
from app.core.logger import logger


class IssueRepository:
    """Repository pattern for issue data access - supports both file and PostgreSQL"""
    
    def __init__(self, db_pool: Optional[asyncpg.Pool] = None):
        """
        Initialize repository with optional database pool.
        
        Args:
            db_pool: asyncpg connection pool (if using PostgreSQL)
        """
        self.db_pool = db_pool
        self.use_database = settings.use_database and db_pool is not None
    
    # === Async PostgreSQL methods ===
    
    async def find_all_async(self) -> List[dict]:
        """Get all issues from PostgreSQL database (async)"""
        if not self.use_database or not self.db_pool:
            # Fallback to file storage
            return self.find_all()
        
        async with self.db_pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT id, title, description, priority, status, 
                       created_at, updated_at
                FROM issues
                ORDER BY created_at DESC
                """
            )
            return [dict(row) for row in rows]
    
    async def find_by_id_async(self, issue_id: str) -> Optional[dict]:
        """Find issue by ID from PostgreSQL (async)"""
        if not self.use_database or not self.db_pool:
            # Fallback to file storage
            return self.find_by_id(issue_id)
        
        async with self.db_pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT id, title, description, priority, status,
                       created_at, updated_at
                FROM issues
                WHERE id = $1
                """,
                issue_id
            )
            return dict(row) if row else None
    
    async def save_async(self, issue: dict) -> dict:
        """Save new issue to PostgreSQL (async)"""
        if not self.use_database or not self.db_pool:
            # Fallback to file storage
            return self.save(issue)
        
        async with self.db_pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO issues (id, title, description, priority, status)
                VALUES ($1, $2, $3, $4, $5)
                """,
                issue["id"],
                issue["title"],
                issue.get("description", ""),
                issue["priority"],
                issue["status"]
            )
            logger.debug(f"Saved issue to database: {issue['id']}")
            return await self.find_by_id_async(issue["id"])
    
    async def update_async(self, issue_id: str, updated_issue: dict) -> dict:
        """Update existing issue in PostgreSQL (async)"""
        if not self.use_database or not self.db_pool:
            # Fallback to file storage
            return self.update(issue_id, updated_issue)
        
        async with self.db_pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE issues
                SET title = $2,
                    description = $3,
                    priority = $4,
                    status = $5,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = $1
                """,
                issue_id,
                updated_issue["title"],
                updated_issue.get("description", ""),
                updated_issue["priority"],
                updated_issue["status"]
            )
            logger.debug(f"Updated issue in database: {issue_id}")
            return await self.find_by_id_async(issue_id)
    
    async def delete_async(self, issue_id: str) -> None:
        """Delete issue from PostgreSQL (async)"""
        if not self.use_database or not self.db_pool:
            # Fallback to file storage
            return self.delete(issue_id)
        
        async with self.db_pool.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM issues WHERE id = $1",
                issue_id
            )
            if result == "DELETE 0":
                raise ValueError(f"Issue not found: {issue_id}")
            logger.debug(f"Deleted issue from database: {issue_id}")
    
    # === Sync file storage methods (fallback) ===
    
    def find_all(self) -> List[dict]:
        """Get all issues from file storage (sync)"""
        return load_data()
    
    def find_by_id(self, issue_id: str) -> Optional[dict]:
        """Find issue by ID from file storage (sync)"""
        issues = self.find_all()
        for issue in issues:
            if issue["id"] == issue_id:
                return issue
        return None
    
    def save(self, issue: dict) -> dict:
        """Save new issue to file storage (sync)"""
        issues = self.find_all()
        issues.append(issue)
        save_data(issues)
        logger.debug(f"Saved issue to file: {issue['id']}")
        return issue
    
    def update(self, issue_id: str, updated_issue: dict) -> dict:
        """Update existing issue in file storage (sync)"""
        issues = self.find_all()
        for i, issue in enumerate(issues):
            if issue["id"] == issue_id:
                issues[i] = updated_issue
                save_data(issues)
                logger.debug(f"Updated issue in file: {issue_id}")
                return updated_issue
        raise ValueError(f"Issue not found: {issue_id}")
    
    def delete(self, issue_id: str) -> None:
        """Delete issue from file storage (sync)"""
        issues = self.find_all()
        for i, issue in enumerate(issues):
            if issue["id"] == issue_id:
                issues.pop(i)
                save_data(issues)
                logger.debug(f"Deleted issue from file: {issue_id}")
                return
        raise ValueError(f"Issue not found: {issue_id}")
