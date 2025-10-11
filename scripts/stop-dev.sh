#!/bin/bash

# Script to stop the development environment

echo "🛑 Stopping Fintech Dashboard..."

cd "$(dirname "$0")/../frontend" || exit

# Stop the Docker containers
docker compose down

echo "✅ Development server stopped successfully."

