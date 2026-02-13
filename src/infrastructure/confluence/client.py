"""
Confluence HTTP Client wrapper.

Encapsulates the atlassian-python-api library, providing a clean
interface for HTTP operations against Confluence Cloud.
"""

from __future__ import annotations

from typing import Any, Optional

import structlog
from atlassian import Confluence

from src.core.exceptions import ConfluenceAuthException
from src.infrastructure.config import Settings, get_settings

logger = structlog.get_logger(__name__)


class ConfluenceClient:
    """
    Low-level HTTP client for Confluence Cloud API.
    
    Wraps the atlassian-python-api Confluence client, handling
    authentication and providing typed method signatures.
    """
    
    def __init__(self, settings: Optional[Settings] = None) -> None:
        """
        Initialize the Confluence client with authentication.
        
        Args:
            settings: Optional Settings instance. If not provided,
                      settings are loaded from environment variables.
        
        Raises:
            ConfluenceAuthException: If authentication fails.
        """
        self._settings = settings or get_settings()
        
        try:
            self._client = Confluence(
                url=self._settings.atlassian_url,
                username=self._settings.atlassian_user_email,
                password=self._settings.atlassian_api_token,
                cloud=True,
            )
            
            logger.info(
                "confluence_client_initialized",
                url=self._settings.atlassian_url,
                user=self._settings.atlassian_user_email,
            )
        except Exception as e:
            logger.error("confluence_authentication_failed", error=str(e))
            raise ConfluenceAuthException(
                "Falha ao inicializar cliente Confluence",
                details=str(e)
            ) from e
    
    @property
    def base_url(self) -> str:
        """Get the Confluence base URL."""
        return self._settings.atlassian_url
    
    def get_page_by_title(
        self,
        space: str,
        title: str,
        expand: str = "version",
    ) -> Optional[dict[str, Any]]:
        """
        Find a page by title within a specific space.
        
        Args:
            space: Confluence space key.
            title: Page title to search for.
            expand: Fields to expand in response.
        
        Returns:
            Page data dict if found, None otherwise.
        """
        try:
            page = self._client.get_page_by_title(
                space=space,
                title=title,
                expand=expand,
            )
            return page if page else None
        except Exception as e:
            logger.warning(
                "page_lookup_failed",
                space=space,
                title=title,
                error=str(e),
            )
            return None
    
    def get_page_by_id(
        self,
        page_id: str,
        expand: str = "version",
    ) -> dict[str, Any]:
        """
        Get a page by its ID.
        
        Args:
            page_id: Confluence page ID.
            expand: Fields to expand in response.
        
        Returns:
            Page data dictionary.
        """
        return self._client.get_page_by_id(page_id=page_id, expand=expand)
    
    def create_page(
        self,
        space: str,
        title: str,
        body: str,
        parent_id: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        Create a new page in Confluence.
        
        Args:
            space: Space key.
            title: Page title.
            body: Page content in Storage Format.
            parent_id: Optional parent page ID.
        
        Returns:
            Created page data.
        """
        return self._client.create_page(
            space=space,
            title=title,
            body=body,
            parent_id=parent_id,
            type="page",
            representation="storage",
        )
    
    def update_page(
        self,
        page_id: str,
        title: str,
        body: str,
        version_comment: Optional[str] = None,
    ) -> dict[str, Any]:
        """
        Update an existing page.
        
        Args:
            page_id: Page ID to update.
            title: Page title.
            body: New content in Storage Format.
            version_comment: Optional version comment.
        
        Returns:
            Updated page data.
        """
        kwargs = {
            "page_id": page_id,
            "title": title,
            "body": body,
            "type": "page",
            "representation": "storage",
        }
        
        if version_comment:
            kwargs["version_comment"] = version_comment
        
        return self._client.update_page(**kwargs)
    
    def remove_page(self, page_id: str) -> None:
        """
        Delete a page from Confluence.
        
        Args:
            page_id: Page ID to delete.
        """
        self._client.remove_page(page_id=page_id)
    
    def get_all_spaces(self, limit: int = 50) -> dict[str, Any]:
        """
        Get all available spaces.
        
        Args:
            limit: Maximum number of spaces to return.
        
        Returns:
            Dictionary with 'results' containing space list.
        """
        return self._client.get_all_spaces(limit=limit)
    
    def get_all_pages_from_space(
        self,
        space: str,
        limit: int = 50,
        expand: str = "version",
    ) -> list[dict[str, Any]]:
        """
        Get all pages from a space.
        
        Args:
            space: Space key.
            limit: Maximum number of pages.
            expand: Fields to expand.
        
        Returns:
            List of page dictionaries.
        """
        return self._client.get_all_pages_from_space(
            space=space,
            limit=limit,
            expand=expand,
        )
