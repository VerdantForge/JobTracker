#!/bin/bash

# CandidateRepresenter.Bot FastAPI Server Start Script
# This script starts the FastAPI server for the AI agent that represents candidates

echo "🤖 Starting CandidateRepresenter.Bot..."
echo "📍 Directory: CandidateRepresenter.Bot/"
echo "🌐 URL: http://localhost:8000"
echo "📋 API Docs: http://localhost:8000/docs"
echo ""

cd "$(dirname "$0")" || {
    echo "❌ Failed to change to CandidateRepresenter.Bot directory"
    exit 1
}

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found. You may need to create one from .env.example"
    echo "   This bot requires JobTracker API access and optionally AI service keys"
    echo ""
fi

echo "📦 Installing dependencies with uv..."
uv sync

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed. Starting FastAPI server..."
    echo ""
    uv run uvicorn server:app --reload --port 8000
else
    echo "❌ uv sync failed. Please check the errors above."
    echo "💡 Make sure you have 'uv' installed: https://github.com/astral-sh/uv"
    exit 1
fi