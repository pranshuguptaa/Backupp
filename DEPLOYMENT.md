# 🚀 AWS EC2 Deployment Guide

Complete guide for deploying the OCR System to AWS EC2 using Docker Compose.

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Cost Overview](#cost-overview)
3. [Quick Start](#quick-start)
4. [Detailed Setup](#detailed-setup)
5. [GitHub Actions Setup](#github-actions-setup)
6. [Monitoring & Maintenance](#monitoring--maintenance)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required

- ✅ AWS Account (sign up at [aws.amazon.com](https://aws.amazon.com))
- ✅ GitHub Repository with your code
- ✅ Credit card for AWS billing
- ✅ SSH client (built into Mac/Linux)
- ✅ Basic command line knowledge

### Optional but Recommended

- Domain name (for custom URL)
- SSL certificate (via AWS Certificate Manager - free)

---

## Cost Overview

### Monthly Costs (Running 24/7)

| Configuration | Instance Type | Monthly Cost* |
|---------------|---------------|---------------|
| **Development** | t3.medium | ~$30/month |
| **Production (CPU)** | t3.xlarge | ~$120/month |
| **Production (GPU)** | g4dn.xlarge | ~$520/month** |

*On-demand pricing. Use Reserved Instances for 40-60% savings with commitment.  
**Reserved g4dn.xlarge: ~$280/month (1-year commitment)

### What Costs Money

- ✅ EC2 instance (per hour, starts when launched)
- ✅ EBS storage (~$10/month for 100GB)
- ✅ Data transfer OUT (first 100GB free/month)
- ❌ Elastic IP (free when attached to running instance)
- ❌ GitHub Actions (2000 free minutes/month)

---

## Quick Start

### TL;DR Version (30 minutes)

```bash
# 1. Launch EC2 (t3.xlarge, Ubuntu 22.04)
# 2. SSH into instance
ssh -i key.pem ubuntu@YOUR_IP

# 3. Run setup script
wget https://raw.githubusercontent.com/YOUR_USERNAME/ocr-system/main/scripts/setup-ec2.sh
chmod +x setup-ec2.sh
./setup-ec2.sh

# 4. Start application
cd /home/ubuntu/ocr-system
docker-compose up -d

# 5. Configure GitHub Actions (add secrets and push)
```

---

## Detailed Setup

### Step 1: Create EC2 Instance

#### 1.1 Launch Instance

```
AWS Console → EC2 → Launch Instance

Name: ocr-system-production
OS Image: Ubuntu Server 22.04 LTS
Instance Type: t3.xlarge (or g4dn.xlarge for GPU)
Key Pair: Create new (save the .pem file!)
```

#### 1.2 Configure Security Group

Open these ports:

| Type | Port | Source | Purpose |
|------|------|--------|---------|
| SSH | 22 | My IP | Server access |
| HTTP | 80 | 0.0.0.0/0 | Frontend |
| Custom | 8000 | 0.0.0.0/0 | Backend API |
| Custom | 8069 | 0.0.0.0/0 | Odoo CRM |

#### 1.3 Configure Storage

- Size: 100 GB (minimum)
- Type: gp3 (General Purpose SSD)

#### 1.4 Allocate Elastic IP

```
EC2 → Elastic IPs → Allocate Elastic IP address
→ Associate with your instance
```

**Save this IP!** You'll use it everywhere.

---

### Step 2: Server Setup

#### 2.1 Connect to Instance

```bash
# Secure your key
chmod 400 ~/.ssh/your-key.pem

# Connect
ssh -i ~/.ssh/your-key.pem ubuntu@YOUR_ELASTIC_IP
```

#### 2.2 Run Automated Setup

Our setup script installs everything automatically:

```bash
# Download setup script
wget https://raw.githubusercontent.com/YOUR_USERNAME/ocr-system/main/scripts/setup-ec2.sh

# Make executable
chmod +x setup-ec2.sh

# Run it
./setup-ec2.sh
```

The script will:
- ✅ Update system packages
- ✅ Install Docker & Docker Compose
- ✅ Install NVIDIA drivers (GPU instances)
- ✅ Generate SSH key for GitHub
- ✅ Clone your repository
- ✅ Create directory structure
- ✅ Setup auto-start service (optional)

#### 2.3 Add SSH Key to GitHub

The script will display your SSH public key. Copy it and:

```
1. Go to: https://github.com/settings/keys
2. Click "New SSH key"
3. Paste the key
4. Save
```

#### 2.4 Configure Environment

```bash
cd /home/ubuntu/ocr-system

# Edit production environment
nano .env.production
```

**Important:** Update these values:

```env
# Change these passwords!
DB_PASSWORD=your-secure-password-here
ODOO_PASSWORD=your-secure-admin-password
```

Generate secure passwords:
```bash
openssl rand -base64 32
```

---

### Step 3: Deploy Application

#### 3.1 Start Services

```bash
cd /home/ubuntu/ocr-system

# Pull images (if any pre-built)
docker-compose pull

# Start all services
docker-compose up -d
```

#### 3.2 Monitor Startup

```bash
# Watch logs
docker-compose logs -f

# Check status
docker-compose ps

# All containers should show "Up"
```

#### 3.3 Verify Services

**From another terminal (local machine):**

```bash
# Test frontend
curl http://YOUR_ELASTIC_IP

# Test backend
curl http://YOUR_ELASTIC_IP:8000/docs

# Test Odoo
curl http://YOUR_ELASTIC_IP:8069
```

**In browser:**
- Frontend: `http://YOUR_ELASTIC_IP`
- Backend API: `http://YOUR_ELASTIC_IP:8000/docs`
- Odoo CRM: `http://YOUR_ELASTIC_IP:8069`

---

### Step 4: GPU Setup (g4dn instances only)

If you launched a GPU instance:

```bash
# Reboot to load NVIDIA drivers
sudo reboot

# Wait 2 minutes, then reconnect
ssh -i ~/.ssh/your-key.pem ubuntu@YOUR_ELASTIC_IP

# Verify GPU is detected
nvidia-smi

# Should show NVIDIA T4 GPU

# Restart containers
cd /home/ubuntu/ocr-system
docker-compose restart ollama
```

---

## GitHub Actions Setup

Automate deployments so `git push` updates your production server!

### Step 1: Add GitHub Secrets

```
Your GitHub Repo → Settings → Secrets and variables → Actions
→ New repository secret
```

Add these 3 secrets:

| Name | Value |
|------|-------|
| `EC2_HOST` | Your Elastic IP (e.g., 54.123.45.67) |
| `EC2_USERNAME` | `ubuntu` |
| `EC2_SSH_KEY` | Contents of your .pem file (entire file) |

**To get EC2_SSH_KEY value:**
```bash
# On your local machine
cat ~/.ssh/your-key.pem

# Copy EVERYTHING including:
# -----BEGIN RSA PRIVATE KEY-----
# ... all lines ...
# -----END RSA PRIVATE KEY-----
```

### Step 2: Test Deployment

```bash
# On your local machine
cd /path/to/your/ocr-system

# Make a small change
echo "# Test" >> README.md

# Commit and push
git add .
git commit -m "Test automated deployment"
git push origin main
```

### Step 3: Watch Deployment

```
GitHub → Your Repo → Actions tab
```

You'll see the workflow running in real-time!

Expected output:
```
✅ Checkout code
✅ Deploy to EC2 via SSH
  - Pulling latest code
  - Rebuilding containers
  - Deployment completed successfully!
✅ Verify Deployment
```

---

## Monitoring & Maintenance

### Daily Health Check

```bash
# SSH into server
ssh -i ~/.ssh/your-key.pem ubuntu@YOUR_ELASTIC_IP

# Run health check
cd /home/ubuntu/ocr-system
./scripts/health-check.sh
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f ollama

# Last 100 lines
docker-compose logs --tail=100 backend
```

### Restart Services

```bash
# Restart specific service
docker-compose restart backend

# Restart all services
docker-compose restart

# Stop and start (full restart)
docker-compose down
docker-compose up -d
```

### Check Resource Usage

```bash
# Install htop
sudo apt-get install htop

# Monitor CPU/RAM
htop

# Check disk space
df -h

# Check Docker disk usage
docker system df
```

### Clean Up Docker

```bash
# Remove unused images
docker image prune -a

# Remove unused volumes (CAREFUL!)
docker volume prune

# Clean everything unused
docker system prune -a
```

---

## Backup & Restore

### Create Backup

```bash
cd /home/ubuntu/ocr-system
./scripts/backup.sh
```

Backups are saved to: `/home/ubuntu/backups/`

### Automatic Backups (Recommended)

Set up daily backups at 2 AM:

```bash
# Edit crontab
crontab -e

# Add this line:
0 2 * * * /home/ubuntu/ocr-system/scripts/backup.sh
```

### Restore from Backup

```bash
cd /home/ubuntu/ocr-system
./scripts/restore.sh /home/ubuntu/backups/ocr-system-backup-YYYYMMDD_HHMMSS.tar.gz
```

---

## Troubleshooting

### Can't Connect to EC2

**Problem:** `ssh: connect to host X.X.X.X port 22: Connection refused`

**Solution:**
1. Check instance is running (AWS Console)
2. Verify Security Group allows SSH from your IP
3. Use correct key: `ssh -i ~/.ssh/your-key.pem ubuntu@IP`
4. Key permissions: `chmod 400 ~/.ssh/your-key.pem`

### Container Won't Start

**Problem:** Container shows "Exited" status

**Solution:**
```bash
# Check logs
docker-compose logs CONTAINER_NAME

# Common issues:
# 1. Port conflict
sudo lsof -i :8000

# 2. Rebuild container
docker-compose build --no-cache CONTAINER_NAME
docker-compose up -d

# 3. Check environment variables
cat .env.production
```

### Database Connection Issues

**Problem:** Backend can't connect to database

**Solution:**
```bash
# Check database is running
docker-compose ps reports-db

# Check logs
docker-compose logs reports-db

# Wait for "database system is ready to accept connections"

# Restart backend
docker-compose restart backend
```

### Out of Disk Space

**Problem:** No space left on device

**Solution:**
```bash
# Check disk usage
df -h

# Clean Docker
docker system prune -a

# Remove old logs
docker-compose logs --tail=0 > /dev/null

# Remove old backups (keep last 7 days)
find /home/ubuntu/backups -mtime +7 -delete
```

### High Memory Usage

**Problem:** System running slow, out of memory

**Solution:**
```bash
# Check memory
free -h

# Restart services to free memory
docker-compose restart

# If persistent, upgrade instance type:
# AWS Console → Stop instance → Change instance type
```

### GitHub Actions Deployment Fails

**Problem:** Deployment workflow fails

**Solution:**
1. Check GitHub Actions logs for exact error
2. Verify secrets are correct (EC2_HOST, EC2_USERNAME, EC2_SSH_KEY)
3. Test SSH manually from your machine
4. Check EC2 instance is running
5. Verify repository permissions on EC2

---

## Cost Optimization

### 1. Stop Instance When Not Using

```bash
# Stop (keeps data, no compute charge)
AWS Console → EC2 → Instance → Stop

# Costs while stopped:
# - EBS: ~$10/month
# - Elastic IP: ~$3.60/month (charges when not attached to running instance)
```

### 2. Use Reserved Instances

Save 40-60% with 1-3 year commitment:

```
AWS Console → EC2 → Reserved Instances → Purchase
```

### 3. Use Smaller Instance for Development

```yaml
# For development, use t3.medium instead of t3.xlarge
# Saves ~$90/month
```

### 4. Enable CloudWatch Billing Alerts

```
AWS Console → Billing → Budgets → Create Budget
Alert when: 80% of $100 (or your limit)
```

---

## Security Best Practices

### 1. Restrict SSH Access

Only allow SSH from your IP:

```
Security Group → Edit inbound rules → SSH → My IP
```

### 2. Use Strong Passwords

```bash
# Generate secure passwords
openssl rand -base64 32
```

### 3. Enable Automatic Updates

```bash
sudo apt-get install unattended-upgrades
sudo dpkg-reconfigure --priority=low unattended-upgrades
```

### 4. Regular Backups

```bash
# Setup daily backups (see Backup section)
crontab -e
0 2 * * * /home/ubuntu/ocr-system/scripts/backup.sh
```

### 5. Monitor Logs

```bash
# Check for suspicious activity
docker-compose logs | grep -i error
```

---

## Scaling Up

### When to Scale?

Scale up when:
- CPU constantly > 80%
- Memory constantly > 80%
- Response times > 2 seconds
- Users experiencing slowness

### How to Scale?

#### Vertical Scaling (Bigger Server)

```
1. Stop instance
2. Change instance type (t3.xlarge → t3.2xlarge)
3. Start instance
```

#### Add Load Balancer (Future)

For very high traffic, add Application Load Balancer and multiple instances.

---

## Support & Resources

### Useful Commands Cheatsheet

```bash
# Connect to server
ssh -i ~/.ssh/key.pem ubuntu@IP

# Navigate to project
cd /home/ubuntu/ocr-system

# View all containers
docker-compose ps

# View logs
docker-compose logs -f

# Restart services
docker-compose restart

# Stop everything
docker-compose down

# Start everything
docker-compose up -d

# Rebuild and restart
docker-compose up -d --build

# Health check
./scripts/health-check.sh

# Backup
./scripts/backup.sh

# Check disk space
df -h

# Check memory
free -h

# Monitor resources
htop
```

### Helpful Links

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [AWS EC2 Documentation](https://docs.aws.amazon.com/ec2/)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Ubuntu Server Guide](https://ubuntu.com/server/docs)

---

## FAQ

**Q: Can I use a different region?**  
A: Yes! Just select your preferred region when launching the EC2 instance.

**Q: Can I use a custom domain?**  
A: Yes! Use Route 53 to point your domain to the Elastic IP, and use Nginx with Let's Encrypt for SSL.

**Q: What if I need to change instance type?**  
A: Stop the instance, change instance type in AWS Console, then start it again. Your data persists.

**Q: How do I enable HTTPS?**  
A: Use Nginx with Let's Encrypt (Certbot). We can set this up if needed.

**Q: Can I run multiple environments (dev/staging/prod)?**  
A: Yes! Launch separate EC2 instances for each environment.

**Q: What if deployment fails?**  
A: The old containers keep running. Check GitHub Actions logs, fix the issue, and push again.

---

## Next Steps

After successful deployment:

1. ✅ Set up custom domain (optional)
2. ✅ Enable HTTPS with SSL certificate
3. ✅ Configure automatic backups
4. ✅ Set up monitoring and alerts
5. ✅ Document your specific configuration
6. ✅ Train team members on deployment process

---

**🎉 Congratulations!** Your OCR system is now running on AWS!

For questions or issues, check the troubleshooting section or review the logs.
