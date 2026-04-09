#!/bin/bash

# FormMocks JobUpEasyApply Test Server Start Script
# This script starts the Flask test server that mocks JobUp's EasyApply form

echo "🧪 Starting FormMocks JobUpEasyApply Test Server..."
echo "📍 Directory: FormMocks/JobUpEasyApply/"
echo "🌐 URL: http://127.0.0.1:5000"
echo "📋 Submissions: http://127.0.0.1:5000/submissions"
echo ""

cd "$(dirname "$0")" || {
    echo "❌ Failed to change to FormMocks/JobUpEasyApply directory"
    exit 1
}

echo "📦 Installing dependencies with uv..."
uv sync

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed. Starting Flask test server..."
    echo ""
    echo "📋 This mock server provides:"
    echo "   • JobUp EasyApply form simulation"
    echo "   • File upload handling"
    echo "   • Form validation testing"
    echo "   • Submission endpoint for verification"
    echo ""
    uv run python app.py
else
    echo "❌ uv sync failed. Please check the errors above."
    echo "💡 Make sure you have 'uv' installed: https://github.com/astral-sh/uv"
    exit 1
fi