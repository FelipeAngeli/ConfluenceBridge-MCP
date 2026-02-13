"""
confluence-bridge-mcp - MCP Server for Confluence Cloud Integration.

This package provides a Model Context Protocol (MCP) server that enables
AI assistants to write and update technical documentation directly in
Confluence Cloud.

Architecture:
    - core/: Cross-cutting concerns (exceptions, decorators)
    - domain/: Business logic (models, interfaces, services)
    - infrastructure/: External dependencies (config, clients, converters)
    - presentation/: MCP server and tools
"""

# Core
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

# Domain
from src.domain.models import PageResult, SpaceInfo, PageContent
from src.domain.services.page_service import PageService

# Infrastructure
from src.infrastructure.config import Settings, get_settings, validate_config_on_startup
from src.infrastructure.markdown_converter import MarkdownConverter
from src.infrastructure.confluence.repository import ConfluenceRepository

# Presentation
from src.presentation.server import mcp, main

# Backwards compatibility aliases
McpError = McpBaseException
ConfluenceBridgeError = McpBaseException
ConfigurationError = ConfigurationException
AuthenticationError = ConfluenceAuthException
ConfluenceAuthError = ConfluenceAuthException
SpaceNotFoundError = ConfluenceResourceException
ConfluenceSpaceNotFoundError = ConfluenceResourceException
PageNotFoundError = ConfluenceResourceException
ConfluencePermissionError = ConfluencePermissionException
MarkdownConversionError = ContentConversionException
PageOperationError = PageOperationException
handle_mcp_errors = safe_execution
format_error_for_user = format_exception_for_user

# Legacy ConfluenceService compatibility
class ConfluenceService:
    """
    Legacy compatibility wrapper for ConfluenceService.

    Deprecated: Use PageService with dependency injection instead.
    """
    def __init__(self, settings=None):
        from src.infrastructure.config import Settings
        repository = ConfluenceRepository(settings=settings)
        converter = MarkdownConverter()
        self._service = PageService(repository, converter)

    def create_page(self, space, title, content, parent_id=None):
        return self._service.create_page(space, title, content, parent_id)

    def update_page(self, page_id, title, content, version_comment=None):
        return self._service.update_page(page_id, title, content, version_comment)

    def publish_page(self, space, title, content, parent_id=None):
        return self._service.publish_page(space, title, content, parent_id)

    def get_page_content(self, page_id):
        return self._service.get_page_content(page_id)

    def delete_page(self, page_id):
        return self._service.delete_page(page_id)

    def get_spaces(self, limit=50):
        return self._service.get_spaces(limit)

    def get_pages_in_space(self, space_key, limit=50):
        return self._service.get_pages_in_space(space_key, limit)

__version__ = "2.0.0"
__all__ = [
    # Core - Exceptions
    "McpBaseException",
    "ConfigurationException",
    "ConfluenceAuthException",
    "ConfluenceResourceException",
    "ConfluencePermissionException",
    "ContentConversionException",
    "PageOperationException",
    # Core - Decorators
    "safe_execution",
    "format_exception_for_user",
    # Domain - Models
    "PageResult",
    "SpaceInfo",
    "PageContent",
    # Domain - Services
    "PageService",
    # Infrastructure
    "Settings",
    "get_settings",
    "validate_config_on_startup",
    "MarkdownConverter",
    "ConfluenceRepository",
    # Presentation
    "mcp",
    "main",
    # Legacy compatibility
    "ConfluenceService",
    "McpError",
    "ConfluenceBridgeError",
    "ConfigurationError",
    "AuthenticationError",
    "ConfluenceAuthError",
    "SpaceNotFoundError",
    "ConfluenceSpaceNotFoundError",
    "PageNotFoundError",
    "ConfluencePermissionError",
    "MarkdownConversionError",
    "PageOperationError",
    "handle_mcp_errors",
    "format_error_for_user",
]
