# JobUp Ingestor Scheduler

A periodic scraping service that automatically ingests job postings from JobUp.ch at scheduled intervals.

## Overview

The JobUp Ingestor Scheduler is a long-running service that:
- Runs the JobUp scraper on a configurable schedule
- Automatically uploads new jobs to the JobTracker backend
- Provides graceful shutdown and error handling
- Suitable for Docker containerization

## Quick Start

### Running Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run the scheduler
python scheduler.py

# With custom config
python scheduler.py --config my_config.yml
```

### Running with Docker Compose

```bash
# Start all services including the job ingestor
docker-compose -f docker-compose-dev.yml up -d

# View logs
docker logs -f jobtracker-job-ingestor

# Stop the service
docker-compose -f docker-compose-dev.yml down
```

## Configuration

Configuration is managed in `config.yml`:

### Scheduler Settings

```yaml
scheduler:
  # Enable/disable scheduled scraping
  enabled: true
  
  # Timezone for scheduling
  timezone: "Europe/Zurich"
  
  # Run immediately on startup
  run_on_startup: false
  
  # Interval-based scheduling
  interval:
    hours: 6
    minutes: 0
```

### Scheduling Options

#### Option 1: Interval-based (Recommended)

Run the scraper every X hours/minutes:

```yaml
scheduler:
  interval:
    hours: 6    # Run every 6 hours
    minutes: 0
```

```yaml
scheduler:
  interval:
    hours: 0    # No hours
    minutes: 30 # Run every 30 minutes
```

#### Option 2: Cron-based

Use cron expressions for specific times:

```yaml
scheduler:
  cron:
    expression: "0 2 * * *"  # Daily at 2 AM
```

**Common Cron Examples:**
- `"0 */6 * * *"` - Every 6 hours
- `"0 2 * * *"` - Daily at 2 AM
- `"0 8,14,20 * * *"` - Three times a day (8 AM, 2 PM, 8 PM)
- `"0 0 * * 1"` - Every Monday at midnight
- `"*/30 * * * *"` - Every 30 minutes

### Scraper Settings

```yaml
scraper:
  # Delay between requests (be respectful)
  delay_between_requests: 1.0
  
  # Retry attempts for failures
  max_retries: 3
```

### JobTracker Upload Settings

```yaml
jobtracker_upload:
  enabled: true
  base_url: "http://localhost:5138"  # Change for Docker
  timeout: 30
  
  behavior:
    skip_existing: false
    update_existing: true
```

**Important for Docker:** When running in Docker Compose, update the `base_url`:
- If JobTracker API is also in Docker Compose: `http://jobtracker-api:5138`
- If JobTracker API is on host: `http://host.docker.internal:5138` (Mac/Windows)

## Features

### Automatic Scheduling
- Interval-based or cron-based scheduling
- Timezone-aware scheduling
- Optional run-on-startup

### Error Handling
- Retry logic for failed requests
- Graceful shutdown on SIGTERM/SIGINT
- Continues scheduling even if individual runs fail
- Comprehensive error logging

### Status Tracking
- Tracks last run time and status
- Logs job scraping and upload statistics
- Maintains run history in logs

### Docker Integration
- Built-in Docker support
- Persistent volume for scraped data
- Automatic restart on failure
- Health monitoring ready

## Running in Production

### Docker Compose (Recommended)

The service is already configured in `docker-compose-dev.yml`:

```yaml
job-ingestor:
  build:
    context: ./JobIngestor.JobUp
  container_name: jobtracker-job-ingestor
  depends_on:
    postgres:
      condition: service_healthy
  environment:
    - TZ=Europe/Zurich
    - PYTHONUNBUFFERED=1
  volumes:
    - ./JobIngestor.JobUp/config.yml:/app/config.yml:ro
    - job_ingestor_data:/app/scraped_data
  networks:
    - jobtracker-network
  restart: unless-stopped
```

**Key Features:**
- Waits for PostgreSQL to be healthy
- Mounts config as read-only
- Persists scraped data in named volume
- Automatically restarts on failure
- Shares network with other services

### Environment Variables

You can override config with environment variables:

```bash
# Set timezone
TZ=Europe/Zurich

# Ensure unbuffered output for logs
PYTHONUNBUFFERED=1
```

## Monitoring and Logs

### View Logs

```bash
# Real-time logs
docker logs -f jobtracker-job-ingestor

# Last 100 lines
docker logs --tail 100 jobtracker-job-ingestor
```

### Log Format

```
2025-10-31 14:30:00 - __main__ - INFO - Starting scheduled scraping job
2025-10-31 14:30:00 - __main__ - INFO - Jobs scraped: 15
2025-10-31 14:30:00 - __main__ - INFO - Jobs uploaded: 12 created, 3 updated
2025-10-31 14:30:00 - __main__ - INFO - Next scheduled run: 2025-10-31 20:30:00+01:00
```

### Scraped Data Location

Data is organized by run timestamp:

```
scraped_data/
  20241031_143000/
    urls/           # Job URLs from search queries
    details/        # Detailed job posting data
    logs/           # Run logs and summaries
```

**Docker Volume:** Data persists in the `job_ingestor_data` volume.

## Troubleshooting

### Service Won't Start

**Check configuration:**
```bash
docker logs jobtracker-job-ingestor
```

**Common issues:**
- Invalid cron expression
- Config file not mounted correctly
- Missing dependencies

### Jobs Not Being Scraped

**Check config:**
- Ensure `scheduler.enabled: true`
- Verify timezone settings
- Check search URLs in config

**Check logs:**
```bash
docker exec jobtracker-job-ingestor cat /app/scraped_data/*/logs/*.log
```

### Jobs Not Uploading

**Check JobTracker API connection:**
```bash
# From within container
docker exec jobtracker-job-ingestor curl http://localhost:5138/health
```

**Update base_url in config.yml:**
- For Docker: Use service name or `host.docker.internal`
- For local: Use `localhost:5138`

### Stop Scheduling

**Option 1: Stop the container**
```bash
docker-compose -f docker-compose-dev.yml stop job-ingestor
```

**Option 2: Disable in config**
```yaml
scheduler:
  enabled: false
```

## Manual Runs

You can still run the orchestrator manually:

```bash
# In container
docker exec jobtracker-job-ingestor python orchestrator.py

# Or locally
python orchestrator.py
```

## Advanced Configuration

### Custom Schedule Examples

**Business Hours Only:**
```yaml
scheduler:
  cron:
    expression: "0 9-17 * * 1-5"  # Hourly, Mon-Fri, 9 AM-5 PM
```

**Off-Peak Hours:**
```yaml
scheduler:
  cron:
    expression: "0 2,14 * * *"  # 2 AM and 2 PM daily
```

**Weekdays Only:**
```yaml
scheduler:
  cron:
    expression: "0 */6 * * 1-5"  # Every 6 hours, Mon-Fri
```

### Development vs Production

**Development (frequent runs):**
```yaml
scheduler:
  interval:
    hours: 0
    minutes: 15  # Every 15 minutes for testing
  run_on_startup: true
```

**Production (conservative):**
```yaml
scheduler:
  interval:
    hours: 12  # Twice daily
  run_on_startup: false
  
scraper:
  delay_between_requests: 2.0  # More respectful
  max_retries: 5
```

## Future Enhancements

Planned features:
- [ ] HTTP health check endpoint
- [ ] Prometheus metrics export
- [ ] Webhook notifications on completion/failure
- [ ] Dynamic schedule adjustment based on job volume
- [ ] Multiple schedule profiles (peak/off-peak)

## Best Practices

1. **Be Respectful:** Don't set intervals too short. JobUp.ch appreciates reasonable request rates.

2. **Monitor Logs:** Regularly check logs for errors or rate limiting.

3. **Timezone Awareness:** Ensure timezone matches your target audience or server location.

4. **Data Retention:** Implement cleanup of old scraped data to manage disk space.

5. **Failure Alerts:** Set up monitoring to alert on repeated failures.

6. **Staged Rollout:** Test schedule changes in development before production.

## Support

For issues or questions:
- Check logs: `docker logs jobtracker-job-ingestor`
- Review config: `docker exec jobtracker-job-ingestor cat /app/config.yml`
- Test manually: `docker exec jobtracker-job-ingestor python orchestrator.py --dry-run`
