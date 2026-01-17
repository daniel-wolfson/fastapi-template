import uuid
from collections import defaultdict
from datetime import datetime, timedelta

from fastapi import Request, HTTPException, status

from app.core.config import settings
from app.core.logger import logger

# Simple in-memory rate limiter (use Redis in production)
request_counts = defaultdict(list)


async def rate_limit_middleware(request: Request, call_next):
    """
    Rate limiting middleware.
    Limits requests per IP address to prevent abuse.
    """
    client_ip = request.client.host
    now = datetime.now()
    
    # Clean old requests outside the time window
    window_size = timedelta(seconds=settings.rate_limit_window_seconds)
    request_counts[client_ip] = [
        req_time for req_time in request_counts[client_ip]
        if now - req_time < window_size
    ]
    
    # Check if limit exceeded
    if len(request_counts[client_ip]) >= settings.rate_limit_requests:
        logger.warning(f"Rate limit exceeded for IP: {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Please try again later."
        )
    
    # Add current request timestamp
    request_counts[client_ip].append(now)
    
    response = await call_next(request)
    
    # Add rate limit headers
    response.headers["X-RateLimit-Limit"] = str(settings.rate_limit_requests)
    response.headers["X-RateLimit-Remaining"] = str(
        settings.rate_limit_requests - len(request_counts[client_ip])
    )
    
    return response
