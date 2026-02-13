"""
Configuration management for confluence-bridge-mcp.

This module handles environment variable validation and configuration
using pydantic-settings for robust validation at startup.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from src.core.exceptions import ConfigurationException

_PROJECT_ROOT = Path(__file__).parent.parent.parent
_ENV_FILE = _PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    All required settings are validated at startup. If any required
    variable is missing, a ConfigurationError is raised with details.
    
    Environment Variables:
        ATLASSIAN_URL: Base URL of your Confluence instance
        ATLASSIAN_USER_EMAIL: Email for API authentication
        ATLASSIAN_API_TOKEN: API token from Atlassian account
        LOG_LEVEL: Logging level (default: INFO)
        DEFAULT_SPACE_KEY: Default space for operations (optional)
    """
    
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    
    atlassian_url: str = Field(
        ...,
        description="Confluence Cloud base URL (e.g., https://your-domain.atlassian.net)",
        json_schema_extra={"env": "ATLASSIAN_URL"},
    )
    
    atlassian_user_email: str = Field(
        ...,
        description="Atlassian account email for authentication",
        json_schema_extra={"env": "ATLASSIAN_USER_EMAIL"},
    )
    
    atlassian_api_token: str = Field(
        ...,
        description="API token generated from Atlassian account settings",
        json_schema_extra={"env": "ATLASSIAN_API_TOKEN"},
    )
    
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR)",
        json_schema_extra={"env": "LOG_LEVEL"},
    )
    
    default_space_key: Optional[str] = Field(
        default=None,
        description="Default Confluence space key for operations",
        json_schema_extra={"env": "DEFAULT_SPACE_KEY"},
    )
    
    @field_validator("atlassian_url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        """Validate and normalize the Atlassian URL."""
        if not v:
            raise ValueError("ATLASSIAN_URL cannot be empty")
        
        v = v.strip().rstrip("/")
        
        if not v.startswith(("http://", "https://")):
            raise ValueError(
                "ATLASSIAN_URL must start with http:// or https://"
            )
        
        return v
    
    @field_validator("atlassian_user_email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        """Validate the user email format."""
        if not v:
            raise ValueError("ATLASSIAN_USER_EMAIL cannot be empty")
        
        v = v.strip()
        
        if "@" not in v:
            raise ValueError(
                "ATLASSIAN_USER_EMAIL must be a valid email address"
            )
        
        return v
    
    @field_validator("atlassian_api_token")
    @classmethod
    def validate_token(cls, v: str) -> str:
        """Validate the API token is present."""
        if not v:
            raise ValueError("ATLASSIAN_API_TOKEN cannot be empty")
        
        return v.strip()
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate and normalize log level."""
        v = v.upper().strip()
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        
        if v not in valid_levels:
            raise ValueError(
                f"LOG_LEVEL must be one of: {', '.join(valid_levels)}"
            )
        
        return v


@lru_cache
def get_settings() -> Settings:
    """
    Get cached application settings.
    
    Settings are loaded once and cached for subsequent calls.
    This function validates all required environment variables
    and raises ConfigurationError if any are missing or invalid.
    
    Returns:
        Validated Settings instance.
    
    Raises:
        ConfigurationException: If required environment variables are missing
            or have invalid values.
    """
    try:
        return Settings()
    except Exception as e:
        error_message = str(e)
        
        missing_vars = []
        if "atlassian_url" in error_message.lower():
            missing_vars.append("ATLASSIAN_URL")
        if "atlassian_user_email" in error_message.lower():
            missing_vars.append("ATLASSIAN_USER_EMAIL")
        if "atlassian_api_token" in error_message.lower():
            missing_vars.append("ATLASSIAN_API_TOKEN")
        
        if missing_vars:
            raise ConfigurationException(
                "Missing required environment variables",
                details=", ".join(missing_vars)
            ) from e
        
        raise ConfigurationException(
            "Invalid configuration",
            details=error_message
        ) from e


def validate_config_on_startup() -> None:
    """
    Validate configuration at application startup.
    
    Call this function early in the application lifecycle to
    fail fast if configuration is invalid.
    
    Raises:
        ConfigurationException: If configuration is invalid.
    """
    get_settings()
