# FastAPI Template (based on Issue Tracker)

A **production-ready** REST API built with FastAPI for tracking issues. Features layered architecture (API → Service → Repository), PostgreSQL with async support, Docker integration, and comprehensive testing.

## ✨ Features

### Core Features

- ✅ Full CRUD operations for issues
- ✅ Data validation with Pydantic schemas
- ✅ UUID generation for issue IDs
- ✅ Priority levels (low, medium, high)
- ✅ Status tracking (open, in_progress, closed)
- ✅ **PostgreSQL database** with async support
- ✅ **Docker Compose** for easy setup
- ✅ Dual storage: PostgreSQL or JSON files (fallback)
- ✅ Auto-generated API documentation (Swagger UI)

### Production Features

- ✅ **Layered Architecture** - Clean separation: API/Service/Repository
- ✅ **Async Operations** - Full async/await with asyncpg
- ✅ **Connection Pooling** - Efficient database connection management
- ✅ **Environment Configuration** - Pydantic Settings with .env support
- ✅ **Structured Logging** - Application-wide logging system
- ✅ **Error Handling** - Global exception middleware
- ✅ **Pagination & Filtering** - Query parameters for efficient data retrieval
- ✅ **Background Tasks** - Async email notifications
- ✅ **Rate Limiting** - IP-based request throttling
- ✅ **Request Tracking** - Unique request IDs for debugging
- ✅ **Comprehensive Testing** - Unit and integration tests with pytest
- ✅ **Custom Middleware** - Timing, error handling, rate limiting, CORS

## 📋 Requirements

- Python 3.9+
- Docker & Docker Compose (for PostgreSQL)
- pip

## 🚀 Quick Start

### Option 1: With PostgreSQL (Recommended)

1. Clone the repository:

```bash
git clone <repository-url>
cd fastapi-template
```

2.Start PostgreSQL with Docker:

```bash
docker-compose up -d
```

3.Create virtual environment and install dependencies:

```bash
python -m venv .venv

# Windows
.\.venv\Scripts\activate

# MacOS/Linux
source .venv/bin/activate
```

4.Install dependencies:

```bash
pip install -r requirements.txt
```

5.Create environment configuration:

```bash
# Copy the example env file
cp .env.example .env

# Edit .env and customize your settings (optional)
```

## 🏃 Running the API

Start the development server:

```bash
fastapi dev main.py
```

Or with uvicorn directly:

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## 📚 API Documentation

Once running, visit:

- **Swagger UI**: `http://localhost:8000/docs` - Interactive API documentation
- **ReDoc**: `http://localhost:8000/redoc` - Alternative API documentation

## 🔗 API Endpoints

| Method | Endpoint              | Description                                  |
| ------ | --------------------- | -------------------------------------------- |
| GET    | `/api/v1/health`      | Health check                                 |
| GET    | `/api/v1/issues`      | Get all issues (with pagination & filtering) |
| GET    | `/api/v1/issues/{id}` | Get issue by ID                              |
| POST   | `/api/v1/issues`      | Create a new issue                           |
| PUT    | `/api/v1/issues/{id}` | Update an issue                              |
| DELETE | `/api/v1/issues/{id}` | Delete an issue                              |

## 📝 Request/Response Examples

### Create an Issue

```bash
curl -X POST http://localhost:8000/api/v1/issues \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Fix login bug",
    "description": "Users cannot log in with special characters in password",
    "priority": "high"
  }'
```

**Response:**

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "title": "Fix login bug",
    "description": "Users cannot log in with special characters in password",
    "priority": "high",
    "status": "open"
}
```

### Get Issues with Pagination & Filtering

```bash
# Get page 2 with 10 items per page
curl http://localhost:8000/api/v1/issues?page=2&limit=10

# Filter by status
curl http://localhost:8000/api/v1/issues?status_filter=open

# Filter by priority
curl http://localhost:8000/api/v1/issues?priority=high

# Combine filters
curl "http://localhost:8000/api/v1/issues?status_filter=open&priority=high&page=1&limit=5"
```

### Update an Issue

```bash
curl -X PUT http://localhost:8000/api/v1/issues/{id} \
  -H "Content-Type: application/json" \
  -d '{
    "status": "in_progress"
  }'
```

## ⚙️ Configuration

Configuration is managed through environment variables. Copy `.env.example` to `.env` and customize:

```env
# Application
APP_NAME=Issue Tracker API
DEBUG=True
DATA_DIR=data
LOG_LEVEL=INFO

# Security
SECRET_KEY=your-secret-key-here

# Rate Limiting
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW_SECONDS=60

# CORS
CORS_ORIGINS=*
```

## Locate the Configuration

- Windows: %APPDATA%\Code\User\settings.json
- MacOS: $HOME/Library/Application Support/Code/User/settings.json
- Linux: $HOME/.config/Code/User/settings.jsonShortcut: Press Ctrl + Shift + P (or Cmd + Shift + P on Mac) to open the Command Palette, type "Preferences: Open User Settings (JSON)", and press Enter.Project Workspace Settings:Located at the root of your project folder under .vscode/settings.json.

## If using the "Markdown All in One" Extension

- https://marketplace.visualstudio.com/items?itemName=We0M.markdown-list

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=app

# Run specific test file
pytest tests/test_api.py

# Run with verbose output
pytest -v
```

### Test Coverage

The test suite includes:

- ✅ Health check endpoint
- ✅ CRUD operations (Create, Read, Update, Delete)
- ✅ Data validation and error handling
- ✅ Pagination functionality
- ✅ Filtering by status and priority
- ✅ 404 error responses
- ✅ Default values and edge cases

## 🔧 Middleware

### Timing Middleware

Tracks request processing time and adds headers:

- `X-Process-Time` - Processing time in seconds
- `X-Request-ID` - Unique request identifier

### Error Handler Middleware

Catches unhandled exceptions and returns consistent error responses:

```json
{
    "detail": "Internal server error"
}
```

### Rate Limiter Middleware

Protects against abuse with IP-based throttling:

- Configurable request limits
- Returns 429 status when exceeded
- Adds rate limit headers to responses

### CORS Middleware

Enables cross-origin requests from frontend applications (configurable via environment variables).

## 📊 Background Tasks

Background tasks run asynchronously without blocking responses:

- 📧 **Email Notifications** - Sent when issues are created, updated, or deleted
- 📈 **Analytics Processing** - Issue data processing for metrics

## 🎯 Project Structure

```text
fastapi-issue-tracker/
├── main.py                      # Application entry point
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
├── pytest.ini                   # Pytest configuration
├── app/
│   ├── __init__.py
│   ├── config.py               # Settings and configuration
│   ├── logger.py               # Logging setup
│   ├── schemas.py              # Pydantic models
│   ├── storage.py              # JSON file operations
│   ├── tasks.py                # Background tasks
│   ├── middleware/
│   │   ├── error_handler.py   # Global error handling
│   │   ├── rate_limiter.py    # Rate limiting
│   │   └── timing.py           # Request timing
│   └── routes/
│       ├── __init__.py
│       └── issues.py           # Issue endpoints
├── tests/
│   ├── __init__.py
│   └── test_api.py             # API tests
├── docs/
│   ├── crash_course.md         # Tutorial documentation
│   └── improvements.md         # Production improvements guide
└── data/
    └── issues.json             # Persistent storage (auto-generated)
```

## 📖 Learning Resources

The `docs/` folder contains comprehensive learning materials:

- **[crash_course.md](docs/crash_course.md)** - Complete FastAPI tutorial covering all core concepts
- **[improvements.md](docs/improvements.md)** - Detailed guide to production improvements

## 🎓 What You'll Learn

By studying this project, you'll understand:

1. **FastAPI Fundamentals**

    - Application setup and configuration
    - Routing and path operations
    - Request/response handling
    - Automatic API documentation

2. **Data Validation**

    - Pydantic models and schemas
    - Type hints and validation
    - Custom field constraints
    - Enum types

3. **Middleware Patterns**

    - Custom middleware creation
    - Request/response interceptors
    - Error handling strategies
    - Cross-cutting concerns

4. **Production Best Practices**

    - Environment configuration
    - Structured logging
    - Background tasks
    - Rate limiting
    - Testing strategies

5. **API Design**
    - RESTful conventions
    - Pagination patterns
    - Filtering and querying
    - Error responses

## 🚀 Next Steps

To extend this project further:

1. **Database Integration** - Replace JSON storage with PostgreSQL/SQLite using SQLAlchemy
2. **Authentication** - Add JWT-based authentication and user management
3. **Caching** - Implement Redis caching for frequently accessed data
4. **Docker** - Containerize the application for easy deployment
5. **CI/CD** - Set up automated testing and deployment pipelines
6. **API Versioning** - Implement more sophisticated versioning strategies
7. **Real-time Features** - Add WebSocket support for real-time updates

## 🤝 Contributing

Contributions are welcome! Feel free to:

- Report bugs
- Suggest new features
- Submit pull requests
- Improve documentation

## 📄 License

MIT

## 🙏 Acknowledgments

This project demonstrates production-ready FastAPI development patterns suitable for learning and real-world applications.
