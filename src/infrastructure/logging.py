"""
Logging configuration for confluence-bridge-mcp.

Configures structlog for structured, human-readable logging.
"""

from __future__ import annotations

import logging
import sys

import structlog

from src.infrastructure.config import get_settings


def configure_logging() -> None:
    """
    Configure structured logging for the application.
    
    Uses structlog with console renderer for development-friendly output.
    Log level is determined by the LOG_LEVEL environment variable.
    """
    settings = get_settings()
    log_level = getattr(logging, settings.log_level, logging.INFO)
    
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="%Y-%m-%d %H:%M:%S"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.dev.ConsoleRenderer(colors=True),
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    
    logging.basicConfig(
        format="%(message)s",
        level=log_level,
        stream=sys.stderr,
    )
