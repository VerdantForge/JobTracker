"""Configuration settings for CandidateRepresenter Bot."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    # JobTracker API configuration
    jobtracker_api_url: str = "http://localhost:5000"
    jobtracker_api_timeout: float = 30.0
    jobtracker_api_max_retries: int = 3

    # OpenAI configuration (for future LangGraph agent)
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o"


# Global settings instance
settings = Settings()
