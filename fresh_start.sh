#!/bin/bash

# ==============================================================================
# OCR System - Fresh Installation & Startup Script
# ==============================================================================
# This script automates the setup and running of the OCR Invoice Processing System
# on a new machine. It assumes Docker and Python 3 are already installed.
# ==============================================================================

GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}==================================================${NC}"
echo -e "${BLUE}  OCR System - Fresh Setup & Start${NC}"
echo -e "${BLUE}==================================================${NC}"

# 1. Check Prerequisites
echo -e "\n${BLUE}📋 Step 1: Checking Prerequisites...${NC}"

if ! command -v docker &> /dev/null; then
    echo -e "${RED}✗ Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python3 is not installed. Please install Python3 first.${NC}"
    exit 1
fi

# Check for Ollama
if ! command -v ollama &> /dev/null; then
    echo -e "${RED}✗ Ollama is not installed.${NC}"
    echo -e "Please install Ollama from https://ollama.com/download"
    exit 1
fi

echo -e "${GREEN}✓ Prerequisites checks passed${NC}"

# 2. Setup Python Environment
echo -e "\n${BLUE}🐍 Step 2: Setting up Python Environment...${NC}"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    source venv/bin/activate
else
    source venv/bin/activate
fi

# Install dependencies
echo "Installing dependencies..."
pip install -r backend/requirements.txt
pip install aiofiles  # Ensure aiofiles is installed (sometimes missed)

echo -e "${GREEN}✓ Python environment ready${NC}"

# 3. Setup Ollama Models
echo -e "\n${BLUE}🦙 Step 3: Setting up AI Models...${NC}"
echo "Checking/Pulling required models (this may take a while)..."

# Check if Ollama service is running
if ! pgrep -x "ollama" > /dev/null; then
    echo "Starting Ollama service..."
    ollama serve & > /dev/null 2>&1
    sleep 5
fi

echo "Pulling 'minicpm-v' (Vision Model)..."
ollama pull minicpm-v

echo "Pulling 'llama3.2' (Text/Mapping Model)..."
ollama pull llama3.2

echo -e "${GREEN}✓ Models ready${NC}"

# 4. Start Infrastructure (Docker)
echo -e "\n${BLUE}🐳 Step 4: Starting Database & CRM...${NC}"
docker-compose up -d

echo "Waiting for services to initialize (10s)..."
sleep 10

echo -e "${GREEN}✓ Docker services started${NC}"

# 5. Initialize CRM
echo -e "\n${BLUE}🔄 Step 5: Initializing CRM...${NC}"
python3 setup_crm.py

# 6. Start Application Services
echo -e "\n${BLUE}🚀 Step 6: Starting Application Services...${NC}"

# Create logs directory
mkdir -p logs

# Kill existing processes on ports
lsof -ti:8000 | xargs kill -9 2>/dev/null
lsof -ti:8080 | xargs kill -9 2>/dev/null

# Start Backend
echo "Starting Backend API..."
(cd backend && nohup python3 -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload > ../logs/backend.log 2>&1 &)
BACKEND_PID=$!
echo -e "✓ Backend running"

# Start Frontend
echo "Starting Frontend..."
nohup python3 -m http.server 8080 --directory "$(pwd)/frontend" > logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo -e "✓ Frontend running (PID: $FRONTEND_PID)"

echo -e "\n${BLUE}==================================================${NC}"
echo -e "${GREEN}  🎉 System setup & running successfully!${NC}"
echo -e "${BLUE}==================================================${NC}"
echo -e "📍 Frontend: http://localhost:8080"
echo -e "📍 Backend:  http://localhost:8000"
echo -e "📍 CRM:      http://localhost:8069"
echo -e "\n📄 Logs are available in the 'logs/' directory."
