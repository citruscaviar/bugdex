"""Application configuration using pydantic-settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central configuration — reads from env vars or .env file."""

    app_name: str = "BugDex"
    debug: bool = False
    database_url: str = "sqlite+aiosqlite:///./bugdex.db"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"  # override in .env if needed

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


# Singleton instance — import this wherever you need config
settings = Settings()
