#!/bin/bash

# Smart Comments App - Local Development Server Script
# This script will start the backend and frontend development servers locally (without Docker)

set -e

echo "🚀 Smart Comments App - Local Development Server"
echo "================================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed. Please install Python 3.11+${NC}"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js is not installed. Please install Node.js 20+${NC}"
    exit 1
fi

# Check if PostgreSQL is accessible
echo "🔍 Checking PostgreSQL connection..."
if ! command -v psql &> /dev/null; then
    echo -e "${YELLOW}⚠️  PostgreSQL client not found.${NC}"
    echo ""
    echo "You have two options:"
    echo ""
    echo "1️⃣  Use Docker for PostgreSQL (recommended):"
    echo "   docker run -d --name smart-comments-db \\"
    echo "     -e POSTGRES_DB=smart_comments \\"
    echo "     -e POSTGRES_USER=postgres \\"
    echo "     -e POSTGRES_PASSWORD=postgres \\"
    echo "     -p 5432:5432 \\"
    echo "     postgres:15-alpine"
    echo ""
    echo "2️⃣  Install PostgreSQL locally:"
    echo "   macOS: brew install postgresql@15"
    echo "   Then: createdb smart_comments"
    echo ""
    read -p "Press Enter after setting up PostgreSQL..."
else
    # Try to connect to check if database exists
    if psql -h localhost -U postgres -lqt 2>/dev/null | cut -d \| -f 1 | grep -qw smart_comments; then
        echo -e "${GREEN}✅ Database 'smart_comments' exists${NC}"
    else
        echo -e "${YELLOW}⚠️  Database 'smart_comments' not found${NC}"
        echo ""
        read -p "Would you like to create it now? (y/n): " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            createdb -h localhost -U postgres smart_comments 2>/dev/null || \
            psql -h localhost -U postgres -c "CREATE DATABASE smart_comments;" 2>/dev/null || \
            echo -e "${YELLOW}Could not create database. You may need to run: createdb smart_comments${NC}"
        fi
    fi
fi
echo ""

echo -e "${GREEN}✅ Python $(python3 --version) installed${NC}"
echo -e "${GREEN}✅ Node $(node --version) installed${NC}"
echo ""

# Backend Setup
echo "🐍 Setting up Backend..."
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing Python dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements/base.txt

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Please edit backend/.env with your database credentials${NC}"
fi

# Create migrations if needed
echo "Creating migrations..."
python manage.py makemigrations

# Run migrations
echo "Running database migrations..."
python manage.py migrate

# Create cache table for Django REST Framework throttling
echo "Creating cache table..."
python manage.py createcachetable

echo -e "${GREEN}✅ Backend setup complete${NC}"
cd ..
echo ""

# Frontend Setup
echo "⚛️  Setting up Frontend..."
cd frontend

# Install dependencies
if [ ! -d "node_modules" ]; then
    echo "Installing npm dependencies..."
    npm install
else
    echo "Dependencies already installed"
fi

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
fi

echo -e "${GREEN}✅ Frontend setup complete${NC}"
cd ..
echo ""

# Create sample data (optional)
echo "📝 Do you want to create sample data? (y/n)"
read -r response
if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    cd backend
    source venv/bin/activate
    python init_sample_data.py
    cd ..
fi

echo ""
echo "🚀 Starting servers..."
echo ""

# Function to cleanup background processes on exit
cleanup() {
    echo ""
    echo "🛑 Stopping servers..."
    kill $(jobs -p) 2>/dev/null || true
    exit
}

# Set trap to cleanup on script exit
trap cleanup EXIT INT TERM

# Start backend server in background
echo "Starting Django backend server on http://localhost:8000"
cd backend
source venv/bin/activate
python manage.py runserver > ../backend.log 2>&1 &
BACKEND_PID=$!
cd ..

# Wait a bit for backend to start
sleep 3

# Start frontend server in background
echo "Starting React frontend server on http://localhost:5173"
cd frontend
npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..

echo ""
echo -e "${GREEN}✨ Servers are running!${NC}"
echo ""
echo "🌐 Access your application:"
echo "   • Frontend:       http://localhost:5173"
echo "   • Backend API:    http://localhost:8000"
echo "   • API Docs:       http://localhost:8000/api/docs/"
echo "   • Django Admin:   http://localhost:8000/admin/"
echo "   • Moderator View: http://localhost:5173/moderator"
echo ""
echo "📋 Logs:"
echo "   • Backend:  tail -f backend.log"
echo "   • Frontend: tail -f frontend.log"
echo ""
echo "Press Ctrl+C to stop all servers"
echo ""

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID
