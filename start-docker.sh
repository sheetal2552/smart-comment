#!/bin/bash

# Smart Comments App - Quick Start Script
# This script will start the application with Docker and initialize sample data

set -e

echo "🚀 Smart Comments App - Quick Start"
echo "===================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "   Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "   Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"
echo ""

# Stop any running containers
echo "🛑 Stopping any existing containers..."
docker-compose down 2>/dev/null || true
echo ""

# Start services
echo "🐳 Starting services with Docker Compose..."
docker-compose up -d
echo ""

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
sleep 10

# Run migrations
echo "📊 Running database migrations..."
docker-compose exec -T backend python manage.py migrate

# Create cache table
echo "🗄️  Creating cache table..."
docker-compose exec -T backend python manage.py createcachetable

# Create sample data
echo "📝 Creating sample blog posts and comments..."
docker-compose exec -T backend python init_sample_data.py

echo ""
echo "✨ Setup complete!"
echo ""
echo "🌐 Access your application:"
echo "   • Frontend:       http://localhost:3000"
echo "   • Backend API:    http://localhost:8000"
echo "   • API Docs:       http://localhost:8000/api/docs/"
echo "   • Moderator View: http://localhost:3000/moderator"
echo ""
echo "📖 Quick commands:"
echo "   • View logs:        docker-compose logs -f"
echo "   • Stop services:    docker-compose down"
echo "   • Restart services: docker-compose restart"
echo ""
echo "🎉 Happy coding!"
