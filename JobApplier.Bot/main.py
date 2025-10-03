from pathlib import Path
from typing import Callable
from browser_use import Agent, AgentHistoryList, ChatOpenAI

from dotenv import load_dotenv
import yaml

load_dotenv()


def apply_to_job(
    start_url: str,  # URL to start the application
    job_application_id: str,  # id in JobTracker
    job_application_type: str,  # type in JobTracker
    applicant_details: dict,  # dict with applicant details (name, email, phone, etc)
    cv_path: Path,  # path to CV file
    motivation_letter_path: Path,  # path to motivation letter file
    candidate_question_answer_tool: Callable,  # function to answer questions the same as a candidate questions (likely an agent)
) -> AgentHistoryList:

    agent = Agent(
        task=f"""
Can you fill out all the forms to apply to this job posting {start_url}?

Try to avoid creating accounts if possible.
Watch out for new tabs opening, and switch to them if needed.

Candidate information to use:
```yaml
{yaml.dump(applicant_details, default_flow_style=False, sort_keys=False, allow_unicode=True, indent=2)}
```
""",
        llm=ChatOpenAI(model="gpt-5"),
        # browser=Browser(use_cloud=True),  # Uses Browser-Use cloud for the browser
        available_file_paths=[cv_path.absolute(), motivation_letter_path.absolute()],
        llm_timeout=60 * 5,
        step_timeout=60 * 5,
    )

    history = agent.run_sync(
        llm_timeout=60 * 5,
        step_timeout=60 * 5,
    )

    return history
