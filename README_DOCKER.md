# JobTracker Docker Deployment Guide

This guide explains how to build, configure, and run the JobTracker system using Docker and Docker Compose.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                  jobtracker-network                      │
│                                                          │
│  ┌─────────────┐      ┌──────────────┐                 │
│  │  Client     │─────▶│  JobTracker  │                 │
│  │  (React)    │      │  API (.NET)  │                 │
│  │  :3000      │      │  :5000       │                 │
│  └─────┬───────┘      └──────┬───────┘                 │
│        │                     │                          │
│        │                     ▼                          │
│        │              ┌─────────────┐                  │
│        │              │ PostgreSQL  │                  │
│        │              │  :5432      │                  │
│        │              └─────────────┘                  │
│        │                                                │
│        ├────────▶ ┌──────────────────┐                │
│        │          │ CandidateRep Bot │                │
│        │          │  (FastAPI)       │                │
│        │          │  :8001           │                │
│        │          └──────────────────┘                │
│        │                     │                         │
│        ├────────▶ ┌──────────▼───────┐                │
│        │          │  JobApplier Bot  │                │
│        │          │  (Playwright)    │                │
│        │          │  :8002           │                │
│        │          └──────────────────┘                │
│        │                     │                         │
│        └────────▶ ┌──────────▼───────┐                │
│                   │   FormMocks      │                │
│                   │   (Flask)        │                │
│                   │   :8003          │                │
│                   └──────────────────┘                │
│                                                        │
│  ┌──────────────┐                                     │
│  │ JobIngestor  │ (Profile: tools)                    │
│  │  (Python)    │                                     │
│  └──────────────┘                                     │
│                                                        │
│  ┌──────────────┐                                     │
│  │   pgweb      │ (Optional DB UI)                    │
│  │   :8081      │                                     │
│  └──────────────┘                                     │
└─────────────────────────────────────────────────────────┘
```

## Services

| Service | Port | Description |
|---------|------|-------------|
| **postgres** | 5432 | PostgreSQL database |
| **pgweb** | 8081 | PostgreSQL web UI (optional) |
| **jobtracker-api** | 5000 | .NET 8.0 Web API (central hub) |
| **jobtracker-client** | 3000 | React frontend |
| **candidate-bot** | 8001 | CandidateRepresenter FastAPI service |
| **applier-bot** | 8002 | JobApplier browser automation service |
| **formmock** | 8003 | JobUp EasyApply form mock |
| **job-ingestor** | - | JobUp scraper (on-demand, profile: tools) |

## Prerequisites

- Docker Engine 20.10 or later
- Docker Compose 2.0 or later
- At least 4GB of available RAM (2GB for browser automation)
- Disk space: ~5GB for images and data

## Environment Variables Setup

### Strategy

JobTracker uses a **hybrid environment variable approach**:
- **Root `.env` file**: Shared secrets (database credentials, shared API keys)
- **Service-specific `.env` files**: Service-specific configuration and secrets
- **docker-compose.yml**: Only variable references and non-sensitive configuration

### Required Environment Files

#### 1. Root `.env` (create if not exists)

Not required if all secrets are in service-specific `.env` files. Create this for shared secrets:

```env
# Database credentials (already defined in docker-compose.yml)
POSTGRES_DB=jobtracker
POSTGRES_USER=jobtracker
POSTGRES_PASSWORD=jobtracker_dev_password
```

#### 2. `CandidateRepresenter.Bot/.env`

Create based on `.env.example`:

```env
# OpenAI API Key
OPENAI_API_KEY=sk-your-openai-key-here

# LangSmith/LMNR Project API Key (optional)
LMNR_PROJECT_API_KEY=your-lmnr-key-here

# JobTracker API URL (set in docker-compose.yml)
# JOBTRACKER_API_URL=http://jobtracker-api:5000
```

#### 3. `JobApplier.Bot/.env`

Create based on `.env.example`:

```env
# API Keys if needed
OPENAI_API_KEY=sk-your-openai-key-here
LMNR_PROJECT_API_KEY=your-lmnr-key-here

# JobTracker API URL (set in docker-compose.yml)
# JOBTRACKER_API_URL=http://jobtracker-api:5000
```

### Security Best Practices

✅ **DO:**
- Keep `.env` files in `.gitignore`
- Use `.env.example` files as templates (committed to git)
- Use strong passwords for production
- Rotate API keys regularly

❌ **DON'T:**
- Commit `.env` files to version control
- Share `.env` files via insecure channels
- Use production secrets in development environments

## Building and Running

### First Time Setup

1. **Clone the repository** (if not already done)

2. **Create environment files**
   ```bash
   # Copy example files
   cp CandidateRepresenter.Bot/.env.example CandidateRepresenter.Bot/.env
   cp JobApplier.Bot/.env.example JobApplier.Bot/.env
   
   # Edit with your actual secrets
   nano CandidateRepresenter.Bot/.env
   nano JobApplier.Bot/.env
   ```

3. **Build all services**
   ```bash
   docker-compose build
   ```

4. **Start all services**
   ```bash
   docker-compose up -d
   ```

5. **Check service health**
   ```bash
   docker-compose ps
   ```

6. **View logs**
   ```bash
   # All services
   docker-compose logs -f
   
   # Specific service
   docker-compose logs -f jobtracker-api
   ```

### Database Initialization

The JobTracker API will automatically apply EF Core migrations on startup. To verify:

```bash
# Check API logs
docker-compose logs jobtracker-api

# Access database via pgweb
open http://localhost:8081
```

### Access Points

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:3000 | React application |
| **API** | http://localhost:5000 | REST API |
| **API Docs** | http://localhost:5000/swagger | Interactive API documentation |
| **CandidateBot** | http://localhost:8001 | FastAPI bot service |
| **ApplierBot** | http://localhost:8002 | Browser automation service |
| **FormMock** | http://localhost:8003 | Mock job application form |
| **pgweb** | http://localhost:8081 | Database web UI |

## Common Operations

### Starting Services

```bash
# Start all services
docker-compose up -d

# Start specific services
docker-compose up -d jobtracker-api postgres

# Start with logs visible
docker-compose up
```

### Stopping Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (⚠️ deletes database data)
docker-compose down -v

# Stop specific service
docker-compose stop jobtracker-api
```

### Rebuilding Services

```bash
# Rebuild all services
docker-compose build

# Rebuild specific service
docker-compose build jobtracker-api

# Rebuild and restart
docker-compose up -d --build jobtracker-api
```

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f jobtracker-api

# Last 100 lines
docker-compose logs --tail=100 candidate-bot

# Follow logs with timestamps
docker-compose logs -f -t
```

### Running JobIngestor (On-Demand)

The JobIngestor is configured with a `tools` profile and doesn't start automatically:

```bash
# Start the ingestor
docker-compose --profile tools up job-ingestor

# Run ingestor and view logs
docker-compose --profile tools run --rm job-ingestor

# Run ingestor in background
docker-compose --profile tools up -d job-ingestor
```

### Database Operations

```bash
# Access PostgreSQL CLI
docker exec -it jobtracker-postgres psql -U jobtracker -d jobtracker

# Backup database
docker exec jobtracker-postgres pg_dump -U jobtracker jobtracker > backup.sql

# Restore database
docker exec -i jobtracker-postgres psql -U jobtracker jobtracker < backup.sql

# Reset database (⚠️ deletes all data)
docker-compose down -v
docker-compose up -d postgres
```

## Service-Specific Notes

### JobTracker API (.NET)

- **Migration application**: Automatically runs on startup
- **Health check**: http://localhost:5000/swagger/index.html
- **Logs**: Check for EF Core migration status

### JobTracker Client (React)

- **Hot reload**: Not enabled in container (rebuild required for changes)
- **Environment**: Uses Vite build with environment variables
- **API URLs**: Configured for host machine access (localhost)

### CandidateRepresenter Bot

- **Requires**: Valid OpenAI API key in `.env`
- **Health check**: http://localhost:8001/health
- **State**: In-memory conversation context (resets on restart)

### JobApplier Bot

- **Browser**: Chromium installed via Playwright
- **Memory**: Allocated 2GB shared memory for browser
- **Display**: Runs headless (no GUI)

### FormMocks

- **Purpose**: Testing job application flows
- **Data**: Saved to `submissions/` and `uploads/` directories
- **Persistence**: Not persistent (files lost on container restart)

## Troubleshooting

### Services Won't Start

```bash
# Check service status
docker-compose ps

# Check logs for errors
docker-compose logs

# Verify environment files exist
ls -la CandidateRepresenter.Bot/.env
ls -la JobApplier.Bot/.env

# Check Docker resources
docker system df
docker system prune  # Clean up if needed
```

### Database Connection Issues

```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check PostgreSQL logs
docker-compose logs postgres

# Verify database is accessible
docker exec -it jobtracker-postgres psql -U jobtracker -d jobtracker -c "\dt"

# Test connection from API container
docker exec -it jobtracker-api curl postgres:5432
```

### Port Conflicts

If ports are already in use:

```bash
# Find process using port
lsof -i :5000
netstat -ano | findstr :5000  # Windows

# Kill process or change port in docker-compose.yml
```

### API Health Check Fails

The health check requires `curl` in the container. If failing:

```bash
# Check API is responding
docker exec -it jobtracker-api curl http://localhost:5000/swagger/index.html

# Disable health check temporarily (edit docker-compose.yml)
# Comment out the healthcheck section
```

### Browser Automation Issues

```bash
# Check shared memory size
docker inspect applier-bot | grep ShmSize

# Increase if needed (edit docker-compose.yml)
# shm_size: '4gb'

# Check Playwright installation
docker exec -it applier-bot playwright --version
```

### Missing Environment Variables

```bash
# Check environment variables in container
docker exec -it candidate-bot env | grep OPENAI

# Verify env file is being loaded
docker-compose config | grep env_file
```

## Performance Optimization

### Image Size

Current image sizes (approximate):
- JobTracker API: ~250MB
- JobTracker Client: ~300MB
- CandidateRepresenter Bot: ~500MB
- JobApplier Bot: ~1.5GB (includes Chromium)
- JobIngestor: ~200MB
- FormMocks: ~200MB

### Build Cache

```bash
# Build with no cache (slow but clean)
docker-compose build --no-cache

# Prune build cache
docker builder prune
```

### Resource Limits

Add to services in `docker-compose.yml`:

```yaml
services:
  jobtracker-api:
    deploy:
      resources:
        limits:
          cpus: '1.0'
          memory: 512M
        reservations:
          memory: 256M
```

## Development Workflow

### Making Changes

1. **Code changes**: Edit files locally
2. **Rebuild affected service**: `docker-compose build <service>`
3. **Restart service**: `docker-compose up -d <service>`
4. **View logs**: `docker-compose logs -f <service>`

### Testing Changes

```bash
# Rebuild and test specific service
docker-compose build candidate-bot
docker-compose up candidate-bot

# Run tests in container
docker-compose run --rm candidate-bot pytest
```

## Network Configuration

All services run on the `jobtracker-network` bridge network. Services communicate using:
- **Service names**: `http://jobtracker-api:5000`
- **Container names**: `http://jobtracker-api:5000`

External access (from host):
- **Localhost**: `http://localhost:5000`

## Next Steps

- [ ] Configure production environment
- [ ] Set up CI/CD pipeline
- [ ] Implement service monitoring
- [ ] Add log aggregation
- [ ] Configure backup strategy
- [ ] Implement secrets management (Vault, AWS Secrets Manager)
- [ ] Set up reverse proxy (Nginx)
- [ ] Configure SSL certificates

## Additional Resources

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [.NET Docker Images](https://hub.docker.com/_/microsoft-dotnet)
- [Python Docker Images](https://hub.docker.com/_/python)
- [PostgreSQL Docker Images](https://hub.docker.com/_/postgres)

## Support

For issues or questions:
1. Check logs: `docker-compose logs <service>`
2. Verify environment: `docker-compose config`
3. Review this documentation
4. Check service-specific README files
