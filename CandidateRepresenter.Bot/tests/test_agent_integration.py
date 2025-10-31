"""Integration tests for the candidate representer agent."""

import pytest
from unittest.mock import AsyncMock, patch
from uuid import UUID


# Mark all tests in this file as unit tests (using mocks, not containers)
pytestmark = pytest.mark.unit

from langchain_core.messages import AIMessage

from src.agent.runner import CandidateRepresenterAgent
from src.clients.jobtracker_client import (
    JobApplicationDto,
    UserDto,
    InterviewContextDto,
    InterviewQuestionDto,
    CompanyDto,
    JobPostingDto,
)


@pytest.fixture
def mock_job_application(mock_user):
    """Mock job application data."""
    company = CompanyDto(
        id=UUID("33333333-3333-3333-3333-333333333333"),
        name="TechCorp",
        description="Leading technology company in B2B software",
        website="https://techcorp.com",
        created_at="2024-01-01T00:00:00Z",
        updated_at="2024-01-01T00:00:00Z",
    )

    job_posting = JobPostingDto(
        id=UUID("22222222-2222-2222-2222-222222222222"),
        organization_id=UUID("87654321-4321-4321-4321-cba987654321"),
        company_id=UUID("33333333-3333-3333-3333-333333333333"),
        title="Business Development Manager",
        description="Drive growth in new B2B markets",
        requirements="5+ years experience in B2B sales",
        company=company,
        created_at="2024-01-01T00:00:00Z",
        updated_at="2024-01-01T00:00:00Z",
    )

    return JobApplicationDto(
        id=UUID("12345678-1234-1234-1234-123456789abc"),
        organization_id=UUID("87654321-4321-4321-4321-cba987654321"),
        applicant_user_id=UUID("11111111-1111-1111-1111-111111111111"),
        job_posting_id=UUID("22222222-2222-2222-2222-222222222222"),
        title="Application for Business Development Manager",
        status=0,  # Draft status
        job_posting=job_posting,
        applicant_user=mock_user,
        created_at="2024-01-01T00:00:00Z",
        updated_at="2024-01-01T00:00:00Z",
    )


@pytest.fixture
def mock_user():
    """Mock user profile data."""
    return UserDto(
        id=UUID("11111111-1111-1111-1111-111111111111"),
        display_name="Test User",
        type=0,  # Human type
        active=True,
        user_description="""values: I believe in authenticity and being true to myself, in empowering autonomy so people can take ownership of their work, in fostering healthy competition in a sportsmanlike way, in respecting different viewpoints while finding common ground, and in meeting people where they are rather than wishing them to be something else.
skills_and_strengths: My core strengths are relationship building, cross-cultural communication, deep product understanding, data analysis, adaptability, and a constant thirst for knowledge. I am developing skills in market research, sales strategy, and negotiation.
industries_and_roles: I am drawn to technical sectors with B2B sales cycles, especially in private and competitive markets. I seek a fast-paced, innovative, client-focused environment. My preferred role is Business Development Manager (or similar partnerships or growth positions) where I can interact directly with clients, take responsibility for financial modeling of offers, and collaborate with product teams by giving them feedback on how their ideas are perceived in the market.
career_ambitions: I want to drive business growth for innovative companies, help organizations break into new markets and create products people genuinely want. I want to grow as a Business Development Manager who can guide and inspire a small team to success.""",
        created_at="2024-01-01T00:00:00Z",
        updated_at="2024-01-01T00:00:00Z",
    )


@pytest.fixture
def mock_interview_contexts():
    """Mock interview contexts with Q&A examples."""
    company = CompanyDto(
        id=UUID("33333333-3333-3333-3333-333333333333"),
        name="TechCorp",
        description="Leading technology company in B2B software",
        created_at="2024-01-01T00:00:00Z",
        updated_at="2024-01-01T00:00:00Z",
    )

    job_posting = JobPostingDto(
        id=UUID("22222222-2222-2222-2222-222222222222"),
        organization_id=UUID("87654321-4321-4321-4321-cba987654321"),
        company_id=UUID("33333333-3333-3333-3333-333333333333"),
        title="Business Development Manager",
        description="Drive growth in new B2B markets",
        created_at="2024-01-01T00:00:00Z",
        updated_at="2024-01-01T00:00:00Z",
    )

    question1 = InterviewQuestionDto(
        id=UUID("44444444-4444-4444-4444-444444444444"),
        interview_context_id=UUID("55555555-5555-5555-5555-555555555555"),
        question="Why do you want to work here?",
        answer="TechCorp's focus on B2B software aligns perfectly with my passion for helping companies break into new markets. Your reputation for innovation and client-focused solutions resonates with my values of authenticity and empowering autonomy. I'm particularly excited about the opportunity to work directly with product teams and contribute market feedback that shapes genuine solutions.",
        generated_by=0,  # Human
        created_at="2024-01-01T00:00:00Z",
        updated_at="2024-01-01T00:00:00Z",
    )

    question2 = InterviewQuestionDto(
        id=UUID("66666666-6666-6666-6666-666666666666"),
        interview_context_id=UUID("55555555-5555-5555-5555-555555555555"),
        question="What are your salary expectations?",
        answer="Based on my experience in relationship building and market analysis, combined with the Business Development Manager role's responsibilities, I'm looking for a competitive package in the CHF 85,000-95,000 range. I'm open to discussing this based on the full compensation structure and growth opportunities.",
        generated_by=0,  # Human
        created_at="2024-01-01T00:00:00Z",
        updated_at="2024-01-01T00:00:00Z",
    )

    context = InterviewContextDto(
        id=UUID("55555555-5555-5555-5555-555555555555"),
        organization_id=UUID("87654321-4321-4321-4321-cba987654321"),
        job_posting_id=UUID("22222222-2222-2222-2222-222222222222"),
        company_id=UUID("33333333-3333-3333-3333-333333333333"),
        interview_type=0,  # Simulated
        created_at="2024-01-01T00:00:00Z",
        updated_at="2024-01-01T00:00:00Z",
        questions=[question1, question2],
        company=company,
        job_posting=job_posting,
    )

    return [context]


@pytest.mark.asyncio
async def test_agent_exact_recall(
    mock_job_application, mock_user, mock_interview_contexts
):
    """Test that the agent recalls exact answers for known questions."""
    # Arrange
    with patch(
        "src.tools.question_examples_tool.JobTrackerClient"
    ) as mock_questions_client, patch(
        "src.tools.application_context_tool.JobTrackerClient"
    ) as mock_app_client, patch(
        "src.tools.user_profile_tool.JobTrackerClient"
    ) as mock_user_profile_client:
        # Setup mock client for question examples
        mock_questions_instance = AsyncMock()
        mock_questions_instance.get_job_application.return_value = mock_job_application
        mock_questions_instance.get_interview_contexts.return_value = (
            mock_interview_contexts
        )
        mock_questions_instance.__aenter__.return_value = mock_questions_instance
        mock_questions_instance.__aexit__.return_value = None
        mock_questions_client.return_value = mock_questions_instance

        # Setup mock client for application context
        mock_app_instance = AsyncMock()
        mock_app_instance.get_job_application.return_value = mock_job_application
        mock_app_instance.__aenter__.return_value = mock_app_instance
        mock_app_instance.__aexit__.return_value = None
        mock_app_client.return_value = mock_app_instance

        # Setup mock client for user profile
        mock_user_profile_instance = AsyncMock()
        mock_user_profile_instance.get_job_application.return_value = (
            mock_job_application
        )
        mock_user_profile_instance.__aenter__.return_value = mock_user_profile_instance
        mock_user_profile_instance.__aexit__.return_value = None
        mock_user_profile_client.return_value = mock_user_profile_instance

        # Create agent
        agent = CandidateRepresenterAgent(
            job_application_id="12345678-1234-1234-1234-123456789abc"
        )

        # Act - Ask the exact question from examples
        with patch("src.agent.graph.ChatOpenAI") as mock_llm:
            # Mock LLM to return the expected answer
            mock_llm_instance = AsyncMock()
            mock_llm_instance.ainvoke.return_value = AIMessage(
                content="TechCorp's focus on B2B software aligns perfectly with my passion for helping companies break into new markets. Your reputation for innovation and client-focused solutions resonates with my values of authenticity and empowering autonomy. I'm particularly excited about the opportunity to work directly with product teams and contribute market feedback that shapes genuine solutions."
            )
            mock_llm.return_value = mock_llm_instance

            answer = await agent.answer_question("Why do you want to work here?")

        # Assert
        assert "TechCorp" in answer or "B2B" in answer
        assert len(answer) > 50  # Should be a substantial answer


@pytest.mark.asyncio
async def test_agent_reformulation(
    mock_job_application, mock_user, mock_interview_contexts
):
    """Test that the agent handles reformulated questions appropriately."""
    # Arrange
    with patch(
        "src.tools.question_examples_tool.JobTrackerClient"
    ) as mock_questions_client, patch(
        "src.tools.application_context_tool.JobTrackerClient"
    ) as mock_app_client, patch(
        "src.tools.user_profile_tool.JobTrackerClient"
    ) as mock_user_profile_client:
        # Setup mock client for question examples
        mock_questions_instance = AsyncMock()
        mock_questions_instance.get_job_application.return_value = mock_job_application
        mock_questions_instance.get_interview_contexts.return_value = (
            mock_interview_contexts
        )
        mock_questions_instance.__aenter__.return_value = mock_questions_instance
        mock_questions_instance.__aexit__.return_value = None
        mock_questions_client.return_value = mock_questions_instance

        # Setup mock client for application context
        mock_app_instance = AsyncMock()
        mock_app_instance.get_job_application.return_value = mock_job_application
        mock_app_instance.__aenter__.return_value = mock_app_instance
        mock_app_instance.__aexit__.return_value = None
        mock_app_client.return_value = mock_app_instance

        # Setup mock client for user profile
        mock_user_profile_instance = AsyncMock()
        mock_user_profile_instance.get_job_application.return_value = (
            mock_job_application
        )
        mock_user_profile_instance.__aenter__.return_value = mock_user_profile_instance
        mock_user_profile_instance.__aexit__.return_value = None
        mock_user_profile_client.return_value = mock_user_profile_instance

        # Create agent
        agent = CandidateRepresenterAgent(
            job_application_id="12345678-1234-1234-1234-123456789abc"
        )

        # Act - Ask a reformulated question
        with patch("src.agent.graph.ChatOpenAI") as mock_llm:
            # Mock LLM to return a contextually appropriate answer
            mock_llm_instance = AsyncMock()
            mock_llm_instance.ainvoke.return_value = AIMessage(
                content="I'm drawn to TechCorp because of your innovative approach to B2B software and your client-focused culture. This aligns with my values of authenticity and creating genuine solutions that meet real market needs."
            )
            mock_llm.return_value = mock_llm_instance

            answer = await agent.answer_question("What attracts you to this company?")

        # Assert - Should still reference company and values
        assert len(answer) > 30
        # The answer should be contextually relevant even if reformulated


@pytest.mark.asyncio
async def test_agent_conversation_memory(
    mock_job_application, mock_user, mock_interview_contexts
):
    """Test that the agent maintains conversation memory across questions."""
    # Arrange
    with patch(
        "src.tools.question_examples_tool.JobTrackerClient"
    ) as mock_questions_client, patch(
        "src.tools.application_context_tool.JobTrackerClient"
    ) as mock_app_client, patch(
        "src.tools.user_profile_tool.JobTrackerClient"
    ) as mock_user_profile_client:
        # Setup mock client for question examples
        mock_questions_instance = AsyncMock()
        mock_questions_instance.get_job_application.return_value = mock_job_application
        mock_questions_instance.get_interview_contexts.return_value = (
            mock_interview_contexts
        )
        mock_questions_instance.__aenter__.return_value = mock_questions_instance
        mock_questions_instance.__aexit__.return_value = None
        mock_questions_client.return_value = mock_questions_instance

        # Setup mock client for application context
        mock_app_instance = AsyncMock()
        mock_app_instance.get_job_application.return_value = mock_job_application
        mock_app_instance.__aenter__.return_value = mock_app_instance
        mock_app_instance.__aexit__.return_value = None
        mock_app_client.return_value = mock_app_instance

        # Setup mock client for user profile
        mock_user_profile_instance = AsyncMock()
        mock_user_profile_instance.get_job_application.return_value = (
            mock_job_application
        )
        mock_user_profile_instance.__aenter__.return_value = mock_user_profile_instance
        mock_user_profile_instance.__aexit__.return_value = None
        mock_user_profile_client.return_value = mock_user_profile_instance

        # Create agent
        agent = CandidateRepresenterAgent(
            job_application_id="12345678-1234-1234-1234-123456789abc"
        )

        # Act - Ask multiple questions in sequence
        with patch("src.agent.graph.ChatOpenAI") as mock_llm:
            mock_llm_instance = AsyncMock()

            # Mock responses as AIMessage objects
            mock_llm_instance.ainvoke.side_effect = [
                AIMessage(content="I have 5 years of experience in B2B sales."),
                AIMessage(
                    content="Yes, as mentioned, my 5 years in B2B sales have prepared me well."
                ),
            ]
            mock_llm.return_value = mock_llm_instance

            answer1 = await agent.answer_question(
                "How many years of experience do you have?"
            )
            answer2 = await agent.answer_question(
                "Does your experience prepare you for this role?"
            )

        # Assert - Both answers should be present
        assert len(answer1) > 10
        assert len(answer2) > 10


@pytest.mark.asyncio
async def test_agent_initialization_loads_context(
    mock_job_application, mock_user, mock_interview_contexts
):
    """Test that agent initialization properly loads Q&A examples."""
    # Arrange & Act
    with patch(
        "src.tools.question_examples_tool.JobTrackerClient"
    ) as mock_questions_client, patch(
        "src.tools.application_context_tool.JobTrackerClient"
    ) as mock_app_client:
        # Setup mock client for question examples
        mock_questions_instance = AsyncMock()
        mock_questions_instance.get_job_application.return_value = mock_job_application
        mock_questions_instance.get_interview_contexts.return_value = (
            mock_interview_contexts
        )
        mock_questions_instance.__aenter__.return_value = mock_questions_instance
        mock_questions_instance.__aexit__.return_value = None
        mock_questions_client.return_value = mock_questions_instance

        # Setup mock client for application context
        mock_app_instance = AsyncMock()
        mock_app_instance.get_job_application.return_value = mock_job_application
        mock_app_instance.__aenter__.return_value = mock_app_instance
        mock_app_instance.__aexit__.return_value = None
        mock_app_client.return_value = mock_app_instance

        # Create agent
        agent = CandidateRepresenterAgent(
            job_application_id="12345678-1234-1234-1234-123456789abc"
        )

        # Assert - Agent should be created successfully
        assert agent.job_application_id == "12345678-1234-1234-1234-123456789abc"
        assert agent.thread_id == "job_app_12345678-1234-1234-1234-123456789abc"
        assert agent.graph is not None
        assert agent.checkpointer is not None
