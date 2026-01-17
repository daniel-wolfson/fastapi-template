# Testing PostgreSQL Integration

## 📋 Test Structure

The project includes comprehensive tests for PostgreSQL functionality in [tests/test_database.py](tests/test_database.py):

### Test Categories

1. **Repository Tests** - Async PostgreSQL operations
2. **Service Tests** - Business logic with database
3. **Connection Tests** - Pool management
4. **Integration Tests** - Full CRUD with real database

---

## 🧪 Running Tests

### Run All Tests (No Database Required)

```powershell
# Run unit tests with mocked database
pytest tests/test_database.py -v
```

**Output:**

```
test_database.py::TestIssueRepositoryAsync::test_find_all_async_returns_issues PASSED
test_database.py::TestIssueRepositoryAsync::test_find_by_id_async_returns_issue PASSED
test_database.py::TestIssueRepositoryAsync::test_save_async_inserts_issue PASSED
test_database.py::TestIssueServiceAsync::test_get_issues_calls_async_repo PASSED
...
```

### Run Integration Tests (Database Required)

```powershell
# Start PostgreSQL first
docker-compose up -d

# Run integration tests
pytest tests/test_database.py -m integration -v
```

### Run Specific Test Classes

```powershell
# Test repository only
pytest tests/test_database.py::TestIssueRepositoryAsync -v

# Test service layer only
pytest tests/test_database.py::TestIssueServiceAsync -v

# Test connection pool
pytest tests/test_database.py::TestDatabaseConnection -v
```

### Run With Coverage

```powershell
pytest tests/test_database.py --cov=app.repositories --cov=app.services --cov-report=html
```

---

## 📊 Test Coverage

### Repository Tests (`TestIssueRepositoryAsync`)

✅ `test_find_all_async_returns_issues` - Fetch all issues  
✅ `test_find_by_id_async_returns_issue` - Get single issue  
✅ `test_find_by_id_async_returns_none_when_not_found` - Handle missing issue  
✅ `test_save_async_inserts_issue` - Insert new issue  
✅ `test_update_async_updates_issue` - Update existing issue  
✅ `test_delete_async_removes_issue` - Delete issue  
✅ `test_delete_async_raises_error_when_not_found` - Handle delete error  
✅ `test_repository_falls_back_to_file_storage_when_no_pool` - Fallback mode

### Service Tests (`TestIssueServiceAsync`)

✅ `test_get_issues_calls_async_repo_when_pool_exists` - Async repo usage  
✅ `test_get_issues_applies_filters` - Status/priority filtering  
✅ `test_get_issues_applies_pagination` - Page/limit handling  
✅ `test_get_issue_returns_404_when_not_found` - Error handling  
✅ `test_create_issue_saves_to_database` - Issue creation  
✅ `test_update_issue_updates_database` - Issue updates  
✅ `test_delete_issue_removes_from_database` - Issue deletion

### Connection Tests (`TestDatabaseConnection`)

✅ `test_connection_pool_creation` - Pool initialization  
✅ `test_connection_pool_closes_properly` - Cleanup  
✅ `test_repository_handles_missing_pool_gracefully` - Fallback

### Integration Tests (`TestPostgreSQLIntegration`)

✅ `test_real_database_connection` - Actual DB connection  
✅ `test_full_crud_cycle_with_database` - Complete CRUD flow

---

## 🎯 Test Configuration

### pytest.ini

```ini
[pytest]
markers =
    integration: Integration tests requiring PostgreSQL (deselect: -m "not integration")
    asyncio: Async tests using asyncio
asyncio_mode = auto
```

### Run Without Integration Tests

```powershell
# Skip integration tests (no database needed)
pytest tests/test_database.py -m "not integration" -v
```

---

## 🔧 Mocking Strategy

Tests use mocked `asyncpg.Pool` to avoid requiring a real database:

```python
@pytest.fixture
def mock_db_pool():
    """Create a mock asyncpg connection pool"""
    pool = MagicMock(spec=asyncpg.Pool)
    conn = AsyncMock()
    pool.acquire.return_value.__aenter__.return_value = conn
    return pool, conn
```

**Benefits:**

-   ✅ Fast test execution
-   ✅ No database setup required
-   ✅ Predictable test data
-   ✅ CI/CD friendly

---

## 📝 Writing New Tests

### Test Async Repository Method

```python
@pytest.mark.asyncio
async def test_my_repo_method(self, mock_db_pool):
    pool, conn = mock_db_pool

    # Mock database response
    conn.fetch.return_value = [MagicMock(id="123", title="Test")]

    # Test your method
    repo = IssueRepository(db_pool=pool)
    result = await repo.find_all_async()

    # Assertions
    assert len(result) == 1
    conn.fetch.assert_called_once()
```

### Test Service Method

```python
@pytest.mark.asyncio
async def test_my_service_method(self, mock_db_pool):
    pool, conn = mock_db_pool

    # Setup mocks
    conn.fetchrow.return_value = MagicMock(id="123", title="Test")

    # Test
    service = IssueService(db_pool=pool)
    result = await service.get_issue("123")

    # Verify
    assert result["id"] == "123"
```

---

## 🚀 CI/CD Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
    test:
        runs-on: ubuntu-latest

        services:
            postgres:
                image: postgres:16-alpine
                env:
                    POSTGRES_USER: fastapi_user
                    POSTGRES_PASSWORD: fastapi_password
                    POSTGRES_DB: issue_tracker
                ports:
                    - 5432:5432
                options: >-
                    --health-cmd pg_isready
                    --health-interval 10s
                    --health-timeout 5s
                    --health-retries 5

        steps:
            - uses: actions/checkout@v3

            - name: Set up Python
              uses: actions/setup-python@v4
              with:
                  python-version: '3.11'

            - name: Install dependencies
              run: |
                  pip install -r requirements.txt

            - name: Run unit tests
              run: pytest tests/test_database.py -m "not integration" -v

            - name: Run integration tests
              env:
                  DATABASE_URL: postgresql+asyncpg://fastapi_user:fastapi_password@localhost:5432/issue_tracker
              run: pytest tests/test_database.py -m integration -v
```

---

## 📊 Example Test Output

```powershell
PS> pytest tests/test_database.py -v

tests/test_database.py::TestIssueRepositoryAsync::test_find_all_async_returns_issues PASSED                          [  5%]
tests/test_database.py::TestIssueRepositoryAsync::test_find_by_id_async_returns_issue PASSED                         [ 10%]
tests/test_database.py::TestIssueRepositoryAsync::test_find_by_id_async_returns_none_when_not_found PASSED          [ 15%]
tests/test_database.py::TestIssueRepositoryAsync::test_save_async_inserts_issue PASSED                              [ 20%]
tests/test_database.py::TestIssueRepositoryAsync::test_update_async_updates_issue PASSED                            [ 25%]
tests/test_database.py::TestIssueRepositoryAsync::test_delete_async_removes_issue PASSED                            [ 30%]
tests/test_database.py::TestIssueRepositoryAsync::test_delete_async_raises_error_when_not_found PASSED              [ 35%]
tests/test_database.py::TestIssueRepositoryAsync::test_repository_falls_back_to_file_storage_when_no_pool PASSED    [ 40%]
tests/test_database.py::TestIssueServiceAsync::test_get_issues_calls_async_repo_when_pool_exists PASSED             [ 45%]
tests/test_database.py::TestIssueServiceAsync::test_get_issues_applies_filters PASSED                               [ 50%]
tests/test_database.py::TestIssueServiceAsync::test_get_issues_applies_pagination PASSED                            [ 55%]
tests/test_database.py::TestIssueServiceAsync::test_get_issue_returns_404_when_not_found PASSED                     [ 60%]
tests/test_database.py::TestIssueServiceAsync::test_create_issue_saves_to_database PASSED                           [ 65%]
tests/test_database.py::TestIssueServiceAsync::test_update_issue_updates_database PASSED                            [ 70%]
tests/test_database.py::TestIssueServiceAsync::test_delete_issue_removes_from_database PASSED                       [ 75%]
tests/test_database.py::TestDatabaseConnection::test_connection_pool_creation PASSED                                [ 80%]
tests/test_database.py::TestDatabaseConnection::test_connection_pool_closes_properly PASSED                         [ 85%]
tests/test_database.py::TestDatabaseConnection::test_repository_handles_missing_pool_gracefully PASSED              [ 90%]

==================== 18 passed in 0.45s ====================
```

---

## 💡 Best Practices

1. **Mock by Default** - Use mocks for unit tests, real DB for integration
2. **Isolate Tests** - Each test should be independent
3. **Clean Up** - Integration tests should clean up their data
4. **Fast Feedback** - Unit tests should run in <1 second
5. **Clear Names** - Test names should describe what they verify
6. **Async Marking** - Always mark async tests with `@pytest.mark.asyncio`

---

## 🔍 Troubleshooting

### Issue: `RuntimeWarning: coroutine was never awaited`

**Solution:** Add `@pytest.mark.asyncio` decorator:

```python
@pytest.mark.asyncio
async def test_my_async_function():
    result = await my_async_function()
```

### Issue: `pytest-asyncio not installed`

**Solution:**

```powershell
pip install pytest-asyncio
```

### Issue: Integration tests fail with connection error

**Solution:** Ensure PostgreSQL is running:

```powershell
docker-compose up -d
docker-compose ps  # Should show "healthy"
```

---

## 📚 References

-   **pytest-asyncio:** https://pytest-asyncio.readthedocs.io/
-   **unittest.mock:** https://docs.python.org/3/library/unittest.mock.html
-   **asyncpg testing:** https://magicstack.github.io/asyncpg/current/testing.html
