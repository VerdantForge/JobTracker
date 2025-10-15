import os
from pathlib import Path
from typing import Callable
from browser_use import Agent, AgentHistoryList, ChatOpenAI, Tools, ActionResult

from dotenv import load_dotenv
from lmnr import Laminar
import yaml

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
