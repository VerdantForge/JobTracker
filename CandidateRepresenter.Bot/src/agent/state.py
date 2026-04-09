"""State definition for the candidate representer agent."""

from typing import Annotated
from langgraph.graph import MessagesState
from langchain_core.messages import BaseMessage


class AgentState(MessagesState):
    """State for the candidate representer agent.

    Extends MessagesState to include job application context and initialization tracking.
    """

    job_application_id: str
    """UUID of the job application being processed."""

    examples_loaded: bool = False
    """Flag indicating whether Q&A examples have been loaded into the system prompt."""

    system_prompt: str = ""
    """The complete system prompt with user profile and examples embedded."""
