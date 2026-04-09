#!/bin/bash

# JobTracker React Frontend Start Script
# This script starts the React Router development server

echo "🚀 Starting JobTracker Frontend (React)..."
echo "📍 Directory: JobTracker.Client/"
echo "🌐 URL: http://localhost:5173"
echo ""

cd "$(dirname "$0")" || {
    echo "❌ Failed to change to JobTracker.Client directory"
    exit 1
}

echo "📦 Installing npm dependencies..."
npm install

echo "🔨 Starting development server..."
if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed. Starting the development server..."
    echo ""
    npm run dev
else
    echo "❌ npm install failed. Please check the errors above."
    exit 1
fi