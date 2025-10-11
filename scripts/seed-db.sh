#!/bin/bash

# Script to seed the database with test data

echo "🌱 Seeding TymePay Database"
echo ""

cd "$(dirname "$0")/.." || exit

# Check if backend is running
if docker ps | grep -q tymepay-backend; then
    echo "🐳 Running seed script in Docker container..."
    echo ""
    docker exec -it tymepay-backend python seed.py "$@"
else
    echo "💻 Running seed script locally..."
    echo ""
    cd backend || exit
    python3 seed.py "$@"
fi

