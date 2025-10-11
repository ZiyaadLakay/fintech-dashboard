#!/bin/bash

# Script to start the development environment

echo "🚀 Starting Fintech Dashboard in development mode..."

cd "$(dirname "$0")/../frontend" || exit

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker and try again."
    exit 1
fi

# Start the Docker containers
docker compose up --build

echo "✅ Development server stopped."

