# Quick Start: JobUp Ingestor Scheduler

## TL;DR

```bash
# Start the service
docker-compose -f docker-compose-dev.yml up -d job-ingestor

# Watch logs
docker logs -f jobtracker-job-ingestor

# Stop the service
docker-compose -f docker-compose-dev.yml stop job-ingestor
```

## What You Get

✅ **Automatic Periodic Scraping** - Runs every 6 hours by default  
✅ **Docker Integration** - Runs as a containerized service  
✅ **Auto-restart** - Restarts automatically on failure  
✅ **Data Persistence** - Scraped data saved in Docker volume  
✅ **JobTracker Integration** - Automatically uploads to backend  
✅ **Flexible Scheduling** - Interval or cron-based  

## Configuration in 30 Seconds

Edit `JobIngestor.JobUp/config.yml`:

```yaml
scheduler:
  enabled: true
  timezone: "Europe/Zurich"
  interval:
    hours: 6  # Change this!
```

## Common Scenarios

### Test with Short Interval (Development)

```yaml
scheduler:
  interval:
    minutes: 5  # Every 5 minutes
  run_on_startup: true  # Run immediately
```

### Production Schedule (Conservative)

```yaml
scheduler:
  interval:
    hours: 12  # Twice daily
  run_on_startup: false
```

### Specific Times (Cron)

```yaml
scheduler:
  cron:
    expression: "0 2,14 * * *"  # 2 AM and 2 PM
```

## Important Notes

### For Local Testing
If running JobTracker API locally (not in Docker), update config:
```yaml
jobtracker_upload:
  base_url: "http://host.docker.internal:5138"  # Already set!
```

### For Production
- Set reasonable intervals (6+ hours)
- Monitor logs for errors
- Implement data cleanup strategy

## Monitoring

```bash
# Real-time logs
docker logs -f jobtracker-job-ingestor

# Check last run
docker exec jobtracker-job-ingestor ls -lt /app/scraped_data

# Manual test
docker exec jobtracker-job-ingestor python orchestrator.py --dry-run
```

## Full Documentation

See [README_SCHEDULER.md](./README_SCHEDULER.md) for complete details.
