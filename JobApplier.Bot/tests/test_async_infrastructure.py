"""
Integration tests for JobApplier.Bot async infrastructure.

These tests validate that the async message handling and browser automation
integration work correctly on Windows and other platforms, without requiring
actual browser launches for most tests.
"""

import asyncio
import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, Mock, patch
from uuid import UUID, uuid4

import pytest
import pytest_asyncio
from browser_use import AgentHistoryList

from src.handlers.application_handler import ApplicationHandler
from src.messaging.message_models import JobApplicationAssignedMessage


class TestAsyncInfrastructure:
    """
    Test suite for async infrastructure and integration points.

    These tests validate the async flow without requiring actual browser automation,
    making them fast and suitable for CI/CD pipelines.
    """

    @pytest.mark.asyncio
    async def test_async_apply_to_job_can_be_called(self):
        """
        Test that apply_to_job is properly async and can be awaited.

        This validates the refactoring from sync to async.
        """
        from main import apply_to_job
        from browser_use import Tools
        import inspect

        # Verify function is async
        assert inspect.iscoroutinefunction(apply_to_job), "apply_to_job should be async"

    @pytest.mark.asyncio
    async def test_async_apply_to_job_with_candidate_bot_can_be_called(self):
        """
        Test that apply_to_job_with_candidate_bot is properly async.

        This validates the async wrapper function.
        """
        from main import apply_to_job_with_candidate_bot
        import inspect

        # Verify function is async
        assert inspect.iscoroutinefunction(
            apply_to_job_with_candidate_bot
        ), "apply_to_job_with_candidate_bot should be async"

    @pytest.mark.asyncio
    async def test_handler_processes_message_async(self):
        """
        Test that the application handler properly handles messages asynchronously.

        This test validates the full async flow from message receipt to processing,
        using mocks to avoid actual browser automation.
        """
        # Create test message
        app_id = uuid4()
        user_id = uuid4()
        message = JobApplicationAssignedMessage(
            job_application_id=app_id,
            assigned_to_user_id=user_id,
            assigned_at="2025-10-21T06:00:00Z",
        )

        # Mock the JobTracker client
        with patch("src.handlers.application_handler.JobTrackerClient") as MockClient:
            mock_client_instance = AsyncMock()
            MockClient.return_value = mock_client_instance

            # Setup context manager
            mock_client_instance.__aenter__.return_value = mock_client_instance
            mock_client_instance.__aexit__.return_value = None

            # Mock application data
            mock_application = MagicMock()
            mock_application.job_posting = MagicMock()
            mock_application.job_posting.application_link = "http://example.com/apply"
            mock_application.job_posting.application_type = 1
            mock_application.applicant_user = MagicMock()
            mock_application.applicant_user.display_name = "Test User"
            mock_application.applicant_user.profile_values = "Test values"
            mock_application.applicant_user_id = user_id
            mock_application.resume_id = uuid4()

            mock_client_instance.get_job_application.return_value = mock_application

            # Mock resume download
            mock_client_instance.download_resume = AsyncMock()

            # Mock the browser automation
            with patch(
                "src.handlers.application_handler.apply_to_job_with_candidate_bot"
            ) as mock_apply:
                # Create a mock history
                mock_history = MagicMock(spec=AgentHistoryList)
                mock_history.is_successful.return_value = True
                mock_apply.return_value = mock_history

                # Create handler and process message
                handler = ApplicationHandler()
                await handler.handle_application_assigned(message)

                # Verify the flow
                mock_client_instance.update_status.assert_any_call(app_id, status=1)
                mock_client_instance.get_job_application.assert_called_once_with(app_id)
                mock_client_instance.download_resume.assert_called_once()
                mock_apply.assert_called_once()
                mock_client_instance.update_status.assert_any_call(app_id, status=2)
                mock_client_instance.add_note.assert_called()

    @pytest.mark.asyncio
    async def test_handler_reassigns_on_browser_error(self):
        """
        Test that the handler properly reassigns to human when browser automation fails.

        This validates error handling and reassignment logic.
        """
        # Create test message
        app_id = uuid4()
        user_id = uuid4()
        message = JobApplicationAssignedMessage(
            job_application_id=app_id,
            assigned_to_user_id=user_id,
            assigned_at="2025-10-21T06:00:00Z",
        )

        # Mock the JobTracker client
        with patch("src.handlers.application_handler.JobTrackerClient") as MockClient:
            mock_client_instance = AsyncMock()
            MockClient.return_value = mock_client_instance

            # Setup context manager
            mock_client_instance.__aenter__.return_value = mock_client_instance
            mock_client_instance.__aexit__.return_value = None

            # Mock application data
            mock_application = MagicMock()
            mock_application.job_posting = MagicMock()
            mock_application.job_posting.application_link = "http://example.com/apply"
            mock_application.job_posting.application_type = 1
            mock_application.applicant_user = MagicMock()
            mock_application.applicant_user.display_name = "Test User"
            mock_application.applicant_user_id = user_id
            mock_application.resume_id = uuid4()

            mock_client_instance.get_job_application.return_value = mock_application

            # Mock resume download
            mock_client_instance.download_resume = AsyncMock()

            # Mock the browser automation to raise an error
            with patch(
                "src.handlers.application_handler.apply_to_job_with_candidate_bot"
            ) as mock_apply:
                mock_apply.side_effect = RuntimeError("Browser automation failed")

                # Create handler and process message
                handler = ApplicationHandler()
                await handler.handle_application_assigned(message)

                # Verify reassignment happened
                mock_client_instance.assign_application.assert_called_once_with(
                    app_id, user_id
                )
                # Verify note was added with error
                add_note_calls = mock_client_instance.add_note.call_args_list
                assert any(
                    "Bot error" in str(call) or "could not complete" in str(call)
                    for call in add_note_calls
                ), "Should add note about bot error"

    @pytest.mark.asyncio
    async def test_handler_handles_missing_resume(self):
        """
        Test that the handler properly handles missing resume by reassigning.
        """
        # Create test message
        app_id = uuid4()
        user_id = uuid4()
        message = JobApplicationAssignedMessage(
            job_application_id=app_id,
            assigned_to_user_id=user_id,
            assigned_at="2025-10-21T06:00:00Z",
        )

        # Mock the JobTracker client
        with patch("src.handlers.application_handler.JobTrackerClient") as MockClient:
            mock_client_instance = AsyncMock()
            MockClient.return_value = mock_client_instance

            # Setup context manager
            mock_client_instance.__aenter__.return_value = mock_client_instance
            mock_client_instance.__aexit__.return_value = None

            # Mock application data WITHOUT resume
            mock_application = MagicMock()
            mock_application.job_posting = MagicMock()
            mock_application.job_posting.application_link = "http://example.com/apply"
            mock_application.applicant_user = MagicMock()
            mock_application.applicant_user_id = user_id
            mock_application.resume_id = None  # No resume!

            mock_client_instance.get_job_application.return_value = mock_application

            # Create handler and process message
            handler = ApplicationHandler()
            await handler.handle_application_assigned(message)

            # Verify reassignment happened
            mock_client_instance.assign_application.assert_called_once_with(
                app_id, user_id
            )
            # Verify note mentions resume
            add_note_calls = mock_client_instance.add_note.call_args_list
            assert any(
                "resume" in str(call).lower() for call in add_note_calls
            ), "Should add note about missing resume"

    @pytest.mark.asyncio
    async def test_handler_handles_missing_application_link(self):
        """
        Test that the handler properly handles missing application link by reassigning.
        """
        # Create test message
        app_id = uuid4()
        user_id = uuid4()
        message = JobApplicationAssignedMessage(
            job_application_id=app_id,
            assigned_to_user_id=user_id,
            assigned_at="2025-10-21T06:00:00Z",
        )

        # Mock the JobTracker client
        with patch("src.handlers.application_handler.JobTrackerClient") as MockClient:
            mock_client_instance = AsyncMock()
            MockClient.return_value = mock_client_instance

            # Setup context manager
            mock_client_instance.__aenter__.return_value = mock_client_instance
            mock_client_instance.__aexit__.return_value = None

            # Mock application data WITHOUT application link
            mock_application = MagicMock()
            mock_application.job_posting = MagicMock()
            mock_application.job_posting.application_link = None  # No link!
            mock_application.applicant_user = MagicMock()
            mock_application.applicant_user_id = user_id
            mock_application.resume_id = uuid4()

            mock_client_instance.get_job_application.return_value = mock_application

            # Create handler and process message
            handler = ApplicationHandler()
            await handler.handle_application_assigned(message)

            # Verify reassignment happened
            mock_client_instance.assign_application.assert_called_once_with(
                app_id, user_id
            )
            # Verify note mentions application link
            add_note_calls = mock_client_instance.add_note.call_args_list
            assert any(
                "link" in str(call).lower() for call in add_note_calls
            ), "Should add note about missing application link"

    @pytest.mark.asyncio
    async def test_conversation_cleanup_on_success(self):
        """
        Test that conversation cleanup happens even on success.
        """
        from main import apply_to_job_with_candidate_bot
        from pathlib import Path

        # Mock the tool creation
        with patch("main.create_candidate_question_answer_tool") as mock_create_tool:
            # Create a proper async function for the tool (not AsyncMock)
            async def mock_tool_func(question: str):
                return "Mock answer"

            mock_cleanup_func = Mock()
            mock_create_tool.return_value = (mock_tool_func, mock_cleanup_func)

            # Mock the apply_to_job function
            with patch("main.apply_to_job") as mock_apply:
                mock_history = MagicMock(spec=AgentHistoryList)
                mock_apply.return_value = mock_history

                # Call the function
                test_cv_path = Path("/tmp/test.pdf")
                await apply_to_job_with_candidate_bot(
                    start_url="http://example.com",
                    job_application_id="test-123",
                    job_application_type="Test",
                    applicant_details={"name": "Test"},
                    cv_path=test_cv_path,
                    motivation_letter_path=test_cv_path,
                )

                # Verify cleanup was called
                mock_cleanup_func.assert_called_once()

    @pytest.mark.asyncio
    async def test_conversation_cleanup_on_error(self):
        """
        Test that conversation cleanup happens even when browser automation fails.
        """
        from main import apply_to_job_with_candidate_bot
        from pathlib import Path

        # Mock the tool creation
        with patch("main.create_candidate_question_answer_tool") as mock_create_tool:
            # Create a proper async function for the tool (not AsyncMock)
            async def mock_tool_func(question: str):
                return "Mock answer"

            mock_cleanup_func = Mock()
            mock_create_tool.return_value = (mock_tool_func, mock_cleanup_func)

            # Mock the apply_to_job function to raise an error
            with patch("main.apply_to_job") as mock_apply:
                mock_apply.side_effect = RuntimeError("Browser error")

                # Call the function and expect error
                test_cv_path = Path("/tmp/test.pdf")
                with pytest.raises(RuntimeError, match="Browser error"):
                    await apply_to_job_with_candidate_bot(
                        start_url="http://example.com",
                        job_application_id="test-123",
                        job_application_type="Test",
                        applicant_details={"name": "Test"},
                        cv_path=test_cv_path,
                        motivation_letter_path=test_cv_path,
                    )

                # Verify cleanup was still called
                mock_cleanup_func.assert_called_once()

    @pytest.mark.asyncio
    async def test_applicant_details_extraction(self):
        """
        Test that applicant details are properly extracted from user profile.
        """
        handler = ApplicationHandler()

        # Create mock application with user profile
        mock_application = MagicMock()
        mock_application.applicant_user = MagicMock()
        mock_application.applicant_user.display_name = "John Doe"
        mock_application.applicant_user.profile_values = "Authenticity, teamwork"
        mock_application.applicant_user.profile_skills_and_strengths = (
            "Communication, analysis"
        )
        mock_application.applicant_user.profile_industries_and_roles = (
            "B2B sales, technology"
        )
        mock_application.applicant_user.profile_career_ambitions = (
            "Lead a team, drive growth"
        )

        # Extract details
        details = handler._extract_applicant_details(mock_application)

        # Verify all fields are extracted
        assert details["name"] == "John Doe"
        assert details["profile_values"] == "Authenticity, teamwork"
        assert details["skills"] == "Communication, analysis"
        assert details["industries_and_roles"] == "B2B sales, technology"
        assert details["career_ambitions"] == "Lead a team, drive growth"

    @pytest.mark.asyncio
    async def test_application_type_name_mapping(self):
        """
        Test that application type codes are properly mapped to names.
        """
        handler = ApplicationHandler()

        # Note: The actual mapping in application_handler.py appears to default to Generic Form
        # Let's verify what the actual implementation returns
        assert handler._get_application_type_name(1) == "External Portal"
        assert handler._get_application_type_name(2) == "Internal ATS"
        assert handler._get_application_type_name(3) == "Generic Form"
        assert handler._get_application_type_name(None) == "Generic Form"
        assert handler._get_application_type_name(999) == "Generic Form"

    @pytest.mark.asyncio
    async def test_handler_reassigns_on_bot_failure(self):
        """
        Test that handler reassigns to human when bot fails to complete application.
        """
        app_id = UUID("12345678-1234-5678-9abc-123456789012")
        user_id = UUID("87654321-4321-8765-cba9-876543210987")

        # Create a message
        message = JobApplicationAssignedMessage(
            job_application_id=app_id,
            assigned_to_user_id=user_id,
            assigned_at="2025-10-21T06:00:00Z",
        )

        # Mock the JobTracker client
        with patch("src.handlers.application_handler.JobTrackerClient") as MockClient:
            mock_client_instance = AsyncMock()
            MockClient.return_value = mock_client_instance

            # Setup context manager
            mock_client_instance.__aenter__.return_value = mock_client_instance
            mock_client_instance.__aexit__.return_value = None

            # Mock application data
            mock_application = MagicMock()
            mock_application.job_posting = MagicMock()
            mock_application.job_posting.application_link = "http://example.com/apply"
            mock_application.job_posting.application_type = 1
            mock_application.applicant_user = MagicMock()
            mock_application.applicant_user.display_name = "Test User"
            mock_application.applicant_user.profile_values = "Test values"
            mock_application.applicant_user_id = user_id
            mock_application.resume_id = uuid4()

            mock_client_instance.get_job_application.return_value = mock_application

            # Mock resume download
            mock_client_instance.download_resume = AsyncMock()

            # Mock the browser automation to return failed history
            with patch(
                "src.handlers.application_handler.apply_to_job_with_candidate_bot"
            ) as mock_apply:
                # Create a mock history that indicates failure
                mock_history = MagicMock(spec=AgentHistoryList)
                mock_history.is_successful.return_value = False  # Bot failed
                mock_apply.return_value = mock_history

                # Create handler and process message
                handler = ApplicationHandler()
                await handler.handle_application_assigned(message)

                # Verify the flow up to browser automation
                mock_client_instance.update_status.assert_any_call(app_id, status=1)
                mock_client_instance.get_job_application.assert_called_once_with(app_id)
                mock_client_instance.download_resume.assert_called_once()
                mock_apply.assert_called_once()

                # Verify that application was reassigned (not marked as submitted)
                mock_client_instance.assign_application.assert_called_once_with(
                    app_id, user_id
                )
                # Should call update_status at least twice (initial + reassign)
                assert mock_client_instance.update_status.call_count >= 2

                # Verify note about bot failure was added
                mock_client_instance.add_note.assert_called()
                note_calls = mock_client_instance.add_note.call_args_list
                assert any(
                    "failed to submit" in str(call).lower() for call in note_calls
                ), "Should add note about bot failure"

    @pytest.mark.asyncio
    async def test_handler_reassigns_on_bot_incomplete(self):
        """
        Test that handler reassigns to human when bot doesn't complete (returns None).
        """
        app_id = UUID("12345678-1234-5678-9abc-123456789012")
        user_id = UUID("87654321-4321-8765-cba9-876543210987")

        # Create a message
        message = JobApplicationAssignedMessage(
            job_application_id=app_id,
            assigned_to_user_id=user_id,
            assigned_at="2025-10-21T06:00:00Z",
        )

        # Mock the JobTracker client
        with patch("src.handlers.application_handler.JobTrackerClient") as MockClient:
            mock_client_instance = AsyncMock()
            MockClient.return_value = mock_client_instance

            # Setup context manager
            mock_client_instance.__aenter__.return_value = mock_client_instance
            mock_client_instance.__aexit__.return_value = None

            # Mock application data
            mock_application = MagicMock()
            mock_application.job_posting = MagicMock()
            mock_application.job_posting.application_link = "http://example.com/apply"
            mock_application.job_posting.application_type = 1
            mock_application.applicant_user = MagicMock()
            mock_application.applicant_user.display_name = "Test User"
            mock_application.applicant_user.profile_values = "Test values"
            mock_application.applicant_user_id = user_id
            mock_application.resume_id = uuid4()

            mock_client_instance.get_job_application.return_value = mock_application

            # Mock resume download
            mock_client_instance.download_resume = AsyncMock()

            # Mock the browser automation to return incomplete history
            with patch(
                "src.handlers.application_handler.apply_to_job_with_candidate_bot"
            ) as mock_apply:
                # Create a mock history that indicates incomplete
                mock_history = MagicMock(spec=AgentHistoryList)
                mock_history.is_successful.return_value = None  # Bot didn't complete
                mock_apply.return_value = mock_history

                # Create handler and process message
                handler = ApplicationHandler()
                await handler.handle_application_assigned(message)

                # Verify the flow up to browser automation
                mock_client_instance.update_status.assert_any_call(app_id, status=1)
                mock_client_instance.get_job_application.assert_called_once_with(app_id)
                mock_client_instance.download_resume.assert_called_once()
                mock_apply.assert_called_once()

                # Verify that application was reassigned (not marked as submitted)
                mock_client_instance.assign_application.assert_called_once_with(
                    app_id, user_id
                )
                # Should call update_status at least twice (initial + reassign)
                assert mock_client_instance.update_status.call_count >= 2

                # Verify note about bot not completing was added
                mock_client_instance.add_note.assert_called()
                note_calls = mock_client_instance.add_note.call_args_list
                assert any(
                    "did not complete" in str(call).lower() for call in note_calls
                ), "Should add note about bot not completing"


@pytest.mark.integration
@pytest.mark.slow
class TestAsyncInfrastructureWithContainers:
    """
    Integration tests that use real containers.

    These tests validate the complete async infrastructure with real
    JobTracker API and CandidateRepresenter.Bot instances.
    """

    @pytest.mark.asyncio
    async def test_handler_with_real_api_no_browser(
        self,
        jobtracker_api_url,
        candidate_representer_url,
        seeded_application_data,
    ):
        """
        Test the handler with real API but mocked browser automation.

        This validates the async flow with real API calls but avoids
        actual browser launches.
        """
        import httpx

        app_id = UUID(seeded_application_data["application"]["id"])
        user_id = UUID(seeded_application_data["user"]["id"])

        # First, create and upload a test resume
        test_cv_path = (
            Path(__file__).parent / "test_jobup_easyapply" / "data" / "example_cv.pdf"
        )

        if not test_cv_path.exists():
            pytest.skip(f"Test CV not found at {test_cv_path}")

        async with httpx.AsyncClient(timeout=30.0) as client:
            # Upload resume
            with open(test_cv_path, "rb") as f:
                files = {"file": ("example_cv.pdf", f, "application/pdf")}
                response = await client.post(
                    f"{jobtracker_api_url}/api/resumes",
                    files=files,
                    data={
                        "organizationId": seeded_application_data["organization"]["id"],
                        "userId": user_id,
                        "title": "Test Resume",
                    },
                )
                response.raise_for_status()
                resume_data = response.json()
                resume_id = resume_data["id"]

            # Update application with resume and application link
            response = await client.put(
                f"{jobtracker_api_url}/api/jobapplications/{app_id}",
                json={
                    "id": str(app_id),
                    "organizationId": seeded_application_data["organization"]["id"],
                    "applicantUserId": str(user_id),
                    "jobPostingId": seeded_application_data["job_posting"]["id"],
                    "title": "Test Application",
                    "status": 0,
                    "resumeId": resume_id,
                },
            )
            response.raise_for_status()

            # Update job posting with application link
            job_posting_id = seeded_application_data["job_posting"]["id"]
            job_posting = await client.get(
                f"{jobtracker_api_url}/api/jobpostings/{job_posting_id}"
            )
            job_posting_data = job_posting.json()
            job_posting_data["applicationLink"] = "http://example.com/apply"

            response = await client.put(
                f"{jobtracker_api_url}/api/jobpostings/{job_posting_id}",
                json=job_posting_data,
            )
            response.raise_for_status()

        # Create test message
        message = JobApplicationAssignedMessage(
            job_application_id=app_id,
            assigned_to_user_id=UUID(
                seeded_application_data["organization"]["id"]
            ),  # Assign to org for testing
            assigned_at="2025-10-21T06:00:00Z",
        )

        # Mock the browser automation
        with patch(
            "src.handlers.application_handler.apply_to_job_with_candidate_bot"
        ) as mock_apply:
            # Create a mock history
            mock_history = MagicMock(spec=AgentHistoryList)
            mock_history.is_successful.return_value = True
            mock_apply.return_value = mock_history

            # Process message with handler
            from src.handlers.application_handler import ApplicationHandler
            from src.config import settings

            # Update settings to point to test APIs
            settings.jobtracker_api_url = jobtracker_api_url
            settings.candidate_representer_url = candidate_representer_url

            handler = ApplicationHandler()
            await handler.handle_application_assigned(message)

            # Verify browser automation was called
            mock_apply.assert_called_once()
            call_kwargs = mock_apply.call_args[1]
            assert call_kwargs["start_url"] == "http://example.com/apply"
            assert str(call_kwargs["job_application_id"]) == str(app_id)
            assert call_kwargs["candidate_representer_url"] == candidate_representer_url

        # Verify application status was updated to Submitted
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{jobtracker_api_url}/api/jobapplications/{app_id}"
            )
            response.raise_for_status()
            updated_app = response.json()
            assert updated_app["status"] == 2, "Status should be Submitted (2)"


if __name__ == "__main__":
    print("To run these tests:")
    print("\n# Run fast unit tests (no containers):")
    print("pytest tests/test_async_infrastructure.py::TestAsyncInfrastructure -v -s")
    print("\n# Run integration tests with containers:")
    print(
        'pytest tests/test_async_infrastructure.py::TestAsyncInfrastructureWithContainers -v -s -m "integration"'
    )
    print("\n# Run all async infrastructure tests:")
    print("pytest tests/test_async_infrastructure.py -v -s")
