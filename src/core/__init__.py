"""
Core module - Cross-cutting concerns for confluence-bridge-mcp.

Contains exceptions, decorators, and shared types used across all layers.
"""

from src.core.exceptions import (
    McpBaseException,
    ConfigurationException,
    ConfluenceAuthException,
    ConfluenceResourceException,
    ConfluencePermissionException,
    ContentConversionException,
    PageOperationException,
)
from src.core.decorators import safe_execution, format_exception_for_user

__all__ = [
    "McpBaseException",
    "ConfigurationException",
    "ConfluenceAuthException",
    "ConfluenceResourceException",
    "ConfluencePermissionException",
    "ContentConversionException",
    "PageOperationException",
    "safe_execution",
    "format_exception_for_user",
]
