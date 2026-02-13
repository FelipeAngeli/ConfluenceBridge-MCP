"""
Confluence infrastructure module.

Contains the Confluence client and repository implementation.
"""

from src.infrastructure.confluence.client import ConfluenceClient
from src.infrastructure.confluence.repository import ConfluenceRepository

__all__ = [
    "ConfluenceClient",
    "ConfluenceRepository",
]
