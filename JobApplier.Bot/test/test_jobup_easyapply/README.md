# JobUp EasyApply Server Test Fixture

This directory contains pytest fixtures for testing automation code against the JobUp EasyApply mock server.

## Overview

The `conftest.py` file provides a session-scoped pytest fixture that automatically:
- Launches the JobUp EasyApply Flask server in a separate process
- Finds an available port dynamically to avoid conflicts
- Waits for the server to be ready before running tests
- Provides the server URL to your tests
- Cleans up the server process when tests complete

## Quick Start

### Running Tests

```bash
# Run all tests in this directory
cd JobApplier.Bot
uv run pytest test/test_jobup_easyapply/ -v

# Run a specific test
uv run pytest test/test_jobup_easyapply/test_jobup_easyapply.py::test_server_health -v

# Run with verbose output showing print statements
uv run pytest test/test_jobup_easyapply/ -v -s
```

## Available Fixtures

### `jobup_server` (session-scoped)

Launches the mock server once for the entire test session.

**Returns:** Base URL of the running server (e.g., `http://127.0.0.1:51234`)

**Example:**
```python
def test_my_bot(jobup_server):
    # jobup_server contains the URL like "http://127.0.0.1:51234"
    response = requests.get(f"{jobup_server}/api/health")
    assert response.status_code == 200
```

### `clean_server_state` (function-scoped)

Cleans uploaded files and submissions before and after each test.

**Example:**
```python
def test_application_submission(jobup_server, clean_server_state):
    # Server state is clean at the start of this test
    # and will be cleaned up after the test completes
    # Submit your application here...
```

### `sample_cv_path`

Provides the path to the example CV file for testing.

**Returns:** `Path` object pointing to `data/example_cv.pdf`

**Example:**
```python
def test_file_upload(jobup_server, sample_cv_path):
    with open(sample_cv_path, 'rb') as cv_file:
        files = {'cv': cv_file}
        response = requests.post(f"{jobup_server}/api/submit", files=files)
```

### `sample_application_data`

Provides sample form data for a valid application.

**Returns:** Dictionary with all required form fields

**Example:**
```python
def test_complete_application(jobup_server, sample_application_data, sample_cv_path):
    with open(sample_cv_path, 'rb') as cv:
        files = {'cv': cv}
        response = requests.post(
            f"{jobup_server}/api/submit",
            data=sample_application_data,
            files=files
        )
    assert response.status_code == 200
```

## Writing Your Own Tests

### Basic Test Structure

```python
import requests

def test_my_feature(jobup_server, clean_server_state):
    """
    Test description here.
    
    jobup_server: Provides the server URL
    clean_server_state: Ensures isolated test environment
    """
    # Your test code here
    response = requests.get(f"{jobup_server}/api/health")
    assert response.status_code == 200
```

### Testing Form Submission

```python
def test_form_submission(jobup_server, clean_server_state, sample_cv_path):
    # Prepare form data
    data = {
        'firstname': 'Jane',
        'lastname': 'Smith',
        'email': 'jane@example.com',
        'phone': '+41 79 999 8888',
        'motivationalLetter': 'I am very interested...',
        'requirement_0': 'true',
        'requirement_1': 'true',
        'requirement_2': 'true',
        'requirement_3': 'false',
        'requirement_4': 'true'
    }
    
    # Submit with file
    with open(sample_cv_path, 'rb') as cv_file:
        files = {'cv': ('my_cv.pdf', cv_file, 'application/pdf')}
        response = requests.post(
            f"{jobup_server}/api/submit",
            data=data,
            files=files
        )
    
    assert response.status_code == 200
    result = response.json()
    assert result['success'] is True
    
    # Verify submission was saved
    submission_id = result['submission_id']
    get_response = requests.get(f"{jobup_server}/api/submissions/{submission_id}")
    assert get_response.status_code == 200
```

### Testing Browser Automation

```python
from browser_use import Agent

async def test_browser_automation(jobup_server, clean_server_state):
    """Example of testing browser automation against the mock server."""
    agent = Agent(
        task=f"Fill out the job application form at {jobup_server}",
        # your agent configuration here...
    )
    
    result = await agent.run()
    
    # Assert your automation worked as expected
    assert "successfully" in result.lower()
```

## Server Endpoints

The mock server provides these endpoints:

- `GET /` - Application form page
- `GET /application/create/<job_id>/` - Form with specific job ID
- `POST /api/submit` - Submit application
- `GET /api/submissions/<id>` - Retrieve submission
- `GET /api/health` - Health check

## Test Data Location

- **Sample CV:** `data/example_cv.pdf`
- **Server Uploads:** `FormMocks/JobUpEasyApply/uploads/` (cleaned between tests)
- **Server Submissions:** `FormMocks/JobUpEasyApply/submissions/` (cleaned between tests)

## Troubleshooting

### Server fails to start

**Error:** `Server failed to start within timeout`

**Solutions:**
1. Check that Flask dependencies are installed in FormMocks/JobUpEasyApply:
   ```bash
   cd FormMocks/JobUpEasyApply
   uv sync
   ```

2. Verify the mock server can run independently:
   ```bash
   cd FormMocks/JobUpEasyApply
   uv run python app.py
   ```

3. Check if the port is already in use (the fixture finds a free port automatically)

### Tests interfere with each other

**Solution:** Make sure to use the `clean_server_state` fixture:
```python
def test_my_test(jobup_server, clean_server_state):
    # This fixture ensures isolation
    pass
```

### Import errors

**Solution:** Make sure you're running tests with `uv run`:
```bash
uv run pytest test/test_jobup_easyapply/ -v
```

## Advanced Usage

### Custom Server Configuration

You can modify the fixture in `conftest.py` to customize:
- Server timeout
- Port range
- Environment variables
- Logging level

### Running Specific Test Subsets

```bash
# Run only validation tests
uv run pytest test/test_jobup_easyapply/ -k "validation" -v

# Run tests matching a pattern
uv run pytest test/test_jobup_easyapply/ -k "submit" -v

# Run with coverage
uv run pytest test/test_jobup_easyapply/ --cov=. -v
```

## Example: Testing Your ApplierBot

```python
import pytest
from your_bot import ApplierBot

@pytest.mark.asyncio
async def test_applier_bot_integration(jobup_server, clean_server_state, sample_cv_path):
    """Test that ApplierBot can successfully fill out the form."""
    bot = ApplierBot(
        server_url=jobup_server,
        cv_path=sample_cv_path,
        applicant_info={
            'firstname': 'Test',
            'lastname': 'User',
            'email': 'test@example.com',
            'phone': '+41 79 123 4567',
        }
    )
    
    result = await bot.apply_to_job()
    
    assert result.success is True
    assert result.submission_id is not None
    
    # Verify the submission was actually created
    response = requests.get(f"{jobup_server}/api/submissions/{result.submission_id}")
    assert response.status_code == 200
```

## Additional Resources

- See `test_jobup_easyapply.py` for comprehensive examples
- Mock server documentation: `FormMocks/JobUpEasyApply/README.md`
- Pytest documentation: https://docs.pytest.org/
