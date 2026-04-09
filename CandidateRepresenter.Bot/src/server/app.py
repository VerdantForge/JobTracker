"""FastAPI application for the CandidateRepresenter agent."""

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware

from .models import (
    ConversationCreateRequest,
    ConversationCreateResponse,
    MessageRequest,
    MessageResponse,
    ErrorResponse,
)
from .conversation_manager import conversation_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for the FastAPI app."""
    # Startup
    print("Starting CandidateRepresenter.Bot HTTP server...")
    yield
    # Shutdown
    print("Shutting down CandidateRepresenter.Bot HTTP server...")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        The configured FastAPI app
    """
    app = FastAPI(
        title="CandidateRepresenter.Bot API",
        description="HTTP API for the CandidateRepresenter agent",
        version="0.1.0",
        lifespan=lifespan,
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure this appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {
            "status": "healthy",
            "active_conversations": conversation_manager.get_active_conversation_count(),
        }

    @app.post(
        "/conversations",
        response_model=ConversationCreateResponse,
        status_code=status.HTTP_201_CREATED,
        responses={
            400: {"model": ErrorResponse, "description": "Invalid request"},
            500: {"model": ErrorResponse, "description": "Internal server error"},
        },
    )
    async def create_conversation(
        request: ConversationCreateRequest,
    ) -> ConversationCreateResponse:
        """Create a new conversation for a job application.

        This initializes an agent instance that will maintain conversation memory
        for the specified job application.

        Args:
            request: The conversation creation request

        Returns:
            Conversation details including the conversation_id

        Raises:
            HTTPException: If there's an error creating the conversation
        """
        try:
            conversation_id = conversation_manager.create_conversation(
                request.job_application_id
            )

            return ConversationCreateResponse(
                conversation_id=conversation_id,
                job_application_id=request.job_application_id,
                message="Conversation created successfully",
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create conversation: {str(e)}",
            )

    @app.post(
        "/conversations/{conversation_id}/messages",
        response_model=MessageResponse,
        responses={
            404: {"model": ErrorResponse, "description": "Conversation not found"},
            500: {"model": ErrorResponse, "description": "Internal server error"},
        },
    )
    async def send_message(
        conversation_id: str,
        request: MessageRequest,
    ) -> MessageResponse:
        """Send a message to an existing conversation.

        The agent will respond to the message while maintaining conversation history.

        Args:
            conversation_id: The conversation ID
            request: The message request

        Returns:
            The agent's response

        Raises:
            HTTPException: If the conversation doesn't exist or there's an error
        """
        # Check if conversation exists
        if not conversation_manager.conversation_exists(conversation_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Conversation not found: {conversation_id}",
            )

        try:
            # Get the agent for this conversation
            agent = conversation_manager.get_agent(conversation_id)

            # Get the answer
            answer = await agent.answer_question(request.message)

            return MessageResponse(
                conversation_id=conversation_id,
                question=request.message,
                answer=answer,
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to process message: {str(e)}",
            )

    @app.post(
        "/conversations/{conversation_id}/messages/stream",
        responses={
            200: {
                "description": "Streaming response",
                "content": {"text/plain": {"example": "I'm excited about..."}},
            },
            404: {"model": ErrorResponse, "description": "Conversation not found"},
            500: {"model": ErrorResponse, "description": "Internal server error"},
        },
    )
    async def stream_message(
        conversation_id: str,
        request: MessageRequest,
    ) -> StreamingResponse:
        """Send a message and stream the response.

        The agent will stream its response token by token for better UX.

        Args:
            conversation_id: The conversation ID
            request: The message request

        Returns:
            Streaming response with the agent's answer

        Raises:
            HTTPException: If the conversation doesn't exist or there's an error
        """
        # Check if conversation exists
        if not conversation_manager.conversation_exists(conversation_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Conversation not found: {conversation_id}",
            )

        async def generate_response() -> AsyncIterator[str]:
            """Generate streaming response."""
            try:
                # Get the agent for this conversation
                agent = conversation_manager.get_agent(conversation_id)

                # Stream the answer
                async for chunk in agent.stream_answer(request.message):
                    yield chunk
            except Exception as e:
                yield f"\n\nError: {str(e)}"

        return StreamingResponse(
            generate_response(),
            media_type="text/plain",
        )

    @app.delete(
        "/conversations/{conversation_id}",
        status_code=status.HTTP_204_NO_CONTENT,
        responses={
            404: {"model": ErrorResponse, "description": "Conversation not found"},
        },
    )
    async def delete_conversation(conversation_id: str):
        """Delete a conversation and free its resources.

        Args:
            conversation_id: The conversation ID

        Raises:
            HTTPException: If the conversation doesn't exist
        """
        if not conversation_manager.delete_conversation(conversation_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Conversation not found: {conversation_id}",
            )

    return app
