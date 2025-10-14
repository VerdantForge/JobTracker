"""Tool to retrieve interview question examples from JobTracker."""

from uuid import UUID

from ..clients.jobtracker_client import JobTrackerClient
from ..formatters.yaml_formatter import YamlFormatter


async def get_question_examples(job_application_id: str) -> str:
    """Retrieve interview question examples for a job application.

    This tool fetches all simulated interview contexts with human-generated
    questions and answers for the organization associated with the job application,
    along with the applicant's profile information. The data is formatted as YAML
    for easy consumption by the LLM.

    Args:
        job_application_id: UUID of the job application as a string

    Returns:
        YAML-formatted string containing:
        - User profile (career ambitions, values, skills, industries)
        - Interview examples grouped by context (company/job posting)
        - Questions and answers for each context

    Raises:
        ValueError: If the job application ID is invalid
        httpx.HTTPStatusError: If any API request fails
        RuntimeError: If data is missing or malformed
    """
    try:
        application_uuid = UUID(job_application_id)
    except ValueError as e:
        raise ValueError(
            f"Invalid job application ID format: {job_application_id}"
        ) from e

    async with JobTrackerClient() as client:
        # Step 1: Fetch the job application to get organization and applicant user IDs
        application = await client.get_job_application(application_uuid)

        if not application.organization_id:
            raise RuntimeError("Job application is missing organization ID")

        if not application.applicant_user_id:
            raise RuntimeError("Job application is missing applicant user ID")

        # Step 2: Fetch the applicant user profile
        user = await client.get_user(application.applicant_user_id)

        # Step 3: Fetch all simulated interview contexts for the organization
        # InterviewType.Simulated = 0
        contexts = await client.get_interview_contexts(
            organization_id=application.organization_id,
            interview_type=0,  # Simulated interviews only
        )

        # Step 4: Format the data as YAML
        yaml_output = YamlFormatter.format_interview_examples(
            user=user,
            contexts=contexts,
        )

        return yaml_output
