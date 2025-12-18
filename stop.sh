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

# Stop Docker services (Odoo + PostgreSQL)
echo ""
echo "🐳 Stopping Docker services (Odoo + CRM)..."
if docker ps | grep -q "odoo"; then
    docker-compose down
    echo "✓ Docker services stopped"
else
    echo "  Docker services not running"
fi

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

# Optional: Stop PostgreSQL (comment out if you want to keep it running)
echo ""
echo "💾 PostgreSQL (port 5432 - for reports)..."
read -p "Stop PostgreSQL? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    if command -v brew >/dev/null 2>&1; then
        brew services stop postgresql 2>/dev/null && echo "✓ PostgreSQL stopped" || echo "  PostgreSQL not running"
    else
        echo "  PostgreSQL management not available (brew not found)"
    fi
else
    echo "  Keeping PostgreSQL running"
fi

echo ""
echo "✅ Core services stopped"
echo ""
echo "Check remaining processes:"
echo "  docker ps                    # Docker containers"
echo "  lsof -i :8000               # Backend"
echo "  lsof -i :8080               # Frontend"
echo "  lsof -i :8069               # Odoo"
echo "  pgrep -f ollama             # Ollama"
