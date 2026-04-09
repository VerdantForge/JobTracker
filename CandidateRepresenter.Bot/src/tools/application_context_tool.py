"""Tool to retrieve current job application context from JobTracker."""

from uuid import UUID

from ..clients.jobtracker_client import JobTrackerClient


class ApplicationContext:
    """Current job application context data."""

    def __init__(
        self,
        job_title: str,
        job_description: str,
        job_requirements: str,
        company_name: str,
        company_description: str,
        company_website: str,
    ):
        self.job_title = job_title
        self.job_description = job_description
        self.job_requirements = job_requirements
        self.company_name = company_name
        self.company_description = company_description
        self.company_website = company_website


async def get_application_context(job_application_id: str) -> ApplicationContext:
    """Retrieve current job application context.

    This tool fetches the job posting and company information for the current
    job application to provide context about the position being applied for.

    Args:
        job_application_id: UUID of the job application as a string

    Returns:
        ApplicationContext with job posting and company details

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
        # Fetch the job application with related entities
        application = await client.get_job_application(application_uuid)

        if not application.job_posting:
            raise RuntimeError("Job application is missing job posting data")

        job_posting = application.job_posting

        if not job_posting.company:
            raise RuntimeError("Job posting is missing company data")

        company = job_posting.company

        # Build the context object
        return ApplicationContext(
            job_title=job_posting.title,
            job_description=job_posting.description,
            job_requirements=job_posting.requirements or "",
            company_name=company.name,
            company_description=company.description or "",
            company_website=company.website or "",
        )
