# JobUp JobTracker Integration

This document describes the integration between the JobUp scraper and the JobTracker backend system.

## Overview

The JobUp scraper can now automatically upload scraped job postings to the JobTracker backend, handling:
- Duplicate detection and prevention
- Company creation and management
- Job posting creation and updates
- Comprehensive error handling and logging

## Configuration

### Basic Setup

Add JobTracker upload configuration to your `config.yml`:

```yaml
jobtracker_upload:
  # Enable/disable upload to JobTracker backend
  enabled: true
  
  # JobTracker API base URL
  base_url: "http://localhost:5000"
  
  # Request timeout in seconds
  timeout: 30
  
  # Upload behavior settings
  behavior:
    skip_existing: false     # Skip jobs that already exist
    update_existing: true    # Update existing jobs with new data
    batch_size: 10          # Future enhancement
```

### JobTracker Backend Requirements

Ensure your JobTracker backend is running and accessible at the configured URL. The system expects:
- Job Postings API endpoints (`/api/jobpostings`)
- Companies API endpoints (`/api/companies`)
- External ID management endpoints
- Standard HTTP status codes for success/error handling

## Usage

### Integrated Workflow (Recommended)

Run the complete scraping and upload process:

```bash
python orchestrator.py
```

### Upload Control Options

```bash
# Disable upload
python orchestrator.py --no-upload

# Skip existing jobs (no updates)
python orchestrator.py --skip-existing

# Don't update existing jobs
python orchestrator.py --no-update

# Upload only (no scraping)
python upload_script.py -d scraped_data/20250101_120000
```

### Standalone Upload Script

Upload previously scraped data:

```bash
# Basic upload
python upload_script.py -d scraped_data/20250101_120000

# With custom JobTracker URL
python upload_script.py -d scraped_data/20250101_120000 --url http://localhost:8080

# Dry run (preview what would be uploaded)
python upload_script.py -d scraped_data/20250101_120000 --dry-run

# Skip existing jobs
python upload_script.py -d scraped_data/20250101_120000 --skip-existing
```

## Data Mapping

### Job Posting Fields

| JobUp Field | JobTracker Field | Notes |
|-------------|------------------|-------|
| title | title | Direct mapping |
| description | description | HTML stripped, text only |
| location | location | City, postal code, country |
| applicationLink | applicationLink | Original JobUp URL |
| publishedAt | publishedAt | ISO date format |
| workloadFte | workloadFte | Percentage converted to decimal |

### Company Fields

| JobUp Field | JobTracker Field | Notes |
|-------------|------------------|-------|
| name | name | Direct mapping |
| description | description | Extracted from page content |
| location | location | Same as job location |
| employeeCount | employeeCount | Extracted from page patterns |

### External IDs

Both companies and job postings get external IDs with system `"jobup.ch"` and the respective JobUp UUID as the value. This enables duplicate detection and updates.

## Duplicate Detection

The system prevents duplicates by:

1. **External ID Matching**: Jobs and companies are matched by JobUp UUID
2. **Smart Updates**: Existing entities are updated only if data has changed
3. **Skip Options**: Configure to skip existing jobs or prevent updates

### Update Behavior

- **Jobs**: Title, description, location, workload, contract type can be updated
- **Companies**: Name, description, location, employee count can be updated
- **External IDs**: Added automatically, not removed
- **Timestamps**: `updatedAt` is automatically managed by JobTracker

## Error Handling

### Network Errors
- Automatic retry for transient failures
- Configurable timeout settings
- Graceful degradation if upload fails

### Validation Errors
- Detailed error logging with job context
- Partial success support (some jobs upload successfully)
- Error summary in final report

### API Errors
- HTTP status code handling
- JobTracker problem details support
- Comprehensive error messages

## Monitoring and Logging

### Upload Results

Each upload generates detailed statistics:

```json
{
  "summary": {
    "total_processed": 50,
    "jobs_created": 30,
    "jobs_updated": 15,
    "jobs_skipped": 5,
    "companies_created": 8,
    "companies_updated": 2,
    "error_count": 0,
    "processing_time_seconds": 45.2
  },
  "successful_jobs": [...],
  "failed_jobs": [...],
  "created_companies": [...],
  "errors": [...]
}
```

### Log Files

- **Orchestrator logs**: Complete workflow including upload phase
- **Upload results**: Detailed JSON reports saved to logs directory
- **Error tracking**: Individual failure reasons and context

## Architecture

### Components

1. **JobTrackerClient**: HTTP API client for JobTracker backend
2. **JobUpDataMapper**: Maps scraped data to JobTracker DTO format
3. **JobTrackerUploadManager**: Orchestrates upload process with duplicate detection
4. **Integration in Orchestrator**: Seamless workflow integration

### Data Flow

```
Scraped Data → Data Mapper → Upload Manager → JobTracker API
     ↓              ↓             ↓              ↓
   JSON Files → DTO Objects → HTTP Requests → Database
```

## Troubleshooting

### Common Issues

**Upload disabled in summary**
- Check `jobtracker_upload.enabled: true` in config.yml
- Verify JobTracker URL is accessible

**Health check failed**
- Ensure JobTracker backend is running
- Check network connectivity and firewall settings
- Verify URL format (include http:// or https://)

**Validation errors**
- Check JobTracker logs for detailed error messages
- Verify required fields are present in scraped data
- Ensure data formats match expected types

**Duplicate handling issues**
- Check external ID system configuration
- Verify JobUp UUIDs are being extracted correctly
- Review skip/update behavior settings

### Debug Mode

Enable debug logging for detailed troubleshooting:

```bash
python upload_script.py -d scraped_data/20250101_120000 --log-level DEBUG
```

## Performance Considerations

### Batch Processing
- Jobs are processed sequentially to avoid overwhelming the API
- Configurable timeout and retry settings
- Memory-efficient streaming for large datasets

### Caching
- Company and job lookup results are cached during upload
- Reduces redundant API calls for duplicate detection
- Cache cleared between upload sessions

### Rate Limiting
- Built-in delays between requests (configurable)
- Respectful API usage patterns
- Graceful handling of rate limit responses

## Future Enhancements

- **Authentication support**: Bearer tokens, API keys
- **Batch upload**: Process multiple jobs in single requests
- **Incremental sync**: Only upload changed data
- **Webhook notifications**: Real-time upload status updates
- **Advanced mapping**: Custom field transformations