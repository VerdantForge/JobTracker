# JobApplier Bot

An automated job application bot built with Python and browser automation capabilities. The bot can operate in two modes:

1. **Standalone Mode**: Direct usage via Python API
2. **Server Mode**: RabbitMQ consumer that listens for job application assignments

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

## Configuration

Copy the example environment file and configure:

```bash
cp .env.example .env
```

Edit `.env` with your settings:

```bash
# RabbitMQ Configuration
RABBITMQ_HOST=localhost
RABBITMQ_PORT=5672
RABBITMQ_USERNAME=guest
RABBITMQ_PASSWORD=guest
RABBITMQ_QUEUE=job-application-assigned-to-ai

# JobTracker API Configuration
JOBTRACKER_API_URL=http://localhost:5117

# CandidateRepresenter.Bot Configuration
CANDIDATE_REPRESENTER_URL=http://localhost:8000

# Storage Configuration
TEMP_RESUME_DIR=./temp/resumes
CLEANUP_TEMP_FILES=true

# Logging Configuration
LOG_LEVEL=INFO
```

## Usage

### Server Mode (RabbitMQ Consumer)

The primary mode of operation. The server listens for job application assignment messages from RabbitMQ and processes them automatically.

```bash
# Start the server
uv run server.py
```

The server will:
1. Connect to RabbitMQ
2. Listen on the configured queue for job application assignments
3. For each assignment:
   - Update application status to "Preparing"
   - Fetch application data from JobTracker
   - Download the applicant's resume
   - Execute the browser automation to fill and submit the application
   - Update status to "Submitted" on success
   - Reassign to human applicant on failure
4. Clean up temporary files

#### Workflow

```
JobTracker assigns application to AI user
    ↓
RabbitMQ message published
    ↓
JobApplier.Bot receives message
    ↓
Status: Draft → Preparing
    ↓
Fetch application data + Download resume
    ↓
Execute browser automation (with CandidateRepresenter.Bot)
    ↓
Success: Status → Submitted
Failure: Status → Preparing, Reassign to human applicant
```

### Standalone Mode (Direct API Usage)

For testing or custom workflows, you can use the bot directly:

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
    candidate_representer_url="http://localhost:8000"
)
```

## Development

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

# Run server with specific Python version
uv run --python 3.13 server.py
```

## Project Structure

```
JobApplier.Bot/
├── src/
│   ├── clients/
│   │   ├── __init__.py
│   │   └── jobtracker_client.py    # HTTP client for JobTracker API
│   ├── handlers/
│   │   ├── __init__.py
│   │   └── application_handler.py  # Business logic orchestrator
│   ├── messaging/
│   │   ├── __init__.py
│   │   ├── consumer.py             # RabbitMQ consumer
│   │   └── message_models.py       # Pydantic message models
│   ├── tools/
│   │   └── ...                     # Browser automation tools
│   └── config.py                   # Configuration management
├── tests/
│   └── ...                         # Test files
├── main.py                         # Standalone bot entry point
├── server.py                       # RabbitMQ consumer server
├── pyproject.toml                  # Project configuration and dependencies
├── .env.example                    # Example environment configuration
└── README.md                       # This file
```

## Key Dependencies

- `browser-use` - Browser automation capabilities
- `httpx` - Async HTTP client for API communication
- `pika` - RabbitMQ client for message consumption
- `pydantic` - Data validation and settings management
- `python-dotenv` - Environment variable management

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

## Testing

### Unit Tests

```bash
# Run all tests
uv run pytest

# Run specific test file
uv run pytest tests/test_consumer.py

# Run with verbose output
uv run pytest -v
```

### Integration Testing with FormMock

For testing the complete workflow without making external API calls, use the FormMock:

1. **Start FormMock**:
   ```bash
   cd FormMocks/JobUpEasyApply
   uv run python app.py
   ```
   FormMock will be available at: `http://127.0.0.1:5000`

2. **Start JobTracker**: 
   ```bash
   cd JobTracker
   dotnet run
   ```

3. **Start CandidateRepresenter.Bot**:
   ```bash
   cd CandidateRepresenter.Bot
   uv run server.py
   ```

4. **Start RabbitMQ** (via Docker Compose):
   ```bash
   docker-compose -f docker-compose-dev.yml up -d rabbitmq
   ```

5. **Start JobApplier.Bot Server**:
   ```bash
   cd JobApplier.Bot
   uv run server.py
   ```

6. **Create test data in JobTracker**:
   - Create an Organization
   - Create a Human User (applicant)
   - Create an AI User (applier bot)
   - Create a Company
   - Create a JobPosting with `applicationLink` = `http://127.0.0.1:5000`
   - Upload a Resume for the applicant
   - Create a JobApplication

7. **Trigger the workflow**:
   ```bash
   curl -X PUT http://localhost:5117/api/jobapplications/{id}/assign \
     -H "Content-Type: application/json" \
     -d '"<ai-user-id>"'
   ```

8. **Verify results**:
   - Check FormMock submissions: `curl http://127.0.0.1:5000/submissions`
   - Check application status in JobTracker: `curl http://localhost:5117/api/jobapplications/{id}`

## Error Handling

The bot implements comprehensive error handling:

### Retry Logic
- **Network errors**: 3 retries with exponential backoff
- **API errors (5xx)**: 3 retries with exponential backoff
- **Client errors (4xx)**: No retry, immediate reassignment to human

### Failure Scenarios

| Scenario | Action |
|----------|--------|
| Resume not found | Reassign to human with note |
| Application link missing | Reassign to human with note |
| Browser automation fails | Reassign to human with error details |
| Network timeout | Retry, then reassign if exhausted |
| RabbitMQ connection lost | Reconnect with exponential backoff |

### Status Transitions

```
Draft → Preparing (when processing starts)
    ↓
Preparing → Submitted (on success)
    OR
Preparing → Preparing + Reassign to human (on failure)
```

## Monitoring and Logging

The server logs all operations to stdout with configurable log levels:

```bash
# Set log level in .env
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

Log output includes:
- RabbitMQ connection status
- Message processing progress
- Application data retrieval
- Browser automation steps
- Status updates
- Error details with stack traces

## Architecture

### Message Flow

```
┌─────────────┐      RabbitMQ       ┌──────────────────┐
│  JobTracker │ ──── Message ────▶ │ JobApplier.Bot   │
│             │                     │   (Consumer)     │
└─────────────┘                     └──────────────────┘
      ▲                                     │
      │                                     ▼
      │                          ┌──────────────────────┐
      │                          │ Fetch Application    │
      │                          │ Download Resume      │
      │                          └──────────────────────┘
      │                                     │
      │                                     ▼
      │                          ┌──────────────────────┐
      │                          │ Browser Automation   │
      │                          │ + CandidateRep.Bot   │
      │                          └──────────────────────┘
      │                                     │
      └──────── Update Status ──────────────┘
              (Submitted/Failed)
```

### Components

1. **Consumer** (`src/messaging/consumer.py`)
   - Listens to RabbitMQ queue
   - Deserializes messages
   - Delegates to handler
   - Handles errors and retries

2. **Handler** (`src/handlers/application_handler.py`)
   - Orchestrates application workflow
   - Manages status transitions
   - Handles reassignment on failure

3. **JobTracker Client** (`src/clients/jobtracker_client.py`)
   - Async HTTP client for JobTracker API
   - Resume download
   - Status updates
   - Application assignment

4. **Main Bot** (`main.py`)
   - Browser automation logic
   - Form filling
   - Integration with CandidateRepresenter.Bot

## Troubleshooting

### Server won't start
- Check RabbitMQ is running: `docker ps | grep rabbitmq`
- Verify connection settings in `.env`
- Check logs for connection errors

### Messages not being processed
- Verify queue name matches JobTracker configuration
- Check message format matches expected schema
- Review RabbitMQ management UI for messages in queue

### Resume download fails
- Ensure JobTracker API is accessible
- Check resume exists and is not archived
- Verify S3/storage service is configured in JobTracker

### Browser automation fails
- Ensure application URL is accessible
- Check CandidateRepresenter.Bot is running
- Review browser automation logs
- For testing, use FormMock instead of external sites

## TODO
