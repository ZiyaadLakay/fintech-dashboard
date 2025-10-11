#!/bin/bash

# Script to clean up Docker resources

echo "🧹 Cleaning up Docker resources..."

cd "$(dirname "$0")/../frontend" || exit

# Stop and remove containers
docker compose down -v

# Remove dangling images
docker image prune -f

echo "✅ Cleanup complete!"

