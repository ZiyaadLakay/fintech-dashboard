#!/bin/bash

# Script to run API tests against the running backend

echo "🧪 Running TymePay API Tests"
echo ""

cd "$(dirname "$0")/.." || exit

# Check if backend is running
echo "Checking if backend is running..."
if ! curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "❌ Error: Backend is not running or not accessible at http://localhost:8000"
    echo ""
    echo "Please start the backend first:"
    echo "  ./scripts/start-dev.sh"
    exit 1
fi

echo "✅ Backend is running"
echo ""

# Check if running in Docker or locally
if docker ps | grep -q tymepay-backend; then
    echo "🐳 Detected Docker environment"
    echo "Running tests inside Docker container..."
    echo ""
    docker exec -it tymepay-backend python test_api.py
else
    echo "💻 Running tests from host machine..."
    echo ""
    
    # Check if requests is installed
    if ! python3 -c "import requests" 2>/dev/null; then
        echo "📦 Installing required package: requests"
        pip3 install requests
        echo ""
    fi
    
    cd backend || exit
    python3 test_api.py
fi

