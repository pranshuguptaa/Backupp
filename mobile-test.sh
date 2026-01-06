#!/bin/bash

echo "🚀 Mobile Testing - Complete Setup"
echo "===================================="
echo ""

# Ensure logs directory exists
mkdir -p logs

# Kill any existing processes
echo "🧹 Step 1: Cleaning up existing processes..."
pkill -f cloudflared 2>/dev/null
pkill -f "uvicorn api:app" 2>/dev/null
pkill -f "http.server 8080" 2>/dev/null
# Don't kill Ollama if it's already running, but we'll check it
sleep 2
echo "✅ Cleanup complete"
echo ""

# Start Ollama (if not running)
echo "🧠 Step 2: Checking Ollama..."
if ! pgrep -x "ollama" > /dev/null; then
    echo "   Starting Ollama..."
    ollama serve > logs/ollama.log 2>&1 &
    sleep 5
    echo "✅ Ollama started"
else
    echo "✅ Ollama is already running"
fi
echo ""

# Start Backend Server
echo "🎯 Step 3: Starting Backend Server..."
# Run in subshell so we don't change main script directory
(cd backend && python3 -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload) > logs/backend.log 2>&1 &
BACKEND_PID=$!
sleep 3

if lsof -i :8000 > /dev/null 2>&1; then
    echo "✅ Backend running on http://localhost:8000 (PID: $BACKEND_PID)"
else
    echo "❌ Backend failed to start. Check logs/backend.log"
    exit 1
fi
echo ""

# Start Frontend Server
echo "🌐 Step 4: Starting Frontend Server..."
# Run from root with --directory flag
python3 -m http.server 8080 --directory frontend > logs/frontend.log 2>&1 &
FRONTEND_PID=$!
sleep 2

if lsof -i :8080 > /dev/null 2>&1; then
    echo "✅ Frontend running on http://localhost:8080 (PID: $FRONTEND_PID)"
else
    echo "❌ Frontend failed to start. Check logs/frontend.log"
    exit 1
fi
echo ""

# Start Backend Tunnel
echo "🔗 Step 5: Starting Backend Tunnel..."
cloudflared tunnel --url http://localhost:8000 > /tmp/backend-tunnel.log 2>&1 &
BACKEND_TUNNEL_PID=$!
sleep 8

# Extract backend URL
BACKEND_URL=$(grep -o 'https://[a-z0-9\-]*\.trycloudflare\.com' /tmp/backend-tunnel.log | head -1)

if [ -z "$BACKEND_URL" ]; then
    echo "❌ Failed to get backend tunnel URL"
    cat /tmp/backend-tunnel.log
    exit 1
fi

echo "✅ Backend Tunnel: $BACKEND_URL"
echo ""

# Update Frontend Files
echo "📝 Step 6: Updating Frontend API URLs..."
sed -i '' "s|const API_BASE_URL = '.*';|const API_BASE_URL = '$BACKEND_URL';|g" frontend/*.js
sed -i '' "s|const API_BASE_URL = '.*';|const API_BASE_URL = '$BACKEND_URL';|g" frontend/*/*.js
echo "✅ Frontend files updated"
echo ""

# Start Frontend Tunnel
echo "🌍 Step 7: Starting Frontend Tunnel..."
echo "===================================="
echo ""
echo "📱 Use the URL below on your mobile device:"
echo ""

# Wait for Ctrl+C
trap "echo 'Stopping...'; pkill -f cloudflared; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT

cloudflared tunnel --url http://localhost:8080
