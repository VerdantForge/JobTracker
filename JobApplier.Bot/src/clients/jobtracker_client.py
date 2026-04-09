"""HTTP client for JobTracker API."""

import logging
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import UUID

import httpx
from pydantic import BaseModel, ConfigDict, Field

from ..config import settings
from .clerk_m2m_client import ClerkM2MClient

logger = logging.getLogger(__name__)


# Pydantic models matching JobTracker DTOs
class UserDto(BaseModel):
    """User data transfer object."""

    id: UUID
    display_name: str = Field(alias="displayName")
    type: int
    active: bool
    user_description: str | None = Field(None, alias="userDescription")
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")
    archived_at: datetime | None = Field(None, alias="archivedAt")

    model_config = ConfigDict(populate_by_name=True)


class CompanyDto(BaseModel):
    """Company data transfer object."""

    id: UUID
    name: str
    description: str | None = None
    website: str | None = None
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")
    archived_at: datetime | None = Field(None, alias="archivedAt")

    model_config = ConfigDict(populate_by_name=True)


class JobPostingDto(BaseModel):
    """Job posting data transfer object."""

    id: UUID
    organization_id: UUID | None = Field(None, alias="organizationId")
    company_id: UUID = Field(alias="companyId")
    title: str
    description: str | None = None
    requirements: str | None = None
    application_link: str | None = Field(None, alias="applicationLink")
    application_type: int | None = Field(None, alias="applicationType")
    company: CompanyDto | None = None
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")
    archived_at: datetime | None = Field(None, alias="archivedAt")

    model_config = ConfigDict(populate_by_name=True)


class ResumeDto(BaseModel):
    """Resume data transfer object."""

    id: UUID
    user_id: UUID = Field(alias="userId")
    organization_id: UUID = Field(alias="organizationId")
    file_name: str = Field(alias="fileName")
    content_type: str = Field(alias="contentType")
    file_size_bytes: int = Field(alias="fileSizeBytes")
    is_default: bool = Field(alias="isDefault")
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")

    model_config = ConfigDict(populate_by_name=True)


class JobApplicationDto(BaseModel):
    """Job application data transfer object."""

    id: UUID
    organization_id: UUID = Field(alias="organizationId")
    job_posting_id: UUID = Field(alias="jobPostingId")
    applicant_user_id: UUID = Field(alias="applicantUserId")
    assigned_to_user_id: UUID | None = Field(None, alias="assignedToUserId")
    title: str
    status: int
    resume_id: UUID | None = Field(None, alias="resumeId")
    job_posting: JobPostingDto | None = Field(None, alias="jobPosting")
    applicant_user: UserDto | None = Field(None, alias="applicantUser")
    assigned_to_user: UserDto | None = Field(None, alias="assignedToUser")
    resume: ResumeDto | None = None
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")
    archived_at: datetime | None = Field(None, alias="archivedAt")

    model_config = ConfigDict(populate_by_name=True)


class JobTrackerClient:
    """Async HTTP client for JobTracker API with M2M authentication."""

    def __init__(
        self,
        base_url: str | None = None,
        timeout: float | None = None,
        max_retries: int | None = None,
        enable_m2m_auth: bool = True,
    ):
        """Initialize the JobTracker client.

        Args:
            base_url: Base URL for the JobTracker API (defaults to settings)
            timeout: Request timeout in seconds (defaults to settings)
            max_retries: Maximum number of retries for failed requests (defaults to settings)
            enable_m2m_auth: Whether to enable M2M authentication (default: True)
        """
        self.base_url = base_url or settings.jobtracker_api_url
        self.timeout = timeout or settings.jobtracker_api_timeout
        self.max_retries = max_retries or settings.jobtracker_api_max_retries
        self._client: httpx.AsyncClient | None = None

        # Initialize M2M client if authentication is enabled and credentials are available
        self.enable_m2m_auth = enable_m2m_auth
        self._m2m_client: ClerkM2MClient | None = None
        if enable_m2m_auth and settings.clerk_machine_secret_key:
            try:
                self._m2m_client = ClerkM2MClient()
                logger.info("M2M authentication enabled for JobTracker API")
            except ValueError as e:
                logger.warning("M2M authentication not available: %s", e)
        elif enable_m2m_auth:
            logger.warning(
                "M2M authentication enabled but CLERK_MACHINE_SECRET_KEY not set"
            )

    async def __aenter__(self):
        """Async context manager entry."""
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            follow_redirects=True,
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self._client:
            await self._client.aclose()
            self._client = None

    async def _request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        """Make an HTTP request with retries and M2M authentication.

        Args:
            method: HTTP method
            path: API path
            **kwargs: Additional request parameters

        Returns:
            httpx.Response object

        Raises:
            httpx.HTTPStatusError: If the request fails after retries
        """
        if not self._client:
            raise RuntimeError(
                "Client not initialized. Use 'async with' context manager."
            )

        # Add M2M token to headers if authentication is enabled
        if self._m2m_client:
            try:
                token = await self._m2m_client.get_token()
                headers = kwargs.get("headers", {})
                headers["Authorization"] = f"Bearer {token}"
                kwargs["headers"] = headers
                logger.debug("Added M2M token to request headers")
            except Exception as e:
                logger.error("Failed to get M2M token: %s", e)
                raise

        last_exception = None
        for attempt in range(self.max_retries):
            try:
                response = await self._client.request(method, path, **kwargs)
                response.raise_for_status()
                return response
            except httpx.HTTPStatusError as e:
                # If we get 401 and have M2M auth, try refreshing the token once
                if e.response.status_code == 401 and self._m2m_client and attempt == 0:
                    logger.warning("Got 401, refreshing M2M token and retrying")
                    try:
                        token = await self._m2m_client.get_token(force_refresh=True)
                        headers = kwargs.get("headers", {})
                        headers["Authorization"] = f"Bearer {token}"
                        kwargs["headers"] = headers
                        continue  # Retry with new token
                    except Exception as refresh_error:
                        logger.error("Failed to refresh M2M token: %s", refresh_error)
                        raise e

                # Don't retry other client errors (4xx)
                if 400 <= e.response.status_code < 500:
                    logger.error(
                        f"Client error ({e.response.status_code}) for {method} {path}: {e.response.text}"
                    )
                    raise
                last_exception = e
                if attempt < self.max_retries - 1:
                    wait_time = 2**attempt  # Exponential backoff
                    logger.warning(
                        f"Server error, retrying in {wait_time}s (attempt {attempt + 1}/{self.max_retries})"
                    )
                    await httpx.AsyncClient().aclose()  # Small delay
            except httpx.RequestError as e:
                last_exception = e
                if attempt < self.max_retries - 1:
                    wait_time = 2**attempt
                    logger.warning(
                        f"Request error, retrying in {wait_time}s (attempt {attempt + 1}/{self.max_retries})"
                    )
                    await httpx.AsyncClient().aclose()

        logger.error(f"Request failed after {self.max_retries} attempts")
        raise last_exception or RuntimeError("Request failed after retries")

    async def get_job_application(
        self, application_id: UUID | str
    ) -> JobApplicationDto:
        """Get a job application by ID.

        Args:
            application_id: UUID of the job application

        Returns:
            JobApplicationDto with related entities loaded

        Raises:
            httpx.HTTPStatusError: If application not found or request fails
        """
        logger.info(f"Fetching job application: {application_id}")
        response = await self._request("GET", f"/api/jobapplications/{application_id}")
        return JobApplicationDto.model_validate(response.json())

    async def get_user(self, user_id: UUID | str) -> UserDto:
        """Get a user by ID.

        Args:
            user_id: UUID of the user

        Returns:
            UserDto with profile information

        Raises:
            httpx.HTTPStatusError: If user not found or request fails
        """
        logger.info(f"Fetching user: {user_id}")
        response = await self._request("GET", f"/api/users/{user_id}")
        return UserDto.model_validate(response.json())

    async def update_status(self, application_id: UUID | str, status: int) -> None:
        """Update the status of a job application.

        Args:
            application_id: UUID of the job application
            status: New status code (0=Draft, 1=Preparing, 2=Submitted, etc.)

        Raises:
            httpx.HTTPStatusError: If update fails
        """
        logger.info(f"Updating application {application_id} status to {status}")
        await self._request(
            "PATCH",
            f"/api/jobapplications/{application_id}/status",
            json={"status": status},
        )
        logger.info(f"Successfully updated status to {status}")

    async def assign_application(
        self, application_id: UUID | str, user_id: UUID | str
    ) -> None:
        """Assign a job application to a user.

        Args:
            application_id: UUID of the job application
            user_id: UUID of the user to assign to

        Raises:
            httpx.HTTPStatusError: If assignment fails
        """
        logger.info(f"Assigning application {application_id} to user {user_id}")
        await self._request(
            "PUT",
            f"/api/jobapplications/{application_id}/assign",
            json=str(user_id),
            headers={"Content-Type": "application/json"},
        )
        logger.info(f"Successfully assigned to user {user_id}")

    async def download_resume(self, resume_id: UUID | str, save_path: Path) -> Path:
        """Download a resume file.

        Args:
            resume_id: UUID of the resume
            save_path: Path where the file should be saved

        Returns:
            Path to the downloaded file

        Raises:
            httpx.HTTPStatusError: If download fails
        """
        logger.info(f"Downloading resume {resume_id} to {save_path}")

        if not self._client:
            raise RuntimeError(
                "Client not initialized. Use 'async with' context manager."
            )

        # Ensure parent directory exists
        save_path.parent.mkdir(parents=True, exist_ok=True)

        # Prepare headers with M2M token if authentication is enabled
        headers = {}
        if self._m2m_client:
            try:
                token = await self._m2m_client.get_token()
                headers["Authorization"] = f"Bearer {token}"
                logger.debug("Added M2M token to download request headers")
            except Exception as e:
                logger.error("Failed to get M2M token for download: %s", e)
                raise

        # Download with streaming to handle large files
        async with self._client.stream(
            "GET", f"/api/resumes/{resume_id}/download", headers=headers
        ) as response:
            response.raise_for_status()

            with open(save_path, "wb") as f:
                async for chunk in response.aiter_bytes():
                    f.write(chunk)

        logger.info(f"Successfully downloaded resume to {save_path}")
        return save_path

    async def add_note(self, application_id: UUID | str, note: str) -> None:
        """Add a note to a job application.

        Args:
            application_id: UUID of the job application
            note: Note text to add

        Raises:
            httpx.HTTPStatusError: If adding note fails
        """
        logger.info(f"Adding note to application {application_id}")
        await self._request(
            "POST",
            f"/api/jobapplications/{application_id}/notes",
            json={"note": note},
        )
        logger.info("Successfully added note")
