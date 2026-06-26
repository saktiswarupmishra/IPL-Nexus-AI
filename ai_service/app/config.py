"""
Configuration module for the IPL Nexus AI Service.
Loads settings from environment variables with sensible defaults.
"""

import os
from pydantic_settings import BaseSettings
from pydantic import Field
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # MongoDB
    MONGODB_URI: str = Field(
        default="mongodb://localhost:27017/ipl_nexus",
        description="MongoDB connection URI"
    )
    DATABASE_NAME: str = Field(
        default="ipl_nexus",
        description="MongoDB database name"
    )

    # Gemini AI
    GEMINI_API_KEY: str | None = Field(
        default=None,
        description="Google Gemini API key (optional — rule-based fallback used if absent)"
    )
    GEMINI_MODEL: str = Field(
        default="gemini-2.0-flash",
        description="Gemini model to use for AI features"
    )

    # Service
    SERVICE_HOST: str = Field(default="0.0.0.0", description="Host to bind the service")
    SERVICE_PORT: int = Field(default=8001, description="Port for the AI service")
    DEBUG: bool = Field(default=False, description="Enable debug mode")

    # Chat
    MAX_CHAT_HISTORY: int = Field(
        default=50,
        description="Maximum chat messages to retain per session"
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


settings = Settings()


def has_gemini_key() -> bool:
    """Check whether a valid Gemini API key is configured."""
    return bool(settings.GEMINI_API_KEY and settings.GEMINI_API_KEY.strip())
