"""Tool to retrieve user profile from JobTracker."""

from uuid import UUID

from ..clients.jobtracker_client import JobTrackerClient


async def get_user_profile(job_application_id: str) -> str:
    """Retrieve user profile for a job application.

    This tool fetches the UserDescription field from the applicant's user record,
    which contains their profile information in YAML format.

    Args:
        job_application_id: UUID of the job application as a string

    Returns:
        YAML-formatted string containing user profile information with keys:
        - values: User's core values and beliefs
        - skills_and_strengths: Skills, strengths, and areas of development
        - industries_and_roles: Industries and roles of interest
        - career_ambitions: Career ambitions and goals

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
        # Fetch the job application to get the applicant user ID
        application = await client.get_job_application(application_uuid)

        if not application.applicant_user:
            raise RuntimeError("Job application is missing applicant user data")

        user = application.applicant_user

        # Return the UserDescription directly (already in YAML format)
        # Return empty string if no profile exists
        return user.user_description or ""
