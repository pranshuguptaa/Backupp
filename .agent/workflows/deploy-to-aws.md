---
description: Deploy OCR System to AWS EC2 using Docker Compose
---

# Deploy to AWS EC2

Complete workflow for deploying the OCR system to AWS EC2 with automated GitHub Actions deployment.

## Overview

This deployment uses:
- **EC2**: Single instance running Docker Compose (simpler than ECS)
- **Docker Compose**: Same setup as local development
- **GitHub Actions**: Automated deployment on `git push`
- **Elastic IP**: Fixed public IP address

## Prerequisites Checklist

- [ ] AWS account with billing enabled
- [ ] GitHub repository with code
- [ ] SSH key pair for EC2 access
- [ ] Budget: $120-530/month depending on instance type

## Deployment Flow

```
Local Changes → Git Push → GitHub Actions → SSH to EC2 → Pull & Restart → Updated App
```

## Steps

### 1. Launch EC2 Instance (AWS Console)

```
AWS Console → EC2 → Launch Instance

Configuration:
- Name: ocr-system-production
- OS: Ubuntu Server 22.04 LTS
- Instance Type: t3.xlarge (CPU) or g4dn.xlarge (GPU)
- Key Pair: Create new, download .pem file
- Storage: 100 GB gp3 SSD
- Security Group:
  * SSH (22) - My IP
  * HTTP (80) - 0.0.0.0/0
  * Custom (8000) - 0.0.0.0/0
  * Custom (8069) - 0.0.0.0/0
```

**Save the .pem file securely!** You cannot download it again.

### 2. Allocate Elastic IP

```
EC2 → Elastic IPs → Allocate Elastic IP
→ Associate with your instance
```

Save this IP - you'll use it for everything.

### 3. Connect via SSH

```bash
# Secure your key
chmod 400 ~/.ssh/your-key.pem

# Connect
ssh -i ~/.ssh/your-key.pem ubuntu@YOUR_ELASTIC_IP
```

### 4. Run Setup Script

```bash
# Clone repository first (or download setup script)
cd /home/ubuntu
git clone git@github.com:YOUR_USERNAME/ocr-system.git
cd ocr-system

# Run setup script
bash scripts/setup-ec2.sh
```

The script installs:
- Docker & Docker Compose
- NVIDIA drivers (GPU instances)
- Required dependencies
- Sets up directory structure

### 5. Configure Environment

```bash
cd /home/ubuntu/ocr-system

# Edit production environment
nano .env.production

# Update these values:
# - DB_PASSWORD (generate with: openssl rand -base64 32)
# - ODOO_PASSWORD (your Odoo admin password)
```

### 6. Deploy Application

```bash
cd /home/ubuntu/ocr-system

# Start all services
docker-compose up -d

# Watch logs
docker-compose logs -f

# Check status
docker-compose ps
```

All containers should show "Up" status.

### 7. Verify Deployment

**In browser:**
- Frontend: `http://YOUR_ELASTIC_IP`
- Backend API: `http://YOUR_ELASTIC_IP:8000/docs`
- Odoo CRM: `http://YOUR_ELASTIC_IP:8069`

**Via terminal:**
```bash
# Run health check
cd /home/ubuntu/ocr-system
bash scripts/health-check.sh
```

### 8. Configure GitHub Actions

**Add secrets to GitHub:**

```
Your GitHub Repo → Settings → Secrets and variables → Actions
→ New repository secret
```

Add these 3 secrets:

| Secret Name | Value |
|-------------|-------|
| `EC2_HOST` | Your Elastic IP |
| `EC2_USERNAME` | `ubuntu` |
| `EC2_SSH_KEY` | Contents of your .pem file (entire file) |

**Get EC2_SSH_KEY value:**
```bash
# On your local machine
cat ~/.ssh/your-key.pem
# Copy everything including BEGIN and END lines
```

### 9. Test Automated Deployment

```bash
# On your local machine
cd /path/to/ocr-system

# Make a change
echo "# Test deployment" >> README.md

# Commit and push
git add .
git commit -m "Test automated deployment"
git push origin main

# Watch deployment on GitHub
# Go to: Your Repo → Actions tab
```

### 10. GPU Instance Additional Step

If using g4dn.xlarge (GPU):

```bash
# SSH into instance
ssh -i ~/.ssh/your-key.pem ubuntu@YOUR_ELASTIC_IP

# Reboot to load NVIDIA drivers
sudo reboot

# Wait 2 minutes, reconnect
ssh -i ~/.ssh/your-key.pem ubuntu@YOUR_ELASTIC_IP

# Verify GPU
nvidia-smi

# Restart Ollama
cd /home/ubuntu/ocr-system
docker-compose restart ollama
```

## Daily Usage

After initial setup, deployment is automatic:

```bash
# Make code changes locally
# ... edit files ...

# Commit and push
git add .
git commit -m "Your changes"
git push origin main

# GitHub Actions automatically:
# 1. SSHs to EC2
# 2. Pulls latest code
# 3. Rebuilds containers
# 4. Restarts services
# Done! ✅
```

## Monitoring Commands

```bash
# SSH into server
ssh -i ~/.ssh/your-key.pem ubuntu@YOUR_ELASTIC_IP

# Navigate to project
cd /home/ubuntu/ocr-system

# View all containers
docker-compose ps

# View logs
docker-compose logs -f

# Health check
bash scripts/health-check.sh

# Restart service
docker-compose restart backend

# Restart all
docker-compose restart
```

## Backup & Restore

### Create Backup

```bash
cd /home/ubuntu/ocr-system
bash scripts/backup.sh
```

### Setup Automatic Backups

```bash
# Edit crontab
crontab -e

# Add this line (runs daily at 2 AM):
0 2 * * * /home/ubuntu/ocr-system/scripts/backup.sh
```

### Restore from Backup

```bash
cd /home/ubuntu/ocr-system
bash scripts/restore.sh /home/ubuntu/backups/ocr-system-backup-YYYYMMDD_HHMMSS.tar.gz
```

## Cost Management

### Stop Instance When Not Using

```bash
AWS Console → EC2 → Select instance → Instance State → Stop

Cost while stopped:
- EC2: $0/month ✅
- Storage: ~$10/month
- Total: ~$10/month
```

### Monitor Costs

```bash
AWS Console → Billing Dashboard → Bills

Set up budget alert:
Billing → Budgets → Create Budget
Alert at: 80% of $50 (or your limit)
```

## Troubleshooting

### Can't SSH

```bash
# Check key permissions
chmod 400 ~/.ssh/your-key.pem

# Check instance is running
# AWS Console → EC2 → Instances

# Check security group allows SSH from your IP
# Security Groups → Inbound rules
```

### Container Won't Start

```bash
# Check logs
docker-compose logs CONTAINER_NAME

# Rebuild
docker-compose build --no-cache CONTAINER_NAME
docker-compose up -d
```

### Out of Disk Space

```bash
# Clean Docker
docker system prune -a

# Remove old logs
docker-compose down
rm -rf logs/*
docker-compose up -d

# Remove old backups
find /home/ubuntu/backups -mtime +7 -delete
```

## Security Best Practices

1. **Restrict SSH access to your IP only**
   - Security Group → SSH → My IP

2. **Use strong passwords**
   ```bash
   openssl rand -base64 32
   ```

3. **Regular backups**
   - Set up cron job (see Backup section)

4. **Monitor logs**
   ```bash
   docker-compose logs | grep -i error
   ```

5. **Keep system updated**
   ```bash
   sudo apt-get update
   sudo apt-get upgrade
   ```

## Files Created

This workflow creates:

- `.github/workflows/deploy.yml` - GitHub Actions workflow
- `.env.production` - Production environment variables
- `scripts/setup-ec2.sh` - EC2 setup automation
- `scripts/health-check.sh` - Health monitoring
- `scripts/backup.sh` - Backup automation
- `scripts/restore.sh` - Restore from backup
- `DEPLOYMENT.md` - Complete deployment guide

## Next Steps

After successful deployment:

1. [ ] Set up custom domain (optional)
2. [ ] Enable HTTPS with SSL (Let's Encrypt)
3. [ ] Configure automatic backups
4. [ ] Set up CloudWatch monitoring
5. [ ] Document instance-specific configuration

## Support

For detailed instructions, see [DEPLOYMENT.md](file:///Users/pranshugupta/Desktop/ocr-system/DEPLOYMENT.md)
