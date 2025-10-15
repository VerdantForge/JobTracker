"""Example usage of the QuestionExamplesTool."""

import asyncio
import sys

from src.tools.question_examples_tool import get_question_examples


async def main():
    """Demonstrate how to use the get_question_examples tool."""
    if len(sys.argv) < 2:
        print("Usage: python example_usage.py <job_application_id>")
        print("\nExample:")
        print("  python example_usage.py 12345678-1234-1234-1234-123456789abc")
        sys.exit(1)

    job_application_id = sys.argv[1]

    print(f"Fetching interview examples for job application: {job_application_id}")
    print("-" * 80)

    try:
        yaml_output = await get_question_examples(job_application_id)
        print(yaml_output)
    except ValueError as e:
        print(f"Error: Invalid input - {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
