#!/bin/bash

# ========================================
# Health Check Script
# ========================================
# 
# Checks the health of all services and reports status
#
# Usage:
#   ./scripts/health-check.sh
#

set -e

echo "🏥 OCR System Health Check"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

HEALTHY=true

# ========================================
# CHECK DOCKER CONTAINERS
# ========================================
echo "📦 Checking Docker containers..."
echo ""

CONTAINERS=("ocr_frontend" "ocr_backend" "ollama_service" "odoo_crm" "odoo_db" "reports_db")

for container in "${CONTAINERS[@]}"; do
    if docker ps --format '{{.Names}}' | grep -q "^${container}$"; then
        STATUS=$(docker inspect --format='{{.State.Status}}' $container)
        if [ "$STATUS" == "running" ]; then
            echo "  ✅ $container - Running"
        else
            echo "  ❌ $container - Not running (Status: $STATUS)"
            HEALTHY=false
        fi
    else
        echo "  ❌ $container - Container not found"
        HEALTHY=false
    fi
done

echo ""

# ========================================
# CHECK SERVICE ENDPOINTS
# ========================================
echo "🌐 Checking service endpoints..."
echo ""

# Check Frontend
if curl -sf http://localhost:80 > /dev/null; then
    echo "  ✅ Frontend (port 80) - Accessible"
else
    echo "  ❌ Frontend (port 80) - Not accessible"
    HEALTHY=false
fi

# Check Backend
if curl -sf http://localhost:8000/docs > /dev/null; then
    echo "  ✅ Backend (port 8000) - Accessible"
else
    echo "  ❌ Backend (port 8000) - Not accessible"
    HEALTHY=false
fi

# Check Ollama
if curl -sf http://localhost:11434/api/tags > /dev/null; then
    echo "  ✅ Ollama (port 11434) - Accessible"
else
    echo "  ❌ Ollama (port 11434) - Not accessible"
    HEALTHY=false
fi

# Check Odoo
if curl -sf http://localhost:8069 > /dev/null; then
    echo "  ✅ Odoo (port 8069) - Accessible"
else
    echo "  ❌ Odoo (port 8069) - Not accessible"
    HEALTHY=false
fi

echo ""

# ========================================
# CHECK DISK SPACE
# ========================================
echo "💾 Checking disk space..."
echo ""

DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -lt 80 ]; then
    echo "  ✅ Disk usage: ${DISK_USAGE}% (Healthy)"
elif [ "$DISK_USAGE" -lt 90 ]; then
    echo "  ⚠️  Disk usage: ${DISK_USAGE}% (Warning)"
else
    echo "  ❌ Disk usage: ${DISK_USAGE}% (Critical)"
    HEALTHY=false
fi

echo ""

# ========================================
# CHECK MEMORY
# ========================================
echo "🧠 Checking memory..."
echo ""

MEM_USAGE=$(free | grep Mem | awk '{print int($3/$2 * 100)}')
if [ "$MEM_USAGE" -lt 80 ]; then
    echo "  ✅ Memory usage: ${MEM_USAGE}% (Healthy)"
elif [ "$MEM_USAGE" -lt 90 ]; then
    echo "  ⚠️  Memory usage: ${MEM_USAGE}% (Warning)"
else
    echo "  ❌ Memory usage: ${MEM_USAGE}% (Critical)"
    HEALTHY=false
fi

echo ""

# ========================================
# CHECK DOCKER VOLUMES
# ========================================
echo "📂 Checking Docker volumes..."
echo ""

VOLUMES=("ocr-system_odoo-db-data" "ocr-system_reports-db-data" "ocr-system_odoo-data" "ocr-system_ollama-models")

for volume in "${VOLUMES[@]}"; do
    if docker volume inspect $volume > /dev/null 2>&1; then
        echo "  ✅ $volume - Exists"
    else
        echo "  ⚠️  $volume - Not found (may not be created yet)"
    fi
done

echo ""

# ========================================
# FINAL REPORT
# ========================================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
if [ "$HEALTHY" = true ]; then
    echo "✅ ALL SYSTEMS HEALTHY"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    exit 0
else
    echo "❌ SOME SYSTEMS UNHEALTHY"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "📝 Troubleshooting commands:"
    echo ""
    echo "  View all container logs:"
    echo "    docker-compose logs"
    echo ""
    echo "  View specific container logs:"
    echo "    docker-compose logs backend"
    echo ""
    echo "  Restart all services:"
    echo "    docker-compose restart"
    echo ""
    echo "  Check container details:"
    echo "    docker-compose ps"
    echo ""
    exit 1
fi
