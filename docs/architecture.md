# FastAPI Issue Tracker - Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT REQUEST                          │
│                    (HTTP GET/POST/PUT/DELETE)                   │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      UVICORN (ASGI Server)                      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FASTAPI APPLICATION                        │
│                          (main.py)                              │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
        ┌────────────────────┴─────────────────────┐
        │        MIDDLEWARE STACK (Sequential)     │
        ├──────────────────────────────────────────┤
        │  1. Error Handler Middleware             │
        │     └─ Catches unhandled exceptions      │
        │                                          │
        │  2. Rate Limiter Middleware              │
        │     └─ IP-based throttling               │
        │                                          │
        │  3. Timing Middleware                    │
        │     └─ Request timing & ID tracking      │
        │                                          │
        │  4. CORS Middleware                      │
        │     └─ Cross-origin support              │
        └────────────────────┬─────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                         ROUTER                                  │
│                  (app/routes/issues.py)                         │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  GET    /api/v1/health          Health Check           │  │
│  │  GET    /api/v1/issues           Get all issues        │  │
│  │  GET    /api/v1/issues/{id}      Get single issue      │  │
│  │  POST   /api/v1/issues           Create issue          │  │
│  │  PUT    /api/v1/issues/{id}      Update issue          │  │
│  │  DELETE /api/v1/issues/{id}      Delete issue          │  │
│  └─────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
          ┌──────────────────┼──────────────────┐
          │                  │                  │
          ▼                  ▼                  ▼
    ┌─────────┐      ┌─────────────┐    ┌──────────┐
    │ Schemas │      │   Storage   │    │  Logger  │
    │ (Models)│      │  (JSON DB)  │    │          │
    └─────────┘      └─────────────┘    └──────────┘
          │                  │                  │
          │                  │                  │
          ▼                  ▼                  ▼
    ┌─────────┐      ┌─────────────┐    ┌──────────┐
    │Pydantic │      │data/issues  │    │ Console  │
    │Validation│     │   .json     │    │ Output   │
    └─────────┘      └─────────────┘    └──────────┘
                             │
                             ▼
                    ┌────────────────┐
                    │ Background     │
                    │ Tasks Queue    │
                    │                │
                    │ • Email Notif. │
                    │ • Analytics    │
                    └────────────────┘
```

## Request Flow

### 1. Incoming Request

```
Client → UVICORN → FastAPI App
```

### 2. Middleware Processing (Sequential)

```
Request → Error Handler → Rate Limiter → Timing → CORS → Route Handler
```

### 3. Route Handler Processing

```
Route Handler → Validate with Pydantic → Log Action → Execute Logic
```

### 4. Data Operations

```
Load from JSON → Apply Filters/Pagination → Update JSON → Return Response
```

### 5. Background Tasks (Async)

```
Response Sent → Background Tasks Execute (Email, Analytics)
```

### 6. Response Flow

```
Route Handler → Middleware (reverse) → Client
        │
        └─ Headers Added:
           • X-Process-Time
           • X-Request-ID
           • X-RateLimit-Limit
           • X-RateLimit-Remaining
```

## Component Interaction Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  CLIENT                                                         │
│  (Browser/cURL/Postman)                                        │
│                                                                 │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 │ HTTP Request
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│  FASTAPI APPLICATION                                            │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Configuration (app/config.py)                           │  │
│  │  • Environment variables                                 │  │
│  │  • Pydantic Settings                                     │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Middleware Layer                                        │  │
│  │  ┌────────────┐  ┌────────────┐  ┌────────────┐        │  │
│  │  │ Error      │→ │ Rate       │→ │ Timing     │        │  │
│  │  │ Handler    │  │ Limiter    │  │ & Tracking │        │  │
│  │  └────────────┘  └────────────┘  └────────────┘        │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Route Handlers (app/routes/issues.py)                  │  │
│  │  • GET /issues    (Pagination + Filtering)              │  │
│  │  • POST /issues   (Create + Background Tasks)           │  │
│  │  • PUT /issues    (Update + Background Tasks)           │  │
│  │  • DELETE /issues (Delete + Background Tasks)           │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌─────────┐ │
│  │  Schemas   │  │  Storage   │  │   Logger   │  │  Tasks  │ │
│  │ (Pydantic) │  │   (JSON)   │  │  (Logging) │  │  (Async)│ │
│  └────────────┘  └────────────┘  └────────────┘  └─────────┘ │
│                                                                 │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 │ HTTP Response + Headers
                 │
                 ▼
┌─────────────────────────────────────────────────────────────────┐
│  CLIENT                                                         │
│  (Receives Response + Headers)                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow for Create Issue

```
┌──────────────┐
│   Client     │
│  POST /api/  │
│  v1/issues   │
└──────┬───────┘
       │
       │ JSON Payload
       │ {
       │   "title": "...",
       │   "description": "...",
       │   "priority": "high"
       │ }
       │
       ▼
┌─────────────────────┐
│  Middleware Stack   │
│  • Rate Limit Check │
│  • Request Timing   │
└─────────┬───────────┘
          │
          ▼
┌──────────────────────┐
│  Pydantic Schema     │
│  IssueCreate         │
│  • Validate title    │
│  • Validate desc     │
│  • Validate priority │
└─────────┬────────────┘
          │
          │ ✓ Valid
          ▼
┌──────────────────────┐
│  Route Handler       │
│  create_issue()      │
│  • Generate UUID     │
│  • Set status="open" │
│  • Log action        │
└─────────┬────────────┘
          │
          ▼
┌──────────────────────┐
│  Storage             │
│  save_data()         │
│  • Load existing     │
│  • Append new issue  │
│  • Write to JSON     │
└─────────┬────────────┘
          │
          ├──────────────────────┐
          │                      │
          ▼                      ▼
┌──────────────────┐   ┌────────────────────┐
│  Return 201      │   │  Background Tasks  │
│  with IssueOut   │   │  • Send email      │
│  response        │   │  • Process analytics│
└──────────────────┘   └────────────────────┘
```

## Middleware Execution Order

### Request Journey (Inbound)

```
1. Request arrives
   ↓
2. Error Handler Middleware (enters)
   ↓
3. Rate Limiter Middleware (enters)
   ↓
4. Timing Middleware (enters)
   ↓
5. CORS Middleware (enters)
   ↓
6. Route Handler executes
```

### Response Journey (Outbound)

```
6. Route Handler returns
   ↓
5. CORS Middleware (exits - adds CORS headers)
   ↓
4. Timing Middleware (exits - adds X-Process-Time, X-Request-ID)
   ↓
3. Rate Limiter Middleware (exits - adds rate limit headers)
   ↓
2. Error Handler Middleware (exits - catches any errors)
   ↓
1. Response sent to client
```

## File Structure Map

```
fastapi-issue-tracker/
│
├── main.py                         ← Entry point, app initialization
│
├── app/
│   ├── config.py                   ← Settings & environment config
│   ├── logger.py                   ← Logging configuration
│   ├── schemas.py                  ← Pydantic models
│   ├── storage.py                  ← JSON file operations
│   ├── tasks.py                    ← Background tasks
│   │
│   ├── middleware/
│   │   ├── error_handler.py        ← Global error handling
│   │   ├── rate_limiter.py         ← Rate limiting logic
│   │   └── timing.py               ← Request timing & tracking
│   │
│   └── routes/
│       └── issues.py               ← Issue CRUD endpoints
│
├── tests/
│   └── test_api.py                 ← Comprehensive test suite
│
├── data/
│   └── issues.json                 ← Persistent storage (auto-created)
│
└── docs/
    ├── crash_course.md             ← Full tutorial
    └── improvements.md             ← Production improvements guide
```

## Technology Stack

```
┌─────────────────────────────────────────────────────────┐
│                    Technology Stack                     │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Web Framework:       FastAPI 0.128.0                  │
│  ASGI Server:         Uvicorn                          │
│  Validation:          Pydantic 2.x                     │
│  Configuration:       Pydantic Settings                │
│  Testing:             Pytest + TestClient              │
│  Storage:             JSON (File-based)                │
│  Logging:             Python logging module            │
│  HTTP Client:         httpx (for testing)             │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

## Key Design Patterns

1. **Middleware Pattern** - Cross-cutting concerns (logging, rate limiting, timing)
2. **Repository Pattern** - Data access abstraction (storage.py)
3. **Schema Pattern** - Request/response validation (Pydantic models)
4. **Background Tasks Pattern** - Async operations without blocking
5. **Dependency Injection** - Settings and logger injection
6. **Router Pattern** - Modular route organization

## Scalability Considerations

### Current Implementation (Small Scale)

-   ✅ JSON file storage
-   ✅ In-memory rate limiting
-   ✅ File-based logging

### Future Enhancements (Large Scale)

-   🔄 PostgreSQL/MongoDB database
-   🔄 Redis for rate limiting
-   🔄 Celery for background tasks
-   🔄 Centralized logging (ELK stack)
-   🔄 Horizontal scaling with load balancer
-   🔄 Caching layer

---

This architecture provides a solid foundation for learning FastAPI while following production-ready patterns!
