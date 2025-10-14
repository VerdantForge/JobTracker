# CandidateRepresenter.Bot

## Objective

### Current
A simple agent which has access to various documents about the candidate in order to answer job application questions in the same way that they would.

The main tool that it will exploit is the bank of Interview Questions and Answers that will be provided. Along with an abstract description of their Ambitions and values.

It will also have access to their CV in order to answer more precise profile and experience questions.

A given question would have a different answer depending on context. For this reason, questions always appear with their Job Description and Company Description context. This way questions like "Why would you want to work here?" can be answered reliably.

### Future
Later we'll integrate a contact candidate tool so that the AI can include them in the loop to get their own answer and add this to its databank of questions and answers.

## Tech Stack

- **LangGraph** for the agent orchestration
  - For the moment, a simple InMemory store for the conversations will suffice
  - We'll include some kind of persistence later and otherwise rely on tracing
- **Laminar** for AI Tracing
- **JobTracker API** for the Question and Answer knowledge base
- **Python 3.13+** with async/await support
- **httpx** for HTTP requests
- **Pydantic** for data validation
- **PyYAML** for formatting

## Project Structure

```
CandidateRepresenter.Bot/
├── src/
│   ├── clients/
│   │   └── jobtracker_client.py      # HTTP client for JobTracker API
│   ├── formatters/
│   │   └── yaml_formatter.py         # YAML formatting for LLM consumption
│   ├── tools/
│   │   └── question_examples_tool.py # Main tool for retrieving Q&A examples
│   └── config.py                     # Configuration management
├── tests/
│   └── test_question_examples_tool.py
├── example_usage.py                  # Example script
├── pyproject.toml                    # Dependencies
└── .env.example                      # Environment variables template
```

## Setup

### Prerequisites

- Python 3.13 or higher
- Access to a running JobTracker API instance (default: http://localhost:5000)
- uv (recommended) or pip for package management

### Installation

1. **Clone the repository** (if not already done)

2. **Install dependencies using uv** (recommended):
   ```bash
   cd CandidateRepresenter.Bot
   uv sync
   ```

   Or using pip:
   ```bash
   pip install -e .
   ```

3. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your JobTracker API URL and other settings
   ```

   Key configuration options:
   - `JOBTRACKER_API_URL`: URL of your JobTracker API (default: http://localhost:5000)
   - `JOBTRACKER_API_TIMEOUT`: Request timeout in seconds (default: 30.0)
   - `JOBTRACKER_API_MAX_RETRIES`: Maximum retries for failed requests (default: 3)

## Usage

### QuestionExamplesTool

The `get_question_examples` tool retrieves interview question examples for a specific job application. It:

1. Fetches the job application to get the organization and applicant user
2. Retrieves the user's profile information (career ambitions, values, skills, industries)
3. Gets all human-generated interview Q&As for that organization
4. Formats everything as YAML for easy LLM consumption

#### Command Line Usage

```bash
python example_usage.py <job_application_id>
```

Example:
```bash
python example_usage.py 12345678-1234-1234-1234-123456789abc
```

#### Programmatic Usage

```python
import asyncio
from src.tools.question_examples_tool import get_question_examples

async def main():
    job_application_id = "12345678-1234-1234-1234-123456789abc"
    yaml_output = await get_question_examples(job_application_id)
    print(yaml_output)

asyncio.run(main())
```

### Output Format

The tool returns YAML-formatted data:

```yaml
user_profile:
  career_ambitions: |
    I want to drive business growth for innovative companies...
  values: |
    I believe in authenticity and being true to myself...
  skills_and_strengths: |
    My core strengths are relationship building...
  industries_and_roles: |
    I am drawn to technical sectors with B2B sales cycles...

interview_examples:
  - company:
      name: "TechCorp"
      description: "Leading technology company..."
    job_posting:
      title: "Senior Software Engineer"
      description: "We are looking for an experienced engineer..."
    questions:
      - question: "Why do you want to work here?"
        answer: "Because TechCorp aligns with my values..."
      - question: "What are your salary expectations?"
        answer: "Based on my experience, I expect..."
  
  - company:
      name: "InnovateCo"
      description: "Innovative startup..."
    job_posting:
      title: "Business Development Manager"
      description: "Drive growth in new markets..."
    questions:
      - question: "How do you approach market research?"
        answer: "I start by understanding customer pain points..."
```

## Development

### Running Tests

```bash
# Using uv
uv run pytest

# Or with pytest directly
pytest
```

### Code Structure

#### JobTrackerClient (`src/clients/jobtracker_client.py`)
- Async HTTP client for JobTracker API
- Pydantic models matching JobTracker DTOs
- Automatic retry logic with exponential backoff
- Type-safe API methods

#### YamlFormatter (`src/formatters/yaml_formatter.py`)
- Converts API responses to YAML format
- Groups questions by interview context
- Includes company and job posting information
- Clean, readable output for LLM consumption

#### QuestionExamplesTool (`src/tools/question_examples_tool.py`)
- Main entry point for retrieving Q&A examples
- Orchestrates API calls and formatting
- Error handling and validation

## Integration with JobTracker

The tool relies on the following JobTracker API endpoints:

1. `GET /api/jobapplications/{id}` - Get job application details
2. `GET /api/users/{id}` - Get user profile information
3. `GET /api/interviewquestions/for-organization/{organizationId}?generatedBy=0` - Get human-generated Q&As

### Data Flow

```
JobApplicationId (input)
    ↓
GET /api/jobapplications/{id}
    ↓ (returns OrganizationId + ApplicantUserId)
    ↓
GET /api/users/{ApplicantUserId}
    ↓ (returns user profile)
    ↓
GET /api/interviewquestions/for-organization/{OrganizationId}?generatedBy=0
    ↓ (returns all human Q&As with context)
    ↓
Format as YAML
    ↓
Return to caller
```

## TODO

- [x] Set up the basic Question and Answer datastore in the JobTracker platform
  - Data model
    - Interview Context (Complete Job Description + Company Description + Interview Type)
    - Questions and Answers (Context ID + Question + Answer)
- [x] Create a Get QuestionExamples tool (gets all Q&A of a single organization generated by humans)
- [ ] Create the basic LangGraph agent which includes system prompt and tool use to QuestionExamples
  - Information on ambitions, values, skills, and industries extracted from user's profile
  - System prompt injection
- [ ] Build out a simple test case with questions:
  - Exactly the same as those in the example set (simple recall)
  - Slightly different question (reformulation) but should get the same answer

## Error Handling

The tool handles various error conditions:

- **Invalid UUID format**: Raises `ValueError` with clear message
- **Missing application**: HTTP 404 from JobTracker API
- **Missing organization/user IDs**: Raises `RuntimeError`
- **Network failures**: Automatic retry with exponential backoff
- **API errors**: Propagates with full error context

## Configuration

Configuration is managed through environment variables and the `Settings` class:

```python
from src.config import settings

# Access configuration
api_url = settings.jobtracker_api_url
timeout = settings.jobtracker_api_timeout
```

## Future Enhancements

1. **LangGraph Agent Integration**
   - System prompt with user profile injection
   - Tool binding for QuestionExamplesTool
   - Conversation memory and state management

2. **Contact Candidate Tool**
   - Allow AI to request clarification from the user
   - Add new Q&As to the knowledge base

3. **CV Access**
   - Parse and provide CV information to the agent
   - Answer experience-related questions

4. **Advanced Filtering**
   - Filter examples by relevance to current application
   - Prioritize recent or high-confidence answers

5. **Caching**
   - Cache frequently accessed Q&As
   - Reduce API load
