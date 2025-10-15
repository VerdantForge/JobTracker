# CandidateRepresenter.Bot Integration

This document describes the integration between JobApplier.Bot and CandidateRepresenter.Bot for intelligent question answering during job application automation.

## Overview

The `candidate_question_tool` provides a seamless integration that allows JobApplier.Bot to forward job application questions to CandidateRepresenter.Bot, which returns authentic, context-aware answers based on the candidate's profile and previous interview Q&As.

## Architecture

```
JobApplier.Bot                     CandidateRepresenter.Bot
    |                                      |
    | 1. Create Tool                       |
    |-------------------------------->     |
    |    POST /conversations               |
    |    {job_application_id}              |
    |                                      |
    |<--------------------------------     |
    |    {conversation_id}                 |
    |                                      |
    | 2. Ask Question                      |
    |-------------------------------->     |
    |    POST /conversations/{id}/messages |
    |    {message: "Why work here?"}       |
    |                                      |
    |<--------------------------------     |
    |    {answer: "I'm excited..."}        |
    |                                      |
    | 3. Cleanup                           |
    |-------------------------------->     |
    |    DELETE /conversations/{id}        |
    |                                      |
```

## Key Features

### 1. Automatic Conversation Management
- Creates a conversation when the tool is initialized
- Maintains conversation context throughout the application process
- Automatically cleans up when the process completes

### 2. Async/Sync Compatibility
- Tool works in both sync contexts (browser automation) and async contexts (tests)
- Uses thread pool executor to handle event loop conflicts
- Transparent to the caller

### 3. Error Handling
- HTTP errors are caught and wrapped with meaningful messages
- Network errors are properly reported
- Cleanup errors are logged but don't disrupt the main flow

### 4. Logging
- Comprehensive logging at INFO and DEBUG levels
- Tool actions are prefixed with `[CANDIDATE_TOOL]` for easy filtering
- Includes conversation IDs and question/answer details

## Usage

### Basic Usage

```python
from src.tools import create_candidate_question_answer_tool
from browser_use import Tools
import asyncio

# Create the tool
tool_func, cleanup_func = asyncio.run(
    create_candidate_question_answer_tool(
        job_application_id="12345678-1234-1234-1234-123456789abc"
    )
)

# Register with browser-use
tools = Tools()
tools.action("candidate_question_answer_tool")(tool_func)

# The tool will now be available during browser automation
# Questions will be forwarded to CandidateRepresenter.Bot

# When done, cleanup
cleanup_func()
```

### Using the High-Level Wrapper

```python
from pathlib import Path
from main import apply_to_job_with_candidate_bot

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
    candidate_representer_url="http://localhost:8000"  # Optional
)
```

## Configuration

### Environment Variables

The tool can be configured via environment variables or parameters:

- `candidate_representer_url`: URL of the CandidateRepresenter.Bot server (default: `http://localhost:8000`)

### Timeouts

- **Conversation Creation**: 30 seconds
- **Message Sending**: 30 seconds
- **Cleanup**: 10 seconds

## Testing

### Unit Tests

Run the comprehensive unit test suite:

```bash
cd JobApplier.Bot
uv run pytest tests/test_candidate_question_tool.py -v
```

Tests cover:
- Conversation creation
- Question forwarding
- Conversation cleanup
- HTTP error handling
- Graceful error recovery
- Custom URL configuration

### Integration Tests

Run integration tests with a live server (requires CandidateRepresenter.Bot running):

```bash
# Start CandidateRepresenter.Bot first
cd CandidateRepresenter.Bot
python server.py

# In another terminal, run integration tests
cd JobApplier.Bot
uv run pytest tests/test_candidate_integration.py::TestCandidateRepresenterIntegration -v -s
```

## Implementation Details

### Tool Generator Pattern

The tool generator uses a closure pattern to capture the conversation state:

```python
async def create_candidate_question_answer_tool(
    job_application_id: str,
    candidate_representer_url: str = "http://localhost:8000",
) -> Tuple[Callable[[str, str], ActionResult], Callable[[], None]]:
    # Create conversation
    conversation_id = ...
    
    # Return tool function (captures conversation_id in closure)
    def candidate_question_answer_tool(job_application_id, question):
        # Uses captured conversation_id
        ...
    
    # Return cleanup function (also captures conversation_id)
    def cleanup():
        # Uses captured conversation_id
        ...
    
    return candidate_question_answer_tool, cleanup
```

### Event Loop Handling

The implementation handles both sync and async contexts:

```python
try:
    loop = asyncio.get_running_loop()
    # Already in async context - use thread pool
    with concurrent.futures.ThreadPoolExecutor() as pool:
        answer = pool.submit(lambda: asyncio.run(_ask_question())).result()
except RuntimeError:
    # No event loop - use asyncio.run()
    answer = asyncio.run(_ask_question())
```

This ensures the tool works correctly whether called from:
- Browser automation (sync context)
- Async tests (async context)
- Direct script usage (either context)

## Troubleshooting

### Connection Errors

If you see connection errors:

```
Network error communicating with CandidateRepresenter.Bot
```

Check that:
1. CandidateRepresenter.Bot is running (`python server.py`)
2. The URL is correct (default: `http://localhost:8000`)
3. No firewall is blocking the connection

### Event Loop Errors

If you see event loop errors, ensure you're using the tool correctly:
- In async context: The tool handles this automatically
- In sync context: The tool handles this automatically
- Don't manually call `asyncio.run()` on tool results

### Timeout Errors

If requests are timing out:
- Check CandidateRepresenter.Bot logs for errors
- Ensure JobTracker API is accessible
- Verify the job_application_id exists in the database

## Future Enhancements

Potential improvements for future versions:

1. **Streaming Support**: Use the `/messages/stream` endpoint for progressive responses
2. **Retry Logic**: Add exponential backoff for failed API calls
3. **Caching**: Cache conversation IDs to reuse across multiple tool calls
4. **Metrics**: Track tool usage, response times, and success rates
5. **Parallel Requests**: Support multiple concurrent conversations

## Dependencies

- `httpx>=0.27.0` - Async HTTP client
- `browser-use>=0.7.10` - Browser automation framework
- `pytest-asyncio>=0.21.0` - Async testing support (dev dependency)

## See Also

- [CandidateRepresenter.Bot Documentation](../CandidateRepresenter.Bot/README.md)
- [JobApplier.Bot README](README.md)
- [Browser-Use Documentation](https://github.com/browser-use/browser-use)
