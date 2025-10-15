# JobApplier.Bot Integration Tests

This directory contains comprehensive integration tests that validate the entire JobApplier.Bot system end-to-end using real AI and testcontainers.

## Overview

The integration tests in `test_applier_integration_testcontainers.py` validate the complete workflow:

```
JobApplier.Bot (Browser Automation + AI)
    ↓
    ├→ CandidateRepresenter.Bot (LangGraph + AI)
    │       ↓
    │       └→ JobTracker API
    │               ↓
    │               └→ PostgreSQL Database
    ↓
JobUp EasyApply Mock Form
```

## Test Architecture

### Containerized Services

All backend services run in Docker containers managed by testcontainers:

1. **PostgreSQL** - Database for JobTracker (postgres:17.6)
2. **JobTracker API** - .NET 8.0 Web API with auto-migrations
3. **CandidateRepresenter.Bot** - Python FastAPI server with LangGraph agent
4. **JobUp EasyApply Mock** - Flask server running in-process

### Test Data

Each test gets a fresh database with seeded data:
- Organization and User with comprehensive profile
- Company and JobPosting
- JobApplication
- InterviewContext with 6 Q&A examples aligned to form questions

## Prerequisites

### Required Software

1. **Docker** - For running testcontainers
2. **Python 3.13+** - For running tests
3. **uv** - Python package manager

Install uv if you don't have it:
```bash
# On Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# On macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Required Environment Variables

```bash
# REQUIRED for AI tests
OPENAI_API_KEY=sk-...

# OPTIONAL - Override default models (for cost control)
OPENAI_MODEL=gpt-4o-mini  # Default is gpt-5 for browser automation
```

### Cost Warning ⚠️

**These tests use REAL AI and will incur OpenAI API costs!**

The full workflow test makes multiple LLM calls:
- Browser automation agent (browser-use)
- CandidateRepresenter.Bot LangGraph agent
- Question answering and context retrieval

Estimated cost per full test run: **$0.10 - $0.50** (varies by model and complexity)

## Running Tests

### Quick Start

```bash
# Navigate to JobApplier.Bot directory
cd JobApplier.Bot

# Install dependencies
uv sync

# Set OpenAI API key
export OPENAI_API_KEY=sk-...

# Run all integration tests
uv run pytest tests/test_applier_integration_testcontainers.py -v -s -m integration
```

### Running Specific Tests

```bash
# Run only environment checks (fast, no AI calls)
uv run pytest tests/test_applier_integration_testcontainers.py::TestJobApplierIntegration::test_environment_prerequisites -v -s

# Run container health checks
uv run pytest tests/test_applier_integration_testcontainers.py::TestJobApplierIntegration::test_containers_health -v -s

# Run the full AI workflow test (slow, uses AI)
uv run pytest tests/test_applier_integration_testcontainers.py::TestJobApplierIntegration::test_full_application_workflow_with_real_ai -v -s

# Run conversation lifecycle test
uv run pytest tests/test_applier_integration_testcontainers.py::TestJobApplierIntegration::test_candidate_bot_conversation_lifecycle -v -s
```

### Filtering by Markers

```bash
# Run only AI tests
uv run pytest tests/ -v -s -m ai

# Skip AI tests (useful for CI without API keys)
uv run pytest tests/ -v -s -m "not ai"

# Run only integration tests
uv run pytest tests/ -v -s -m integration

# Skip slow tests
uv run pytest tests/ -v -s -m "not slow"
```

## Test Details

### test_environment_prerequisites

**Duration:** < 1 second  
**Cost:** $0  

Validates:
- OPENAI_API_KEY is set
- Test data files (CV, motivation letter) exist

### test_containers_health

**Duration:** ~30 seconds (container startup)  
**Cost:** $0  

Validates:
- PostgreSQL container running
- JobTracker API responding
- CandidateRepresenter.Bot healthy
- JobUp mock server healthy

### test_full_application_workflow_with_real_ai

**Duration:** 2-5 minutes  
**Cost:** $0.10 - $0.50  

**This is the main end-to-end test!**

Validates:
1. Browser automation navigates to JobUp form
2. AI fills personal details (firstname, lastname, email, phone)
3. AI asks questions via CandidateRepresenter.Bot:
   - "Why do you want to work here?"
   - Survey questions about culture, location, experience, etc.
4. CandidateRepresenter.Bot fetches context from JobTracker
5. Answers are generated from interview context
6. Form is submitted successfully
7. Submission data is validated:
   - Personal details match expected values
   - Survey questions answered correctly (4/5 required)
   - CV/motivation letter uploaded

### test_candidate_bot_conversation_lifecycle

**Duration:** 10-30 seconds  
**Cost:** $0.01 - $0.05  

Validates:
- Conversation creation
- Question/answer exchange
- Answer contains context from job posting
- Conversation cleanup

### test_verify_interview_context_accessible

**Duration:** < 1 second  
**Cost:** $0  

Validates:
- Interview context retrievable via API
- Questions properly seeded

## Expected Output

### Successful Test Run

```
STARTING FULL AI INTEGRATION TEST
================================================================================
Application ID: 12345678-1234-1234-1234-123456789abc
JobTracker API: http://localhost:12345
CandidateRepresenter.Bot: http://localhost:12346
JobUp Server: http://127.0.0.1:5001
Start URL: http://127.0.0.1:5001/application/create/12345678-1234-1234-1234-123456789abc/
================================================================================

WARNING: This test will make real API calls to OpenAI
and will incur costs. The test may take several minutes.

[Browser automation happens here - multiple LLM calls]

================================================================================
BROWSER AUTOMATION COMPLETED SUCCESSFULLY
================================================================================

================================================================================
VERIFYING FORM SUBMISSION
================================================================================

Found submission ID: 1745678901234

✓ Submission marked as successful
✓ First name: John
✓ Last name: Doe
✓ Email: john.doe@example.com
✓ Phone: +41 79 123 45 67
✓ Motivation letter present (234 chars)

✓ Survey Questions:
  ✓ question_1: true (expected: true)
  ✓ question_2: true (expected: true)
  ✓ question_3: true (expected: true)
  ✓ question_4: false (expected: false)
  ✓ question_5: true (expected: true)

✓ Survey accuracy: 5/5 questions answered as expected

✓ Documents uploaded: 1 CV file(s)
  ✓ CV file size: 12345 bytes
  ✓ CV content type: application/pdf

================================================================================
FORM SUBMISSION VERIFICATION COMPLETE
================================================================================

✅ ALL VALIDATIONS PASSED!
✅ Personal details filled correctly
✅ Survey questions: 5/5 answered as expected
✅ Documents uploaded successfully

================================================================================
```

## Troubleshooting

### "OPENAI_API_KEY not set"

Set the environment variable:
```bash
export OPENAI_API_KEY=sk-...
```

### Docker containers fail to start

1. Ensure Docker is running
2. Check Docker has enough resources (4GB RAM minimum)
3. Check for port conflicts (5000, 5432, 8000)

### Tests timeout during container startup

Increase timeout in conftest.py:
```python
wait_for_logs(container, "Application started", timeout=120)  # Increase from 60
```

### "Submissions directory not found"

The JobUp mock server may not have started correctly. Check:
1. FormMocks/JobUpEasyApply directory exists
2. JobUp server fixture is properly imported

### Browser automation fails

1. Check browser-use installation: `uv run pip show browser-use`
2. Ensure sufficient system resources
3. Try running with headless mode disabled (for debugging)

### CandidateRepresenter.Bot returns errors

1. Check JOBTRACKER_API_URL is set correctly in container
2. Verify seeded data exists in database
3. Check CandidateRepresenter.Bot logs

## Development

### Adding New Tests

1. Add test method to `TestJobApplierIntegration` class
2. Use appropriate markers: `@pytest.mark.integration`, `@pytest.mark.ai`, `@pytest.mark.slow`
3. Document expected cost and duration
4. Use fixtures from conftest.py

### Modifying Seeded Data

Edit `conftest.py` fixtures:
- `test_user` - User profile data
- `test_company` - Company information
- `test_job_posting` - Job posting details
- `test_interview_context_with_questions` - Interview Q&A

### Debugging

Run with verbose logging:
```bash
uv run pytest tests/test_applier_integration_testcontainers.py -v -s --log-cli-level=DEBUG
```

Access container logs:
```bash
docker ps  # Find container IDs
docker logs <container_id>
```

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Integration Tests

on: [push, pull_request]

jobs:
  integration-tests:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.13'
      
      - name: Install uv
        run: curl -LsSf https://astral.sh/uv/install.sh | sh
      
      - name: Install dependencies
        run: |
          cd JobApplier.Bot
          uv sync
      
      - name: Run integration tests
        env:
          OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
        run: |
          cd JobApplier.Bot
          uv run pytest tests/test_applier_integration_testcontainers.py -v -s -m integration
```

### Skip AI Tests in CI

For CI pipelines without API keys:
```yaml
- name: Run tests (skip AI)
  run: |
    cd JobApplier.Bot
    uv run pytest tests/ -v -s -m "not ai"
```

## Performance Tips

### Reduce API Costs

1. Use cheaper models:
   ```bash
   export OPENAI_MODEL=gpt-4o-mini
   ```

2. Run only specific tests during development

3. Use session-scoped fixtures to reuse containers

### Speed Up Tests

1. Keep containers running between test runs (session scope)
2. Use parallel test execution (with caution for AI tests)
3. Cache Docker images

## Further Reading

- [Testcontainers Python Documentation](https://testcontainers-python.readthedocs.io/)
- [pytest Documentation](https://docs.pytest.org/)
- [browser-use Documentation](https://github.com/browser-use/browser-use)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review test output and logs
3. Open an issue in the repository

---

**Remember:** These tests use real AI and will incur costs. Always monitor your API usage and set appropriate spending limits in your OpenAI account.
