#!/bin/bash

# JobApplier.Bot Server Start Script
# This script starts the RabbitMQ consumer server for automated job applications

echo "🤖 Starting JobApplier.Bot Server..."
echo "📍 Directory: JobApplier.Bot/"
echo "🔗 Mode: RabbitMQ Consumer"
echo ""

cd "$(dirname "$0")" || {
    echo "❌ Failed to change to JobApplier.Bot directory"
    exit 1
}

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found. You may need to create one from .env.example"
    echo "   This bot requires RabbitMQ, JobTracker API, and CandidateRepresenter.Bot access"
    echo ""
fi

echo "📦 Installing dependencies with uv..."
uv sync

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed. Starting RabbitMQ consumer server..."
    echo ""
    echo "📋 This server will:"
    echo "   • Listen for job application assignments from RabbitMQ"
    echo "   • Download applicant resumes from JobTracker"
    echo "   • Use browser automation to fill and submit applications"
    echo "   • Update application status based on success/failure"
    echo ""
    uv run server.py
else
    echo "❌ uv sync failed. Please check the errors above."
    echo "💡 Make sure you have 'uv' installed: https://github.com/astral-sh/uv"
    exit 1
fi