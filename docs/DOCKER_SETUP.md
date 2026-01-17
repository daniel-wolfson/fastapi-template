# FastAPI Issue Tracker - Docker PostgreSQL Setup

## 🚀 Quick Start

### 1. Start PostgreSQL with Docker

```powershell
# Start PostgreSQL container with seed data
docker-compose up -d

# Check container status
docker ps

# View logs
docker-compose logs -f postgres
```

### 2. Install Dependencies

```powershell
# Install Python dependencies including asyncpg
pip install -r requirements.txt
```

### 3. Configure Environment

```powershell
# Copy example env file
copy .env.example .env

# Edit .env if needed (default settings work with docker-compose)
```

### 4. Run Application

```powershell
# Start FastAPI server
fastapi dev main.py

# Or use uvicorn directly
uvicorn main:app --reload
```

### 5. Test the API

```powershell
# Health check (shows database status)
curl http://localhost:8000/api/v1/health

# Get all issues (from PostgreSQL)
curl http://localhost:8000/api/v1/issues

# Create new issue
curl -X POST http://localhost:8000/api/v1/issues `
  -H "Content-Type: application/json" `
  -d '{"title": "Test Issue", "description": "Testing PostgreSQL", "priority": "high"}'
```

---

## 🐳 Docker Commands

### Container Management

```powershell
# Start container
docker-compose up -d

# Stop container
docker-compose stop

# Restart container
docker-compose restart

# Stop and remove container + volumes
docker-compose down -v

# View container logs
docker-compose logs postgres
docker-compose logs -f postgres  # Follow logs
```

### Database Access

```powershell
# Connect to PostgreSQL using psql
docker exec -it fastapi-issue-tracker-db psql -U fastapi_user -d issue_tracker

# View issues in database
docker exec -it fastapi-issue-tracker-db psql -U fastapi_user -d issue_tracker -c "SELECT * FROM issues;"

# Count issues
docker exec -it fastapi-issue-tracker-db psql -U fastapi_user -d issue_tracker -c "SELECT COUNT(*) FROM issues;"
```

### Database Backup & Restore

```powershell
# Backup database
docker exec fastapi-issue-tracker-db pg_dump -U fastapi_user issue_tracker > backup.sql

# Restore database
Get-Content backup.sql | docker exec -i fastapi-issue-tracker-db psql -U fastapi_user issue_tracker
```

---

## 📊 Database Schema

The database is automatically initialized with the following schema:

```sql
CREATE TABLE issues (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    priority VARCHAR(50) CHECK (priority IN ('low', 'medium', 'high')),
    status VARCHAR(50) CHECK (status IN ('open', 'in_progress', 'closed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
```

**Seed Data:** 8 sample issues are automatically created on first start.

---

## ⚙️ Configuration Options

### Using PostgreSQL (Default)

```env
USE_DATABASE=True
DATABASE_URL=postgresql+asyncpg://fastapi_user:fastapi_password@localhost:5432/issue_tracker
```

### Using File Storage (Fallback)

```env
USE_DATABASE=False
DATA_DIR=data
```

The application automatically falls back to file storage if database connection fails.

---

## 🔧 Troubleshooting

### Port 5432 Already in Use

```powershell
# Check what's using port 5432
netstat -ano | findstr :5432

# Change port in docker-compose.yml
ports:
  - "5433:5432"  # Use different host port

# Update DATABASE_URL in .env
DATABASE_URL=postgresql+asyncpg://fastapi_user:fastapi_password@localhost:5433/issue_tracker
```

### Container Won't Start

```powershell
# View detailed logs
docker-compose logs postgres

# Remove and recreate
docker-compose down -v
docker-compose up -d
```

### Connection Refused

```powershell
# Wait for PostgreSQL to be ready
docker-compose ps

# Check health status
docker inspect fastapi-issue-tracker-db | Select-String -Pattern "Health"

# Test connection manually
docker exec -it fastapi-issue-tracker-db pg_isready -U fastapi_user
```

### Reset Database

```powershell
# Stop and remove everything
docker-compose down -v

# Start fresh (seed data will be reloaded)
docker-compose up -d
```

---

## 📝 Environment Variables

| Variable          | Description                                      | Default                    |
| ----------------- | ------------------------------------------------ | -------------------------- |
| `DATABASE_URL`    | PostgreSQL connection string                     | `postgresql+asyncpg://...` |
| `USE_DATABASE`    | Enable PostgreSQL (True) or file storage (False) | `True`                     |
| `DB_POOL_SIZE`    | Max connections in pool                          | `10`                       |
| `DB_MAX_OVERFLOW` | Additional connections allowed                   | `20`                       |

---

## 🎯 Testing

```powershell
# Run all tests
pytest -v

# Run with coverage
pytest --cov=app --cov-report=html

# Test specific endpoint
pytest tests/test_api.py::test_create_issue -v
```

---

## 📚 Additional Resources

-   **Docker Compose Docs:** https://docs.docker.com/compose/
-   **PostgreSQL Docs:** https://www.postgresql.org/docs/
-   **asyncpg Docs:** https://magicstack.github.io/asyncpg/
-   **FastAPI Docs:** https://fastapi.tiangolo.com/
