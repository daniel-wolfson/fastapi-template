from fastapi import Request, status
from fastapi.responses import JSONResponse

from app.core.logger import logger


async def error_handler_middleware(request: Request, call_next):
    """
    Global error handler middleware.
    Catches all unhandled exceptions and returns a clean error response.
    """
    try:
        response = await call_next(request)
        return response
    except Exception as exc:
        logger.error(f"Unhandled error: {exc}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error"}
        )
