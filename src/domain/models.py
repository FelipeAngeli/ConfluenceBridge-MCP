"""
Domain Models for confluence-bridge-mcp.

Este módulo contém os DTOs (Data Transfer Objects) usados
para transferir dados entre as camadas da aplicação.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class PageResult(BaseModel):
    """Result model for page operations."""
    
    page_id: str = Field(..., description="Confluence page ID")
    title: str = Field(..., description="Page title")
    space_key: str = Field(..., description="Space key where page resides")
    url: str = Field(..., description="Full URL to the page")
    version: int = Field(..., description="Current page version number")
    operation: str = Field(..., description="Operation performed: 'created' or 'updated'")


class SpaceInfo(BaseModel):
    """Model for Confluence space information."""
    
    key: str = Field(..., description="Space key")
    name: str = Field(..., description="Space display name")
    type: str = Field(..., description="Space type (global, personal)")


class PageContent(BaseModel):
    """Model for page content retrieval."""
    
    id: str = Field(..., description="Page ID")
    title: str = Field(..., description="Page title")
    content: str = Field(..., description="Page content in storage format")
    version: int = Field(..., description="Current version number")
