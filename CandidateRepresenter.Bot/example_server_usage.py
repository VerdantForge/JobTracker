"""Example script demonstrating HTTP server usage.

This script shows how to interact with the CandidateRepresenter.Bot HTTP server
to create conversations and get answers to questions.

Prerequisites:
    1. Start the server: uvicorn server:app --reload
    2. Ensure JobTracker API is running
    3. Have a valid job application ID
"""

import asyncio
import httpx


async def main():
    """Demonstrate HTTP server usage."""
    # Configuration
    server_url = "http://localhost:8000"
    job_application_id = "12345678-1234-1234-1234-123456789abc"  # Replace with real ID

    async with httpx.AsyncClient(base_url=server_url, timeout=60.0) as client:
        print("=" * 80)
        print("CandidateRepresenter.Bot HTTP Server Example")
        print("=" * 80)

        # 1. Check server health
        print("\n1. Checking server health...")
        response = await client.get("/health")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")

        # 2. Create a conversation
        print("\n2. Creating conversation...")
        response = await client.post(
            "/conversations", json={"job_application_id": job_application_id}
        )
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   Conversation ID: {data['conversation_id']}")
        conversation_id = data["conversation_id"]

        # 3. Send a message
        print("\n3. Sending a message...")
        question = "Why do you want to work here?"
        response = await client.post(
            f"/conversations/{conversation_id}/messages",
            json={"message": question},
        )
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   Question: {data['question']}")
        print(f"   Answer: {data['answer'][:100]}...")  # First 100 chars

        # 4. Send another message (testing conversation memory)
        print("\n4. Sending follow-up message...")
        question2 = "What are your salary expectations?"
        response = await client.post(
            f"/conversations/{conversation_id}/messages",
            json={"message": question2},
        )
        print(f"   Status: {response.status_code}")
        data = response.json()
        print(f"   Question: {data['question']}")
        print(f"   Answer: {data['answer'][:100]}...")  # First 100 chars

        # 5. Stream a message
        print("\n5. Streaming a message...")
        question3 = "Tell me about yourself"
        print(f"   Question: {question3}")
        print("   Answer (streaming): ", end="", flush=True)

        async with client.stream(
            "POST",
            f"/conversations/{conversation_id}/messages/stream",
            json={"message": question3},
        ) as response:
            async for chunk in response.aiter_text():
                print(chunk, end="", flush=True)
        print()  # New line after streaming

        # 6. Delete the conversation
        print("\n6. Cleaning up conversation...")
        response = await client.delete(f"/conversations/{conversation_id}")
        print(f"   Status: {response.status_code}")
        print("   Conversation deleted")

        print("\n" + "=" * 80)
        print("Example completed successfully!")
        print("=" * 80)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except httpx.ConnectError:
        print("Error: Could not connect to server.")
        print("Make sure the server is running: uvicorn server:app --reload")
    except Exception as e:
        print(f"Error: {e}")
        import traceback

        traceback.print_exc()
