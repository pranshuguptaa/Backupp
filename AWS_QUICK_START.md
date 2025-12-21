# 🚀 AWS Deployment - Quick Reference

## Files Created

### Core Deployment Files

1. **`.github/workflows/deploy.yml`**
   - GitHub Actions workflow for automated deployment
   - Triggers on push to `main` branch
   - SSHs to EC2 and updates containers

2. **`.env.production`**
   - Production environment variables
   - **⚠️ UPDATE PASSWORDS before deploying!**
   - Generate secure passwords: `openssl rand -base64 32`

3. **`scripts/setup-ec2.sh`**
   - Automated EC2 instance setup
   - Installs Docker, Docker Compose, NVIDIA drivers
   - Clones repository and sets up structure

4. **`scripts/health-check.sh`**
   - Monitors all services
   - Checks containers, endpoints, disk, memory
   - Run anytime: `./scripts/health-check.sh`

5. **`scripts/backup.sh`**
   - Backs up databases, data, volumes
   - Saves to `/home/ubuntu/backups/`
   - Set up cron: `0 2 * * * /home/ubuntu/ocr-system/scripts/backup.sh`

6. **`scripts/restore.sh`**
   - Restores from backup
   - Usage: `./scripts/restore.sh /path/to/backup.tar.gz`

7. **`DEPLOYMENT.md`**
   - Complete deployment documentation
   - Step-by-step instructions
   - Troubleshooting guide

8. **`.agent/workflows/deploy-to-aws.md`**
   - Workflow for `/deploy-to-aws` command
   - Quick deployment checklist

---

## Quick Start Commands

### On AWS (First Time Setup)

```bash
# 1. Launch EC2 instance (AWS Console)
#    - Ubuntu 22.04 LTS
#    - t3.xlarge or g4dn.xlarge
#    - Open ports: 22, 80, 8000, 8069

# 2. Connect via SSH
ssh -i ~/.ssh/your-key.pem ubuntu@YOUR_ELASTIC_IP

# 3. Clone and setup
cd /home/ubuntu
git clone git@github.com:YOUR_USERNAME/ocr-system.git
cd ocr-system
bash scripts/setup-ec2.sh

# 4. Configure environment
nano .env.production
# Update DB_PASSWORD and ODOO_PASSWORD

# 5. Deploy
docker-compose up -d

# 6. Verify
bash scripts/health-check.sh
```

### On GitHub (Enable Auto-Deploy)

```
1. Go to: Your Repo → Settings → Secrets → Actions
2. Add secrets:
   - EC2_HOST: your.elastic.ip.address
   - EC2_USERNAME: ubuntu
   - EC2_SSH_KEY: (paste entire .pem file contents)
3. Push code → Automatic deployment! ✨
```

---

## Daily Commands

### On Your Local Machine

```bash
# Make changes
# ... edit files ...

# Deploy automatically
git add .
git commit -m "Your changes"
git push origin main

# Watch deployment: GitHub → Actions tab
```

### On EC2 Server

```bash
# Connect
ssh -i ~/.ssh/your-key.pem ubuntu@YOUR_ELASTIC_IP

# Check status
cd /home/ubuntu/ocr-system
docker-compose ps

# View logs
docker-compose logs -f

# Health check
bash scripts/health-check.sh

# Restart service
docker-compose restart backend

# Backup
bash scripts/backup.sh
```

---

## Important URLs

Replace `YOUR_ELASTIC_IP` with your actual IP:

- **Frontend**: http://YOUR_ELASTIC_IP
- **Backend API**: http://YOUR_ELASTIC_IP:8000/docs
- **Odoo CRM**: http://YOUR_ELASTIC_IP:8069

---

## Cost Estimates

| Instance | Monthly Cost (on-demand) | Use Case |
|----------|--------------------------|----------|
| **t3.medium** | ~$30 | Development/Testing |
| **t3.xlarge** | ~$120 | Production (CPU) |
| **g4dn.xlarge** | ~$520 | Production (GPU) |

💡 **Save 40-60%** with Reserved Instances (1-year commitment)

---

## Troubleshooting Quick Fixes

### Can't connect to EC2
```bash
chmod 400 ~/.ssh/your-key.pem
# Check Security Group allows SSH from your IP
```

### Container won't start
```bash
docker-compose logs CONTAINER_NAME
docker-compose restart CONTAINER_NAME
```

### Out of disk space
```bash
docker system prune -a
find /home/ubuntu/backups -mtime +7 -delete
```

### GitHub Actions fails
```bash
# Check secrets are correct
# Verify EC2 is running
# Test SSH manually
```

---

## Security Checklist

- [ ] Updated passwords in `.env.production`
- [ ] Restricted SSH to your IP only (Security Group)
- [ ] `.env.production` is in `.gitignore`
- [ ] Set up automatic backups (cron job)
- [ ] Enabled billing alerts on AWS
- [ ] Using strong passwords (32+ characters)

---

## Before You Commit

**⚠️ NEVER commit these files:**
- `.env.production` ← Contains passwords!
- `*.pem` ← SSH private keys!
- AWS credentials

Already protected in `.gitignore` ✅

---

## Next Steps

After deployment:

1. Test all endpoints are accessible
2. Set up automatic backups (cron job)
3. Configure AWS billing alerts
4. Consider custom domain + HTTPS
5. Set up monitoring (CloudWatch)

---

## Support

- **Detailed Guide**: See [`DEPLOYMENT.md`](file:///Users/pranshugupta/Desktop/ocr-system/DEPLOYMENT.md)
- **Workflow**: Use `/deploy-to-aws` for step-by-step process
- **Logs**: `docker-compose logs -f`
- **Health**: `bash scripts/health-check.sh`

---

**🎉 Ready to deploy!** Follow the Quick Start Commands above.
