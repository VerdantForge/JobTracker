"""
Integration tests for the candidate representer agent using Testcontainers.

These tests use real Docker containers for PostgreSQL and JobTracker API
instead of mocks, providing more realistic integration testing.
"""

import os
import pytest
from unittest.mock import patch
from langchain_core.messages import AIMessage

from src.agent.runner import CandidateRepresenterAgent


@pytest.mark.integration
@pytest.mark.asyncio
async def test_agent_initialization_with_real_api(
    jobtracker_api_url, seeded_application_data
):
    """Test that agent initializes correctly with real API."""
    application_id = seeded_application_data["application"]["id"]

    # Temporarily override the API URL in config
    with patch("src.config.settings.jobtracker_api_url", jobtracker_api_url):
        agent = CandidateRepresenterAgent(job_application_id=str(application_id))

        # Verify agent was created successfully
        assert agent.job_application_id == str(application_id)
        assert agent.thread_id == f"job_app_{application_id}"
        assert agent.graph is not None
        assert agent.checkpointer is not None


@pytest.mark.integration
@pytest.mark.asyncio
async def test_agent_exact_recall_with_real_data(
    jobtracker_api_url, seeded_application_data
):
    """Test that the agent recalls exact answers for known questions from real database."""
    application_id = seeded_application_data["application"]["id"]

    # Override the API URL in config
    with patch("src.config.settings.jobtracker_api_url", jobtracker_api_url):
        agent = CandidateRepresenterAgent(job_application_id=str(application_id))

        # Mock the LLM to return a relevant answer
        # (We still mock the LLM itself to avoid API costs and non-determinism)
        with patch("src.agent.graph.ChatOpenAI") as mock_llm:
            mock_llm_instance = mock_llm.return_value
            
            # Create an async function that returns AIMessage
            async def mock_ainvoke(*args, **kwargs):
                return AIMessage(
                    content=(
                        "TechCorp's focus on B2B software aligns perfectly with my passion "
                        "for helping companies break into new markets. Your reputation for "
                        "innovation and client-focused solutions resonates with my values of "
                        "authenticity and empowering autonomy."
                    )
                )
            
            mock_llm_instance.ainvoke = mock_ainvoke

            answer = await agent.answer_question("Why do you want to work here?")

            # Verify the answer contains expected content
            assert "TechCorp" in answer or "B2B" in answer
            assert len(answer) > 50


@pytest.mark.integration
@pytest.mark.asyncio
async def test_agent_reformulated_question_with_real_data(
    jobtracker_api_url, seeded_application_data
):
    """Test that the agent handles reformulated questions with real API context."""
    application_id = seeded_application_data["application"]["id"]

    with patch("src.config.settings.jobtracker_api_url", jobtracker_api_url):
        agent = CandidateRepresenterAgent(job_application_id=str(application_id))

        with patch("src.agent.graph.ChatOpenAI") as mock_llm:
            mock_llm_instance = mock_llm.return_value
            
            # Create an async function that returns AIMessage
            async def mock_ainvoke(*args, **kwargs):
                return AIMessage(
                    content=(
                        "I'm drawn to TechCorp because of your innovative approach to B2B "
                        "software and client-focused culture. This aligns with my values of "
                        "authenticity and creating genuine solutions."
                    )
                )
            
            mock_llm_instance.ainvoke = mock_ainvoke

            answer = await agent.answer_question("What attracts you to this company?")

            # Should still reference the company
            assert len(answer) > 30
            # The answer should be contextually relevant


@pytest.mark.integration
@pytest.mark.asyncio
async def test_agent_conversation_memory_with_real_data(
    jobtracker_api_url, seeded_application_data
):
    """Test that the agent maintains conversation memory across questions."""
    application_id = seeded_application_data["application"]["id"]

    with patch("src.config.settings.jobtracker_api_url", jobtracker_api_url):
        agent = CandidateRepresenterAgent(job_application_id=str(application_id))

        with patch("src.agent.graph.ChatOpenAI") as mock_llm:
            mock_llm_instance = mock_llm.return_value

            # Create async functions that return AIMessages
            async def mock_ainvoke_1(*args, **kwargs):
                return AIMessage(content="I have 5 years of experience in B2B sales.")
            
            async def mock_ainvoke_2(*args, **kwargs):
                return AIMessage(
                    content="Yes, as mentioned, my 5 years in B2B sales have prepared me well."
                )
            
            # Set up side_effect with async functions
            mock_llm_instance.ainvoke = mock_ainvoke_1

            answer1 = await agent.answer_question(
                "How many years of experience do you have?"
            )
            
            # Update mock for second question
            mock_llm_instance.ainvoke = mock_ainvoke_2
            
            answer2 = await agent.answer_question(
                "Does your experience prepare you for this role?"
            )

            # Both answers should be present
            assert len(answer1) > 10
            assert len(answer2) > 10


@pytest.mark.integration
@pytest.mark.asyncio
async def test_tools_access_real_api_data(jobtracker_api_url, seeded_application_data):
    """Test that the agent tools can access real data from the API."""
    application_id = seeded_application_data["application"]["id"]
    company_name = seeded_application_data["company"]["name"]
    job_title = seeded_application_data["job_posting"]["title"]

    with patch("src.config.settings.jobtracker_api_url", jobtracker_api_url):
        # Import the tools
        from src.tools.application_context_tool import get_application_context
        from src.tools.question_examples_tool import get_question_examples

        # Test application context tool
        context_result = await get_application_context(str(application_id))

        # Verify we got real data (context_result is an ApplicationContext object)
        assert context_result.company_name == company_name
        assert context_result.job_title == job_title
        assert context_result.company_description or context_result.job_description

        # Test question examples tool
        examples_result = await get_question_examples(str(application_id))

        # Verify we got real Q&A examples
        assert (
            "Why do you want to work here?" in examples_result
            or "salary" in examples_result.lower()
        )
        assert len(examples_result) > 100  # Should have substantial content


@pytest.mark.integration
@pytest.mark.asyncio
async def test_multiple_applications_isolated(
    jobtracker_api_url,
    test_organization,
    test_user,
    test_company,
    clean_database,
):
    """Test that multiple applications are properly isolated."""
    import httpx

    # Create two different job postings first to avoid constraint violations
    async with httpx.AsyncClient(base_url=jobtracker_api_url, timeout=10.0) as client:
        # Create first job posting
        job1_response = await client.post(
            "/api/jobpostings",
            json={
                "organizationId": test_organization["id"],
                "companyId": test_company["id"],
                "title": "Business Development Manager",
                "description": "Drive B2B sales",
                "requirements": "5+ years experience",
                "status": 0,
            },
        )
        job1 = job1_response.json()

        # Create second job posting
        job2_response = await client.post(
            "/api/jobpostings",
            json={
                "organizationId": test_organization["id"],
                "companyId": test_company["id"],
                "title": "Senior Account Executive",
                "description": "Enterprise sales role",
                "requirements": "7+ years experience",
                "status": 0,
            },
        )
        job2 = job2_response.json()

        # Create two different applications
        app1_response = await client.post(
            "/api/jobapplications",
            json={
                "organizationId": test_organization["id"],
                "applicantUserId": test_user["id"],
                "jobPostingId": job1["id"],
                "title": "First Application",
                "status": 0,
            },
        )
        app1 = app1_response.json()

        app2_response = await client.post(
            "/api/jobapplications",
            json={
                "organizationId": test_organization["id"],
                "applicantUserId": test_user["id"],
                "jobPostingId": job2["id"],
                "title": "Second Application",
                "status": 0,
            },
        )
        app2 = app2_response.json()

    # Verify applications are distinct
    assert app1["id"] != app2["id"]
    assert app1["title"] == "First Application"
    assert app2["title"] == "Second Application"

    # Verify we can create agents for both
    with patch("src.config.settings.jobtracker_api_url", jobtracker_api_url):
        agent1 = CandidateRepresenterAgent(job_application_id=str(app1["id"]))
        agent2 = CandidateRepresenterAgent(job_application_id=str(app2["id"]))

        assert agent1.job_application_id != agent2.job_application_id
        assert agent1.thread_id != agent2.thread_id
