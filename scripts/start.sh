#!/bin/bash

# Visual Understanding Chat Assistant - Development Startup Script
# This script starts both backend and frontend in development mode

set -e

echo "🚀 Starting Visual Understanding Chat Assistant"
echo "============================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check if port is available
port_available() {
    ! nc -z localhost $1 >/dev/null 2>&1
}

# Check prerequisites
echo -e "${BLUE}Checking prerequisites...${NC}"

if ! command_exists python3; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    exit 1
fi

if ! command_exists node; then
    echo -e "${RED}Error: Node.js is not installed${NC}"
    exit 1
fi

if ! command_exists npm; then
    echo -e "${RED}Error: npm is not installed${NC}"
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Warning: .env file not found${NC}"
    echo "Creating .env file from template..."
    
    cat > .env << EOL
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Application Configuration
APP_ENV=development
DEBUG=true

# Database Configuration
DATABASE_URL=sqlite:///./conversations.db

# Video Processing Configuration
MAX_VIDEO_DURATION=120
MAX_FILE_SIZE=104857600
UPLOAD_DIRECTORY=uploads
PROCESSED_DIRECTORY=processed

# AI Configuration
AI_MODEL=gpt-4-vision-preview
AI_MAX_TOKENS=1000
AI_TEMPERATURE=0.7
CONTEXT_WINDOW=10

# Server Configuration
HOST=0.0.0.0
PORT=8000
RELOAD=true
EOL
    
    echo -e "${YELLOW}Please edit .env file with your OpenAI API key${NC}"
    echo "Press any key to continue after editing .env..."
    read -n 1
fi

# Check if OpenAI API key is set
source .env
if [ "$OPENAI_API_KEY" = "your_openai_api_key_here" ]; then
    echo -e "${RED}Error: Please set your OpenAI API key in .env file${NC}"
    exit 1
fi

# Check if ports are available
if ! port_available 8000; then
    echo -e "${RED}Error: Port 8000 is already in use${NC}"
    exit 1
fi

if ! port_available 3000; then
    echo -e "${RED}Error: Port 3000 is already in use${NC}"
    exit 1
fi

# Create necessary directories
echo -e "${BLUE}Creating directories...${NC}"
mkdir -p uploads processed logs

# Setup Python virtual environment
echo -e "${BLUE}Setting up Python environment...${NC}"
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate || source venv/Scripts/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Initialize database
echo -e "${BLUE}Initializing database...${NC}"
python -c "
import asyncio
from backend.conversation_manager import ConversationManager
asyncio.run(ConversationManager().initialize_database())
print('Database initialized successfully')
"

# Setup frontend
echo -e "${BLUE}Setting up frontend...${NC}"
cd frontend

if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install
fi

cd ..

# Function to start backend
start_backend() {
    echo -e "${GREEN}Starting backend server...${NC}"
    source venv/bin/activate || source venv/Scripts/activate
    python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000 &
    BACKEND_PID=$!
    echo "Backend PID: $BACKEND_PID"
}

# Function to start frontend
start_frontend() {
    echo -e "${GREEN}Starting frontend server...${NC}"
    cd frontend
    npm start &
    FRONTEND_PID=$!
    echo "Frontend PID: $FRONTEND_PID"
    cd ..
}

# Start services
echo -e "${BLUE}Starting services...${NC}"
start_backend
sleep 5  # Wait for backend to start
start_frontend

# Wait for services to be ready
echo -e "${BLUE}Waiting for services to be ready...${NC}"
sleep 10

# Check if services are running
if curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${GREEN}✅ Backend is running at http://localhost:8000${NC}"
    echo -e "${GREEN}📖 API Documentation: http://localhost:8000/docs${NC}"
else
    echo -e "${RED}❌ Backend failed to start${NC}"
fi

echo -e "${GREEN}✅ Frontend should be starting at http://localhost:3000${NC}"

echo ""
echo -e "${GREEN}🎉 Visual Understanding Chat Assistant is starting!${NC}"
echo "============================================="
echo "Backend API: http://localhost:8000"
echo "Frontend UI: http://localhost:3000"
echo "API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"

# Function to cleanup on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}Stopping services...${NC}"
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    
    # Kill any remaining processes
    pkill -f "uvicorn backend.main:app" 2>/dev/null || true
    pkill -f "npm start" 2>/dev/null || true
    
    echo -e "${GREEN}Services stopped${NC}"
    exit 0
}

# Trap Ctrl+C
trap cleanup INT

# Wait for user to stop
wait 