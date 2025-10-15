"""Tests for the HTTP server endpoints."""

import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, patch, MagicMock

from src.server.app import create_app
from src.server.conversation_manager import conversation_manager


@pytest.fixture
def app():
    """Create a test FastAPI app."""
    return create_app()


@pytest.fixture
async def client(app):
    """Create a test HTTP client."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture(autouse=True)
def clear_conversations():
    """Clear all conversations before each test."""
    # Clear the conversation manager's internal state
    conversation_manager._conversations.clear()
    yield
    conversation_manager._conversations.clear()


@pytest.mark.asyncio
async def test_health_check(client):
    """Test the health check endpoint."""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "active_conversations" in data


@pytest.mark.asyncio
async def test_create_conversation(client):
    """Test creating a new conversation."""
    job_app_id = "12345678-1234-1234-1234-123456789abc"

    # Mock the CandidateRepresenterAgent initialization
    with patch(
        "src.server.conversation_manager.CandidateRepresenterAgent"
    ) as mock_agent:
        mock_instance = MagicMock()
        mock_agent.return_value = mock_instance

        response = await client.post(
            "/conversations",
            json={"job_application_id": job_app_id},
        )

        assert response.status_code == 201
        data = response.json()
        assert data["conversation_id"] == f"job_app_{job_app_id}"
        assert data["job_application_id"] == job_app_id
        assert data["message"] == "Conversation created successfully"

        # Verify agent was created
        mock_agent.assert_called_once_with(job_app_id)


@pytest.mark.asyncio
async def test_create_conversation_idempotent(client):
    """Test that creating the same conversation twice is idempotent."""
    job_app_id = "12345678-1234-1234-1234-123456789abc"

    with patch(
        "src.server.conversation_manager.CandidateRepresenterAgent"
    ) as mock_agent:
        mock_instance = MagicMock()
        mock_agent.return_value = mock_instance

        # Create conversation first time
        response1 = await client.post(
            "/conversations",
            json={"job_application_id": job_app_id},
        )
        assert response1.status_code == 201

        # Create conversation second time
        response2 = await client.post(
            "/conversations",
            json={"job_application_id": job_app_id},
        )
        assert response2.status_code == 201

        # Should return same conversation_id
        assert (
            response1.json()["conversation_id"] == response2.json()["conversation_id"]
        )

        # Agent should only be created once
        mock_agent.assert_called_once()


@pytest.mark.asyncio
async def test_send_message(client):
    """Test sending a message to a conversation."""
    job_app_id = "12345678-1234-1234-1234-123456789abc"
    conversation_id = f"job_app_{job_app_id}"
    question = "Why do you want to work here?"
    answer = "I'm excited about this opportunity because..."

    with patch(
        "src.server.conversation_manager.CandidateRepresenterAgent"
    ) as mock_agent:
        mock_instance = MagicMock()
        mock_instance.answer_question = AsyncMock(return_value=answer)
        mock_agent.return_value = mock_instance

        # Create conversation
        await client.post(
            "/conversations",
            json={"job_application_id": job_app_id},
        )

        # Send message
        response = await client.post(
            f"/conversations/{conversation_id}/messages",
            json={"message": question},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["conversation_id"] == conversation_id
        assert data["question"] == question
        assert data["answer"] == answer

        # Verify agent method was called
        mock_instance.answer_question.assert_called_once_with(question)


@pytest.mark.asyncio
async def test_send_message_conversation_not_found(client):
    """Test sending a message to a non-existent conversation."""
    conversation_id = "job_app_nonexistent"
    question = "Why do you want to work here?"

    response = await client.post(
        f"/conversations/{conversation_id}/messages",
        json={"message": question},
    )

    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_stream_message(client):
    """Test streaming a message response."""
    job_app_id = "12345678-1234-1234-1234-123456789abc"
    conversation_id = f"job_app_{job_app_id}"
    question = "Tell me about yourself"

    async def mock_stream_answer(q):
        """Mock streaming response."""
        chunks = ["I am ", "a software ", "engineer ", "with experience..."]
        for chunk in chunks:
            yield chunk

    with patch(
        "src.server.conversation_manager.CandidateRepresenterAgent"
    ) as mock_agent:
        mock_instance = MagicMock()
        mock_instance.stream_answer = mock_stream_answer
        mock_agent.return_value = mock_instance

        # Create conversation
        await client.post(
            "/conversations",
            json={"job_application_id": job_app_id},
        )

        # Stream message
        response = await client.post(
            f"/conversations/{conversation_id}/messages/stream",
            json={"message": question},
        )

        assert response.status_code == 200
        assert response.headers["content-type"] == "text/plain; charset=utf-8"

        # Read streamed content
        content = b""
        async for chunk in response.aiter_bytes():
            content += chunk

        full_response = content.decode("utf-8")
        assert "software engineer" in full_response


@pytest.mark.asyncio
async def test_stream_message_conversation_not_found(client):
    """Test streaming a message to a non-existent conversation."""
    conversation_id = "job_app_nonexistent"
    question = "Tell me about yourself"

    response = await client.post(
        f"/conversations/{conversation_id}/messages/stream",
        json={"message": question},
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_conversation(client):
    """Test deleting a conversation."""
    job_app_id = "12345678-1234-1234-1234-123456789abc"
    conversation_id = f"job_app_{job_app_id}"

    with patch(
        "src.server.conversation_manager.CandidateRepresenterAgent"
    ) as mock_agent:
        mock_instance = MagicMock()
        mock_agent.return_value = mock_instance

        # Create conversation
        await client.post(
            "/conversations",
            json={"job_application_id": job_app_id},
        )

        # Verify it exists
        assert conversation_manager.conversation_exists(conversation_id)

        # Delete conversation
        response = await client.delete(f"/conversations/{conversation_id}")
        assert response.status_code == 204

        # Verify it's gone
        assert not conversation_manager.conversation_exists(conversation_id)


@pytest.mark.asyncio
async def test_delete_conversation_not_found(client):
    """Test deleting a non-existent conversation."""
    conversation_id = "job_app_nonexistent"

    response = await client.delete(f"/conversations/{conversation_id}")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_conversation_memory_persists(client):
    """Test that conversation memory is maintained across messages."""
    job_app_id = "12345678-1234-1234-1234-123456789abc"
    conversation_id = f"job_app_{job_app_id}"

    with patch(
        "src.server.conversation_manager.CandidateRepresenterAgent"
    ) as mock_agent:
        mock_instance = MagicMock()
        mock_instance.answer_question = AsyncMock(
            side_effect=["Answer 1", "Answer 2", "Answer 3"]
        )
        mock_agent.return_value = mock_instance

        # Create conversation
        await client.post(
            "/conversations",
            json={"job_application_id": job_app_id},
        )

        # Send multiple messages
        questions = ["Question 1", "Question 2", "Question 3"]
        for i, question in enumerate(questions):
            response = await client.post(
                f"/conversations/{conversation_id}/messages",
                json={"message": question},
            )
            assert response.status_code == 200
            data = response.json()
            assert data["answer"] == f"Answer {i + 1}"

        # Verify the same agent instance was used
        assert mock_instance.answer_question.call_count == 3
