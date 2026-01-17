# Quick Start Guide

This guide will help you get the FastAPI Issue Tracker up and running in minutes.

## Prerequisites

-   Python 3.9 or higher
-   pip package manager
-   Virtual environment (recommended)

## Installation Steps

### 1. Navigate to Project Directory

```bash
cd d:\Projects\Python\fastapi-issue-tracker
```

### 2. Activate Virtual Environment

If you already have a virtual environment:

```bash
# Windows
.\.venv\Scripts\activate

# MacOS/Linux
source .venv/bin/activate
```

If you don't have a virtual environment, create one:

```bash
python -m venv .venv
.\.venv\Scripts\activate  # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:

-   fastapi - The FastAPI framework
-   pydantic-settings - Environment configuration management
-   pytest - Testing framework
-   pytest-cov - Code coverage for tests
-   uvicorn - ASGI server
-   And other essential dependencies

**Note for Windows users:** The requirements.txt has been optimized for Windows compatibility. Some Linux-specific packages (like `uvloop`) are excluded.

### 3b. Install FastAPI CLI Tools

For the `fastapi dev` command to work, install FastAPI with standard extras:

```bash
pip install "fastapi[standard]"
```

This adds development tools like:

-   fastapi-cli - The `fastapi` command
-   watchfiles - Auto-reload on file changes
-   Development utilities

### 4. Set Up Environment (Optional)

```bash
# Copy the example environment file
copy .env.example .env

# Edit .env if you want to customize settings
# Default settings work fine for development
```

### 5. Run the Application

1. **Regular start server**:

```bash
fastapi dev main.py
```

2. **special full restart server**:

```bash
taskkill /f /im python.exe >nul 2>&1
timeout /t 3 >nul ;& fastapi dev main.py
```

You should see output like:

```
INFO:     Will watch for changes in these directories: ['D:\\Projects\\Python\\fastapi-issue-tracker']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using WatchFiles
INFO:     Started server process [67890]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### 6. Test the API

Open your browser and visit:

1. **Interactive API Docs**: http://localhost:8000/docs
2. **Health Check**: http://localhost:8000/api/v1/health
3. **Alternative Docs**: http://localhost:8000/redoc

## Testing the API with curl

### Health Check

```bash
curl http://localhost:8000/api/v1/health
```

### Create an Issue

```bash
curl -X POST http://localhost:8000/api/v1/issues \
  -H "Content-Type: application/json" \
  -d "{\"title\": \"Test Issue\", \"description\": \"This is a test\", \"priority\": \"high\"}"
```

### Get All Issues

```bash
curl http://localhost:8000/api/v1/issues
```

### Get Issues with Pagination

```bash
curl "http://localhost:8000/api/v1/issues?page=1&limit=10"
```

### Filter by Status

```bash
curl "http://localhost:8000/api/v1/issues?status_filter=open"
```

## Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=app

# Run specific test file
pytest tests/test_api.py
```

## Common Issues

### Issue: "Module not found" error

**Solution**: Make sure your virtual environment is activated and dependencies are installed:

```bash
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### Issue: Port 8000 already in use

**Solution**: Either:

1. Stop the process using port 8000
2. Or use a different port:

```bash
uvicorn main:app --reload --port 8001
```

### Issue: Import errors

**Solution**: Make sure you're running from the project root directory:

```bash
cd d:\Projects\Python\fastapi-issue-tracker
python -m pytest  # or
fastapi dev main.py
```

## What's Next?

1. **Explore the API Docs**: Visit http://localhost:8000/docs and try out different endpoints
2. **Read the Tutorial**: Check out [docs/crash_course.md](docs/crash_course.md)
3. **Learn About Improvements**: Review [docs/improvements.md](docs/improvements.md)
4. **Run the Tests**: Execute `pytest` to see all tests passing
5. **Customize Configuration**: Edit `.env` to change app settings
6. **Add Your Features**: Extend the API with your own endpoints

## Development Workflow

1. Make changes to your code
2. The server automatically reloads (hot-reload enabled)
3. Test your changes via Swagger UI or curl
4. Write tests for new features in `tests/`
5. Run `pytest` to verify everything works
6. Check logs in the console for debugging

## Production Deployment

For production deployment:

1. Set `DEBUG=False` in your `.env` file
2. Generate a secure `SECRET_KEY`
3. Configure `CORS_ORIGINS` to your frontend domain
4. Adjust rate limiting settings if needed
5. Use a production ASGI server (already using uvicorn)
6. Set up proper logging to files or a logging service

## Support

If you encounter issues:

1. Check the [README.md](README.md) for detailed documentation
2. Review the tutorial in [docs/crash_course.md](docs/crash_course.md)
3. Look at the improvements guide in [docs/improvements.md](docs/improvements.md)
4. Check the test files in `tests/` for usage examples

Happy coding! 🚀
