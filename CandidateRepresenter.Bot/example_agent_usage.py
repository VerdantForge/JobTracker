"""Example usage of the CandidateRepresenter Agent."""

import asyncio
from src.agent import CandidateRepresenterAgent


async def main():
    """Demonstrate the CandidateRepresenter Agent capabilities."""

    # Replace with a valid job application ID from your JobTracker instance
    job_application_id = "12345678-1234-1234-1234-123456789abc"

    print("=" * 80)
    print("CandidateRepresenter Agent - Example Usage")
    print("=" * 80)
    print()

    # Initialize the agent
    print(f"Initializing agent for job application: {job_application_id}")
    agent = CandidateRepresenterAgent(job_application_id=job_application_id)
    print("✓ Agent initialized successfully")
    print()

    # Example 1: Simple question
    print("-" * 80)
    print("Example 1: Asking a simple question")
    print("-" * 80)
    question1 = "Why do you want to work here?"
    print(f"Question: {question1}")
    print()

    answer1 = await agent.answer_question(question1)
    print(f"Answer: {answer1}")
    print()

    # Example 2: Follow-up question (demonstrating memory)
    print("-" * 80)
    print("Example 2: Follow-up question (conversation memory)")
    print("-" * 80)
    question2 = "What are your salary expectations?"
    print(f"Question: {question2}")
    print()

    answer2 = await agent.answer_question(question2)
    print(f"Answer: {answer2}")
    print()

    # Example 3: Streaming response
    print("-" * 80)
    print("Example 3: Streaming response")
    print("-" * 80)
    question3 = "What makes you a good fit for this role?"
    print(f"Question: {question3}")
    print()
    print("Answer (streaming): ", end="")

    async for chunk in agent.stream_answer(question3):
        print(chunk, end="", flush=True)
    print("\n")

    # Example 4: Reset conversation and start fresh
    print("-" * 80)
    print("Example 4: Resetting conversation")
    print("-" * 80)
    print("Resetting conversation memory...")
    await agent.reset_conversation()
    print("✓ Conversation reset")
    print()

    question4 = "Tell me about yourself"
    print(f"Question: {question4}")
    print()

    answer4 = await agent.answer_question(question4)
    print(f"Answer: {answer4}")
    print()

    print("=" * 80)
    print("Example completed!")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
