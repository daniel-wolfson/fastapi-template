import time
import uuid
from fastapi import Request

async def timing_middleware(request: Request, call_next):
    """Timing middleware to measure request processing time and add headers."""
    request_id = str(uuid.uuid4())
    start = time.perf_counter()
    response = await call_next(request)
    process_time = time.perf_counter() - start
    response.headers["X-Process-Time"] = f"{process_time:.4f}s"
    response.headers["X-Request-ID"] = request_id
    return response
