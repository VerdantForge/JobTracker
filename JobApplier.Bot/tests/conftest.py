"""
Pytest fixtures for integration testing with Testcontainers.

Provides session-scoped containers for PostgreSQL, JobTracker API, and
CandidateRepresenter.Bot, along with utilities for data seeding and cleanup.
"""

import asyncio
import os
import time
from pathlib import Path
from typing import AsyncGenerator
from uuid import UUID

import httpx
import pytest
import pytest_asyncio
from dotenv import load_dotenv
from testcontainers.postgres import PostgresContainer
from testcontainers.core.container import DockerContainer
from testcontainers.core.image import DockerImage
from testcontainers.core.waiting_utils import wait_for_logs
from testcontainers.core.network import Network

# Load environment variables from .env file
env_file = Path(__file__).parent.parent / ".env"
if env_file.exists():
    load_dotenv(env_file)


@pytest.fixture(scope="session")
def docker_network():
    """
    Create a shared Docker network for containers to communicate.

    Returns:
        Network: Docker network instance
    """
    from testcontainers.core.docker_client import DockerClient
    import uuid

    # Create a network using the Docker client
    docker_client = DockerClient()
    network_name = f"testcontainers-test-network-{uuid.uuid4().hex[:8]}"

    # Create the network
    docker_network = docker_client.client.networks.create(network_name, driver="bridge")

    yield docker_network

    # Clean up network
    try:
        docker_network.remove()
    except Exception:
        pass  # Ignore errors during cleanup


@pytest.fixture(scope="session")
def postgres_container(docker_network):
    """
    Start a PostgreSQL container for the test session.

    Args:
        docker_network: Shared Docker network

    Returns:
        PostgresContainer: Running PostgreSQL container
    """
    container = PostgresContainer(
        image="postgres:17.6",
        username="jobtracker_test",
        password="test_password",
        dbname="jobtracker_test",
    )

    # Add container to the shared network with a specific alias
    container.with_network(docker_network)
    container.with_network_aliases("postgres")

    container.start()

    # Wait for PostgreSQL to be ready
    time.sleep(2)

    yield container

    container.stop()


@pytest.fixture(scope="session")
def jobtracker_api_container(docker_network, postgres_container):
    """
    Start a JobTracker API container for the test session.

    Args:
        docker_network: Shared Docker network
        postgres_container: PostgreSQL container fixture

    Returns:
        DockerContainer: Running JobTracker API container
    """
    # Use the container name 'postgres' for connection string
    # Containers on the same network can communicate using container names
    connection_string = (
        "Host=postgres;Port=5432;"
        "Database=jobtracker_test;Username=jobtracker_test;Password=test_password"
    )

    # Build path to repo root
    repo_root = Path(__file__).parent.parent.parent
    jobtracker_path = repo_root / "JobTracker"

    if not jobtracker_path.exists():
        pytest.fail(f"JobTracker directory not found at {jobtracker_path}")

    # Build the image from Dockerfile
    image = DockerImage(
        path=str(repo_root),
        tag="jobtracker-test:latest",
        dockerfile_path="JobTracker/Dockerfile",
    )

    # Build the image and get the tag
    built_image = image.__enter__()

    try:
        # Create container from the built image
        container = DockerContainer(str(built_image))
        container.with_env("ASPNETCORE_ENVIRONMENT", "Development")
        container.with_env("ASPNETCORE_URLS", "http://+:5000")
        container.with_env("ConnectionStrings__DefaultConnection", connection_string)
        container.with_exposed_ports(5000)
        container.with_bind_ports(5000, None)  # Random host port

        # Add container to the shared network with an alias
        container.with_network(docker_network)
        container.with_network_aliases("jobtracker-api")

        container.start()

        # Wait for application to be ready by checking logs
        wait_for_logs(container, "Application started", timeout=60)

        # Give it a moment to fully initialize
        # The API auto-migrates the database on startup in Development mode
        time.sleep(3)

        yield container

        # Clean up container
        container.stop()
    finally:
        # Clean up image
        image.__exit__(None, None, None)


@pytest.fixture(scope="session")
def candidate_representer_container(docker_network, jobtracker_api_container):
    """
    Start a CandidateRepresenter.Bot container for the test session.

    Args:
        docker_network: Shared Docker network
        jobtracker_api_container: JobTracker API container fixture

    Returns:
        DockerContainer: Running CandidateRepresenter.Bot container
    """
    # Check for OpenAI API key
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        pytest.skip("OPENAI_API_KEY not set - skipping AI integration tests")

    # Build path to repo root
    repo_root = Path(__file__).parent.parent.parent
    candidate_bot_path = repo_root / "CandidateRepresenter.Bot"

    if not candidate_bot_path.exists():
        pytest.fail(
            f"CandidateRepresenter.Bot directory not found at {candidate_bot_path}"
        )

    # Build the image from Dockerfile
    image = DockerImage(
        path=str(candidate_bot_path),
        tag="candidate-representer-test:latest",
        dockerfile_path="Dockerfile",
    )

    # Build the image and get the tag
    built_image = image.__enter__()

    try:
        # Create container from the built image
        container = DockerContainer(str(built_image))

        # Set environment variables
        container.with_env("OPENAI_API_KEY", openai_api_key)
        container.with_env("JOBTRACKER_API_URL", "http://jobtracker-api:5000")
        container.with_env("HOST", "0.0.0.0")
        container.with_env("PORT", "8001")

        container.with_exposed_ports(8001)
        container.with_bind_ports(8001, None)  # Random host port

        # Add container to the shared network
        container.with_network(docker_network)
        container.with_network_aliases("candidate-representer")

        container.start()

        # Wait for application to be ready by checking logs
        wait_for_logs(container, "Application startup complete", timeout=60)

        # Give it a moment to fully initialize
        time.sleep(2)

        yield container

        # Clean up container
        container.stop()
    finally:
        # Clean up image
        image.__exit__(None, None, None)


@pytest.fixture(scope="session")
def jobtracker_api_url(jobtracker_api_container) -> str:
    """
    Get the base URL for the JobTracker API.

    Args:
        jobtracker_api_container: JobTracker API container fixture

    Returns:
        str: Base URL for the API (e.g., "http://localhost:12345")
    """
    host = jobtracker_api_container.get_container_host_ip()
    port = jobtracker_api_container.get_exposed_port(5000)
    return f"http://{host}:{port}"


@pytest.fixture(scope="session")
def candidate_representer_url(candidate_representer_container) -> str:
    """
    Get the base URL for the CandidateRepresenter.Bot API.

    Args:
        candidate_representer_container: CandidateRepresenter.Bot container fixture

    Returns:
        str: Base URL for the API (e.g., "http://localhost:12346")
    """
    host = candidate_representer_container.get_container_host_ip()
    port = candidate_representer_container.get_exposed_port(8001)
    return f"http://{host}:{port}"


@pytest.fixture(scope="session")
def event_loop():
    """
    Create an event loop for the test session.

    This is needed for session-scoped async fixtures.
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def clean_database(jobtracker_api_url):
    """
    Clean the database before and after each test.

    This ensures test isolation while keeping containers running.

    Args:
        jobtracker_api_url: Base URL for JobTracker API
    """

    async def truncate_tables():
        """Truncate all tables in the correct order."""
        async with httpx.AsyncClient(
            base_url=jobtracker_api_url, timeout=10.0
        ) as client:
            # Delete in reverse dependency order
            endpoints = [
                "/api/interviewquestions",
                "/api/interviewcontexts",
                "/api/jobapplications",
                "/api/jobpostings",
                "/api/companies",
                "/api/userorganizations",
                "/api/organizations",
                "/api/users",
            ]

            for endpoint in endpoints:
                try:
                    # Get all entities
                    response = await client.get(endpoint)
                    if response.status_code == 200:
                        entities = response.json()
                        # Delete each entity
                        for entity in entities:
                            entity_id = entity.get("id")
                            if entity_id:
                                await client.delete(f"{endpoint}/{entity_id}")
                except Exception:
                    # Ignore errors during cleanup
                    pass

    # Clean before test
    await truncate_tables()

    yield

    # Clean after test
    await truncate_tables()


@pytest_asyncio.fixture
async def test_organization(jobtracker_api_url, clean_database):
    """
    Create a test organization.

    Args:
        jobtracker_api_url: Base URL for JobTracker API
        clean_database: Ensures clean state

    Returns:
        dict: Created organization data
    """
    async with httpx.AsyncClient(base_url=jobtracker_api_url, timeout=10.0) as client:
        response = await client.post(
            "/api/organizations",
            json={
                "name": "Test Organization",
            },
        )
        response.raise_for_status()
        return response.json()


@pytest_asyncio.fixture
async def test_user(jobtracker_api_url, test_organization):
    """
    Create a test user with comprehensive profile.

    Args:
        jobtracker_api_url: Base URL for JobTracker API
        test_organization: Test organization fixture

    Returns:
        dict: Created user data
    """
    async with httpx.AsyncClient(base_url=jobtracker_api_url, timeout=10.0) as client:
        response = await client.post(
            "/api/users",
            json={
                "displayName": "John Doe",
                "type": 0,  # Human
                "active": True,
                "profileCareerAmbitions": (
                    "I want to drive business growth for innovative companies, "
                    "help organizations break into new markets and create products "
                    "people genuinely want. I want to grow as a Business Development "
                    "Manager who can guide and inspire a small team to success."
                ),
                "profileValues": (
                    "I believe in authenticity and being true to myself, in empowering "
                    "autonomy so people can take ownership of their work, in fostering "
                    "healthy competition in a sportsmanlike way, in respecting different "
                    "viewpoints while finding common ground, and in meeting people where "
                    "they are rather than wishing them to be something else."
                ),
                "profileSkillsAndStrengths": (
                    "My core strengths are relationship building, cross-cultural communication, "
                    "deep product understanding, data analysis, adaptability, and a constant "
                    "thirst for knowledge. I am developing skills in market research, sales "
                    "strategy, and negotiation."
                ),
                "profileIndustriesAndRoles": (
                    "I am drawn to technical sectors with B2B sales cycles, especially in "
                    "private and competitive markets. I seek a fast-paced, innovative, "
                    "client-focused environment. My preferred role is Business Development "
                    "Manager (or similar partnerships or growth positions) where I can interact "
                    "directly with clients, take responsibility for financial modeling of offers, "
                    "and collaborate with product teams by giving them feedback on how their "
                    "ideas are perceived in the market."
                ),
            },
        )
        response.raise_for_status()
        user = response.json()

        # Add user to organization
        await client.post(
            "/api/userorganizations",
            json={
                "userId": user["id"],
                "organizationId": test_organization["id"],
                "role": "Member",
            },
        )

        return user


@pytest_asyncio.fixture
async def test_company(jobtracker_api_url, test_organization):
    """
    Create a test company.

    Args:
        jobtracker_api_url: Base URL for JobTracker API
        test_organization: Test organization fixture

    Returns:
        dict: Created company data
    """
    async with httpx.AsyncClient(base_url=jobtracker_api_url, timeout=10.0) as client:
        response = await client.post(
            "/api/companies",
            json={
                "name": "TechCorp SA",
                "description": "Leading technology company specializing in B2B software solutions for the Swiss market",
                "website": "https://techcorp.ch",
            },
        )
        response.raise_for_status()
        return response.json()


@pytest_asyncio.fixture
async def test_job_posting(jobtracker_api_url, test_organization, test_company):
    """
    Create a test job posting.

    Args:
        jobtracker_api_url: Base URL for JobTracker API
        test_organization: Test organization fixture
        test_company: Test company fixture

    Returns:
        dict: Created job posting data
    """
    async with httpx.AsyncClient(base_url=jobtracker_api_url, timeout=10.0) as client:
        response = await client.post(
            "/api/jobpostings",
            json={
                "organizationId": test_organization["id"],
                "companyId": test_company["id"],
                "title": "Business Development Manager - Romandie",
                "description": (
                    "Join TechCorp SA as we expand our presence in French-speaking Switzerland. "
                    "We are looking for a dynamic Business Development Manager to drive B2B sales "
                    "of our technological solutions. You will manage client relationships, identify "
                    "new market opportunities, and work closely with our product team."
                ),
                "requirements": (
                    "5+ years experience in B2B sales, knowledge of Swiss Romande market, "
                    "fluent in French and English (B2), experience with technological solutions"
                ),
            },
        )
        response.raise_for_status()
        return response.json()


@pytest_asyncio.fixture
async def test_application(
    jobtracker_api_url, test_organization, test_user, test_job_posting
):
    """
    Create a test job application.

    Args:
        jobtracker_api_url: Base URL for JobTracker API
        test_organization: Test organization fixture
        test_user: Test user fixture
        test_job_posting: Test job posting fixture

    Returns:
        dict: Created application data
    """
    async with httpx.AsyncClient(base_url=jobtracker_api_url, timeout=10.0) as client:
        response = await client.post(
            "/api/jobapplications",
            json={
                "organizationId": test_organization["id"],
                "applicantUserId": test_user["id"],
                "jobPostingId": test_job_posting["id"],
                "title": f"Application for {test_job_posting['title']}",
                "status": 0,  # Draft
            },
        )
        response.raise_for_status()
        return response.json()


@pytest_asyncio.fixture
async def test_interview_context_with_questions(
    jobtracker_api_url, test_organization, test_company, test_job_posting
):
    """
    Create a test interview context with Q&A examples.

    Args:
        jobtracker_api_url: Base URL for JobTracker API
        test_organization: Test organization fixture
        test_company: Test company fixture
        test_job_posting: Test job posting fixture

    Returns:
        dict: Created interview context with questions
    """
    async with httpx.AsyncClient(base_url=jobtracker_api_url, timeout=10.0) as client:
        # Create interview context
        context_response = await client.post(
            "/api/interviewcontexts",
            json={
                "organizationId": test_organization["id"],
                "jobPostingId": test_job_posting["id"],
                "companyId": test_company["id"],
                "interviewType": 0,  # Simulated
            },
        )
        context_response.raise_for_status()
        context = context_response.json()

        # Add interview questions with answers aligned to JobUp form
        questions = [
            {
                "question": "Why do you want to work here?",
                "answer": (
                    "TechCorp SA's focus on B2B software for the Swiss market aligns perfectly "
                    "with my passion for helping companies break into new markets. Your reputation "
                    "for innovation and client-focused solutions resonates with my values of "
                    "authenticity and empowering autonomy. I'm particularly excited about working "
                    "in the Romandie region where I can leverage my cross-cultural communication "
                    "skills and deep understanding of the local business environment."
                ),
            },
            {
                "question": "Do you know the culture and economic fabric of French-speaking Switzerland?",
                "answer": (
                    "Yes, I have extensive knowledge of the Swiss Romande region. I understand "
                    "the unique business culture that values precision, reliability, and long-term "
                    "relationships. I'm familiar with the economic landscape including the strong "
                    "presence of financial services, pharmaceuticals, and technology sectors in "
                    "the region, as well as the importance of multilingual capabilities."
                ),
            },
            {
                "question": "Do you live in the region, less than an hour from Lausanne?",
                "answer": (
                    "Yes, I am based in the Lausanne area and live within easy commuting distance. "
                    "This proximity allows me to be highly responsive to client needs and actively "
                    "participate in the local business community."
                ),
            },
            {
                "question": "Do you have B2B commercial experience in technological solutions for businesses?",
                "answer": (
                    "Yes, I have over 5 years of B2B sales experience specifically in technological "
                    "solutions. My background includes selling software and technology services to "
                    "businesses, where I've developed strong skills in understanding technical "
                    "products and translating their value into business outcomes for clients."
                ),
            },
            {
                "question": "Have you already managed a portfolio of more than 50 professional clients?",
                "answer": (
                    "While I haven't managed a portfolio of more than 50 clients simultaneously, "
                    "I have experience managing strategic accounts and building strong relationships "
                    "with key clients. I focus on quality over quantity, ensuring each client "
                    "receives excellent service and support."
                ),
            },
            {
                "question": "Do you have good knowledge of English (B2)?",
                "answer": (
                    "Yes, I am fluent in English at a professional level (B2 or higher). I regularly "
                    "use English in business communications, presentations, and negotiations. My "
                    "cross-cultural communication skills allow me to work effectively with "
                    "international teams and clients."
                ),
            },
        ]

        for q_data in questions:
            await client.post(
                "/api/interviewquestions",
                json={
                    "interviewContextId": context["id"],
                    "question": q_data["question"],
                    "answer": q_data["answer"],
                    "generatedBy": 0,  # Human
                },
            )

        # Fetch the context with questions
        final_response = await client.get(f"/api/interviewcontexts/{context['id']}")
        final_response.raise_for_status()
        return final_response.json()


@pytest_asyncio.fixture
async def seeded_application_data(
    test_organization,
    test_user,
    test_company,
    test_job_posting,
    test_application,
    test_interview_context_with_questions,
):
    """
    Fixture that provides a complete seeded application with all related data.

    Returns:
        dict: Dictionary with all seeded entities
    """
    # Transform the interview context to use the expected field name
    interview_context = test_interview_context_with_questions.copy()
    # The API returns 'questions' but we'll keep a copy as 'interviewQuestions' for backward compatibility
    if "questions" in interview_context:
        interview_context["interviewQuestions"] = interview_context["questions"]

    return {
        "organization": test_organization,
        "user": test_user,
        "company": test_company,
        "job_posting": test_job_posting,
        "application": test_application,
        "interview_context": interview_context,
    }
