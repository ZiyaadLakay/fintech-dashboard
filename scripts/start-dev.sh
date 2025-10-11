#!/bin/bash

# Script to start the development environment (frontend + backend + database)

echo "🚀 Starting TymePay Dashboard in development mode..."
echo "   - PostgreSQL Database on port 5432"
echo "   - Backend API on http://localhost:8000"
echo "   - Frontend on http://localhost:3000"
echo ""

cd "$(dirname "$0")/.." || exit

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker and try again."
    exit 1
fi

# Create .env file for backend if it doesn't exist
if [ ! -f backend/.env ]; then
    echo "📝 Creating backend/.env from .env.example..."
    cp backend/.env.example backend/.env
fi

# Start the Docker containers
docker compose up --build -d

echo "✅ Development server started in detached mode."

