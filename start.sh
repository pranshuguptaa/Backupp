#!/bin/bash

# OCR Invoice Processing System - Startup Script
# This script starts the backend and frontend services locally

set -e  # Exit on error

echo "=================================================="
echo "  OCR Invoice Processing System - Startup"
echo "=================================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to check if a command exists
command_exists() {
    command -v "$1" > /dev/null 2>&1
}

# Function to check if a port is in use
port_in_use() {
    lsof -i :"$1" > /dev/null 2>&1
}

echo "📋 Step 1: Checking Prerequisites..."
echo "-----------------------------------"

# Check Python
if command_exists python3; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✓${NC} Python3 found: $PYTHON_VERSION"
else
    echo -e "${RED}✗${NC} Python3 not found. Please install Python 3.9+"
    exit 1
fi

# Check Ollama
if command_exists ollama; then
    echo -e "${GREEN}✓${NC} Ollama found"
else
    echo -e "${RED}✗${NC} Ollama not found. Please install Ollama"
    echo "   Visit: https://ollama.ai"
    exit 1
fi

echo ""
echo "🚀 Step 2: Starting Services..."
echo "-----------------------------------"

# Start Ollama (if not running)
if ! port_in_use 11434; then
    echo "Starting Ollama..."
    ollama serve > /dev/null 2>&1 &
    sleep 3
    echo -e "${GREEN}✓${NC} Ollama started on port 11434"
else
    echo -e "${GREEN}✓${NC} Ollama already running on port 11434"
fi

# Check required Ollama models
echo ""
echo "📦 Step 3: Checking Ollama Models..."
echo "-----------------------------------"

MODELS_NEEDED=("minicpm-v" "llama3.2")
for model in "${MODELS_NEEDED[@]}"; do
    if ollama list | grep -q "$model"; then
        echo -e "${GREEN}✓${NC} Model '$model' found"
    else
        echo -e "${YELLOW}⚠${NC} Model '$model' not found. Pulling..."
        ollama pull "$model"
    fi
done

# Kill existing processes on required ports
echo ""
echo "🔧 Step 4: Preparing Ports..."
echo "-----------------------------------"

if port_in_use 8000; then
    echo "Stopping existing process on port 8000..."
    lsof -ti:8000 | xargs kill -9 2>/dev/null || true
    sleep 1
fi

if port_in_use 8080; then
    echo "Stopping existing process on port 8080..."
    lsof -ti:8080 | xargs kill -9 2>/dev/null || true
    sleep 1
fi

echo -e "${GREEN}✓${NC} Ports 8000 and 8080 are ready"

# Create logs directory
mkdir -p "$(dirname "$0")/logs"

# Start Backend
echo ""
echo "🎯 Step 5: Starting Backend (FastAPI)..."
echo "-----------------------------------"
cd "$(dirname "$0")"

# Start backend in background - run from backend/ folder
cd backend && python3 -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
cd ..
sleep 3

# Check if backend started successfully
if port_in_use 8000; then
    echo -e "${GREEN}✓${NC} Backend running on http://localhost:8000"
    echo "   PID: $BACKEND_PID"
    echo "   Logs: logs/backend.log"
else
    echo -e "${RED}✗${NC} Backend failed to start. Check logs/backend.log"
    exit 1
fi

# Start Frontend
echo ""
echo "🌐 Step 6: Starting Frontend..."
echo "-----------------------------------"

# Ensure log file exists
mkdir -p logs
touch logs/frontend.log

# Run python from current directory, pointing to frontend folder
python3 -m http.server 8080 --directory "$(pwd)/frontend" > logs/frontend.log 2>&1 &
FRONTEND_PID=$!
sleep 2

# Check if frontend started successfully
if port_in_use 8080; then
    echo -e "${GREEN}✓${NC} Frontend running on http://localhost:8080"
    echo "   PID: $FRONTEND_PID"
    echo "   Logs: logs/frontend.log"
else
    echo -e "${RED}✗${NC} Frontend failed to start. Check logs/frontend.log"
    echo "   Debug info:"
    ls -l logs/frontend.log
    exit 1
fi


# Verify backend API
echo ""
echo "✅ Step 7: Verification..."
echo "-----------------------------------"

sleep 1
API_STATUS=$(curl -s http://localhost:8000/ | python3 -c "import sys, json; print(json.load(sys.stdin)['message'])" 2>/dev/null || echo "Failed")

if [ "$API_STATUS" = "OCR Invoice Processing API" ]; then
    echo -e "${GREEN}✓${NC} Backend API responding correctly"
else
    echo -e "${YELLOW}⚠${NC} Backend API might not be fully ready yet"
fi

# Print summary
echo ""
echo "=================================================="
echo "  🎉 All Services Started Successfully!"
echo "=================================================="
echo ""
echo "📍 Access Points:"
echo "   Frontend:        http://localhost:8080"
echo "   Backend API:     http://localhost:8000"
echo "   API Docs:        http://localhost:8000/docs"
echo ""
echo "🔧 Service PIDs:"
echo "   Backend:  $BACKEND_PID"
echo "   Frontend: $FRONTEND_PID"
echo ""
echo "📝 Logs:"
echo "   Backend:  logs/backend.log"
echo "   Frontend: logs/frontend.log"
echo ""
echo "🛑 To stop all services, run:"
echo "   ./stop.sh"
echo ""
echo "📊 Check service status:"
echo "   lsof -i :8000  # Backend"
echo "   lsof -i :8080  # Frontend"
echo "   lsof -i :11434 # Ollama"
echo ""
echo "=================================================="
