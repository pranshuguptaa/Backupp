#!/bin/bash

# OCR Invoice Processing System - Stop Script
# This script stops all services

echo "Stopping OCR Invoice Processing System..."
echo ""

# Stop backend
echo "📍 Stopping backend (port 8000)..."
lsof -ti:8000 | xargs kill -9 2>/dev/null && echo "✓ Backend stopped" || echo "  No process on port 8000"

# Stop frontend
echo "📍 Stopping frontend (port 8080)..."
lsof -ti:8080 | xargs kill -9 2>/dev/null && echo "✓ Frontend stopped" || echo "  No process on port 8080"

# Optional: Stop Ollama (comment out if you want to keep it running)
echo ""
echo "🤖 Ollama (port 11434)..."
read -p "Stop Ollama? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    pkill -f "ollama serve" 2>/dev/null && echo "✓ Ollama stopped" || echo "  Ollama not running"
else
    echo "  Keeping Ollama running"
fi

echo ""
echo "✅ Services stopped"
echo ""
echo "Check remaining processes:"
echo "  lsof -i :8000               # Backend"
echo "  lsof -i :8080               # Frontend"
echo "  lsof -i :11434              # Ollama"
echo "  pgrep -f ollama             # Ollama"
