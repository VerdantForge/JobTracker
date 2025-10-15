"""Manages active agent conversations."""

from typing import Dict
from ..agent.runner import CandidateRepresenterAgent


class ConversationManager:
    """Manages active agent conversations.

    Each conversation is identified by a unique conversation_id and maintains
    its own agent instance with conversation memory.
    """

    def __init__(self):
        """Initialize the conversation manager."""
        self._conversations: Dict[str, CandidateRepresenterAgent] = {}

    def create_conversation(self, job_application_id: str) -> str:
        """Create a new conversation for a job application.

        Args:
            job_application_id: UUID of the job application

        Returns:
            The conversation_id for the new conversation

        Raises:
            ValueError: If a conversation already exists for this job application
        """
        conversation_id = f"job_app_{job_application_id}"

        if conversation_id in self._conversations:
            # Return existing conversation ID
            return conversation_id

        # Create new agent instance
        agent = CandidateRepresenterAgent(job_application_id)
        self._conversations[conversation_id] = agent

        return conversation_id

    def get_agent(self, conversation_id: str) -> CandidateRepresenterAgent:
        """Get the agent for a conversation.

        Args:
            conversation_id: The conversation ID

        Returns:
            The agent instance

        Raises:
            KeyError: If the conversation doesn't exist
        """
        if conversation_id not in self._conversations:
            raise KeyError(f"Conversation not found: {conversation_id}")

        return self._conversations[conversation_id]

    def conversation_exists(self, conversation_id: str) -> bool:
        """Check if a conversation exists.

        Args:
            conversation_id: The conversation ID

        Returns:
            True if the conversation exists, False otherwise
        """
        return conversation_id in self._conversations

    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation.

        Args:
            conversation_id: The conversation ID

        Returns:
            True if the conversation was deleted, False if it didn't exist
        """
        if conversation_id in self._conversations:
            del self._conversations[conversation_id]
            return True
        return False

    def get_active_conversation_count(self) -> int:
        """Get the number of active conversations.

        Returns:
            The number of active conversations
        """
        return len(self._conversations)


# Global conversation manager instance
conversation_manager = ConversationManager()
