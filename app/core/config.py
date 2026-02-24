"""
Configuration management for EYWA bot.
Loads and validates environment variables.
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field, validator, ConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        protected_namespaces=('settings_',)  # Fix model_name conflict warning
    )
    
    # Telegram Configuration
    telegram_bot_token: str = Field(..., env="TELEGRAM_BOT_TOKEN")
    
    # OpenClaw LLM Configuration
    openclaw_api_key: Optional[str] = Field(None, env="OPENCLAW_API_KEY")
    openclaw_base_url: str = Field(
        default="http://localhost:11434/api/generate",
        env="OPENCLAW_BASE_URL"
    )
    model_name: str = Field(default="openclaw", env="MODEL_NAME")
    
    # LLM Parameters
    max_tokens: int = Field(default=2048, env="MAX_TOKENS")
    temperature: float = Field(default=0.7, env="TEMPERATURE")
    
    # Application Settings
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Web Server Settings
    web_host: str = Field(default="0.0.0.0", env="WEB_HOST")
    web_port: int = Field(default=8000, env="WEB_PORT")
    
    @validator("temperature")
    def validate_temperature(cls, v):
        """Ensure temperature is between 0 and 1."""
        if not 0 <= v <= 1:
            raise ValueError("Temperature must be between 0 and 1")
        return v
    
    @validator("max_tokens")
    def validate_max_tokens(cls, v):
        """Ensure max_tokens is positive."""
        if v <= 0:
            raise ValueError("max_tokens must be positive")
        return v


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """
    Get or create the global settings instance.
    
    Returns:
        Settings: Application settings
    """
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reload_settings() -> Settings:
    """
    Reload settings from environment.
    Useful for testing or configuration updates.
    
    Returns:
        Settings: Reloaded application settings
    """
    global _settings
    _settings = Settings()
    return _settings
