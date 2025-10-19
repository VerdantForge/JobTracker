"""Messaging module for RabbitMQ integration."""

from .consumer import ApplicationConsumer
from .message_models import JobApplicationAssignedMessage

__all__ = ["ApplicationConsumer", "JobApplicationAssignedMessage"]
