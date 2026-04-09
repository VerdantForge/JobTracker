# Use Python 3.12 base image
FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files
COPY pyproject.toml ./
COPY uv.lock ./

# Install uv for dependency management
RUN pip install --no-cache-dir uv

# Install dependencies using uv
RUN uv pip install --system -r pyproject.toml

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p uploads submissions

# Expose port
EXPOSE 8003

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV FLASK_APP=app.py
ENV FLASK_RUN_PORT=8003

# Run Flask application
CMD ["python", "-m", "flask", "run", "--host", "0.0.0.0", "--port", "8003"]
