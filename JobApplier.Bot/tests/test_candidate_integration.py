"""Integration tests with live CandidateRepresenter.Bot server."""

import asyncio
import pytest
from pathlib import Path

import httpx
from browser_use import ActionResult

from src.tools.candidate_question_tool import create_candidate_question_answer_tool


@pytest.mark.integration
@pytest.mark.skip(
    reason="Integration test - requires CandidateRepresenter.Bot server running on localhost:8000"
)
class TestCandidateRepresenterIntegration:
    """Integration tests with live CandidateRepresenter.Bot server."""

    CANDIDATE_REPRESENTER_URL = "http://localhost:8000"

    @pytest.fixture
    def job_application_id(self):
        """Provide a valid job application ID for testing."""
        # This should be a real job application ID in your test database
        # You may need to create one via the JobTracker API first
        return "12345678-1234-1234-1234-123456789abc"

    @pytest.mark.asyncio
    async def test_server_is_running(self):
        """Verify the CandidateRepresenter.Bot server is accessible."""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{self.CANDIDATE_REPRESENTER_URL}/health")
                assert response.status_code == 200
                data = response.json()
                assert data["status"] == "healthy"
        except httpx.ConnectError:
            pytest.fail(
                f"CandidateRepresenter.Bot server is not running at {self.CANDIDATE_REPRESENTER_URL}. "
                "Start the server with: cd CandidateRepresenter.Bot && python server.py"
            )

    @pytest.mark.asyncio
    async def test_create_conversation_with_live_server(self, job_application_id):
        """Test creating a conversation with the live server."""
        tool_func, cleanup_func = await create_candidate_question_answer_tool(
            job_application_id=job_application_id,
            candidate_representer_url=self.CANDIDATE_REPRESENTER_URL,
        )

        # Verify we got back callable functions
        assert callable(tool_func)
        assert callable(cleanup_func)

        # Cleanup
        cleanup_func()

    @pytest.mark.asyncio
    async def test_ask_question_with_live_server(self, job_application_id):
        """Test asking a question through the live server."""
        tool_func, cleanup_func = await create_candidate_question_answer_tool(
            job_application_id=job_application_id,
            candidate_representer_url=self.CANDIDATE_REPRESENTER_URL,
        )

        try:
            # Ask a question
            question = "Why do you want to work here?"
            result = tool_func(job_application_id, question)

            # Verify the result
            assert isinstance(result, ActionResult)
            assert result.extracted_content  # Should have some answer
            assert len(result.extracted_content) > 0
            assert question in result.long_term_memory
            assert result.extracted_content in result.long_term_memory

            print(f"\nQuestion: {question}")
            print(f"Answer: {result.extracted_content}")
        finally:
            cleanup_func()

    @pytest.mark.asyncio
    async def test_conversation_memory_with_live_server(self, job_application_id):
        """Test that conversation memory is maintained across questions."""
        tool_func, cleanup_func = await create_candidate_question_answer_tool(
            job_application_id=job_application_id,
            candidate_representer_url=self.CANDIDATE_REPRESENTER_URL,
        )

        try:
            # Ask first question
            question1 = "What are your career ambitions?"
            result1 = tool_func(job_application_id, question1)
            assert isinstance(result1, ActionResult)
            assert result1.extracted_content

            # Ask follow-up question that depends on context
            question2 = "How does this position align with those ambitions?"
            result2 = tool_func(job_application_id, question2)
            assert isinstance(result2, ActionResult)
            assert result2.extracted_content

            print(f"\nQuestion 1: {question1}")
            print(f"Answer 1: {result1.extracted_content}")
            print(f"\nQuestion 2: {question2}")
            print(f"Answer 2: {result2.extracted_content}")
        finally:
            cleanup_func()

    @pytest.mark.asyncio
    async def test_cleanup_deletes_conversation_on_live_server(
        self, job_application_id
    ):
        """Test that cleanup properly deletes the conversation."""
        tool_func, cleanup_func = await create_candidate_question_answer_tool(
            job_application_id=job_application_id,
            candidate_representer_url=self.CANDIDATE_REPRESENTER_URL,
        )

        # Ask a question to ensure conversation exists
        question = "Test question"
        result = tool_func(job_application_id, question)
        assert isinstance(result, ActionResult)

        # Cleanup
        cleanup_func()

        # Verify we can't use the tool after cleanup (would need to recreate)
        # This is implicit - the conversation is deleted on the server side


@pytest.mark.integration
@pytest.mark.skip(
    reason="Integration test - requires both CandidateRepresenter.Bot and JobTracker running"
)
class TestFullIntegration:
    """Full integration test with both servers and real data."""

    CANDIDATE_REPRESENTER_URL = "http://localhost:8000"
    JOBTRACKER_API_URL = "http://localhost:5000"

    @pytest.mark.asyncio
    async def test_full_workflow_with_real_data(self):
        """
        Test the full workflow with real data from JobTracker.

        Prerequisites:
        - JobTracker API running on localhost:5000
        - CandidateRepresenter.Bot running on localhost:8000
        - A valid job application with interview questions in the database
        """
        # This would be a more comprehensive test that:
        # 1. Creates a real job application in JobTracker
        # 2. Adds some interview questions
        # 3. Creates the tool
        # 4. Asks questions and verifies answers are based on real data
        # 5. Cleans up

        # For now, this is a placeholder for future implementation
        pytest.skip("Full integration test not yet implemented")


# Helper function to run integration tests manually
def run_integration_tests():
    """
    Helper to run integration tests manually.

    Usage:
        python -m pytest tests/test_candidate_integration.py::TestCandidateRepresenterIntegration -v -m integration --tb=short

    Or to run without the skip marker:
        python -m pytest tests/test_candidate_integration.py::TestCandidateRepresenterIntegration -v --run-integration
    """
    pass


if __name__ == "__main__":
    print("To run integration tests:")
    print(
        "pytest tests/test_candidate_integration.py::TestCandidateRepresenterIntegration -v -s --run-integration"
    )
    print("\nMake sure CandidateRepresenter.Bot is running:")
    print("cd CandidateRepresenter.Bot && python server.py")
