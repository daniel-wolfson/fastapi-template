"""Centralized logging configuration"""
import logging
import sys
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path
from app.core.config import settings

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format=settings.log_format,
    handlers=[logging.StreamHandler(sys.stdout)]
)

if settings.log_file_enabled:
    # Ensure logs directory exists
    log_dir = Path(settings.log_dir)
    log_dir.mkdir(exist_ok=True)
    
    # Rotating file handler — one file per day, e.g. logs/issue_tracker.2026-07-04.log
    file_handler = TimedRotatingFileHandler(
        suffix=settings.log_file_suffix,
        filename=log_dir / f"{settings.app_name}.log",
        interval=settings.interval, # every `interval` days
        backupCount=30,             # keep last 30 days
        when="midnight",            # rotate at midnight
        encoding="utf-8",
        utc=False,
    )
    file_handler.setFormatter(logging.Formatter(settings.log_format))
    logging.getLogger().addHandler(file_handler)

logger = logging.getLogger("issue_tracker")
