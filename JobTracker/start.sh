#!/bin/bash

# JobTracker .NET API Backend Start Script
# This script starts the ASP.NET Core Web API on the default development port

echo "🚀 Starting JobTracker Backend API..."
echo "📍 Directory: JobTracker/"
echo "🌐 URL: http://localhost:5000"
echo ""

cd "$(dirname "$0")" || {
    echo "❌ Failed to change to JobTracker directory"
    exit 1
}

echo "📦 Restoring NuGet packages..."
dotnet restore

echo "🔨 Building project..."
dotnet build

if [ $? -eq 0 ]; then
    echo "✅ Build successful. Starting the API..."
    echo ""
    dotnet run
else
    echo "❌ Build failed. Please check the errors above."
    exit 1
fi