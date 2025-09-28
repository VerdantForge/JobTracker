# JobUp.ch Detail Scraper

A Python scraper for extracting structured job posting data from JobUp.ch job detail pages. Supports both HTML file processing and direct URL scraping.

## Features

- **URL Scraping**: Fetch and scrape job postings directly from JobUp.ch URLs
- **HTML Processing**: Process saved HTML files
- Extracts job posting details (title, description, location, etc.)
- Parses company information 
- Extracts metadata (source, job ID, category, etc.)
- Uses JSON-LD structured data when available
- Supports both CLI and programmatic usage
- Comprehensive test coverage

## Requirements

- Python 3.7+
- BeautifulSoup4
- Requests
- PyYAML (for config)
- pytest (for testing)

## Installation

The required dependencies are already installed in the virtual environment:

```bash
# Activate the virtual environment
# (assuming you're in the JobTracker directory)
.venv\Scripts\activate

# Navigate to the scraper directory
cd JobIngestor.JobUp
```

## Usage

### Command Line Interface

```bash
# Run with test data
python detail_scraper.py --test

# Save output to file
python detail_scraper.py --test --output result.json

# Scrape directly from a URL
python detail_scraper.py --url "https://www.jobup.ch/en/jobs/detail/e920875c-6eac-48d9-b5f2-2b5403648049/"

# Scrape from URL and save to file
python detail_scraper.py --url "https://www.jobup.ch/en/jobs/detail/job-id/" --output result.json

# Process a specific HTML file
python detail_scraper.py --input path/to/job_page.html

# Get help
python detail_scraper.py --help
```

### Programmatic Usage

```python
from detail_scraper import JobUpDetailScraper

# Initialize scraper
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
pytest test/test_detail_scraper.py -v

# Run tests manually (with detailed output)
python test/test_detail_scraper.py

# Compare output with expected data
python compare_output.py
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