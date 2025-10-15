# JobApplier Bot

An automated job application bot built with Python and browser automation capabilities.

## Prerequisites

Make sure you have [uv](https://github.com/astral-sh/uv) installed. If you don't have it yet, install it with:

```bash
# On Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# On macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## Installation

To install the project dependencies using [uv](https://github.com/astral-sh/uv):

```bash
# Install dependencies (creates virtual environment automatically)
uv sync

# Alternatively, if you want to install in development mode
uv sync --dev
```

## Usage

### Running the Bot

```bash
# Run the main application
uv run main.py

# Or activate the virtual environment and run directly
uv shell
python main.py
```

### Development Commands

```bash
# Add a new dependency
uv add <package-name>

# Add a development dependency
uv add --dev <package-name>

# Remove a dependency
uv remove <package-name>

# Update all dependencies
uv sync --upgrade

# Run with specific Python version
uv run --python 3.13 main.py
```

## Project Structure

- `main.py` - Entry point for the job application bot
- `pyproject.toml` - Project configuration and dependencies
- `uv.lock` - Lock file ensuring reproducible builds
- `README.md` - This file

## Dependencies

The project uses:
- `browser-use` - For browser automation capabilities
- `httpx` - For HTTP client communication with CandidateRepresenter.Bot

## CandidateRepresenter.Bot Integration

The JobApplier.Bot can integrate with the CandidateRepresenter.Bot to get authentic, context-aware answers to job application questions. This integration creates a conversation with the CandidateRepresenter.Bot and forwards all questions through its REST API.

### Usage

```python
from pathlib import Path
from main import apply_to_job_with_candidate_bot

# Apply to a job using CandidateRepresenter.Bot for question answering
history = apply_to_job_with_candidate_bot(
    start_url="https://example.com/apply",
    job_application_id="12345678-1234-1234-1234-123456789abc",
    job_application_type="JobUp EasyApply",
    applicant_details={
        "firstname": "John",
        "lastname": "Doe",
        "email": "john.doe@example.com",
        "phone": "+41 79 123 45 67"
    },
    cv_path=Path("path/to/cv.pdf"),
    motivation_letter_path=Path("path/to/motivation_letter.pdf"),
    candidate_representer_url="http://localhost:8000"  # Optional, defaults to localhost:8000
)
```

### How It Works

1. **Conversation Creation**: When `apply_to_job_with_candidate_bot` is called, it creates a conversation with the CandidateRepresenter.Bot for the specific job application
2. **Question Forwarding**: All questions asked during the browser automation are forwarded to the CandidateRepresenter.Bot via REST API
3. **Context Maintenance**: The CandidateRepresenter.Bot maintains conversation memory, allowing for context-aware follow-up responses
4. **Automatic Cleanup**: The conversation is automatically deleted when the application process completes

### Tool Generator

You can also use the tool generator directly:

```python
import asyncio
from src.tools import create_candidate_question_answer_tool
from browser_use import Tools

# Create the tool
tool_func, cleanup_func = asyncio.run(
    create_candidate_question_answer_tool(
        job_application_id="12345678-1234-1234-1234-123456789abc",
        candidate_representer_url="http://localhost:8000"
    )
)

# Register with browser-use
tools = Tools()
tools.action("candidate_question_answer_tool")(tool_func)

# Use the tools with your agent...

# Cleanup when done
cleanup_func()
```

## Development

This project uses UV for dependency management, which provides:
- Fast dependency resolution
- Automatic virtual environment management
- Reproducible builds with lock files
- Python version management

## Testing

```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_candidate_question_tool.py

# Run with verbose output
uv run pytest -v
```

# TODO
