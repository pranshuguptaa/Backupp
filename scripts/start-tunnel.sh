#!/bin/bash

# ========================================
# Cloudflare Tunnel Startup Script
# ========================================
# 
# Starts Cloudflare Tunnel to expose local services
# for testing on mobile devices
#
# Usage:
#   ./scripts/start-tunnel.sh
#

echo "🌐 Starting Cloudflare Tunnel..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check if cloudflared is installed
if ! command -v cloudflared &> /dev/null; then
    echo "❌ cloudflared is not installed!"
    echo ""
    echo "Install with:"
    echo "  brew install cloudflared"
    echo ""
    exit 1
fi

# Check if Docker containers are running
echo "🔍 Checking if Docker containers are running..."
if ! docker ps | grep -q "ocr_frontend"; then
    echo "⚠️  Warning: Docker containers don't seem to be running"
    echo ""
    read -p "Start Docker containers now? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "🐳 Starting Docker containers..."
        docker-compose up -d
        echo "⏳ Waiting for services to start..."
        sleep 10
    else
        echo "⚠️  Continuing without starting containers..."
    fi
fi
echo ""

# Check if tunnel is configured
if [ ! -f "cloudflare-tunnel-config.yml" ]; then
    echo "❌ Tunnel configuration not found!"
    echo ""
    echo "Please configure your tunnel first:"
    echo "  1. cloudflared tunnel login"
    echo "  2. cloudflared tunnel create ocr-system"
    echo "  3. Update cloudflare-tunnel-config.yml with your tunnel ID"
    echo ""
    exit 1
fi

# Show local services status
echo "📊 Local Services Status:"
echo "  Frontend:  http://localhost:80"
echo "  Backend:   http://localhost:8000"
echo "  Odoo CRM:  http://localhost:8069"
echo ""

# Start the tunnel
echo "🚀 Starting Cloudflare Tunnel..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📱 Access from mobile using the URLs shown below:"
echo ""

# Run cloudflared with the config file
cloudflared tunnel --config cloudflare-tunnel-config.yml run

# This will keep running until you press Ctrl+C
