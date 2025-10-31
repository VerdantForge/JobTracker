# Use Python 3.12 base image with uv
FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Copy project configuration files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --frozen --no-dev

# Copy application code
COPY . .

# Create directory for scraped data
RUN mkdir -p scraped_data

# Set environment variables
ENV PYTHONUNBUFFERED=1

# Default command runs scheduler (can be overridden to run orchestrator manually)
CMD ["uv", "run", "python", "scheduler.py"]
