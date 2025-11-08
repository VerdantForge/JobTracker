#!/bin/bash

# JobIngestor.JobUp Scheduler Start Script
# This script starts the periodic job scraping service

echo "📥 Starting JobIngestor.JobUp Scheduler..."
echo "📍 Directory: JobIngestor.JobUp/"
echo "⏰ Mode: Scheduled Job Scraping"
echo ""

cd "$(dirname "$0")" || {
    echo "❌ Failed to change to JobIngestor.JobUp directory"
    exit 1
}

# Check if config.yml exists
if [ ! -f "config.yml" ]; then
    echo "⚠️  No config.yml file found. Please create one to configure the scheduler."
    echo "   Check README_SCHEDULER.md for configuration examples."
    echo ""
fi

echo "📦 Installing dependencies..."
if command -v uv &> /dev/null; then
    echo "Using uv for dependency management..."
    uv sync
    if [ $? -eq 0 ]; then
        echo "✅ Dependencies installed. Starting scheduler..."
        echo ""
        echo "📋 This scheduler will:"
        echo "   • Run job scraping on configured intervals"
        echo "   • Upload new jobs to JobTracker API"
        echo "   • Log all operations and statistics"
        echo "   • Handle retries and error recovery"
        echo ""
        uv run python scheduler.py
    else
        echo "❌ uv sync failed. Please check the errors above."
        exit 1
    fi
else
    echo "Using pip for dependency management..."
    pip install -r requirements.txt
    if [ $? -eq 0 ]; then
        echo "✅ Dependencies installed. Starting scheduler..."
        echo ""
        python scheduler.py
    else
        echo "❌ pip install failed. Please check the errors above."
        exit 1
    fi
fi