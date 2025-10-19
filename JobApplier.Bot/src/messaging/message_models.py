"""Pydantic models for RabbitMQ messages."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class JobApplicationAssignedMessage(BaseModel):
    """
    Message published when a job application is assigned to an AI user.

    This matches the C# DTO from JobTracker:
    public record JobApplicationAssignedMessage(
        Guid JobApplicationId,
        Guid AssignedToUserId,
        DateTimeOffset AssignedAt
    );
    """

    job_application_id: UUID = Field(alias="jobApplicationId")
    assigned_to_user_id: UUID = Field(alias="assignedToUserId")
    assigned_at: datetime = Field(alias="assignedAt")

    class Config:
        """Pydantic configuration."""

        populate_by_name = True
        json_schema_extra = {
            "example": {
                "jobApplicationId": "550e8400-e29b-41d4-a716-446655440000",
                "assignedToUserId": "550e8400-e29b-41d4-a716-446655440001",
                "assignedAt": "2025-01-19T19:30:00Z",
            }
        }
