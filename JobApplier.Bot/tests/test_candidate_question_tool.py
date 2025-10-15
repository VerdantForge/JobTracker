"""Tests for the candidate question tool generator."""

import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from browser_use import ActionResult

from src.tools.candidate_question_tool import create_candidate_question_answer_tool


class TestCandidateQuestionTool:
    """Test suite for the candidate question tool generator."""

    @pytest.mark.asyncio
    async def test_tool_creation_creates_conversation(self):
        """Test that tool creation successfully creates a conversation."""
        job_application_id = "test-app-123"
        conversation_id = f"job_app_{job_application_id}"

        # Mock the HTTP client
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = {
                "conversation_id": conversation_id,
                "job_application_id": job_application_id,
                "message": "Conversation created successfully",
            }
            mock_response.raise_for_status = MagicMock()

            mock_client.return_value.__aenter__.return_value.post = AsyncMock(
                return_value=mock_response
            )

            # Create the tool
            tool_func, cleanup_func = await create_candidate_question_answer_tool(
                job_application_id=job_application_id,
                candidate_representer_url="http://localhost:8000",
            )

            # Verify the conversation creation API was called
            mock_client.return_value.__aenter__.return_value.post.assert_called_once()
            call_args = mock_client.return_value.__aenter__.return_value.post.call_args
            assert call_args[0][0] == "http://localhost:8000/conversations"
            assert call_args[1]["json"]["job_application_id"] == job_application_id

            # Verify we got back a callable tool and cleanup function
            assert callable(tool_func)
            assert callable(cleanup_func)

    @pytest.mark.asyncio
    async def test_tool_forwards_question_to_api(self):
        """Test that the tool correctly forwards questions to the API."""
        job_application_id = "test-app-123"
        conversation_id = f"job_app_{job_application_id}"
        question = "Why do you want to work here?"
        expected_answer = (
            "I'm excited about this opportunity because it aligns with my values..."
        )

        # Mock conversation creation
        with patch("httpx.AsyncClient") as mock_client:
            # Mock conversation creation response
            create_response = MagicMock()
            create_response.json.return_value = {
                "conversation_id": conversation_id,
                "job_application_id": job_application_id,
            }
            create_response.raise_for_status = MagicMock()

            # Mock message response
            message_response = MagicMock()
            message_response.json.return_value = {
                "conversation_id": conversation_id,
                "question": question,
                "answer": expected_answer,
            }
            message_response.raise_for_status = MagicMock()

            # Setup the mock to return different responses
            async_client_instance = mock_client.return_value.__aenter__.return_value
            async_client_instance.post = AsyncMock(side_effect=[create_response])

            # Create the tool
            tool_func, cleanup_func = await create_candidate_question_answer_tool(
                job_application_id=job_application_id
            )

            # Now mock the message endpoint for the actual tool call
            with patch("httpx.AsyncClient") as mock_message_client:
                mock_message_client.return_value.__aenter__.return_value.post = (
                    AsyncMock(return_value=message_response)
                )

                # Use the tool
                result = tool_func(job_application_id, question)

                # Verify the message API was called
                mock_message_client.return_value.__aenter__.return_value.post.assert_called_once()
                call_args = (
                    mock_message_client.return_value.__aenter__.return_value.post.call_args
                )
                assert (
                    call_args[0][0]
                    == f"http://localhost:8000/conversations/{conversation_id}/messages"
                )
                assert call_args[1]["json"]["message"] == question

                # Verify the result
                assert isinstance(result, ActionResult)
                assert result.extracted_content == expected_answer
                assert question in result.long_term_memory
                assert expected_answer in result.long_term_memory

    @pytest.mark.asyncio
    async def test_cleanup_deletes_conversation(self):
        """Test that cleanup successfully deletes the conversation."""
        job_application_id = "test-app-123"
        conversation_id = f"job_app_{job_application_id}"

        # Mock conversation creation
        with patch("httpx.AsyncClient") as mock_client:
            create_response = MagicMock()
            create_response.json.return_value = {
                "conversation_id": conversation_id,
                "job_application_id": job_application_id,
            }
            create_response.raise_for_status = MagicMock()

            mock_client.return_value.__aenter__.return_value.post = AsyncMock(
                return_value=create_response
            )

            # Create the tool
            tool_func, cleanup_func = await create_candidate_question_answer_tool(
                job_application_id=job_application_id
            )

            # Mock the delete endpoint
            with patch("httpx.AsyncClient") as mock_delete_client:
                delete_response = MagicMock()
                delete_response.raise_for_status = MagicMock()
                mock_delete_client.return_value.__aenter__.return_value.delete = (
                    AsyncMock(return_value=delete_response)
                )

                # Call cleanup
                cleanup_func()

                # Verify the delete API was called
                mock_delete_client.return_value.__aenter__.return_value.delete.assert_called_once()
                call_args = (
                    mock_delete_client.return_value.__aenter__.return_value.delete.call_args
                )
                assert (
                    call_args[0][0]
                    == f"http://localhost:8000/conversations/{conversation_id}"
                )

    @pytest.mark.asyncio
    async def test_tool_handles_http_errors(self):
        """Test that the tool properly handles HTTP errors from the API."""
        job_application_id = "test-app-123"
        conversation_id = f"job_app_{job_application_id}"
        question = "Test question"

        # Mock conversation creation
        with patch("httpx.AsyncClient") as mock_client:
            create_response = MagicMock()
            create_response.json.return_value = {
                "conversation_id": conversation_id,
                "job_application_id": job_application_id,
            }
            create_response.raise_for_status = MagicMock()

            mock_client.return_value.__aenter__.return_value.post = AsyncMock(
                return_value=create_response
            )

            # Create the tool
            tool_func, cleanup_func = await create_candidate_question_answer_tool(
                job_application_id=job_application_id
            )

            # Mock an HTTP error for the message endpoint
            import httpx

            with patch("httpx.AsyncClient") as mock_message_client:
                error_response = MagicMock()
                error_response.status_code = 500
                error_response.text = "Internal Server Error"

                mock_message_client.return_value.__aenter__.return_value.post = (
                    AsyncMock(
                        side_effect=httpx.HTTPStatusError(
                            "Server error",
                            request=MagicMock(),
                            response=error_response,
                        )
                    )
                )

                # Use the tool - should raise RuntimeError
                with pytest.raises(RuntimeError) as exc_info:
                    tool_func(job_application_id, question)

                assert "HTTP error from CandidateRepresenter.Bot" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_cleanup_handles_errors_gracefully(self):
        """Test that cleanup errors are logged but don't raise exceptions."""
        job_application_id = "test-app-123"
        conversation_id = f"job_app_{job_application_id}"

        # Mock conversation creation
        with patch("httpx.AsyncClient") as mock_client:
            create_response = MagicMock()
            create_response.json.return_value = {
                "conversation_id": conversation_id,
                "job_application_id": job_application_id,
            }
            create_response.raise_for_status = MagicMock()

            mock_client.return_value.__aenter__.return_value.post = AsyncMock(
                return_value=create_response
            )

            # Create the tool
            tool_func, cleanup_func = await create_candidate_question_answer_tool(
                job_application_id=job_application_id
            )

            # Mock a failure in the delete endpoint
            import httpx

            with patch("httpx.AsyncClient") as mock_delete_client:
                mock_delete_client.return_value.__aenter__.return_value.delete = (
                    AsyncMock(
                        side_effect=httpx.RequestError(
                            "Network error", request=MagicMock()
                        )
                    )
                )

                # Call cleanup - should not raise an exception
                cleanup_func()  # Should complete without raising

    @pytest.mark.asyncio
    async def test_tool_with_custom_url(self):
        """Test that the tool works with a custom CandidateRepresenter URL."""
        job_application_id = "test-app-123"
        custom_url = "http://custom-server:9000"
        conversation_id = f"job_app_{job_application_id}"

        with patch("httpx.AsyncClient") as mock_client:
            create_response = MagicMock()
            create_response.json.return_value = {
                "conversation_id": conversation_id,
                "job_application_id": job_application_id,
            }
            create_response.raise_for_status = MagicMock()

            mock_client.return_value.__aenter__.return_value.post = AsyncMock(
                return_value=create_response
            )

            # Create the tool with custom URL
            tool_func, cleanup_func = await create_candidate_question_answer_tool(
                job_application_id=job_application_id,
                candidate_representer_url=custom_url,
            )

            # Verify the custom URL was used
            call_args = mock_client.return_value.__aenter__.return_value.post.call_args
            assert call_args[0][0] == f"{custom_url}/conversations"
