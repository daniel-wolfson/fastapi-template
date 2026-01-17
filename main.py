from datetime import datetime, timezone
import asyncpg
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.api import api_router
from app.api.v1.dependencies import set_db_pool
from app.middleware.timing import timing_middleware
from app.middleware.error_handler import error_handler_middleware
from app.middleware.rate_limiter import rate_limit_middleware
from app.core.config import settings
from app.core.logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events.
    Handles database connection pool lifecycle.
    """
    # Startup: Initialize database pool
    db_pool = None
    if settings.use_database:
        try:
            logger.info("Connecting to PostgreSQL database...")
            db_pool = await asyncpg.create_pool(
                settings.database_url.replace("postgresql+asyncpg://", "postgresql://"),
                min_size=5,
                max_size=settings.db_pool_size,
            )
            set_db_pool(db_pool)
            logger.info("✅ Database connection pool established")
        except Exception as e:
            logger.error(f"❌ Failed to connect to database: {e}")
            logger.warning("⚠️  Falling back to file storage")
            settings.use_database = False
    else:
        logger.info("Using file storage (database disabled)")
    
    yield
    
    # Shutdown: Close database pool
    if db_pool:
        await db_pool.close()
        logger.info("Database connection pool closed")


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="A mini production-style API built with FastAPI and PostgreSQL",
    debug=settings.debug,
    lifespan=lifespan
)

# Add middleware (order matters - first added is outermost)
app.middleware("http")(error_handler_middleware)
app.middleware("http")(rate_limit_middleware)
app.middleware("http")(timing_middleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/v1/health")
async def health_check():
    """
    Health check endpoint.
    Returns the status, database status, and current timestamp.
    """
    logger.info("Health check called")
    return {
        "status": "ok",
        "version": "0.1.0",
        "database": "postgresql" if settings.use_database else "file_storage",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


app.include_router(api_router)

logger.info(f"Application started - {settings.app_name} v0.1.0")

