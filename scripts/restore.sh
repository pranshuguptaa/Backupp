#!/bin/bash

# ========================================
# Restore Script for OCR System
# ========================================
# 
# Restores system from a backup created by backup.sh
#
# Usage:
#   ./scripts/restore.sh /path/to/backup.tar.gz
#

set -e

# Check if backup file is provided
if [ $# -eq 0 ]; then
    echo "❌ Error: No backup file specified"
    echo ""
    echo "Usage: $0 /path/to/backup.tar.gz"
    echo ""
    echo "Available backups:"
    ls -lh /home/ubuntu/backups/ocr-system-backup-*.tar.gz 2>/dev/null || echo "  No backups found"
    exit 1
fi

BACKUP_FILE="$1"

if [ ! -f "$BACKUP_FILE" ]; then
    echo "❌ Error: Backup file not found: $BACKUP_FILE"
    exit 1
fi

echo "🔄 OCR System Restore Script"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Backup: $BACKUP_FILE"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "⚠️  WARNING: This will overwrite existing data!"
echo ""
read -p "Are you sure you want to continue? (yes/no): " CONFIRM

if [ "$CONFIRM" != "yes" ]; then
    echo "Restore cancelled."
    exit 0
fi

echo ""

# Create temporary directory
TEMP_DIR=$(mktemp -d)
echo "📂 Extracting backup to temporary directory..."
tar -xzf "$BACKUP_FILE" -C "$TEMP_DIR"

BACKUP_DIR=$(ls -d "$TEMP_DIR"/ocr-system-backup-* | head -n1)

if [ ! -d "$BACKUP_DIR" ]; then
    echo "❌ Error: Invalid backup structure"
    rm -rf "$TEMP_DIR"
    exit 1
fi

echo "  ✓ Backup extracted"
echo ""

# ========================================
# STOP SERVICES
# ========================================
echo "🛑 Stopping services..."
cd /home/ubuntu/ocr-system
docker-compose down
echo "  ✓ Services stopped"
echo ""

# ========================================
# RESTORE DATABASES
# ========================================
echo "📊 Restoring databases..."

# Start only database containers
docker-compose up -d odoo-db reports-db
echo "  → Waiting for databases to be ready..."
sleep 10

# Restore Odoo Database
if [ -f "$BACKUP_DIR/odoo_db.sql" ]; then
    echo "  → Restoring Odoo database..."
    docker exec -i odoo_db psql -U odoo postgres < "$BACKUP_DIR/odoo_db.sql"
    echo "    ✓ Odoo database restored"
fi

# Restore Reports Database
if [ -f "$BACKUP_DIR/reports_db.sql" ]; then
    echo "  → Restoring Reports database..."
    docker exec -i reports_db psql -U postgres postgres < "$BACKUP_DIR/reports_db.sql"
    echo "    ✓ Reports database restored"
fi

echo ""

# ========================================
# RESTORE APPLICATION DATA
# ========================================
echo "📁 Restoring application data..."

cd /home/ubuntu/ocr-system

# Restore data directory
if [ -f "$BACKUP_DIR/data.tar.gz" ]; then
    echo "  → Restoring data directory..."
    rm -rf data
    tar -xzf "$BACKUP_DIR/data.tar.gz"
    echo "    ✓ Data directory restored"
fi

# Restore logs directory
if [ -f "$BACKUP_DIR/logs.tar.gz" ]; then
    echo "  → Restoring logs directory..."
    rm -rf logs
    tar -xzf "$BACKUP_DIR/logs.tar.gz"
    echo "    ✓ Logs directory restored"
fi

# Restore environment file
if [ -f "$BACKUP_DIR/.env.production" ]; then
    echo "  → Restoring environment configuration..."
    cp "$BACKUP_DIR/.env.production" .env.production
    echo "    ✓ Environment file restored"
fi

echo ""

# ========================================
# RESTORE DOCKER VOLUMES
# ========================================
echo "🐳 Restoring Docker volumes..."

if [ -f "$BACKUP_DIR/ollama-models.tar.gz" ]; then
    echo "  → Restoring Ollama models..."
    docker run --rm \
        -v ocr-system_ollama-models:/data \
        -v "$BACKUP_DIR":/backup \
        ubuntu tar -xzf /backup/ollama-models.tar.gz -C /data
    echo "    ✓ Ollama models restored"
fi

echo ""

# ========================================
# START SERVICES
# ========================================
echo "🚀 Starting all services..."
cd /home/ubuntu/ocr-system
docker-compose up -d
echo "  ✓ Services started"
echo ""

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 15

# ========================================
# CLEANUP
# ========================================
echo "🧹 Cleaning up temporary files..."
rm -rf "$TEMP_DIR"
echo "  ✓ Cleanup complete"
echo ""

# ========================================
# VERIFY RESTORE
# ========================================
echo "🔍 Verifying restore..."
cd /home/ubuntu/ocr-system
bash scripts/health-check.sh || echo "  ⚠️  Some services may need more time to start"
echo ""

# ========================================
# FINAL REPORT
# ========================================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ RESTORE COMPLETED SUCCESSFULLY"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📝 Next steps:"
echo "  1. Verify all services are running:"
echo "     docker-compose ps"
echo ""
echo "  2. Check application logs:"
echo "     docker-compose logs -f"
echo ""
echo "  3. Test application endpoints:"
echo "     curl http://localhost:80"
echo "     curl http://localhost:8000/docs"
echo ""
