"""Business logic layer for issues - Service Pattern with async support"""
import uuid
from typing import Optional, List
from fastapi import HTTPException, status, BackgroundTasks
import asyncpg

from app.schemas.issue import IssueCreate, IssueUpdate
from app.repositories.issue_repository import IssueRepository
from app.tasks import send_email_notification, process_issue_analytics
from app.core.logger import logger


class IssueService:
    """Service layer for issue business logic - async support for PostgreSQL"""
    
    def __init__(self, db_pool: Optional[asyncpg.Pool] = None):
        """
        Initialize service with optional database pool.
        
        Args:
            db_pool: asyncpg connection pool for PostgreSQL
        """
        self.repository = IssueRepository(db_pool)
        self.use_async = db_pool is not None
    
    async def get_issues(
        self,
        status_filter: Optional[str] = None,
        priority: Optional[str] = None,
        page: int = 1,
        limit: int = 10
    ) -> List[dict]:
        """
        Get filtered and paginated issues (async).
        
        Business rules:
        - Page numbers start at 1
        - Default limit is 10 items per page
        - Filters are case-sensitive
        """
        # Fetch from database or file storage
        if self.use_async:
            issues = await self.repository.find_all_async()
        else:
            issues = self.repository.find_all()
        
        # Apply filters
        if status_filter:
            issues = [i for i in issues if i.get("status") == status_filter]
        if priority:
            issues = [i for i in issues if i.get("priority") == priority]
        
        # Apply pagination
        start = (page - 1) * limit
        end = start + limit
        paginated_issues = issues[start:end]
        
        logger.info(f"Returning {len(paginated_issues)} issues out of {len(issues)} total")
        return paginated_issues
    
    async def get_issue(self, issue_id: str) -> dict:
        """
        Get single issue by ID (async).
        
        Raises:
            HTTPException: 404 if issue not found
        """
        if self.use_async:
            issue = await self.repository.find_by_id_async(issue_id)
        else:
            issue = self.repository.find_by_id(issue_id)
            
        if not issue:
            logger.warning(f"Issue not found: {issue_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Issue not found"
            )
        logger.info(f"Retrieved issue: {issue_id}")
        return issue
    
    async def create_issue(
        self,
        payload: IssueCreate,
        background_tasks: BackgroundTasks
    ) -> dict:
        """
        Create new issue (async).
        
        Business rules:
        - All new issues start with status="open"
        - UUID is auto-generated
        - Email notification sent asynchronously
        - Analytics processed in background
        """
        logger.info(f"Creating new issue: {payload.title}")
        
        issue = {
            "id": str(uuid.uuid4()),
            "title": payload.title,
            "description": payload.description,
            "priority": payload.priority.value,
            "status": "open",
        }
        
        if self.use_async:
            issue = await self.repository.save_async(issue)
        else:
            issue = self.repository.save(issue)
        
        # Schedule background tasks
        background_tasks.add_task(
            send_email_notification,
            issue["id"],
            issue["title"],
            "created"
        )
        background_tasks.add_task(process_issue_analytics, issue)
        
        logger.info(f"Issue created successfully: {issue['id']}")
        return issue
    
    async def update_issue(
        self,
        issue_id: str,
        payload: IssueUpdate,
        background_tasks: BackgroundTasks
    ) -> dict:
        """
        Update existing issue (async).
        
        Business rules:
        - Only provided fields are updated (partial updates)
        - Email notification sent on update
        """
        logger.info(f"Updating issue: {issue_id}")
        
        # Retrieve existing issue (raises 404 if not found)
        issue = await self.get_issue(issue_id)
        
        # Apply partial updates
        if payload.title is not None:
            issue["title"] = payload.title
        if payload.description is not None:
            issue["description"] = payload.description
        if payload.priority is not None:
            issue["priority"] = payload.priority.value
        if payload.status is not None:
            issue["status"] = payload.status.value
        
        if self.use_async:
            issue = await self.repository.update_async(issue_id, issue)
        else:
            issue = self.repository.update(issue_id, issue)
        
        # Schedule background notification
        background_tasks.add_task(
            send_email_notification,
            issue["id"],
            issue["title"],
            "updated"
        )
        
        logger.info(f"Issue updated successfully: {issue_id}")
        return issue
    
    async def delete_issue(
        self,
        issue_id: str,
        background_tasks: BackgroundTasks
    ) -> None:
        """
        Delete issue (async).
        
        Business rules:
        - Issue must exist (404 if not)
        - Email notification sent on deletion
        """
        logger.info(f"Deleting issue: {issue_id}")
        
        # Retrieve issue to get title for notification
        issue = await self.get_issue(issue_id)
        
        if self.use_async:
            await self.repository.delete_async(issue_id)
        else:
            self.repository.delete(issue_id)
        
        # Schedule background notification
        background_tasks.add_task(
            send_email_notification,
            issue_id,
            issue["title"],
            "deleted"
        )
        
        logger.info(f"Issue deleted successfully: {issue_id}")
