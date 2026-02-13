"""
Confluence Repository implementation.

Implements IConfluenceRepository interface, translating between
domain models and the low-level Confluence client.
"""

from __future__ import annotations

from typing import Optional

import structlog

from src.core.exceptions import (
    ConfluencePermissionException,
    ConfluenceResourceException,
    PageOperationException,
)
from src.domain.interfaces import IConfluenceRepository
from src.domain.models import PageContent, PageResult, SpaceInfo
from src.infrastructure.confluence.client import ConfluenceClient
from src.infrastructure.config import Settings

logger = structlog.get_logger(__name__)


class ConfluenceRepository(IConfluenceRepository):
    """
    Repository implementation for Confluence operations.
    
    Translates between domain models and the Confluence HTTP client,
    handling error mapping and response transformation.
    """
    
    def __init__(self, client: Optional[ConfluenceClient] = None, settings: Optional[Settings] = None) -> None:
        """
        Initialize the repository.
        
        Args:
            client: Optional ConfluenceClient. If not provided, one is created.
            settings: Optional Settings for client initialization.
        """
        self._client = client or ConfluenceClient(settings)
    
    def get_page_by_title(self, space: str, title: str) -> Optional[dict]:
        """Find a page by title within a specific space."""
        return self._client.get_page_by_title(space=space, title=title)
    
    def get_page_by_id(self, page_id: str, expand: str = "version") -> dict:
        """Get a page by its ID."""
        try:
            return self._client.get_page_by_id(page_id=page_id, expand=expand)
        except Exception as e:
            logger.error("get_page_by_id_failed", page_id=page_id, error=str(e))
            raise ConfluenceResourceException("page", page_id) from e
    
    def create_page(
        self,
        space: str,
        title: str,
        body: str,
        parent_id: Optional[str] = None,
    ) -> PageResult:
        """Create a new page in Confluence."""
        try:
            result = self._client.create_page(
                space=space,
                title=title,
                body=body,
                parent_id=parent_id,
            )
            
            page_url = f"{self._client.base_url}/wiki/spaces/{space}/pages/{result['id']}"
            
            logger.info(
                "page_created",
                page_id=result["id"],
                title=title,
                space=space,
                url=page_url,
            )
            
            return PageResult(
                page_id=result["id"],
                title=title,
                space_key=space,
                url=page_url,
                version=1,
                operation="created",
            )
            
        except Exception as e:
            error_str = str(e).lower()
            
            if "space" in error_str and ("not found" in error_str or "does not exist" in error_str):
                raise ConfluenceResourceException("space", space) from e
            
            if "permission" in error_str or "forbidden" in error_str:
                raise ConfluencePermissionException(space, "criar páginas em") from e
            
            logger.error(
                "page_creation_failed",
                space=space,
                title=title,
                error=str(e),
            )
            raise PageOperationException("create", title, details=str(e)) from e
    
    def update_page(
        self,
        page_id: str,
        title: str,
        body: str,
        current_version: int,
        space: str,
        version_comment: Optional[str] = None,
    ) -> PageResult:
        """Update an existing page."""
        try:
            result = self._client.update_page(
                page_id=page_id,
                title=title,
                body=body,
                version_comment=version_comment,
            )
            
            new_version = result.get("version", {}).get("number", current_version + 1)
            page_url = f"{self._client.base_url}/wiki/spaces/{space}/pages/{page_id}"
            
            logger.info(
                "page_updated",
                page_id=page_id,
                title=title,
                space=space,
                old_version=current_version,
                new_version=new_version,
                url=page_url,
            )
            
            return PageResult(
                page_id=page_id,
                title=title,
                space_key=space,
                url=page_url,
                version=new_version,
                operation="updated",
            )
            
        except Exception as e:
            error_str = str(e).lower()
            
            if "permission" in error_str or "forbidden" in error_str:
                raise ConfluencePermissionException(space, "atualizar páginas em") from e
            
            logger.error(
                "page_update_failed",
                page_id=page_id,
                title=title,
                error=str(e),
            )
            raise PageOperationException("update", title, details=str(e)) from e
    
    def delete_page(self, page_id: str) -> bool:
        """Remove a page from Confluence."""
        try:
            self._client.remove_page(page_id=page_id)
            logger.info("page_deleted", page_id=page_id)
            return True
        except Exception as e:
            error_str = str(e).lower()
            
            if "not found" in error_str:
                raise ConfluenceResourceException("page", page_id) from e
            
            logger.error("page_deletion_failed", page_id=page_id, error=str(e))
            raise PageOperationException("delete", f"page {page_id}", details=str(e)) from e
    
    def get_spaces(self, limit: int = 50) -> list[SpaceInfo]:
        """List available spaces."""
        try:
            spaces = self._client.get_all_spaces(limit=limit)
            return [
                SpaceInfo(
                    key=s.get("key", ""),
                    name=s.get("name", ""),
                    type=s.get("type", "global"),
                )
                for s in spaces.get("results", [])
            ]
        except Exception as e:
            logger.error("get_spaces_failed", error=str(e))
            raise PageOperationException("list", "spaces", details=str(e)) from e
    
    def get_pages_in_space(self, space_key: str, limit: int = 50) -> list[PageContent]:
        """List pages in a space."""
        try:
            pages = self._client.get_all_pages_from_space(
                space=space_key,
                limit=limit,
            )
            return [
                PageContent(
                    id=p.get("id", ""),
                    title=p.get("title", ""),
                    content="",
                    version=p.get("version", {}).get("number", 1),
                )
                for p in pages
            ]
        except Exception as e:
            logger.error("get_pages_in_space_failed", space_key=space_key, error=str(e))
            raise PageOperationException("list", f"pages in {space_key}", details=str(e)) from e
