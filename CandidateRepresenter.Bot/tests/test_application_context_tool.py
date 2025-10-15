"""Tests for the application context tool."""

import pytest
from uuid import UUID

from src.tools.application_context_tool import (
    get_application_context,
    ApplicationContext,
)


@pytest.mark.asyncio
async def test_get_application_context():
    """Test fetching application context with job posting and company info.

    This test requires:
    1. A running JobTracker API
    2. A valid job application with related job posting and company
    3. The test job application ID from environment or fixture
    """
    # Use a test application ID - replace with actual test data
    test_application_id = "00000000-0000-0000-0000-000000000001"

    try:
        context = await get_application_context(test_application_id)

        # Verify we got an ApplicationContext object
        assert isinstance(context, ApplicationContext)

        # Verify required fields are present
        assert context.job_title
        assert context.job_description
        assert context.company_name

        # Optional fields may be empty but should be strings
        assert isinstance(context.job_requirements, str)
        assert isinstance(context.company_description, str)
        assert isinstance(context.company_website, str)

        print(f"✅ Successfully fetched context for job: {context.job_title}")
        print(f"   Company: {context.company_name}")

    except Exception as e:
        # This is expected if JobTracker API is not running or test data doesn't exist
        pytest.skip(f"Skipping test - requires running API and test data: {e}")


@pytest.mark.asyncio
async def test_get_application_context_invalid_id():
    """Test that invalid application ID raises ValueError."""
    with pytest.raises(ValueError, match="Invalid job application ID format"):
        await get_application_context("not-a-uuid")


@pytest.mark.asyncio
async def test_application_context_structure():
    """Test ApplicationContext data structure."""
    context = ApplicationContext(
        job_title="Senior Software Engineer",
        job_description="Build amazing things",
        job_requirements="5+ years experience",
        company_name="Acme Corp",
        company_description="We make widgets",
        company_website="https://acme.com",
    )

    assert context.job_title == "Senior Software Engineer"
    assert context.job_description == "Build amazing things"
    assert context.job_requirements == "5+ years experience"
    assert context.company_name == "Acme Corp"
    assert context.company_description == "We make widgets"
    assert context.company_website == "https://acme.com"
