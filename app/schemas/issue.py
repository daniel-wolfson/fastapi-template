"""Issue-related Pydantic schemas for data validation"""
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class IssuePriority(str, Enum):
    """Priority levels for issues"""
    low = "low"
    medium = "medium"
    high = "high"


class IssueStatus(str, Enum):
    """Status values for issue lifecycle"""
    open = "open"
    in_progress = "in_progress"
    closed = "closed"


class IssueCreate(BaseModel):
    """Schema for creating a new issue"""
    title: str = Field(..., min_length=3, max_length=100, description="Issue title")
    description: str = Field(..., min_length=5, max_length=2000, description="Detailed description")
    priority: IssuePriority = Field(default=IssuePriority.medium, description="Priority level")
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "Fix login bug",
                    "description": "Users cannot log in with special characters",
                    "priority": "high"
                }
            ]
        }
    }


class IssueUpdate(BaseModel):
    """Schema for updating an existing issue (partial updates allowed)"""
    title: Optional[str] = Field(default=None, min_length=3, max_length=100)
    description: Optional[str] = Field(default=None, min_length=5, max_length=2000)
    priority: Optional[IssuePriority] = None
    status: Optional[IssueStatus] = None
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "status": "in_progress",
                    "priority": "high"
                }
            ]
        }
    }


class IssueOut(BaseModel):
    """Schema for issue output/response"""
    id: str = Field(..., description="Unique identifier (UUID)")
    title: str
    description: str
    priority: IssuePriority
    status: IssueStatus
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "550e8400-e29b-41d4-a716-446655440000",
                    "title": "Fix login bug",
                    "description": "Users cannot log in with special characters",
                    "priority": "high",
                    "status": "open"
                }
            ]
        }
    }
