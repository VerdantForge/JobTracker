"""Tests for the question examples tool."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

import pytest
from httpx import Response

from src.clients.jobtracker_client import (
    CompanyDto,
    InterviewContextDto,
    InterviewQuestionDto,
    JobApplicationDto,
    JobPostingDto,
    UserDto,
)
from src.config import settings
from src.tools.question_examples_tool import get_question_examples


@pytest.fixture
def mock_user():
    """Create a mock user with profile data."""
    return UserDto(
        id=uuid4(),
        displayName="Test User",
        type=0,
        active=True,
        profileValues="I value authenticity and integrity",
        profileSkillsAndStrengths="Strong communication and technical skills",
        profileIndustriesAndRoles="Technology and software development",
        profileCareerAmbitions="I want to lead innovative technical projects",
        createdAt=datetime.now(timezone.utc),
        updatedAt=datetime.now(timezone.utc),
        archivedAt=None,
    )


@pytest.fixture
def mock_company():
    """Create a mock company."""
    return CompanyDto(
        id=uuid4(),
        name="TechCorp",
        description="Leading technology company",
        website="https://techcorp.com",
        createdAt=datetime.now(timezone.utc),
        updatedAt=datetime.now(timezone.utc),
        archivedAt=None,
    )


@pytest.fixture
def mock_job_posting(mock_company):
    """Create a mock job posting."""
    return JobPostingDto(
        id=uuid4(),
        organizationId=uuid4(),
        companyId=mock_company.id,
        title="Senior Software Engineer",
        description="We are looking for an experienced engineer...",
        requirements="5+ years experience",
        company=mock_company,
        createdAt=datetime.now(timezone.utc),
        updatedAt=datetime.now(timezone.utc),
        archivedAt=None,
    )


@pytest.fixture
def mock_application(mock_user, mock_job_posting):
    """Create a mock job application."""
    return JobApplicationDto(
        id=uuid4(),
        organizationId=uuid4(),
        jobPostingId=mock_job_posting.id,
        applicantUserId=mock_user.id,
        title="Application for Senior Software Engineer",
        status=0,
        jobPosting=mock_job_posting,
        applicantUser=mock_user,
        createdAt=datetime.now(timezone.utc),
        updatedAt=datetime.now(timezone.utc),
        archivedAt=None,
    )


@pytest.fixture
def mock_interview_context_with_questions(mock_job_posting, mock_company):
    """Create a mock interview context with questions."""
    context_id = uuid4()
    org_id = uuid4()

    # Create questions first
    questions = [
        InterviewQuestionDto(
            id=uuid4(),
            interviewContextId=context_id,
            question="Why do you want to work here?",
            answer="Because TechCorp aligns with my values...",
            generatedBy=0,
            confidenceScore=None,
            notes=None,
            interviewContext=None,  # Avoid circular reference
            createdAt=datetime.now(timezone.utc),
            updatedAt=datetime.now(timezone.utc),
            archivedAt=None,
        ),
        InterviewQuestionDto(
            id=uuid4(),
            interviewContextId=context_id,
            question="What are your salary expectations?",
            answer="Based on my experience, I expect...",
            generatedBy=0,
            confidenceScore=None,
            notes=None,
            interviewContext=None,  # Avoid circular reference
            createdAt=datetime.now(timezone.utc),
            updatedAt=datetime.now(timezone.utc),
            archivedAt=None,
        ),
    ]

    # Create context with questions
    return InterviewContextDto(
        id=context_id,
        organizationId=org_id,
        jobPostingId=mock_job_posting.id,
        companyId=mock_company.id,
        jobApplicationId=None,
        interviewType=0,
        notes=None,
        jobPosting=mock_job_posting,
        company=mock_company,
        jobApplication=None,
        questions=questions,
        createdAt=datetime.now(timezone.utc),
        updatedAt=datetime.now(timezone.utc),
        archivedAt=None,
    )


@pytest.mark.asyncio
async def test_get_question_examples_success(
    mock_clerk_credentials,
    httpx_mock,
    mock_application,
    mock_interview_context_with_questions,
):
    """Test successful retrieval of question examples."""
    app_id = str(mock_application.id)
    base_url = settings.jobtracker_api_url

    # Mock Clerk M2M token endpoint (required for authentication)
    httpx_mock.add_response(
        url="https://api.clerk.com/v1/m2m_tokens",
        json={
            "id": "mt_test123",
            "subject": "mch_bot123",
            "scopes": ["mch_api456"],
            "claims": None,
            "revoked": False,
            "revocationReason": None,
            "expired": False,
            "expiration": int((datetime.now(timezone.utc).timestamp() + 3600) * 1000),
            "createdAt": int(datetime.now(timezone.utc).timestamp() * 1000),
            "updatedAt": int(datetime.now(timezone.utc).timestamp() * 1000),
            "token": "mt_test_token_secret",
        },
    )

    # Mock API responses
    httpx_mock.add_response(
        url=f"{base_url}/api/jobapplications/{app_id}",
        json=mock_application.model_dump(by_alias=True, mode="json"),
    )

    httpx_mock.add_response(
        url=f"{base_url}/api/InterviewContexts?organizationId={mock_application.organization_id}&interviewType=0",
        json=[
            mock_interview_context_with_questions.model_dump(by_alias=True, mode="json")
        ],
    )

    # Call the tool
    result = await get_question_examples(app_id)

    # Verify the result is valid YAML
    assert result is not None
    assert isinstance(result, str)
    assert "interview_examples:" in result
    assert "TechCorp" in result
    assert "Why do you want to work here?" in result


@pytest.mark.asyncio
async def test_get_question_examples_invalid_uuid():
    """Test error handling for invalid UUID."""
    with pytest.raises(ValueError, match="Invalid job application ID format"):
        await get_question_examples("not-a-uuid")


@pytest.mark.asyncio
async def test_get_question_examples_missing_organization(
    mock_clerk_credentials, httpx_mock
):
    """Test error handling when organization ID is missing."""
    app_id = str(uuid4())
    base_url = settings.jobtracker_api_url

    # Mock Clerk M2M token endpoint (required for authentication)
    httpx_mock.add_response(
        url="https://api.clerk.com/v1/m2m_tokens",
        json={
            "id": "mt_test123",
            "subject": "mch_bot123",
            "scopes": ["mch_api456"],
            "claims": None,
            "revoked": False,
            "revocationReason": None,
            "expired": False,
            "expiration": int((datetime.now(timezone.utc).timestamp() + 3600) * 1000),
            "createdAt": int(datetime.now(timezone.utc).timestamp() * 1000),
            "updatedAt": int(datetime.now(timezone.utc).timestamp() * 1000),
            "token": "mt_test_token_secret",
        },
    )

    # Create a mock response with null organization_id
    mock_response = {
        "id": app_id,
        "organizationId": None,  # This will cause the validation to fail or our check to catch it
        "jobPostingId": str(uuid4()),
        "applicantUserId": str(uuid4()),
        "title": "Test Application",
        "status": 0,
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "archivedAt": None,
    }

    httpx_mock.add_response(
        url=f"{base_url}/api/jobapplications/{app_id}",
        json=mock_response,
    )

    # This should fail during validation when trying to parse the response
    with pytest.raises(
        (RuntimeError, Exception)
    ):  # Could be validation error or our runtime error
        await get_question_examples(app_id)
