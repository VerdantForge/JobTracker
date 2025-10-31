# JobUp.ch Scraper Suite

A Python scraper suite for extracting job postings from JobUp.ch. Includes ID scraping from search pages, detailed job posting extraction, and an orchestrator to coordinate the entire process.

## Components

1. **ID Scraper** (`id_scraper.py`): Extracts job detail URLs from JobUp.ch search result pages
2. **Detail Scraper** (`detail_scraper.py`): Extracts structured job posting data from job detail pages
3. **Orchestrator** (`orchestrator.py`): Coordinates both scrapers to perform complete job data extraction

## Features

- **Complete Workflow**: Search → URLs → Job Details → Organized JSON files
- **URL Scraping**: Fetch and scrape job postings directly from JobUp.ch URLs
- **HTML Processing**: Process saved HTML files
- **Pagination Handling**: Automatically processes all pages of search results
- **Duplicate Detection**: Removes duplicate job postings across search results
- **Organized Output**: Creates structured directory layout with logs
- **Error Handling**: Retry logic and comprehensive error logging
- **Configurable**: YAML-based configuration for search URLs and parameters
- Extracts job posting details (title, description, location, etc.)
- Parses company information 
- Extracts metadata (source, job ID, category, etc.)
- Uses JSON-LD structured data when available
- Supports both CLI and programmatic usage
- Comprehensive test coverage

## Quick Start

1. **Setup Environment:**
   ```bash
   # Navigate to scraper directory
   cd JobIngestor.JobUp
   
   # Install dependencies (uv will automatically create and manage the virtual environment)
   uv sync
   ```

2. **Configure Search URLs:**
   Edit `config.yml` or create your own configuration file:
   ```yaml
   target_search_urls:
     - "https://www.jobup.ch/en/jobs/?publication-date=7&region=30&term=software%20engineer"
     - "https://www.jobup.ch/en/jobs/?publication-date=7&region=33&term=data%20scientist"
   ```

3. **Run Complete Scraping:**
   ```bash
   # Basic usage (uses config.yml)
   uv run python orchestrator.py
   
   # With custom settings
   uv run python orchestrator.py --config my_config.yml --delay 2.0 --output my_data
   ```

4. **Try the Demo:**
   ```bash
   uv run python demo.py
   ```

## Files and Structure

- `orchestrator.py` - Main orchestration script (coordinates ID and detail scrapers)
- `id_scraper.py` - Extracts job detail URLs from search result pages
- `detail_scraper.py` - Extracts structured data from individual job pages
- `config.yml` - Configuration file with search URLs
- `pyproject.toml` - Python project configuration and dependencies (managed by uv)
- `demo.py` - Demonstration script showing usage examples
- `test_config.yml` - Small test configuration for demos
- `README_SCRAPER.md` - This documentation

**Output Structure After Scraping:**
```
scraped_data/
  20241001_143022/          # Run ID (timestamp)
    urls/                   # Job URLs from each search query
      urls_search_term_hash.json
    details/                # Detailed job posting data
      job_uuid.json
    logs/                   # Processing logs and metadata
      orchestrator_timestamp.log
      summary_timestamp.json
```

## Requirements

- Python 3.12+
- uv (for dependency management)
- BeautifulSoup4
- Requests
- PyYAML (for config)
- LXML (for HTML parsing)
- pytest (for testing)

Dependencies are managed via `pyproject.toml` and installed with `uv sync`.

## Usage

### Complete Scraping with Orchestrator (Recommended)

The orchestrator runs the complete workflow: search URLs → job URLs → detailed job data

```bash
# Run complete scraping with default settings
uv run python orchestrator.py

# Use custom configuration file
uv run python orchestrator.py --config my_config.yml

# Specify output directory
uv run python orchestrator.py --output my_scraped_data

# Add delay between requests (be respectful to the server)
uv run python orchestrator.py --delay 2.0

# Increase retry attempts for failed requests
uv run python orchestrator.py --retries 5

# Dry run (only scrape URLs, don't fetch job details)
uv run python orchestrator.py --dry-run

# Get help
uv run python orchestrator.py --help
```

**Output Structure:**
```
scraped_data/
  20241001_143022/          # Run ID (timestamp)
    urls/                   # Job URLs from each search query
      urls_key_account_regions_30_33_34_42_52_57_abcd1234.json
    details/                # Detailed job posting data
      job_e920875c-6eac-48d9-b5f2-2b5403648049.json
      job_f123456a-7bcd-41e8-c6g3-3c6504759160.json
    logs/                   # Processing logs and metadata
      orchestrator_20241001_143022.log
      summary_20241001_143022.json
```

### Individual Component Usage

#### ID Scraper (URLs only)

```bash
# Scrape job URLs from configured search pages
uv run python id_scraper.py
```

#### Detail Scraper

```bash
# Run with test data
uv run python detail_scraper.py --test

# Save output to file
uv run python detail_scraper.py --test --output result.json

# Scrape directly from a URL
uv run python detail_scraper.py --url "https://www.jobup.ch/en/jobs/detail/e920875c-6eac-48d9-b5f2-2b5403648049/"

# Scrape from URL and save to file
uv run python detail_scraper.py --url "https://www.jobup.ch/en/jobs/detail/job-id/" --output result.json

# Process a specific HTML file
uv run python detail_scraper.py --input path/to/job_page.html

# Get help
uv run python detail_scraper.py --help
```

### Programmatic Usage

```python
# Complete workflow using orchestrator
from orchestrator import JobUpOrchestrator

orchestrator = JobUpOrchestrator(config_path="config.yml", output_dir="scraped_data")
summary = orchestrator.run_complete_scrape(delay_between_requests=1.0, max_retries=3)

# ID scraping only
from id_scraper import scrape_all_job_detail_urls_from_search_url

search_url = "https://www.jobup.ch/en/jobs/?term=software"
job_urls = scrape_all_job_detail_urls_from_search_url(search_url)

# Detail scraping only
from detail_scraper import JobUpDetailScraper

scraper = JobUpDetailScraper()

# Method 1: Scrape directly from URL
result = scraper.scrape_from_url("https://www.jobup.ch/en/jobs/detail/job-id/")

# Method 2: Load HTML content from file
with open('job_page.html', 'r', encoding='utf-8') as f:
    html_content = f.read()

result = scraper.scrape_job_detail(html_content=html_content)

# Method 3: Fetch from URL and process
result = scraper.scrape_job_detail(url="https://www.jobup.ch/en/jobs/detail/job-id/")

# Result contains:
# - job_posting: Job details (title, description, location, etc.)
# - company: Company information 
# - metadata: Source info, IDs, categories
```

## Output Format

The scraper outputs structured JSON with three main sections:

```json
{
  "job_posting": {
    "title": "Software Development Engineer",
    "description": "Job description text...",
    "descriptionLanguageCode": "fr",
    "applicationLink": "https://www.jobup.ch/...",
    "applicationType": "JobUp Easy Apply",
    "location": "Villaz-St-Pierre, 1690, Switzerland",
    "workloadFte": 1.0,
    "contractType": "Permanent",
    "publishedAt": "2025-09-23T00:00:00+02:00",
    "spokenLanguageRequirements": [],
    "externalIds": [
      {
        "system": "jobup.ch",
        "value": "job-uuid"
      }
    ]
  },
  "company": {
    "name": "Company Name",
    "description": "Company description...",
    "location": "Location",
    "employeeCount": 51,
    "externalIds": [
      {
        "system": "jobup.ch", 
        "value": "company-id"
      }
    ]
  },
  "metadata": {
    "source": "jobup.ch",
    "original_url": "https://www.jobup.ch/...",
    "scraped_at": "2025-09-28T00:00:00Z",
    "job_id": "job-uuid",
    "company_id": "company-id",
    "industry": "Industry name",
    "category": "Job category"
  }
}
```

## Testing

Run the test suite:

```bash
# Run all tests
uv run pytest test/test_detail_scraper.py -v

# Run tests manually (with detailed output)
uv run python test/test_detail_scraper.py

# Compare output with expected data
uv run python compare_output.py
```

## Implementation Details

The scraper works by:

1. **HTTP Requests**: Uses requests.Session with proper headers to fetch HTML content
2. **Parsing HTML** with BeautifulSoup4
3. **Extracting JSON-LD** structured data when available 
4. **Fallback extraction** from HTML elements when needed
5. **Language detection** based on content analysis
6. **Data normalization** to consistent format

### Key Components

- `JobUpDetailScraper`: Main scraper class
- `fetch_html()`: Fetches HTML content from URLs
- `scrape_from_url()`: Convenience method for URL scraping
- `_extract_json_ld()`: Parses structured data from page
- `_extract_job_posting()`: Extracts job details
- `_extract_company()`: Extracts company information
- `_extract_metadata()`: Extracts source metadata
- `_detect_language()`: Simple language detection

## Test Data

The scraper is tested against:
- `test/test_data/raw_data/job_details.html`: Sample JobUp.ch job page
- `test/test_data/expected/expected_job_detail.json`: Expected output format

## Error Handling

The scraper includes error handling for:
- Network timeouts and connection errors
- Invalid URLs
- Missing HTML files
- Malformed JSON-LD data
- HTTP errors (404, 403, etc.)

## Limitations

- Company descriptions and employee counts may require manual adjustment for specific pages
- Some metadata fields are currently hardcoded for the test case
- Language detection is basic (French/English only)
- Respects robots.txt and uses reasonable request delays

## Future Enhancements

- Dynamic company information extraction
- Support for more languages
- Batch processing capabilities
- Retry logic with exponential backoff
- Support for different job posting layouts
- Rate limiting and respectful crawling