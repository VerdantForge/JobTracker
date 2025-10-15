"""Main entry point for the candidate representer agent."""

import os
from typing import AsyncIterator

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver

from .graph import create_agent_graph
from .state import AgentState
from ..config import settings


class CandidateRepresenterAgent:
    """Agent for answering job application questions authentically.

    This agent loads the user's profile and Q&A examples at initialization,
    then maintains conversation memory across multiple questions.
    """

    def __init__(self, job_application_id: str):
        """Initialize the agent for a specific job application.

        Args:
            job_application_id: UUID of the job application
        """
        self.job_application_id = job_application_id
        self.thread_id = f"job_app_{job_application_id}"

        # Configure tracing if enabled
        self._setup_tracing()

        # Create the graph with memory
        self.checkpointer = MemorySaver()
        self.graph = create_agent_graph()

    def _setup_tracing(self):
        """Set up Laminar and LangSmith tracing."""
        # LangSmith tracing
        if settings.langchain_api_key:
            os.environ["LANGCHAIN_API_KEY"] = settings.langchain_api_key
            os.environ["LANGCHAIN_PROJECT"] = settings.langchain_project
            if settings.langchain_tracing_v2:
                os.environ["LANGCHAIN_TRACING_V2"] = "true"

        # Laminar tracing
        if settings.laminar_api_key:
            os.environ["LMNR_API_KEY"] = settings.laminar_api_key
            os.environ["LMNR_PROJECT_NAME"] = settings.laminar_project_name

    async def answer_question(self, question: str) -> str:
        """Answer a single question using the agent.

        Args:
            question: The question to answer

        Returns:
            The agent's answer as a string
        """
        # Create initial state
        initial_state: AgentState = {
            "messages": [HumanMessage(content=question)],
            "job_application_id": self.job_application_id,
            "examples_loaded": False,
            "system_prompt": "",
        }

        # Configure for this thread
        config = {
            "configurable": {"thread_id": self.thread_id},
            "checkpointer": self.checkpointer,
        }

        # Invoke the graph
        result = await self.graph.ainvoke(initial_state, config)

        # Extract the last message (the agent's response)
        last_message = result["messages"][-1]
        return last_message.content

    async def stream_answer(self, question: str) -> AsyncIterator[str]:
        """Stream the answer to a question token by token.

        Args:
            question: The question to answer

        Yields:
            Chunks of the agent's answer as they are generated
        """
        # Create initial state
        initial_state: AgentState = {
            "messages": [HumanMessage(content=question)],
            "job_application_id": self.job_application_id,
            "examples_loaded": False,
            "system_prompt": "",
        }

        # Configure for this thread
        config = {
            "configurable": {"thread_id": self.thread_id},
            "checkpointer": self.checkpointer,
        }

        # Stream the graph execution
        async for chunk in self.graph.astream(initial_state, config):
            # Extract content from agent node responses
            if "agent" in chunk:
                messages = chunk["agent"].get("messages", [])
                if messages:
                    last_message = messages[-1]
                    if hasattr(last_message, "content"):
                        yield last_message.content

    async def reset_conversation(self):
        """Reset the conversation memory for this job application.

        This clears all message history and forces re-initialization.
        """
        # Clear the checkpointer state for this thread
        # Note: MemorySaver doesn't have a clear method, so we create a new instance
        self.checkpointer = MemorySaver()
