#!/bin/bash

# Script to stop the development environment

echo "🛑 Stopping TymePay Dashboard..."

cd "$(dirname "$0")/.." || exit

# Stop the Docker containers
docker compose down

echo "✅ Development server stopped successfully."

