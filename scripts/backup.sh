#!/bin/bash

# ========================================
# Backup Script for OCR System
# ========================================
# 
# Backs up:
# - PostgreSQL databases (Odoo + Reports)
# - Application data
# - Docker volumes
#
# Usage:
#   ./scripts/backup.sh
#
# Optional: Set up cron job for automatic backups
#   crontab -e
#   0 2 * * * /home/ubuntu/ocr-system/scripts/backup.sh
#   (Runs daily at 2 AM)
#

set -e

# Configuration
BACKUP_DIR="/home/ubuntu/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="ocr-system-backup-${DATE}"
RETENTION_DAYS=7  # Keep backups for 7 days

echo "🗄️  OCR System Backup Script"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Backup: $BACKUP_NAME"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Create backup directory
mkdir -p "$BACKUP_DIR/$BACKUP_NAME"

# ========================================
# BACKUP DATABASES
# ========================================
echo "📊 Backing up databases..."

# Backup Odoo Database
echo "  → Backing up Odoo database..."
docker exec odoo_db pg_dump -U odoo postgres > "$BACKUP_DIR/$BACKUP_NAME/odoo_db.sql"
echo "    ✓ Odoo database backed up"

# Backup Reports Database
echo "  → Backing up Reports database..."
docker exec reports_db pg_dump -U postgres postgres > "$BACKUP_DIR/$BACKUP_NAME/reports_db.sql"
echo "    ✓ Reports database backed up"

echo ""

# ========================================
# BACKUP APPLICATION DATA
# ========================================
echo "📁 Backing up application data..."

cd /home/ubuntu/ocr-system

# Backup data directory
if [ -d "data" ]; then
    echo "  → Backing up data directory..."
    tar -czf "$BACKUP_DIR/$BACKUP_NAME/data.tar.gz" data
    echo "    ✓ Data directory backed up"
fi

# Backup logs directory
if [ -d "logs" ]; then
    echo "  → Backing up logs directory..."
    tar -czf "$BACKUP_DIR/$BACKUP_NAME/logs.tar.gz" logs
    echo "    ✓ Logs directory backed up"
fi

# Backup environment file
if [ -f ".env.production" ]; then
    echo "  → Backing up environment configuration..."
    cp .env.production "$BACKUP_DIR/$BACKUP_NAME/.env.production"
    echo "    ✓ Environment file backed up"
fi

echo ""

# ========================================
# BACKUP DOCKER VOLUMES
# ========================================
echo "🐳 Backing up Docker volumes..."

# Backup Ollama models
echo "  → Backing up Ollama models..."
docker run --rm \
    -v ocr-system_ollama-models:/data \
    -v "$BACKUP_DIR/$BACKUP_NAME":/backup \
    ubuntu tar -czf /backup/ollama-models.tar.gz -C /data .
echo "    ✓ Ollama models backed up"

echo ""

# ========================================
# CREATE BACKUP METADATA
# ========================================
echo "📝 Creating backup metadata..."

cat > "$BACKUP_DIR/$BACKUP_NAME/metadata.txt" <<EOF
OCR System Backup
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Backup Date: $(date)
Backup Name: $BACKUP_NAME
Hostname: $(hostname)
Instance Type: $(curl -s http://169.254.169.254/latest/meta-data/instance-type 2>/dev/null || echo "unknown")

Contents:
- odoo_db.sql (PostgreSQL dump)
- reports_db.sql (PostgreSQL dump)
- data.tar.gz (Application data)
- logs.tar.gz (Application logs)
- .env.production (Environment configuration)
- ollama-models.tar.gz (AI models)

Docker Containers:
$(docker-compose ps)

System Info:
Disk Usage: $(df -h / | awk 'NR==2 {print $5}')
Memory Usage: $(free -h | awk 'NR==2 {print $3 "/" $2}')
EOF

echo "  ✓ Metadata created"
echo ""

# ========================================
# COMPRESS ENTIRE BACKUP
# ========================================
echo "📦 Compressing backup..."

cd "$BACKUP_DIR"
tar -czf "${BACKUP_NAME}.tar.gz" "$BACKUP_NAME"
rm -rf "$BACKUP_NAME"

BACKUP_SIZE=$(du -h "${BACKUP_NAME}.tar.gz" | cut -f1)
echo "  ✓ Backup compressed: $BACKUP_SIZE"
echo ""

# ========================================
# CLEANUP OLD BACKUPS
# ========================================
echo "🧹 Cleaning up old backups (keeping last $RETENTION_DAYS days)..."

find "$BACKUP_DIR" -name "ocr-system-backup-*.tar.gz" -mtime +$RETENTION_DAYS -delete
REMAINING=$(ls -1 "$BACKUP_DIR"/ocr-system-backup-*.tar.gz 2>/dev/null | wc -l)
echo "  ✓ Old backups cleaned up ($REMAINING backups remaining)"
echo ""

# ========================================
# FINAL REPORT
# ========================================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ BACKUP COMPLETED SUCCESSFULLY"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📁 Backup location: $BACKUP_DIR/${BACKUP_NAME}.tar.gz"
echo "💾 Backup size: $BACKUP_SIZE"
echo "📊 Total backups: $REMAINING"
echo ""
echo "📝 To restore from this backup:"
echo "   ./scripts/restore.sh $BACKUP_DIR/${BACKUP_NAME}.tar.gz"
echo ""
