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

    # OpenAI configuration
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o"

    # Laminar configuration (cost tracking and logging)
    laminar_api_key: str | None = None
    laminar_project_name: str = "candidaterepresenter-bot"

    # LangSmith configuration (debugging and tracing)
    langchain_api_key: str | None = None
    langchain_project: str = "candidaterepresenter-bot"
    langchain_tracing_v2: bool = False


# Global settings instance
settings = Settings()
