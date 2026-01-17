# Developer Guide

Welcome to the FastAPI Issue Tracker project! This guide will help you understand the codebase and contribute effectively.

## 📚 Documentation Index

1. **[README.md](../README.md)** - Project overview and features
2. **[QUICKSTART.md](../QUICKSTART.md)** - Get started in 5 minutes
3. **[crash_course.md](crash_course.md)** - Complete FastAPI tutorial
4. **[improvements.md](improvements.md)** - Production improvements guide
5. **[architecture.md](architecture.md)** - System architecture and design patterns
6. **[IMPLEMENTATION_SUMMARY.md](../IMPLEMENTATION_SUMMARY.md)** - All changes made

## 🎯 Quick Navigation

### For Beginners

Start here in this order:

1. Read [QUICKSTART.md](../QUICKSTART.md) to get the app running
2. Follow [crash_course.md](crash_course.md) to understand FastAPI basics
3. Review [architecture.md](architecture.md) to see how it all fits together

### For Intermediate Developers

1. Review [improvements.md](improvements.md) for production patterns
2. Check [IMPLEMENTATION_SUMMARY.md](../IMPLEMENTATION_SUMMARY.md) for what's implemented
3. Read the test files in `tests/` to understand usage patterns

### For Advanced Developers

1. Review the middleware implementations
2. Study the background task patterns
3. Extend the project with database integration

## 🏗️ Project Structure

```
fastapi-issue-tracker/
│
├── 📄 main.py                          # Application entry point
├── 📄 requirements.txt                 # Python dependencies
├── 📄 .env.example                     # Environment variables template
├── 📄 pytest.ini                       # Test configuration
│
├── 📁 app/                             # Application package
│   ├── 📄 config.py                    # Settings & configuration
│   ├── 📄 logger.py                    # Logging setup
│   ├── 📄 schemas.py                   # Pydantic models
│   ├── 📄 storage.py                   # Data persistence
│   ├── 📄 tasks.py                     # Background tasks
│   │
│   ├── 📁 middleware/                  # Custom middleware
│   │   ├── 📄 error_handler.py        # Exception handling
│   │   ├── 📄 rate_limiter.py         # Request throttling
│   │   └── 📄 timing.py               # Request tracking
│   │
│   └── 📁 routes/                      # API routes
│       └── 📄 issues.py               # Issue endpoints
│
├── 📁 tests/                           # Test suite
│   └── 📄 test_api.py                 # API tests
│
├── 📁 docs/                            # Documentation
│   ├── 📄 crash_course.md             # FastAPI tutorial
│   ├── 📄 improvements.md             # Production guide
│   └── 📄 architecture.md             # System design
│
└── 📁 data/                            # Data storage (auto-created)
    └── 📄 issues.json                 # JSON database
```

## 🔍 Code Organization

### main.py - Application Bootstrap

The entry point that:

-   Creates the FastAPI app instance
-   Registers middleware (order matters!)
-   Includes routers
-   Defines the health check endpoint

**Key Concept**: Middleware are registered in reverse order of execution for outbound responses.

### app/config.py - Configuration Management

Centralized settings using Pydantic Settings:

-   Reads from environment variables
-   Provides type-safe configuration
-   Supports .env files

**Usage**:

```python
from app.config import settings
print(settings.app_name)
```

### app/schemas.py - Data Models

Pydantic models for validation:

-   `IssuePriority` - Enum for priority levels
-   `IssueStatus` - Enum for status values
-   `IssueCreate` - Request model for creating issues
-   `IssueUpdate` - Request model for updates (partial)
-   `IssueOut` - Response model

**Key Concept**: Separate models for input (Create/Update) and output (Out) provide flexibility.

### app/storage.py - Data Persistence

Simple JSON file storage:

-   `load_data()` - Reads from JSON
-   `save_data()` - Writes to JSON

**Note**: In production, replace with a proper database.

### app/logger.py - Logging

Centralized logger configuration:

-   Console output for development
-   Configurable log levels
-   Structured format with timestamps

**Usage**:

```python
from app.logger import logger
logger.info("Message")
logger.error("Error", exc_info=True)
```

### app/tasks.py - Background Operations

Async tasks that don't block responses:

-   `send_email_notification()` - Email placeholder
-   `process_issue_analytics()` - Analytics placeholder

**Usage**:

```python
background_tasks.add_task(send_email_notification, id, title)
```

### app/middleware/ - Cross-Cutting Concerns

#### error_handler.py

Catches all unhandled exceptions:

```python
try:
    response = await call_next(request)
except Exception as exc:
    logger.error(f"Error: {exc}", exc_info=True)
    return JSONResponse(...)
```

#### rate_limiter.py

Throttles requests by IP:

```python
if len(request_counts[client_ip]) >= RATE_LIMIT:
    raise HTTPException(status_code=429, ...)
```

#### timing.py

Tracks request performance:

```python
start = time.perf_counter()
response = await call_next(request)
response.headers["X-Process-Time"] = f"{time.perf_counter() - start:.4f}s"
```

### app/routes/issues.py - API Endpoints

Each endpoint follows this pattern:

1. **Validate** - Pydantic automatically validates input
2. **Log** - Record the operation
3. **Execute** - Perform business logic
4. **Persist** - Save changes
5. **Respond** - Return data
6. **Background** - Queue async tasks

Example:

```python
@router.post("", response_model=IssueOut, status_code=status.HTTP_201_CREATED)
def create_issue(payload: IssueCreate, background_tasks: BackgroundTasks):
    logger.info(f"Creating issue: {payload.title}")
    # ... business logic ...
    background_tasks.add_task(send_email_notification, ...)
    return issue
```

## 🧪 Testing

### Test Structure

-   `test_api.py` - Integration tests using TestClient
-   Each test follows AAA pattern: Arrange, Act, Assert

### Running Tests

```bash
# All tests
pytest

# Specific test
pytest tests/test_api.py::test_create_issue

# With coverage
pytest --cov=app

# Verbose
pytest -v
```

### Writing Tests

```python
def test_something(client):
    # Arrange
    data = {"title": "Test", ...}

    # Act
    response = client.post("/api/v1/issues", json=data)

    # Assert
    assert response.status_code == 201
    assert response.json()["title"] == "Test"
```

## 🎨 Code Style

### Python Style Guide

-   Follow PEP 8
-   Use type hints
-   Document with docstrings
-   Keep functions focused and small

### FastAPI Best Practices

1. Use `response_model` for type safety
2. Set appropriate `status_code`
3. Use dependency injection for shared logic
4. Separate concerns (routes, schemas, storage)

### Example:

```python
@router.get("/{issue_id}", response_model=IssueOut)
def get_issue(issue_id: str):
    """
    Get a single issue by ID.

    Args:
        issue_id: UUID of the issue

    Returns:
        IssueOut: The issue data

    Raises:
        HTTPException: 404 if not found
    """
    logger.info(f"Fetching issue: {issue_id}")
    # Implementation...
```

## 🔧 Common Development Tasks

### Adding a New Field to Issues

1. Update `app/schemas.py`:

```python
class IssueCreate(BaseModel):
    title: str
    description: str
    priority: IssuePriority
    assignee: Optional[str] = None  # New field
```

2. Update `app/routes/issues.py`:

```python
issue = {
    "id": str(uuid.uuid4()),
    "title": payload.title,
    "assignee": payload.assignee,  # New field
    # ...
}
```

3. Write tests in `tests/test_api.py`:

```python
def test_create_issue_with_assignee(client):
    data = {
        "title": "Test",
        "description": "Test",
        "assignee": "john@example.com"
    }
    response = client.post("/api/v1/issues", json=data)
    assert response.json()["assignee"] == "john@example.com"
```

### Adding a New Endpoint

1. Add route in `app/routes/issues.py`:

```python
@router.get("/stats")
def get_stats():
    """Get issue statistics."""
    issues = load_data()
    return {
        "total": len(issues),
        "open": len([i for i in issues if i["status"] == "open"]),
        # ...
    }
```

2. Write tests:

```python
def test_get_stats(client):
    # Create some test issues first
    # ...
    response = client.get("/api/v1/issues/stats")
    assert "total" in response.json()
```

### Adding New Middleware

1. Create file in `app/middleware/`:

```python
# app/middleware/auth.py
from fastapi import Request, HTTPException

async def auth_middleware(request: Request, call_next):
    token = request.headers.get("Authorization")
    if not token:
        raise HTTPException(status_code=401, detail="Unauthorized")
    response = await call_next(request)
    return response
```

2. Register in `main.py`:

```python
from app.middleware.auth import auth_middleware
app.middleware("http")(auth_middleware)
```

## 🐛 Debugging Tips

### 1. Check Logs

```python
logger.debug("Variable value", extra={"var": value})
```

### 2. Use Swagger UI

Visit http://localhost:8000/docs to test endpoints interactively.

### 3. FastAPI Debug Mode

Set `DEBUG=True` in `.env` for detailed error messages.

### 4. Inspect Request/Response

Check these headers:

-   `X-Request-ID` - Unique request identifier
-   `X-Process-Time` - Processing time
-   `X-RateLimit-Remaining` - Rate limit status

### 5. Test Specific Scenarios

```python
pytest tests/test_api.py::test_name -v -s
```

## 📦 Dependencies

### Core Dependencies

-   **fastapi[standard]** - Web framework + extras
-   **pydantic-settings** - Configuration management
-   **uvicorn** - ASGI server

### Development Dependencies

-   **pytest** - Testing framework
-   **pytest-cov** - Coverage reporting
-   **httpx** - HTTP client for testing

### Adding Dependencies

```bash
pip install package-name
pip freeze > requirements.txt
```

## 🚀 Deployment Checklist

Before deploying to production:

-   [ ] Set `DEBUG=False` in environment
-   [ ] Generate secure `SECRET_KEY`
-   [ ] Configure `CORS_ORIGINS` properly
-   [ ] Set appropriate rate limits
-   [ ] Replace JSON storage with database
-   [ ] Set up proper logging (file/remote)
-   [ ] Configure HTTPS
-   [ ] Set up monitoring
-   [ ] Run all tests
-   [ ] Review security headers

## 📚 Further Learning

### FastAPI Resources

-   [Official Documentation](https://fastapi.tiangolo.com/)
-   [Pydantic Documentation](https://docs.pydantic.dev/)
-   [Uvicorn Documentation](https://www.uvicorn.org/)

### Next Topics to Explore

1. Database integration with SQLAlchemy
2. JWT authentication
3. Dependency injection patterns
4. WebSocket support
5. Docker containerization
6. CI/CD pipelines

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write/update tests
5. Ensure all tests pass
6. Submit a pull request

## 💡 Pro Tips

1. **Use the Swagger UI** - It's your best friend for API testing
2. **Read the logs** - They tell you exactly what's happening
3. **Write tests first** - TDD helps design better APIs
4. **Keep middleware simple** - Complex logic belongs elsewhere
5. **Use type hints** - They help catch errors early
6. **Document as you go** - Future you will thank present you

## ❓ FAQ

**Q: Why JSON instead of a database?**  
A: Simplicity for learning. Easy to upgrade later.

**Q: Why separate Create/Update/Out schemas?**  
A: Flexibility. Different validation rules and fields for each operation.

**Q: Why middleware for rate limiting?**  
A: It's a cross-cutting concern that applies to all routes.

**Q: How do I add authentication?**  
A: Check out the FastAPI security docs for JWT examples.

**Q: Can I use this in production?**  
A: After adding a proper database and authentication, yes!

---

Happy coding! If you have questions, check the docs or create an issue. 🚀
