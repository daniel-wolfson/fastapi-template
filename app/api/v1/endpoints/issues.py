"""Issue API endpoints - thin controller layer with async support"""
from typing import Optional
from fastapi import APIRouter, status, BackgroundTasks, Depends

from app.schemas.issue import IssueCreate, IssueUpdate, IssueOut
from app.services.issue_service import IssueService
from app.api.v1.dependencies import get_issue_service
from app.core.logger import logger

router = APIRouter(prefix="/issues", tags=["Issues"])


@router.get("", response_model=list[IssueOut])
async def get_issues(
    status_filter: Optional[str] = None,
    priority: Optional[str] = None,
    page: int = 1,
    limit: int = 10,
    service: IssueService = Depends(get_issue_service)
):
    """
    Get all issues with pagination and filtering.
    
    - **status_filter**: Filter by issue status (open, in_progress, closed)
    - **priority**: Filter by priority (low, medium, high)
    - **page**: Page number (starts at 1)
    - **limit**: Number of items per page (default: 10)
    """
    logger.info(f"GET /issues - page: {page}, limit: {limit}, status: {status_filter}, priority: {priority}")
    return await service.get_issues(
        status_filter=status_filter,
        priority=priority,
        page=page,
        limit=limit
    )


@router.post("", response_model=IssueOut, status_code=status.HTTP_201_CREATED)
async def create_issue(
    payload: IssueCreate,
    background_tasks: BackgroundTasks,
    service: IssueService = Depends(get_issue_service)
):
    """
    Create a new issue.
    
    - Issue will be created with status="open"
    - Email notification sent in background
    - Returns the created issue with generated UUID
    """
    logger.info(f"POST /issues - title: {payload.title}")
    return await service.create_issue(payload, background_tasks)


@router.get("/{issue_id}", response_model=IssueOut)
async def get_issue(
    issue_id: str,
    service: IssueService = Depends(get_issue_service)
):
    """
    Get a single issue by ID.
    
    Returns 404 if issue not found.
    """
    logger.info(f"GET /issues/{issue_id}")
    return await service.get_issue(issue_id)


@router.put("/{issue_id}", response_model=IssueOut)
async def update_issue(
    issue_id: str,
    payload: IssueUpdate,
    background_tasks: BackgroundTasks,
    service: IssueService = Depends(get_issue_service)
):
    """
    Update an existing issue.
    
    - Partial updates allowed (only send fields to update)
    - Email notification sent in background
    - Returns 404 if issue not found
    """
    logger.info(f"PUT /issues/{issue_id}")
    return await service.update_issue(issue_id, payload, background_tasks)


@router.delete("/{issue_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_issue(
    issue_id: str,
    background_tasks: BackgroundTasks,
    service: IssueService = Depends(get_issue_service)
):
    """
    Delete an issue by ID.
    
    - Email notification sent in background
    - Returns 404 if issue not found
    - Returns 204 No Content on success
    """
    logger.info(f"DELETE /issues/{issue_id}")
    await service.delete_issue(issue_id, background_tasks)
