"""HTTP server entry point for the CandidateRepresenter agent.

Run with:
    uvicorn server:app --reload

Or for production:
    uvicorn server:app --host 0.0.0.0 --port 8000
"""

from src.server.app import create_app

app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
