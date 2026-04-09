"""Configuration management for JobApplier.Bot."""

import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

# Load environment variables from .env file
load_dotenv()


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # RabbitMQ Configuration
    rabbitmq_host: str = Field(default="localhost", alias="RABBITMQ_HOST")
    rabbitmq_port: int = Field(default=5672, alias="RABBITMQ_PORT")
    rabbitmq_username: str = Field(default="guest", alias="RABBITMQ_USERNAME")
    rabbitmq_password: str = Field(default="guest", alias="RABBITMQ_PASSWORD")
    rabbitmq_queue: str = Field(
        default="job-application-assigned-to-ai", alias="RABBITMQ_QUEUE"
    )
    rabbitmq_prefetch_count: int = Field(default=1, alias="RABBITMQ_PREFETCH_COUNT")

    # JobTracker API Configuration
    jobtracker_api_url: str = Field(
        default="http://localhost:5138", alias="JOBTRACKER_API_URL"
    )
    jobtracker_api_timeout: float = Field(default=30.0, alias="JOBTRACKER_API_TIMEOUT")
    jobtracker_api_max_retries: int = Field(
        default=3, alias="JOBTRACKER_API_MAX_RETRIES"
    )

    # CandidateRepresenter.Bot Configuration
    candidate_representer_url: str = Field(
        default="http://localhost:8000", alias="CANDIDATE_REPRESENTER_URL"
    )

    # Clerk M2M Authentication
    clerk_machine_secret_key: str = Field(default="", alias="CLERK_MACHINE_SECRET_KEY")
    clerk_api_base_url: str = Field(
        default="https://api.clerk.com/v1", alias="CLERK_API_BASE_URL"
    )

    # Storage Configuration
    temp_resume_dir: str = Field(default="./temp/resumes", alias="TEMP_RESUME_DIR")
    cleanup_temp_files: bool = Field(default=True, alias="CLEANUP_TEMP_FILES")

    # Logging Configuration
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    class Config:
        """Pydantic configuration."""

        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # Ignore extra environment variables

    @property
    def temp_resume_path(self) -> Path:
        """Get the temporary resume directory as a Path object."""
        path = Path(self.temp_resume_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path


# Global settings instance
settings = Settings()
