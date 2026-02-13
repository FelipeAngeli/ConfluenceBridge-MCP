"""
Page Service - Business Logic for page operations.

Contains the core business logic for Confluence page operations,
including the upsert (publish) logic.
"""

from __future__ import annotations

from typing import Optional

import structlog

from src.core.exceptions import ConfluenceResourceException
from src.domain.interfaces import IConfluenceRepository, IMarkdownConverter
from src.domain.models import PageContent, PageResult, SpaceInfo

logger = structlog.get_logger(__name__)


class PageService:
    """
    Service class for Confluence page operations.
    
    Encapsulates business logic for page management, including
    upsert (update or insert) logic for publishing documentation.
    
    This service depends on abstractions (interfaces) rather than
    concrete implementations, following the Dependency Inversion Principle.
    """
    
    def __init__(
        self,
        repository: IConfluenceRepository,
        markdown_converter: IMarkdownConverter,
    ) -> None:
        """
        Initialize PageService with dependencies.
        
        Args:
            repository: Repository for Confluence operations.
            markdown_converter: Converter for Markdown to Storage Format.
        """
        self._repository = repository
        self._converter = markdown_converter
    
    def create_page(
        self,
        space: str,
        title: str,
        content: str,
        parent_id: Optional[str] = None,
    ) -> PageResult:
        """
        Create a new Confluence page.
        
        Args:
            space: Space key.
            title: Page title.
            content: Page content in Markdown.
            parent_id: Optional parent page ID.
            
        Returns:
            PageResult with created page details.
        """
        logger.info("create_page_request", space=space, title=title)
        storage_body = self._converter.convert(content)
        return self._repository.create_page(space, title, storage_body, parent_id)
    
    def update_page(
        self,
        page_id: str,
        title: str,
        content: str,
        version_comment: Optional[str] = None,
    ) -> PageResult:
        """
        Update an existing Confluence page.
        
        Args:
            page_id: ID of the page to update.
            title: New or existing page title.
            content: New page content in Markdown.
            version_comment: Optional comment for version history.
            
        Returns:
            PageResult with updated page details.
        """
        logger.info("update_page_request", page_id=page_id, title=title)
        
        page_info = self._repository.get_page_by_id(page_id, expand="space,version")
        space_key = page_info.get("space", {}).get("key")
        current_version = page_info.get("version", {}).get("number", 1)
        
        storage_body = self._converter.convert(content)
        
        return self._repository.update_page(
            page_id=page_id,
            title=title,
            body=storage_body,
            current_version=current_version,
            space=space_key,
            version_comment=version_comment,
        )
    
    def publish_page(
        self,
        space: str,
        title: str,
        content: str,
        parent_id: Optional[str] = None,
    ) -> PageResult:
        """
        Publish a page to Confluence using Upsert logic.
        
        This method implements "Update or Insert" behavior:
        - If a page with the given title exists in the space: UPDATE it
        - If no page exists with that title: CREATE a new page
        
        Args:
            space: Confluence space key (e.g., "DEV", "DOCS").
            title: Page title. Used as unique identifier within the space.
            content: Page content in Markdown format.
            parent_id: Optional parent page ID for creating page hierarchy.
        
        Returns:
            PageResult containing page details and operation performed.
        """
        logger.info(
            "publish_page_started",
            space=space,
            title=title,
            content_length=len(content),
        )
        
        storage_body = self._converter.convert(content)
        existing_page = self._repository.get_page_by_title(space=space, title=title)
        
        if existing_page:
            current_version = existing_page.get("version", {}).get("number", 1)
            
            logger.info(
                "page_exists_updating",
                page_id=existing_page["id"],
                current_version=current_version,
            )
            
            return self._repository.update_page(
                page_id=existing_page["id"],
                title=title,
                body=storage_body,
                current_version=current_version,
                space=space,
            )
        else:
            logger.info("page_not_found_creating", space=space, title=title)
            
            return self._repository.create_page(
                space=space,
                title=title,
                body=storage_body,
                parent_id=parent_id,
            )
    
    def get_page_content(self, page_id: str) -> PageContent:
        """
        Retrieve page content by ID.
        
        Args:
            page_id: Confluence page ID.
        
        Returns:
            PageContent with page title, content, and metadata.
        """
        try:
            page = self._repository.get_page_by_id(
                page_id=page_id,
                expand="body.storage,version",
            )
            return PageContent(
                id=page["id"],
                title=page["title"],
                content=page.get("body", {}).get("storage", {}).get("value", ""),
                version=page.get("version", {}).get("number", 1),
            )
        except Exception as e:
            logger.error("get_page_content_failed", page_id=page_id, error=str(e))
            raise ConfluenceResourceException("page", page_id) from e
    
    def delete_page(self, page_id: str) -> bool:
        """
        Delete a Confluence page.
        
        Args:
            page_id: ID of the page to delete.
        
        Returns:
            True if deletion was successful.
        """
        return self._repository.delete_page(page_id)
    
    def get_spaces(self, limit: int = 50) -> list[SpaceInfo]:
        """
        List available Confluence spaces.
        
        Args:
            limit: Maximum number of spaces to return.
        
        Returns:
            List of SpaceInfo objects.
        """
        return self._repository.get_spaces(limit=limit)
    
    def get_pages_in_space(self, space_key: str, limit: int = 50) -> list[PageContent]:
        """
        List pages in a specific Confluence space.
        
        Args:
            space_key: The space key to list pages from.
            limit: Maximum number of pages to return.
        
        Returns:
            List of PageContent objects.
        """
        return self._repository.get_pages_in_space(space_key, limit=limit)
