"""Tests for PostgreSQL database operations and async repository methods"""
import pytest
import asyncpg
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from app.repositories.issue_repository import IssueRepository
from app.services.issue_service import IssueService


def create_mock_record(data: dict):
    """Create a mock asyncpg.Record that behaves like a dict"""
    record = MagicMock()
    record.__getitem__ = lambda self, key: data[key]
    record.get = lambda key, default=None: data.get(key, default)
    record.keys = lambda: data.keys()
    record.__iter__ = lambda self: iter(data.keys())
    return record


# Mock PostgreSQL connection pool
@pytest.fixture
def mock_db_pool():
    """Create a mock asyncpg connection pool"""
    pool = MagicMock(spec=asyncpg.Pool)
    conn = AsyncMock()
    pool.acquire.return_value.__aenter__.return_value = conn
    pool.acquire.return_value.__aexit__.return_value = None
    return pool, conn


# Repository Tests
class TestIssueRepositoryAsync:
    """Tests for async PostgreSQL repository methods"""
    
    @pytest.mark.asyncio
    async def test_find_all_async_returns_issues(self, mock_db_pool):
        """Test finding all issues from PostgreSQL"""
        pool, conn = mock_db_pool
        
        # Mock database response
        mock_issues = [
            {"id": str(uuid4()), "title": "Issue 1", "priority": "high", "status": "open"},
            {"id": str(uuid4()), "title": "Issue 2", "priority": "low", "status": "closed"}
        ]
        conn.fetch.return_value = [create_mock_record(issue) for issue in mock_issues]
        
        # Test
        repo = IssueRepository(db_pool=pool)
        issues = await repo.find_all_async()
        
        # Verify
        assert len(issues) == 2
        assert issues[0]["title"] == "Issue 1"
        conn.fetch.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_find_by_id_async_returns_issue(self, mock_db_pool):
        """Test finding a single issue by ID from PostgreSQL"""
        pool, conn = mock_db_pool
        issue_id = str(uuid4())
        
        # Mock database response
        mock_issue = {"id": issue_id, "title": "Test Issue", "priority": "medium", "status": "open"}
        conn.fetchrow.return_value = create_mock_record(mock_issue)
        
        # Test
        repo = IssueRepository(db_pool=pool)
        issue = await repo.find_by_id_async(issue_id)
        
        # Verify
        assert issue["id"] == issue_id
        assert issue["title"] == "Test Issue"
        conn.fetchrow.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_find_by_id_async_returns_none_when_not_found(self, mock_db_pool):
        """Test finding non-existent issue returns None"""
        pool, conn = mock_db_pool
        conn.fetchrow.return_value = None
        
        # Test
        repo = IssueRepository(db_pool=pool)
        issue = await repo.find_by_id_async("nonexistent-id")
        
        # Verify
        assert issue is None
    
    @pytest.mark.asyncio
    async def test_save_async_inserts_issue(self, mock_db_pool):
        """Test saving a new issue to PostgreSQL"""
        pool, conn = mock_db_pool
        
        new_issue = {
            "id": str(uuid4()),
            "title": "New Issue",
            "description": "Test description",
            "priority": "high",
            "status": "open"
        }
        
        # Mock fetch to return the saved issue
        conn.fetchrow.return_value = create_mock_record(new_issue)
        
        # Test
        repo = IssueRepository(db_pool=pool)
        result = await repo.save_async(new_issue)
        
        # Verify
        assert result["id"] == new_issue["id"]
        conn.execute.assert_called_once()
        conn.fetchrow.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_async_updates_issue(self, mock_db_pool):
        """Test updating an existing issue in PostgreSQL"""
        pool, conn = mock_db_pool
        issue_id = str(uuid4())
        
        updated_issue = {
            "id": issue_id,
            "title": "Updated Title",
            "description": "Updated description",
            "priority": "low",
            "status": "in_progress"
        }
        
        conn.fetchrow.return_value = create_mock_record(updated_issue)
        
        # Test
        repo = IssueRepository(db_pool=pool)
        result = await repo.update_async(issue_id, updated_issue)
        
        # Verify
        assert result["title"] == "Updated Title"
        assert result["status"] == "in_progress"
        conn.execute.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_delete_async_removes_issue(self, mock_db_pool):
        """Test deleting an issue from PostgreSQL"""
        pool, conn = mock_db_pool
        issue_id = str(uuid4())
        
        # Mock successful deletion
        conn.execute.return_value = "DELETE 1"
        
        # Test
        repo = IssueRepository(db_pool=pool)
        await repo.delete_async(issue_id)
        
        # Verify
        conn.execute.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_delete_async_raises_error_when_not_found(self, mock_db_pool):
        """Test deleting non-existent issue raises error"""
        pool, conn = mock_db_pool
        
        # Mock no rows deleted
        conn.execute.return_value = "DELETE 0"
        
        # Test
        repo = IssueRepository(db_pool=pool)
        
        with pytest.raises(ValueError, match="Issue not found"):
            await repo.delete_async("nonexistent-id")
    
    def test_repository_falls_back_to_file_storage_when_no_pool(self):
        """Test repository uses file storage when no pool provided"""
        repo = IssueRepository(db_pool=None)
        
        assert repo.db_pool is None
        assert repo.use_database is False


# Service Tests
class TestIssueServiceAsync:
    """Tests for async service layer with PostgreSQL"""
    
    @pytest.mark.asyncio
    async def test_get_issues_calls_async_repo_when_pool_exists(self, mock_db_pool):
        """Test service uses async repository methods when database pool exists"""
        pool, conn = mock_db_pool
        
        mock_issues = [
            {"id": str(uuid4()), "title": "Issue 1", "priority": "high", "status": "open"}
        ]
        conn.fetch.return_value = [create_mock_record(issue) for issue in mock_issues]
        
        # Test
        service = IssueService(db_pool=pool)
        issues = await service.get_issues()
        
        # Verify
        assert len(issues) == 1
        assert service.use_async is True
    
    @pytest.mark.asyncio
    async def test_get_issues_applies_filters(self, mock_db_pool):
        """Test service properly filters issues"""
        pool, conn = mock_db_pool
        
        mock_issues = [
            {"id": str(uuid4()), "title": "Issue 1", "priority": "high", "status": "open"},
            {"id": str(uuid4()), "title": "Issue 2", "priority": "low", "status": "closed"},
            {"id": str(uuid4()), "title": "Issue 3", "priority": "high", "status": "open"}
        ]
        conn.fetch.return_value = [create_mock_record(issue) for issue in mock_issues]
        
        # Test filtering by priority
        service = IssueService(db_pool=pool)
        issues = await service.get_issues(priority="high")
        
        # Verify
        assert len(issues) == 2
        assert all(issue.get("priority") == "high" for issue in issues)
    
    @pytest.mark.asyncio
    async def test_get_issues_applies_pagination(self, mock_db_pool):
        """Test service properly paginates results"""
        pool, conn = mock_db_pool
        
        # Create 25 mock issues
        mock_issues = [
            {"id": str(uuid4()), "title": f"Issue {i}", "priority": "medium", "status": "open"}
            for i in range(25)
        ]
        conn.fetch.return_value = [create_mock_record(issue) for issue in mock_issues]
        
        # Test pagination
        service = IssueService(db_pool=pool)
        page1 = await service.get_issues(page=1, limit=10)
        page2 = await service.get_issues(page=2, limit=10)
        
        # Verify
        assert len(page1) == 10
        assert len(page2) == 10
    
    @pytest.mark.asyncio
    async def test_get_issue_returns_404_when_not_found(self, mock_db_pool):
        """Test service raises HTTPException when issue not found"""
        pool, conn = mock_db_pool
        conn.fetchrow.return_value = None
        
        from fastapi import HTTPException
        
        service = IssueService(db_pool=pool)
        
        with pytest.raises(HTTPException) as exc_info:
            await service.get_issue("nonexistent-id")
        
        assert exc_info.value.status_code == 404
    
    @pytest.mark.asyncio
    async def test_create_issue_saves_to_database(self, mock_db_pool):
        """Test creating issue saves to PostgreSQL"""
        pool, conn = mock_db_pool
        
        from app.schemas.issue import IssueCreate, IssuePriority
        from fastapi import BackgroundTasks
        
        new_issue = {
            "id": str(uuid4()),
            "title": "New Issue",
            "description": "Test",
            "priority": "high",
            "status": "open"
        }
        
        conn.fetchrow.return_value = create_mock_record(new_issue)
        
        payload = IssueCreate(
            title="New Issue",
            description="Test description longer than 5 chars",
            priority=IssuePriority.high
        )
        
        service = IssueService(db_pool=pool)
        background_tasks = BackgroundTasks()
        
        result = await service.create_issue(payload, background_tasks)
        
        # Verify
        assert result["title"] == "New Issue"
        assert result["status"] == "open"
        conn.execute.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_issue_updates_database(self, mock_db_pool):
        """Test updating issue modifies PostgreSQL record"""
        pool, conn = mock_db_pool
        issue_id = str(uuid4())
        
        from app.schemas.issue import IssueUpdate, IssueStatus
        from fastapi import BackgroundTasks
        
        existing_issue = {
            "id": issue_id,
            "title": "Original",
            "description": "Test",
            "priority": "medium",
            "status": "open"
        }
        
        updated_issue = {
            **existing_issue,
            "status": "closed"
        }
        
        # Mock find and update with proper dict-like records
        conn.fetchrow.side_effect = [
            create_mock_record(existing_issue),
            create_mock_record(updated_issue)
        ]
        
        payload = IssueUpdate(status=IssueStatus.closed)
        
        service = IssueService(db_pool=pool)
        background_tasks = BackgroundTasks()
        
        result = await service.update_issue(issue_id, payload, background_tasks)
        
        # Verify
        assert result["status"] == "closed"
    
    @pytest.mark.asyncio
    async def test_delete_issue_removes_from_database(self, mock_db_pool):
        """Test deleting issue removes from PostgreSQL"""
        pool, conn = mock_db_pool
        issue_id = str(uuid4())
        
        from fastapi import BackgroundTasks
        
        existing_issue = {
            "id": issue_id,
            "title": "To Delete",
            "description": "Test",
            "priority": "low",
            "status": "open"
        }
        
        # Mock get_issue call and delete call
        conn.fetchrow.return_value = create_mock_record(existing_issue)
        conn.execute.return_value = "DELETE 1"
        
        service = IssueService(db_pool=pool)
        background_tasks = BackgroundTasks()
        
        await service.delete_issue(issue_id, background_tasks)
        
        # Verify delete was called
        assert conn.execute.call_count >= 1


# Connection Pool Tests
class TestDatabaseConnection:
    """Tests for database connection and pool management"""
    
    @pytest.mark.asyncio
    async def test_connection_pool_creation(self):
        """Test creating asyncpg connection pool"""
        with patch('asyncpg.create_pool', new_callable=AsyncMock) as mock_create_pool:
            mock_pool = MagicMock(spec=asyncpg.Pool)
            mock_create_pool.return_value = mock_pool
            
            pool = await asyncpg.create_pool(
                "postgresql://postgres:123456@localhost/db_test",
                min_size=5,
                max_size=10
            )
            
            assert pool is not None
            mock_create_pool.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_connection_pool_closes_properly(self):
        """Test connection pool cleanup"""
        mock_pool = AsyncMock(spec=asyncpg.Pool)
        
        await mock_pool.close()
        
        mock_pool.close.assert_called_once()
    
    def test_repository_handles_missing_pool_gracefully(self):
        """Test repository works without database pool"""
        repo = IssueRepository(db_pool=None)
        
        # Should fall back to file storage
        assert repo.use_database is False
        
        # Sync methods should work
        issues = repo.find_all()
        assert isinstance(issues, list)


# Integration Test Markers
class TestPostgreSQLIntegration:
    """Integration tests requiring actual PostgreSQL database
    
    NOTE: These tests are marked with @pytest.mark.integration
    and require a running PostgreSQL instance.
    Run with: pytest -m integration
    """
    
    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_real_database_connection(self):
        """Test connecting to real PostgreSQL database"""
        # This test requires DATABASE_URL environment variable
        import os
        database_url = os.getenv(
            "DATABASE_URL",
            "postgresql://postgres:123456@localhost:5432/issue_tracker"
        )
        
        pool = await asyncpg.create_pool(database_url, min_size=1, max_size=2)
        
        try:
            async with pool.acquire() as conn:
                result = await conn.fetchval("SELECT 1")
                assert result == 1
        finally:
            await pool.close()
    
    @pytest.mark.integration
    @pytest.mark.asyncio
    async def test_full_crud_cycle_with_database(self):
        """Test complete CRUD operations with real database"""
        import os
        from app.schemas.issue import IssueCreate, IssueUpdate, IssuePriority, IssueStatus
        from fastapi import BackgroundTasks
        
        database_url = os.getenv(
            "DATABASE_URL",
            "postgresql://fastapi_user:fastapi_password@localhost:5432/issue_tracker"
        )
        
        pool = await asyncpg.create_pool(database_url.replace("postgresql+asyncpg://", "postgresql://"))
        
        try:
            service = IssueService(db_pool=pool)
            background_tasks = BackgroundTasks()
            
            # Create
            payload = IssueCreate(
                title="Integration Test Issue",
                description="Testing CRUD",
                priority=IssuePriority.high
            )
            created = await service.create_issue(payload, background_tasks)
            issue_id = created["id"]
            
            # Read
            retrieved = await service.get_issue(issue_id)
            assert retrieved["title"] == "Integration Test Issue"
            
            # Update
            update_payload = IssueUpdate(status=IssueStatus.closed)
            updated = await service.update_issue(issue_id, update_payload, background_tasks)
            assert updated["status"] == "closed"
            
            # Delete
            await service.delete_issue(issue_id, background_tasks)
            
            # Verify deleted
            from fastapi import HTTPException
            with pytest.raises(HTTPException):
                await service.get_issue(issue_id)
        
        finally:
            await pool.close()
