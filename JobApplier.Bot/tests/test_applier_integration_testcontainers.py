"""
Integration tests for JobApplier.Bot using Testcontainers.

These tests use real Docker containers for PostgreSQL, JobTracker API, and
CandidateRepresenter.Bot, along with a real JobUp EasyApply mock server.

WARNING: These tests use REAL AI (OpenAI GPT models) and will incur API costs.
They are designed to validate that the AI configuration can successfully solve
a complete job application end-to-end.

Set OPENAI_API_KEY environment variable to run these tests.
"""

import asyncio
import os
import time
from pathlib import Path

import httpx
import pytest
import pytest_asyncio
import requests

# Import the JobUp server fixtures from the existing test module
from tests.test_jobup_easyapply.conftest import (
    jobup_server,
    clean_server_state,
    sample_cv_path,
)


@pytest.fixture
def check_openai_api_key():
    """Check that OpenAI API key is set before running AI tests."""
    if not os.getenv("OPENAI_API_KEY"):
        pytest.skip("OPENAI_API_KEY not set - skipping AI integration tests")


@pytest.mark.integration
@pytest.mark.ai
@pytest.mark.slow
@pytest.mark.skip(reason="Integration tests with real AI - run manually when needed")
class TestJobApplierIntegration:
    """
    Integration tests for the complete JobApplier.Bot workflow.

    These tests validate the full stack:
    - PostgreSQL database
    - JobTracker API with seeded data
    - CandidateRepresenter.Bot for question answering
    - JobUp EasyApply mock form
    - JobApplier.Bot with real browser automation and AI
    """

    @pytest.mark.asyncio
    async def test_environment_prerequisites(self, check_openai_api_key):
        """Verify that all environment prerequisites are met."""
        # Check OpenAI API key
        assert os.getenv("OPENAI_API_KEY"), "OPENAI_API_KEY must be set"

        # Check that test files exist
        test_dir = Path(__file__).parent
        cv_path = test_dir / "test_jobup_easyapply" / "data" / "example_cv.pdf"
        letter_path = (
            test_dir / "test_jobup_easyapply" / "data" / "example_motivation_letter.pdf"
        )

        assert cv_path.exists(), f"Test CV not found at {cv_path}"
        assert (
            letter_path.exists()
        ), f"Test motivation letter not found at {letter_path}"

    @pytest.mark.asyncio
    async def test_containers_health(
        self,
        check_openai_api_key,
        jobtracker_api_url,
        candidate_representer_url,
        jobup_server,
    ):
        """Verify that all containers are running and healthy."""
        # Test JobTracker API
        async with httpx.AsyncClient(timeout=10.0) as client:
            # Check organizations endpoint (any simple endpoint)
            response = await client.get(f"{jobtracker_api_url}/api/organizations")
            assert response.status_code == 200

        # Test CandidateRepresenter.Bot
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{candidate_representer_url}/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"

        # Test JobUp server
        response = requests.get(f"{jobup_server}/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    @pytest.mark.asyncio
    async def test_full_application_workflow_with_real_ai(
        self,
        check_openai_api_key,
        jobtracker_api_url,
        candidate_representer_url,
        jobup_server,
        clean_server_state,
        seeded_application_data,
    ):
        """
        Test the complete job application workflow with real AI.

        WARNING: This test uses real AI models and will incur OpenAI API costs.

        This test validates the entire system can solve a job application:
        1. Browser automation navigates to the JobUp form
        2. AI agent fills out personal details
        3. AI agent asks questions via CandidateRepresenter.Bot
        4. CandidateRepresenter.Bot fetches context from JobTracker
        5. Form is submitted with authentic answers
        6. Submission is validated for correctness
        """
        from main import apply_to_job_with_candidate_bot

        # Get test data
        application_id = seeded_application_data["application"]["id"]
        user = seeded_application_data["user"]

        # Prepare test files
        test_dir = Path(__file__).parent
        cv_path = test_dir / "test_jobup_easyapply" / "data" / "example_cv.pdf"
        motivation_letter_path = (
            test_dir / "test_jobup_easyapply" / "data" / "example_motivation_letter.pdf"
        )

        # Prepare applicant details
        applicant_details = {
            "firstname": "John",
            "lastname": "Doe",
            "email": "john.doe@example.com",
            "phone": "+41 79 123 45 67",
        }

        # Prepare start URL
        start_url = f"{jobup_server}/application/create/{application_id}/"

        print("\n" + "=" * 80)
        print("STARTING FULL AI INTEGRATION TEST")
        print("=" * 80)
        print(f"Application ID: {application_id}")
        print(f"JobTracker API: {jobtracker_api_url}")
        print(f"CandidateRepresenter.Bot: {candidate_representer_url}")
        print(f"JobUp Server: {jobup_server}")
        print(f"Start URL: {start_url}")
        print("=" * 80)
        print("\nWARNING: This test will make real API calls to OpenAI")
        print("and will incur costs. The test may take several minutes.\n")

        # Run the application with real AI
        # Since we're in an async context, run the sync function in an executor
        import concurrent.futures

        loop = asyncio.get_event_loop()
        with concurrent.futures.ThreadPoolExecutor() as pool:
            history = await loop.run_in_executor(
                pool,
                lambda: apply_to_job_with_candidate_bot(
                    start_url=start_url,
                    job_application_id=str(application_id),
                    job_application_type="JobUp EasyApply",
                    applicant_details=applicant_details,
                    cv_path=cv_path,
                    motivation_letter_path=motivation_letter_path,
                    candidate_representer_url=candidate_representer_url,
                ),
            )

        # Verify the agent completed successfully
        assert (
            history.is_successful()
        ), "Browser automation should complete successfully"

        print("\n" + "=" * 80)
        print("BROWSER AUTOMATION COMPLETED SUCCESSFULLY")
        print("=" * 80)

        # Now verify the submission
        await self._verify_form_submission(
            jobup_server, application_id, applicant_details, seeded_application_data
        )

    async def _verify_form_submission(
        self, jobup_server, application_id, applicant_details, seeded_application_data
    ):
        """
        Verify that the form was submitted correctly.

        Args:
            jobup_server: Base URL of JobUp server
            application_id: Application ID
            applicant_details: Expected applicant details
            seeded_application_data: Seeded test data for validation
        """
        print("\n" + "=" * 80)
        print("VERIFYING FORM SUBMISSION")
        print("=" * 80)

        # Find the submission file
        mock_server_dir = (
            Path(__file__).parent.parent.parent / "FormMocks" / "JobUpEasyApply"
        )
        submissions_dir = mock_server_dir / "submissions"

        if not submissions_dir.exists():
            pytest.fail(f"Submissions directory not found: {submissions_dir}")

        submission_files = list(submissions_dir.glob("*.json"))
        if not submission_files:
            pytest.fail("No submission files found - automation may have failed")

        # Get the most recent submission
        latest_submission_file = max(submission_files, key=lambda f: f.stat().st_mtime)
        submission_id = latest_submission_file.stem

        print(f"\nFound submission ID: {submission_id}")

        # Fetch submission data from API
        api_url = f"{jobup_server}/api/submissions/{submission_id}"
        response = requests.get(api_url)
        assert response.status_code == 200

        submission = response.json()
        assert submission["success"] is True

        print("\n✓ Submission marked as successful")

        # Verify personal details
        personal_data = submission["data"]["personal_data"]

        assert personal_data["firstname"] == applicant_details["firstname"]
        print(f"✓ First name: {personal_data['firstname']}")

        assert personal_data["lastname"] == applicant_details["lastname"]
        print(f"✓ Last name: {personal_data['lastname']}")

        assert personal_data["email"] == applicant_details["email"]
        print(f"✓ Email: {personal_data['email']}")

        assert personal_data["phone"] == applicant_details["phone"]
        print(f"✓ Phone: {personal_data['phone']}")

        assert personal_data["motivational_letter"] != ""
        print(
            f"✓ Motivation letter present ({len(personal_data['motivational_letter'])} chars)"
        )

        # Verify survey questions
        survey_questions = submission["data"]["survey_questions"]

        # Get the expected answers from the interview context
        interview_questions = seeded_application_data["interview_context"][
            "interviewQuestions"
        ]

        # Map questions to expected boolean answers
        # Based on the seeded data in conftest.py:
        # Q1: Culture knowledge -> Yes -> true
        # Q2: Location -> Yes -> true
        # Q3: B2B experience -> Yes -> true
        # Q4: Portfolio > 50 clients -> No/Quality focus -> false
        # Q5: English B2 -> Yes -> true

        expected_answers = {
            "question_1": "true",  # Culture and economic fabric
            "question_2": "true",  # Location near Lausanne
            "question_3": "true",  # B2B commercial experience
            "question_4": "false",  # Portfolio > 50 clients (answer indicates quality over quantity)
            "question_5": "true",  # English knowledge B2
        }

        print("\n✓ Survey Questions:")
        all_correct = True
        for question_key, expected_value in expected_answers.items():
            actual_value = survey_questions.get(question_key)
            is_correct = actual_value == expected_value

            if is_correct:
                print(
                    f"  ✓ {question_key}: {actual_value} (expected: {expected_value})"
                )
            else:
                print(
                    f"  ✗ {question_key}: {actual_value} (expected: {expected_value})"
                )
                all_correct = False

        # For this AI test, we allow some flexibility since the AI might interpret
        # questions differently. We require at least 4 out of 5 to be correct.
        correct_count = sum(
            1 for k, v in expected_answers.items() if survey_questions.get(k) == v
        )

        print(f"\n✓ Survey accuracy: {correct_count}/5 questions answered as expected")

        # We require at least 4/5 correct for the test to pass
        assert (
            correct_count >= 4
        ), f"Expected at least 4/5 questions correct, got {correct_count}/5"

        # Verify documents were uploaded
        documents = submission["data"]["documents"]
        assert len(documents["cv"]) >= 1, "CV file should be uploaded"
        print(f"\n✓ Documents uploaded: {len(documents['cv'])} CV file(s)")

        cv_doc = documents["cv"][0]
        assert cv_doc["size"] > 0
        assert cv_doc["content_type"] == "application/pdf"
        print(f"  ✓ CV file size: {cv_doc['size']} bytes")
        print(f"  ✓ CV content type: {cv_doc['content_type']}")

        print("\n" + "=" * 80)
        print("FORM SUBMISSION VERIFICATION COMPLETE")
        print("=" * 80)
        print("\n✅ ALL VALIDATIONS PASSED!")
        print(f"✅ Personal details filled correctly")
        print(f"✅ Survey questions: {correct_count}/5 answered as expected")
        print(f"✅ Documents uploaded successfully")
        print("\n" + "=" * 80)

    @pytest.mark.asyncio
    async def test_candidate_bot_conversation_lifecycle(
        self,
        check_openai_api_key,
        candidate_representer_url,
        seeded_application_data,
    ):
        """
        Test that conversations with CandidateRepresenter.Bot are properly managed.

        This validates:
        1. Conversation can be created
        2. Questions can be asked
        3. Conversation can be deleted
        """
        application_id = seeded_application_data["application"]["id"]

        # Create a conversation
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{candidate_representer_url}/conversations",
                json={"job_application_id": str(application_id)},
            )
            assert response.status_code == 201  # Created
            data = response.json()
            conversation_id = data["conversation_id"]

            print(f"\n✓ Conversation created: {conversation_id}")

            # Ask a question
            response = await client.post(
                f"{candidate_representer_url}/conversations/{conversation_id}/messages",
                json={"message": "Why do you want to work here?"},
            )
            assert response.status_code == 200
            data = response.json()
            answer = data["answer"]

            print(f"✓ Question asked, received answer ({len(answer)} chars)")
            assert len(answer) > 50, "Answer should be substantial"

            # Verify answer contains relevant context from seeded data
            # The answer should mention TechCorp SA or related concepts
            answer_lower = answer.lower()
            has_context = (
                "techcorp" in answer_lower
                or "b2b" in answer_lower
                or "swiss" in answer_lower
                or "market" in answer_lower
            )
            assert has_context, "Answer should contain context from the job posting"
            print(f"✓ Answer contains relevant context from job posting")

            # Delete the conversation
            response = await client.delete(
                f"{candidate_representer_url}/conversations/{conversation_id}"
            )
            assert (
                response.status_code == 204
            )  # No Content is the correct status for DELETE

            print(f"✓ Conversation deleted successfully")

    @pytest.mark.asyncio
    async def test_verify_interview_context_accessible(
        self,
        check_openai_api_key,
        jobtracker_api_url,
        seeded_application_data,
    ):
        """
        Verify that the seeded interview context is accessible via the API.

        This ensures CandidateRepresenter.Bot can fetch the necessary context.
        """
        interview_context_id = seeded_application_data["interview_context"]["id"]

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{jobtracker_api_url}/api/interviewcontexts/{interview_context_id}"
            )
            assert response.status_code == 200

            context = response.json()
            assert "questions" in context
            questions = context["questions"]

            print(f"\n✓ Interview context accessible")
            print(f"✓ Found {len(questions)} interview questions:")

            for q in questions:
                print(f"  - {q['question'][:60]}...")

            # Verify we have the expected questions
            assert len(questions) >= 5, "Should have at least 5 interview questions"


# Helper to run these tests manually with proper markers
def pytest_configure(config):
    """Register custom markers."""
    config.addinivalue_line(
        "markers", "ai: marks tests that use real AI and incur API costs"
    )


if __name__ == "__main__":
    print("To run these integration tests:")
    print("\n# Run all integration tests (requires OPENAI_API_KEY):")
    print(
        "pytest tests/test_applier_integration_testcontainers.py -v -s -m integration"
    )
    print("\n# Run only the full workflow test:")
    print(
        "pytest tests/test_applier_integration_testcontainers.py::TestJobApplierIntegration::test_full_application_workflow_with_real_ai -v -s"
    )
    print("\n# Skip AI tests (if you don't have API key):")
    print('pytest tests/ -v -m "not ai"')
    print("\nWARNING: AI tests will make real API calls to OpenAI and incur costs!\n")
