#!/bin/bash
# Copyright (c) 2026 Ankan Ghosh
# All rights reserved.


echo "🚀 Starting YantraIQ..."
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Build and start containers
echo "📦 Building and starting containers..."
docker-compose up --build -d

# Wait for backend to be ready
echo "⏳ Waiting for backend to be ready..."
sleep 10

# Check if backend is healthy
until curl -f http://localhost:8000/health > /dev/null 2>&1; do
    echo "   Still waiting for backend..."
    sleep 2
done

echo "✅ Backend is ready!"

# Seed the database
echo "🌱 Seeding database with demo data..."
docker-compose exec -T backend python -m app.seed

echo ""
echo "✨ YantraIQ is ready!"
echo ""
echo "📍 Access points:"
echo "   Frontend:  http://localhost:3000"
echo "   Backend:   http://localhost:8000"
echo "   API Docs:  http://localhost:8000/docs"
echo ""
echo "🔑 Test credentials:"
echo "   Admin:      admin@yantraiq.com / admin123"
echo "   Manager:    manager@yantraiq.com / manager123"
echo "   Technician: tech1@yantraiq.com / tech123"
echo "   Employee:   employee@yantraiq.com / employee123"
echo ""
echo "📝 View logs: docker-compose logs -f"
echo "🛑 Stop:      docker-compose down"
echo ""

