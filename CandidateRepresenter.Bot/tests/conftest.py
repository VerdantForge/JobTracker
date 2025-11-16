"""
Pytest fixtures for integration testing with Testcontainers.

Provides session-scoped containers for PostgreSQL and JobTracker API,
along with utilities for data seeding and cleanup.
"""

import asyncio
import os
import time
from pathlib import Path
from typing import AsyncGenerator
from uuid import UUID

import httpx
import pytest
from testcontainers.postgres import PostgresContainer
from testcontainers.rabbitmq import RabbitMqContainer
from testcontainers.core.container import DockerContainer
from testcontainers.core.image import DockerImage
from testcontainers.core.waiting_utils import wait_for_logs
from testcontainers.core.network import Network


@pytest.fixture
def mock_clerk_credentials(monkeypatch):
    """
    Set mock Clerk credentials for testing.

    This ensures M2M authentication is enabled during tests,
    making behavior consistent between local and CI environments.
    """
    monkeypatch.setenv("CLERK_MACHINE_SECRET_KEY", "test_clerk_secret_key")
    monkeypatch.setenv("CLERK_API_BASE_URL", "https://api.clerk.com/v1")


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
def rabbitmq_container(docker_network):
    """
    Start a RabbitMQ container for the test session.

    Args:
        docker_network: Shared Docker network

    Returns:
        RabbitMqContainer: Running RabbitMQ container
    """
    container = RabbitMqContainer(
        image="rabbitmq:3.13-management",
        username="jobtracker_test",
        password="test_password",
    )

    # Add container to the shared network with a specific alias
    container.with_network(docker_network)
    container.with_network_aliases("rabbitmq")

    container.start()

    # Wait for RabbitMQ to be ready
    time.sleep(3)

    yield container

    container.stop()


@pytest.fixture(scope="session")
def jobtracker_api_container(docker_network, postgres_container, rabbitmq_container):
    """
    Start a JobTracker API container for the test session.

    Args:
        docker_network: Shared Docker network
        postgres_container: PostgreSQL container fixture
        rabbitmq_container: RabbitMQ container fixture

    Returns:
        DockerContainer: Running JobTracker API container
    """
    # Use the container name 'postgres' for connection string
    # Containers on the same network can communicate using container names
    connection_string = (
        "Host=postgres;Port=5432;"
        "Database=jobtracker_test;Username=jobtracker_test;Password=test_password"
    )

    # Build path to repo root (two levels up from CandidateRepresenter.Bot)
    repo_root = Path(__file__).parent.parent.parent
    jobtracker_path = repo_root / "JobTracker"

    if not jobtracker_path.exists():
        pytest.fail(f"JobTracker directory not found at {jobtracker_path}")

    # Build the image from Dockerfile (build context is repo root, not JobTracker dir)
    # Build the image outside the context manager to keep it available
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

        # Configure RabbitMQ connection
        container.with_env("RabbitMQ__Host", "rabbitmq")
        container.with_env("RabbitMQ__Port", "5672")
        container.with_env("RabbitMQ__Username", "jobtracker_test")
        container.with_env("RabbitMQ__Password", "test_password")
        container.with_env("RabbitMQ__VirtualHost", "/")
        container.with_env(
            "RabbitMQ__Queues__JobApplicationAssignedToAi",
            "job-application-assigned-to-ai",
        )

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
def event_loop():
    """
    Create an event loop for the test session.

    This is needed for session-scoped async fixtures.
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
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
            # Note: We'd need a dedicated cleanup endpoint in the API
            # For now, we'll delete entities in the correct order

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


@pytest.fixture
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


@pytest.fixture
async def test_user(jobtracker_api_url, test_organization):
    """
    Create a test user with profile.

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
                "displayName": "Test User",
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


@pytest.fixture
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
                "name": "TechCorp",
                "description": "Leading technology company in B2B software",
                "website": "https://techcorp.com",
            },
        )
        response.raise_for_status()
        return response.json()


@pytest.fixture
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
                "title": "Business Development Manager",
                "description": "Drive growth in new B2B markets",
                "requirements": "5+ years experience in B2B sales",
            },
        )
        response.raise_for_status()
        return response.json()


@pytest.fixture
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


@pytest.fixture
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

        # Add interview questions
        questions = [
            {
                "question": "Why do you want to work here?",
                "answer": (
                    "TechCorp's focus on B2B software aligns perfectly with my passion "
                    "for helping companies break into new markets. Your reputation for "
                    "innovation and client-focused solutions resonates with my values of "
                    "authenticity and empowering autonomy. I'm particularly excited about "
                    "the opportunity to work directly with product teams and contribute "
                    "market feedback that shapes genuine solutions."
                ),
            },
            {
                "question": "What are your salary expectations?",
                "answer": (
                    "Based on my experience in relationship building and market analysis, "
                    "combined with the Business Development Manager role's responsibilities, "
                    "I'm looking for a competitive package in the CHF 85,000-95,000 range. "
                    "I'm open to discussing this based on the full compensation structure "
                    "and growth opportunities."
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


@pytest.fixture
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
    return {
        "organization": test_organization,
        "user": test_user,
        "company": test_company,
        "job_posting": test_job_posting,
        "application": test_application,
        "interview_context": test_interview_context_with_questions,
    }
