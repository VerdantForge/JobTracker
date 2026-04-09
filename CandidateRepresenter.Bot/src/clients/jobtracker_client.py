"""HTTP client for JobTracker API."""

import logging
from datetime import datetime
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

    class Config:
        populate_by_name = True


class JobPostingDto(BaseModel):
    """Job posting data transfer object."""

    id: UUID
    organization_id: UUID | None = Field(alias="organizationId")
    company_id: UUID = Field(alias="companyId")
    title: str
    description: str
    requirements: str | None = None
    company: CompanyDto | None = None
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")
    archived_at: datetime | None = Field(None, alias="archivedAt")

    class Config:
        populate_by_name = True


class JobApplicationDto(BaseModel):
    """Job application data transfer object."""

    id: UUID
    organization_id: UUID = Field(alias="organizationId")
    job_posting_id: UUID = Field(alias="jobPostingId")
    applicant_user_id: UUID = Field(alias="applicantUserId")
    title: str
    status: int
    job_posting: JobPostingDto | None = Field(None, alias="jobPosting")
    applicant_user: UserDto | None = Field(None, alias="applicantUser")
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")
    archived_at: datetime | None = Field(None, alias="archivedAt")

    class Config:
        populate_by_name = True


class InterviewContextDto(BaseModel):
    """Interview context data transfer object."""

    id: UUID
    organization_id: UUID = Field(alias="organizationId")
    job_posting_id: UUID | None = Field(None, alias="jobPostingId")
    company_id: UUID | None = Field(None, alias="companyId")
    job_application_id: UUID | None = Field(None, alias="jobApplicationId")
    interview_type: int = Field(alias="interviewType")
    notes: str | None = None
    job_posting: JobPostingDto | None = Field(None, alias="jobPosting")
    company: CompanyDto | None = None
    job_application: "JobApplicationDto | None" = Field(None, alias="jobApplication")
    questions: list["InterviewQuestionDto"] = Field(default_factory=list)
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")
    archived_at: datetime | None = Field(None, alias="archivedAt")

    model_config = ConfigDict(populate_by_name=True)


class InterviewQuestionDto(BaseModel):
    """Interview question data transfer object."""

    id: UUID
    interview_context_id: UUID = Field(alias="interviewContextId")
    question: str
    answer: str
    generated_by: int = Field(alias="generatedBy")
    confidence_score: float | None = Field(None, alias="confidenceScore")
    notes: str | None = None
    interview_context: "InterviewContextDto | None" = Field(
        None, alias="interviewContext"
    )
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
                    raise
                last_exception = e
                if attempt < self.max_retries - 1:
                    # Exponential backoff
                    await httpx.AsyncClient().aclose()  # Small delay
            except httpx.RequestError as e:
                last_exception = e
                if attempt < self.max_retries - 1:
                    await httpx.AsyncClient().aclose()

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
        response = await self._request("GET", f"/api/users/{user_id}")
        return UserDto.model_validate(response.json())

    async def get_interview_contexts(
        self,
        organization_id: UUID | str,
        interview_type: int | None = None,  # 0 = Simulated, 1 = Real
        job_posting_id: UUID | str | None = None,
        job_application_id: UUID | str | None = None,
    ) -> list[InterviewContextDto]:
        """Get interview contexts for an organization.

        Args:
            organization_id: UUID of the organization
            interview_type: Filter by interview type (0=Simulated, 1=Real)
            job_posting_id: Optional filter by job posting
            job_application_id: Optional filter by job application

        Returns:
            List of InterviewContextDto with questions loaded

        Raises:
            httpx.HTTPStatusError: If request fails
        """
        params = {"organizationId": str(organization_id)}

        if interview_type is not None:
            params["interviewType"] = interview_type

        if job_posting_id is not None:
            params["jobPostingId"] = str(job_posting_id)

        if job_application_id is not None:
            params["jobApplicationId"] = str(job_application_id)

        response = await self._request(
            "GET",
            "/api/InterviewContexts",
            params=params,
        )
        return [InterviewContextDto.model_validate(ctx) for ctx in response.json()]
