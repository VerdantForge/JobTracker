"""Tool generator for integrating with CandidateRepresenter.Bot."""

import asyncio
import logging
from typing import Callable, Tuple

import httpx
from browser_use import ActionResult

logger = logging.getLogger(__name__)


async def create_candidate_question_answer_tool(
    job_application_id: str,
    candidate_representer_url: str = "http://localhost:8000",
) -> Tuple[Callable[[str, str], ActionResult], Callable[[], None]]:
    """
    Creates a candidate_question_answer_tool for a specific job application.

    This function initializes a conversation with CandidateRepresenter.Bot and returns
    a configured tool that forwards questions via REST API. All questions asked through
    the tool will be sent to the CandidateRepresenter.Bot which maintains conversation
    memory for authentic, context-aware responses.

    Args:
        job_application_id: The job application ID to create a conversation for
        candidate_representer_url: URL of the CandidateRepresenter.Bot server
            (default: http://localhost:8000)

    Returns:
        A tuple of (tool_function, cleanup_function):
        - tool_function: A callable that accepts (job_application_id, question) and
            returns an ActionResult with the candidate's answer
        - cleanup_function: A callable to delete the conversation and free resources

    Raises:
        httpx.HTTPStatusError: If the conversation creation fails
        httpx.RequestError: If there's a network error

    Example:
        >>> tool, cleanup = await create_candidate_question_answer_tool("app-123")
        >>> result = tool("app-123", "Why do you want to work here?")
        >>> print(result.extracted_content)
        "I'm excited about this opportunity because..."
        >>> cleanup()
    """
    logger.info(
        f"Creating candidate question answer tool for job application: {job_application_id}"
    )

    # Initialize conversation with CandidateRepresenter.Bot
    async with httpx.AsyncClient(timeout=30.0) as client:
        logger.debug(
            f"Creating conversation at {candidate_representer_url}/conversations"
        )
        response = await client.post(
            f"{candidate_representer_url}/conversations",
            json={"job_application_id": job_application_id},
        )
        response.raise_for_status()
        data = response.json()
        conversation_id = data["conversation_id"]

    logger.info(f"Conversation created successfully: {conversation_id}")

    # Create the tool function (closure captures conversation_id and URL)
    def candidate_question_answer_tool(
        job_application_id: str,  # Required by browser-use signature
        question: str,
    ) -> ActionResult:
        """
        Forward a question to CandidateRepresenter.Bot via REST API.

        This tool function is meant to be used by browser automation agents to get
        authentic answers from the candidate's perspective. The CandidateRepresenter.Bot
        maintains conversation memory, so follow-up questions will have context.

        Args:
            job_application_id: The job application ID (passed by browser-use)
            question: The question to ask the candidate

        Returns:
            ActionResult containing the candidate's answer in extracted_content
            and a memory entry in long_term_memory

        Raises:
            RuntimeError: If the API call fails or returns an error
        """
        logger.info(
            f"[CANDIDATE_TOOL] Processing question for job application '{job_application_id}': '{question}'"
        )

        async def _ask_question() -> str:
            """Internal async function to call the REST API."""
            async with httpx.AsyncClient(timeout=30.0) as client:
                logger.debug(
                    f"Sending message to conversation {conversation_id}: {question}"
                )
                response = await client.post(
                    f"{candidate_representer_url}/conversations/{conversation_id}/messages",
                    json={"message": question},
                )
                response.raise_for_status()
                response_data = response.json()
                return response_data["answer"]

        try:
            # Run async function in sync context (browser-use expects sync)
            # Check if there's already a running event loop
            try:
                loop = asyncio.get_running_loop()
                # If we're in an async context, create a task and wait for it
                import concurrent.futures

                with concurrent.futures.ThreadPoolExecutor() as pool:
                    answer = pool.submit(lambda: asyncio.run(_ask_question())).result()
            except RuntimeError:
                # No running event loop, use asyncio.run()
                answer = asyncio.run(_ask_question())

            logger.info(
                f"[CANDIDATE_TOOL] Received answer (length: {len(answer)} chars)"
            )

            return ActionResult(
                extracted_content=answer,
                long_term_memory=f"Asked candidate via CandidateRepresenter: {question}\nAnswer: {answer}",
            )
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error from CandidateRepresenter.Bot: {e.response.status_code} - {e.response.text}"
            logger.error(f"[CANDIDATE_TOOL] {error_msg}")
            raise RuntimeError(error_msg) from e
        except httpx.RequestError as e:
            error_msg = (
                f"Network error communicating with CandidateRepresenter.Bot: {str(e)}"
            )
            logger.error(f"[CANDIDATE_TOOL] {error_msg}")
            raise RuntimeError(error_msg) from e
        except Exception as e:
            error_msg = f"Unexpected error in candidate_question_answer_tool: {str(e)}"
            logger.error(f"[CANDIDATE_TOOL] {error_msg}")
            raise RuntimeError(error_msg) from e

    # Create cleanup function
    def cleanup() -> None:
        """
        Delete the conversation with CandidateRepresenter.Bot to free resources.

        This should be called when the job application process is complete to clean up
        the conversation and free server resources.

        Raises:
            RuntimeError: If the cleanup fails (logged but not raised to avoid
                disrupting the main flow)
        """
        logger.info(f"Cleaning up conversation: {conversation_id}")

        async def _cleanup() -> None:
            """Internal async function to delete the conversation."""
            async with httpx.AsyncClient(timeout=10.0) as client:
                logger.debug(
                    f"Deleting conversation at {candidate_representer_url}/conversations/{conversation_id}"
                )
                response = await client.delete(
                    f"{candidate_representer_url}/conversations/{conversation_id}"
                )
                response.raise_for_status()

        try:
            # Check if there's already a running event loop
            try:
                loop = asyncio.get_running_loop()
                # If we're in an async context, create a task in a separate thread
                import concurrent.futures

                with concurrent.futures.ThreadPoolExecutor() as pool:
                    pool.submit(lambda: asyncio.run(_cleanup())).result()
            except RuntimeError:
                # No running event loop, use asyncio.run()
                asyncio.run(_cleanup())

            logger.info(f"Conversation {conversation_id} deleted successfully")
        except Exception as e:
            # Log the error but don't raise it to avoid disrupting the main flow
            logger.error(
                f"Failed to cleanup conversation {conversation_id}: {str(e)}",
                exc_info=True,
            )

    return candidate_question_answer_tool, cleanup
