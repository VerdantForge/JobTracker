"""Pydantic models for the HTTP API."""

from pydantic import BaseModel, Field
from typing import Optional


class ConversationCreateRequest(BaseModel):
    """Request to create a new conversation for a job application."""

    job_application_id: str = Field(
        ...,
        description="UUID of the job application",
        examples=["12345678-1234-1234-1234-123456789abc"],
    )


class ConversationCreateResponse(BaseModel):
    """Response after creating a conversation."""

    conversation_id: str = Field(
        ...,
        description="Unique ID for this conversation thread",
        examples=["job_app_12345678-1234-1234-1234-123456789abc"],
    )
    job_application_id: str = Field(
        ...,
        description="UUID of the job application",
        examples=["12345678-1234-1234-1234-123456789abc"],
    )
    message: str = Field(
        ...,
        description="Success message",
        examples=["Conversation created successfully"],
    )


class MessageRequest(BaseModel):
    """Request to send a message in a conversation."""

    message: str = Field(
        ...,
        description="The question or message to send to the agent",
        examples=["Why do you want to work here?"],
    )


class MessageResponse(BaseModel):
    """Response containing the agent's answer."""

    conversation_id: str = Field(
        ...,
        description="Unique ID for this conversation thread",
        examples=["job_app_12345678-1234-1234-1234-123456789abc"],
    )
    question: str = Field(
        ...,
        description="The question that was asked",
        examples=["Why do you want to work here?"],
    )
    answer: str = Field(
        ...,
        description="The agent's response",
        examples=[
            "I'm excited about this opportunity because it aligns with my career ambitions..."
        ],
    )


class ErrorResponse(BaseModel):
    """Error response model."""

    detail: str = Field(
        ...,
        description="Error message",
        examples=["Job application not found"],
    )
    error_type: Optional[str] = Field(
        None,
        description="Type of error",
        examples=["NotFoundError", "ValidationError"],
    )
