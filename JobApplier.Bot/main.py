import asyncio
import os
from pathlib import Path
from typing import Callable, Optional
from browser_use import Agent, AgentHistoryList, ChatOpenAI, Tools, ActionResult

from dotenv import load_dotenv
from lmnr import Laminar
import yaml

from src.tools import create_candidate_question_answer_tool

load_dotenv()


def apply_to_job(
    start_url: str,  # URL to start the application
    job_application_id: str,  # id in JobTracker
    job_application_type: str,  # type in JobTracker
    applicant_details: dict,  # dict with applicant details (name, email, phone, etc)
    cv_path: Path,  # path to CV file
    motivation_letter_path: Path,  # path to motivation letter file
    tools: Tools,  # tools to use
) -> AgentHistoryList:

    # Initialize Laminar only if API key is available (optional for testing)
    LAMINAR_API_KEY = os.getenv("LAMINAR_API_KEY")
    if LAMINAR_API_KEY:
        Laminar.initialize(project_api_key=LAMINAR_API_KEY)
    else:
        print("Warning: LAMINAR_API_KEY not found, Laminar integration disabled")

    agent = Agent(
        task=f"""
Can you help our client candidate fill out this job posting {start_url}?
Make sure to use the question answering tool to get the candidates own responses to questions about their profile, experience, ambitions, etc.. Unless you already have this information explicitly
Make sure to ask questions one at a time, and wait for the answer before proceeding. Since we don't want to spend too much time on each file, just take their answers as it, we'll be counselling them in a separate process.
if for some reason you can't get an answer and the question is not too important, just give an answer that will get them an interview, rather than spending too much time on it.

This is job application id {job_application_id} of type {job_application_type} in JobTracker, so make sure to log all your actions there.

Try to avoid creating accounts if possible.
Watch out for new tabs opening, and switch to them if needed.

Candidate information to use:
```yaml
{yaml.dump(applicant_details, default_flow_style=False, sort_keys=False, allow_unicode=True, indent=2)}
```
""",
        llm=ChatOpenAI(model="gpt-5"),
        # browser=Browser(use_cloud=True),  # Uses Browser-Use cloud for the browser
        available_file_paths=[
            str(cv_path.absolute()),
            str(motivation_letter_path.absolute()),
        ],
        tools=tools,
        llm_timeout=60 * 2,
        step_timeout=60 * 2,
    )

    history = agent.run_sync(max_steps=50)

    return history


def apply_to_job_with_candidate_bot(
    start_url: str,
    job_application_id: str,
    job_application_type: str,
    applicant_details: dict,
    cv_path: Path,
    motivation_letter_path: Path,
    candidate_representer_url: str = "http://localhost:8000",
) -> AgentHistoryList:
    """
    Apply to a job using real CandidateRepresenter.Bot for answering questions.

    This function creates a conversation with CandidateRepresenter.Bot and uses it
    to provide authentic, context-aware answers to job application questions during
    the browser automation process.

    Args:
        start_url: URL to start the application
        job_application_id: ID in JobTracker
        job_application_type: Type in JobTracker (e.g., "JobUp EasyApply")
        applicant_details: Dict with applicant details (name, email, phone, etc)
        cv_path: Path to CV file
        motivation_letter_path: Path to motivation letter file
        candidate_representer_url: URL of the CandidateRepresenter.Bot server
            (default: http://localhost:8000)

    Returns:
        AgentHistoryList: The history of the browser automation agent

    Raises:
        RuntimeError: If conversation creation or cleanup fails

    Example:
        >>> history = apply_to_job_with_candidate_bot(
        ...     start_url="https://example.com/apply",
        ...     job_application_id="app-123",
        ...     job_application_type="JobUp EasyApply",
        ...     applicant_details={"firstname": "John", "lastname": "Doe", ...},
        ...     cv_path=Path("cv.pdf"),
        ...     motivation_letter_path=Path("letter.pdf")
        ... )
    """
    # Create the tool and cleanup function
    # Handle both sync and async contexts
    try:
        loop = asyncio.get_running_loop()
        # If we're in an async context, create a task in a separate thread
        import concurrent.futures

        with concurrent.futures.ThreadPoolExecutor() as pool:
            tool_func, cleanup_func = pool.submit(
                lambda: asyncio.run(
                    create_candidate_question_answer_tool(
                        job_application_id=job_application_id,
                        candidate_representer_url=candidate_representer_url,
                    )
                )
            ).result()
    except RuntimeError:
        # No running event loop, use asyncio.run() directly
        tool_func, cleanup_func = asyncio.run(
            create_candidate_question_answer_tool(
                job_application_id=job_application_id,
                candidate_representer_url=candidate_representer_url,
            )
        )

    # Register with browser-use
    tools = Tools()
    tools.action("candidate_question_answer_tool")(tool_func)

    try:
        # Run the application
        history = apply_to_job(
            start_url=start_url,
            job_application_id=job_application_id,
            job_application_type=job_application_type,
            applicant_details=applicant_details,
            cv_path=cv_path,
            motivation_letter_path=motivation_letter_path,
            tools=tools,
        )
        return history
    finally:
        # Always cleanup the conversation, even if the application fails
        cleanup_func()
