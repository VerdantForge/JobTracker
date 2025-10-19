"""Messaging module for RabbitMQ integration."""

from .message_models import JobApplicationAssignedMessage

# Note: ApplicationConsumer not imported here to avoid circular imports
# Import it directly when needed: from src.messaging.consumer import ApplicationConsumer

__all__ = ["JobApplicationAssignedMessage"]
