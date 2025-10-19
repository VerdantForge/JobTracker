"""Helper script to create test data in JobTracker for integration testing."""

import asyncio
import sys
from pathlib import Path
from uuid import UUID

# Add parent directory to path to import from src
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.clients.jobtracker_client import JobTrackerClient
from src.config import settings


async def create_test_scenario():
    """
    Creates a complete test scenario in JobTracker.

    Returns:
        Dict with all created entity IDs for easy testing
    """
    print("=" * 60)
    print("JobTracker Test Data Setup")
    print("=" * 60)
    print(f"JobTracker API: {settings.jobtracker_api_url}")
    print("=" * 60)

    async with JobTrackerClient() as client:
        print("\nNote: This script expects you to manually create the following")
        print("entities in JobTracker using Swagger UI or curl:")
        print()
        print("1. Organization")
        print("2. Human User (applicant)")
        print("3. AI User (applier bot)")
        print("4. Company")
        print("5. JobPosting with applicationLink = 'http://127.0.0.1:5000'")
        print("6. Resume upload for the applicant")
        print("7. JobApplication")
        print()
        print("Then use the assign endpoint to trigger the workflow:")
        print()
        print("  curl -X PUT http://localhost:5117/api/jobapplications/{id}/assign \\")
        print('    -H "Content-Type: application/json" \\')
        print("    -d '\"<ai-user-id>\"'")
        print()
        print("=" * 60)
        print()
        print("Swagger UI: http://localhost:5117/swagger")
        print("FormMock: http://127.0.0.1:5000")
        print()


if __name__ == "__main__":
    asyncio.run(create_test_scenario())
