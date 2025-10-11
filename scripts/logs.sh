#!/bin/bash

# Script to view logs from the development environment

cd "$(dirname "$0")/../frontend" || exit

echo "📋 Showing logs (Press Ctrl+C to exit)..."

# Follow the logs
docker compose logs -f

