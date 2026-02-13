"""
Presentation module - MCP Server Layer for confluence-bridge-mcp.

Contains the FastMCP server, tools, and response formatters.
"""

from src.presentation.server import mcp, main

__all__ = [
    "mcp",
    "main",
]
