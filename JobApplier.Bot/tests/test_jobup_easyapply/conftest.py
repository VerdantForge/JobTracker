"""
Pytest fixtures for JobUp EasyApply server testing.

Provides a session-scoped fixture that launches the mock server
and ensures proper cleanup after tests complete.
"""

import pytest
import subprocess
import time
import socket
import requests
from pathlib import Path
import shutil
import sys
import signal
import atexit


def find_free_port():
    """Find an available port for the test server."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        s.listen(1)
        port = s.getsockname()[1]
    return port


def wait_for_server(base_url, timeout=10, poll_interval=0.1):
    """Wait for server to become ready by polling health endpoint."""
    start_time = time.time()
    health_url = f"{base_url}/api/health"
    
    while time.time() - start_time < timeout:
        try:
            response = requests.get(health_url, timeout=1)
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'healthy':
                    return True
        except requests.exceptions.RequestException:
            pass
        time.sleep(poll_interval)
    
    return False


@pytest.fixture(scope="session")
def jobup_server():
    """
    Launch JobUp EasyApply mock server for the test session.
    
    Yields:
        str: Base URL of the running server (e.g., "http://127.0.0.1:5001")
    
    The server is automatically shut down after all tests complete.
    """
    # Find the mock server directory
    mock_server_dir = Path(__file__).parent.parent.parent.parent / "FormMocks" / "JobUpEasyApply"
    
    if not mock_server_dir.exists():
        pytest.fail(f"Mock server directory not found: {mock_server_dir}")
    
    app_py = mock_server_dir / "app.py"
    if not app_py.exists():
        pytest.fail(f"Mock server app.py not found: {app_py}")
    
    # Find a free port
    port = find_free_port()
    base_url = f"http://127.0.0.1:{port}"
    
    # Launch the server as a subprocess using uv run
    # This ensures the Flask server runs in its own managed environment
    env = {
        "FLASK_APP": "app.py",
        "FLASK_ENV": "testing",
        "FLASK_RUN_PORT": str(port),
        "PYTHONUNBUFFERED": "1",
    }
    
    process = subprocess.Popen(
        ["uv", "run", "python", "app.py"],
        cwd=str(mock_server_dir),
        env={**subprocess.os.environ, **env},
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    
    # Register cleanup handler in case of unexpected exit
    def cleanup():
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
    
    atexit.register(cleanup)
    
    # Wait for server to be ready
    server_ready = wait_for_server(base_url, timeout=10)
    
    if not server_ready:
        # Collect any error output
        stdout, stderr = process.communicate(timeout=1)
        cleanup()
        pytest.fail(
            f"Server failed to start within timeout.\n"
            f"STDOUT: {stdout}\n"
            f"STDERR: {stderr}"
        )
    
    # Check if process is still running
    if process.poll() is not None:
        stdout, stderr = process.communicate()
        pytest.fail(
            f"Server process exited prematurely.\n"
            f"STDOUT: {stdout}\n"
            f"STDERR: {stderr}"
        )
    
    # Yield the base URL to tests
    yield base_url
    
    # Cleanup: Terminate the server process
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


@pytest.fixture(scope="function")
def clean_server_state(jobup_server):
    """
    Clean up server state between tests.
    
    Removes uploaded files and submission data to ensure test isolation.
    This fixture depends on jobup_server to ensure the server is running.
    """
    # Find the mock server directory
    mock_server_dir = Path(__file__).parent.parent.parent.parent / "FormMocks" / "JobUpEasyApply"
    
    uploads_dir = mock_server_dir / "uploads"
    submissions_dir = mock_server_dir / "submissions"
    
    # Clean before test runs
    for directory in [uploads_dir, submissions_dir]:
        if directory.exists():
            for file in directory.iterdir():
                if file.is_file():
                    file.unlink()
    
    yield
    
    # Clean after test completes
    for directory in [uploads_dir, submissions_dir]:
        if directory.exists():
            for file in directory.iterdir():
                if file.is_file():
                    file.unlink()


@pytest.fixture
def sample_cv_path():
    """Provide path to sample CV file for testing."""
    return Path(__file__).parent / "data" / "example_cv.pdf"


@pytest.fixture
def sample_application_data():
    """Provide sample application form data for testing."""
    return {
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.doe@example.com',
        'phone': '+41 79 123 45 67',
        'motivationalLetter': 'I am very interested in this position because I have extensive experience in the field and am passionate about the company\'s mission.',
        'requirement_0': 'true',
        'requirement_1': 'true',
        'requirement_2': 'true',
        'requirement_3': 'false',
        'requirement_4': 'true'
    }
