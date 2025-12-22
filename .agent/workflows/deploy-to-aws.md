---
description: Deploy OCR System to AWS EC2 using Docker Compose
---

# 🚀 Deploy OCR System to AWS - Complete Beginner's Guide

This guide will walk you through deploying your OCR invoice processing system to AWS EC2 for demonstration purposes. No prior AWS experience needed!

---

## 📚 Table of Contents

1. [What You'll Need](#what-youll-need)
2. [Understanding the Deployment](#understanding-the-deployment)
3. [Step-by-Step Deployment](#step-by-step-deployment)
4. [Accessing Your Application](#accessing-your-application)
5. [Troubleshooting](#troubleshooting)
6. [Cost Management](#cost-management)
7. [Stopping & Cleanup](#stopping--cleanup)

---

## What You'll Need

Before starting, make sure you have:

- [ ] **AWS Account** - Sign up at [aws.amazon.com](https://aws.amazon.com) (free tier available)
- [ ] **Credit/Debit Card** - Required for AWS verification (won't be charged if using free tier)
- [ ] **Your Project Files** - The OCR system codebase
- [ ] **30-60 Minutes** - Time to complete the deployment

---

## Understanding the Deployment

### What is AWS EC2?
**EC2 (Elastic Compute Cloud)** is like renting a computer in the cloud. Instead of running your OCR system on your laptop, it runs on Amazon's servers, making it accessible from anywhere.

### What We'll Deploy
Your OCR system has 3 main components:
1. **Backend API** (FastAPI) - Processes invoices
2. **Frontend** (HTML/CSS/JS) - User interface
3. **Ollama** - AI model for OCR processing

### Architecture Overview
```
Internet → AWS EC2 Server → Backend API (port 8000)
                         → Frontend (port 8080)
                         → Ollama (port 11434)
```

---

## Step-by-Step Deployment

### 🎯 Phase 1: AWS Account Setup

#### Step 1.1: Create AWS Account

1. Go to [aws.amazon.com](https://aws.amazon.com)
2. Click **"Create an AWS Account"**
3. Fill in:
   - Email address
   - Password
   - AWS account name (e.g., "OCR-Demo-Account")
4. Choose **"Personal"** account type
5. Enter billing information (required even for free tier)
6. Verify phone number
7. Choose **"Basic Support - Free"** plan

> **💡 Tip**: AWS Free Tier gives you 750 hours/month of t2.micro instances for 12 months!

#### Step 1.2: Access AWS Console

1. Log in to [AWS Console](https://console.aws.amazon.com)
2. You'll see the AWS Management Console dashboard
3. In the search bar at top, type **"EC2"**
4. Click on **"EC2"** to open the EC2 Dashboard

---

### 🖥️ Phase 2: Launch EC2 Instance

#### Step 2.1: Start Instance Creation

1. In EC2 Dashboard, click the orange **"Launch Instance"** button
2. You'll see "Launch an instance" page

#### Step 2.2: Configure Instance

**Name your instance:**
```
Name: ocr-demo-server
```

**Choose AMI (Operating System):**
1. Select **"Ubuntu"**
2. Choose **"Ubuntu Server 24.04 LTS"** (or latest LTS version)
3. Architecture: **64-bit (x86)**

> **What's an AMI?** It's like choosing which operating system you want on your computer - we're choosing Ubuntu Linux.

**Choose Instance Type:**
1. Select **"t2.large"** or **"t3.large"**
   - t2.large: 2 vCPUs, 8 GB RAM
   - t3.large: 2 vCPUs, 8 GB RAM (newer generation)

> **⚠️ Important**: Ollama needs at least 8 GB RAM to run AI models. t2.micro (free tier) won't work well.
> 
> **💰 Cost**: ~$0.10/hour or ~$70/month. For demo, you'll only run it when needed.

#### Step 2.3: Create Key Pair (SSH Access)

1. Under **"Key pair (login)"**, click **"Create new key pair"**
2. Fill in:
   - **Name**: `ocr-demo-key`
   - **Key pair type**: RSA
   - **Private key file format**: 
     - Mac/Linux: Choose `.pem`
     - Windows: Choose `.ppk` (if using PuTTY) or `.pem` (if using WSL)
3. Click **"Create key pair"**
4. **IMPORTANT**: Save the downloaded file! You can't download it again.
   - Move it to a safe location (e.g., `~/.ssh/ocr-demo-key.pem`)

**Secure your key (Mac/Linux):**
```bash
# Move key to .ssh folder
mv ~/Downloads/ocr-demo-key.pem ~/.ssh/

# Set proper permissions
chmod 400 ~/.ssh/ocr-demo-key.pem
```

#### Step 2.4: Configure Network Settings

1. Under **"Network settings"**, click **"Edit"**
2. **VPC**: Leave as default
3. **Subnet**: Leave as default (No preference)
4. **Auto-assign public IP**: **Enable** ✓
5. **Firewall (security groups)**: Select **"Create security group"**
   - Name: `ocr-demo-security-group`
   - Description: `Security group for OCR demo application`

**Add these rules:**

| Type | Protocol | Port Range | Source | Description |
|------|----------|------------|--------|-------------|
| SSH | TCP | 22 | My IP | SSH access from your IP |
| Custom TCP | TCP | 8000 | Anywhere (0.0.0.0/0) | Backend API |
| Custom TCP | TCP | 8080 | Anywhere (0.0.0.0/0) | Frontend |
| Custom TCP | TCP | 11434 | My IP | Ollama (optional, for debugging) |

> **🔒 Security Note**: 
> - "My IP" restricts access to only your current internet connection (more secure)
> - "Anywhere" allows access from any IP (needed for demo, but less secure)
> - For production, use proper authentication and HTTPS

#### Step 2.5: Configure Storage

1. Under **"Configure storage"**:
   - Size: **30 GB** (minimum)
   - Volume type: **gp3** (General Purpose SSD)
   - Delete on termination: **Yes** ✓

> **Why 30 GB?** Ollama models are large (4-8 GB each), plus system files and dependencies.

#### Step 2.6: Review and Launch

1. In **"Summary"** panel on right, review your settings:
   - Name: ocr-demo-server
   - AMI: Ubuntu Server 24.04 LTS
   - Instance type: t2.large
   - Key pair: ocr-demo-key
   - Storage: 30 GB
2. Click **"Launch instance"** (orange button)
3. Wait 1-2 minutes for instance to start

#### Step 2.7: Get Your Server IP

1. Click **"View all instances"**
2. Find your instance (`ocr-demo-server`)
3. Wait until **Instance state** shows "Running" (green dot)
4. Note down the **Public IPv4 address** (e.g., `54.123.45.67`)

---

### 🔌 Phase 3: Connect to Your Server

#### Step 3.1: Connect via SSH

**On Mac/Linux:**
```bash
# Replace with YOUR actual IP address
ssh -i ~/.ssh/ocr-demo-key.pem ubuntu@54.123.45.67
```

**On Windows (using PowerShell/CMD with OpenSSH):**
```bash
ssh -i C:\Users\YourName\.ssh\ocr-demo-key.pem ubuntu@54.123.45.67
```

**First time connection:**
- You'll see: "Are you sure you want to continue connecting?"
- Type: `yes` and press Enter

**You're now inside your AWS server!** The prompt will change to something like:
```
ubuntu@ip-172-31-12-34:~$
```

> **Troubleshooting SSH**:
> - "Permission denied": Check key file permissions (`chmod 400`)
> - "Connection refused": Check security group has SSH (port 22) open
> - "No route to host": Check if instance is running and has public IP

---

### 📦 Phase 4: Install Dependencies

Now you're logged into your EC2 server. Let's install everything needed.

#### Step 4.1: Update System

```bash
# Update package list
sudo apt update

# Upgrade existing packages
sudo apt upgrade -y
```

> **What does this do?** Like updating apps on your phone, this gets the latest security patches.

#### Step 4.2: Install Python and Tools

```bash
# Install Python and pip
sudo apt install -y python3 python3-pip python3-venv git curl

# Verify installation
python3 --version  # Should show Python 3.12+ (Ubuntu 24.04)
pip3 --version
git --version
```

#### Step 4.3: Install Ollama

```bash
# Download and install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Verify installation
ollama --version

# Start Ollama service
sudo systemctl start ollama
sudo systemctl enable ollama  # Auto-start on boot

# Check if Ollama is running
sudo systemctl status ollama
```

> **Press 'q' to exit the status view**

#### Step 4.4: Pull Ollama Models

This will take 10-15 minutes as models are large (4-8 GB each):

```bash
# Pull required models
ollama pull minicpm-v
ollama pull llama3.2

# Verify models are installed
ollama list
```

**Expected output:**
```
NAME           ID           SIZE    MODIFIED
minicpm-v      abcdef123    4.2 GB  2 minutes ago
llama3.2       ghijk456     7.3 GB  5 minutes ago
```

---

### 🚀 Phase 5: Upload and Setup Your Project

#### Step 5.1: Create Project Directory

```bash
# Create directory
mkdir -p ~/ocr-system
cd ~/ocr-system
```

#### Step 5.2: Upload Your Files

**Option A: Using Git (Recommended if your code is on GitHub)**

```bash
# Clone your repository
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git .

# Or if it's a private repo, use token authentication
```

**Option B: Using SCP (Secure Copy)**

On your **local machine** (open a new terminal, don't close the SSH session):

```bash
# Navigate to your project on local machine
cd /Users/pranshugupta/Desktop/ocr-system

# Upload entire project to EC2
# Replace 54.123.45.67 with YOUR server IP
scp -i ~/.ssh/ocr-demo-key.pem -r . ubuntu@54.123.45.67:~/ocr-system/
```

This will take 1-5 minutes depending on your internet speed.

**Option C: Using rsync (Faster for large projects)**

```bash
# On your local machine
rsync -avz -e "ssh -i ~/.ssh/ocr-demo-key.pem" \
  --exclude 'node_modules' \
  --exclude '.git' \
  --exclude 'logs/*' \
  --exclude 'data/uploads/*' \
  /Users/pranshugupta/Desktop/ocr-system/ \
  ubuntu@54.123.45.67:~/ocr-system/
```

#### Step 5.3: Install Python Dependencies

Back in your **SSH session** on the EC2 server:

```bash
cd ~/ocr-system

# Install backend dependencies
pip3 install -r backend/requirements.txt

# Verify installation
pip3 list | grep fastapi
pip3 list | grep uvicorn
```

#### Step 5.4: Create Necessary Directories

```bash
# Create logs and data directories
mkdir -p logs
mkdir -p data/uploads
mkdir -p data/results

# Set permissions
chmod 755 logs data
```

---

### ⚙️ Phase 6: Configure the Application

#### Step 6.1: Create Environment File

```bash
# Create .env file
nano .env
```

**Add this content** (adjust as needed):
```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Ollama Configuration
OLLAMA_HOST=http://localhost:11434

# File Upload Configuration
UPLOAD_DIR=data/uploads
RESULTS_DIR=data/results

# Logging
LOG_LEVEL=INFO
```

**Save and exit**:
- Press `Ctrl + X`
- Press `Y` to confirm
- Press `Enter` to save

#### Step 6.2: Update Frontend API URL

Your frontend needs to know the backend's public IP address.

```bash
# Get your EC2 public IP (note it down)
curl http://checkip.amazonaws.com

# Update frontend files
cd ~/ocr-system

# Replace localhost with your PUBLIC IP
# Replace 54.123.45.67 with YOUR actual EC2 public IP!
PUBLIC_IP="54.123.45.67"

# Update all frontend JavaScript files
find frontend -name "*.js" -type f -exec sed -i "s|http://localhost:8000|http://$PUBLIC_IP:8000|g" {} +

# Verify the change
grep "API_BASE_URL" frontend/app.js
```

Expected output:
```javascript
const API_BASE_URL = 'http://54.123.45.67:8000';
```

---

### 🎬 Phase 7: Start the Application

#### Step 7.1: Test Backend Manually (Optional)

```bash
# Start backend (foreground - for testing)
cd ~/ocr-system/backend
python3 -m uvicorn api:app --host 0.0.0.0 --port 8000

# If it starts successfully, you'll see:
# INFO:     Started server process
# INFO:     Uvicorn running on http://0.0.0.0:8000

# Press Ctrl+C to stop
```

#### Step 7.2: Create Startup Script

Let's create a simple script to start everything:

```bash
cd ~/ocr-system
nano start-server.sh
```

**Add this content:**
```bash
#!/bin/bash

echo "🚀 Starting OCR System..."

# Navigate to project directory
cd ~/ocr-system

# Create logs directory if it doesn't exist
mkdir -p logs

# Start Backend
echo "📡 Starting Backend API..."
cd backend
nohup python3 -m uvicorn api:app --host 0.0.0.0 --port 8000 > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "Backend started with PID: $BACKEND_PID"
cd ..

# Wait for backend to start
sleep 5

# Start Frontend
echo "🌐 Starting Frontend..."
cd frontend
nohup python3 -m http.server 8080 > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "Frontend started with PID: $FRONTEND_PID"
cd ..

# Save PIDs
echo $BACKEND_PID > logs/backend.pid
echo $FRONTEND_PID > logs/frontend.pid

echo ""
echo "✅ All services started!"
echo ""
echo "📍 Access Points:"
echo "   Frontend:  http://$(curl -s http://checkip.amazonaws.com):8080"
echo "   Backend:   http://$(curl -s http://checkip.amazonaws.com):8000"
echo "   API Docs:  http://$(curl -s http://checkip.amazonaws.com):8000/docs"
echo ""
echo "📝 Logs:"
echo "   Backend:  tail -f ~/ocr-system/logs/backend.log"
echo "   Frontend: tail -f ~/ocr-system/logs/frontend.log"
echo ""
echo "🛑 To stop: ./stop-server.sh"
```

**Make it executable:**
```bash
chmod +x start-server.sh
```

#### Step 7.3: Create Stop Script

```bash
nano stop-server.sh
```

**Add this content:**
```bash
#!/bin/bash

echo "🛑 Stopping OCR System..."

# Read PIDs
if [ -f logs/backend.pid ]; then
    BACKEND_PID=$(cat logs/backend.pid)
    kill $BACKEND_PID 2>/dev/null && echo "✓ Backend stopped (PID: $BACKEND_PID)"
    rm logs/backend.pid
fi

if [ -f logs/frontend.pid ]; then
    FRONTEND_PID=$(cat logs/frontend.pid)
    kill $FRONTEND_PID 2>/dev/null && echo "✓ Frontend stopped (PID: $FRONTEND_PID)"
    rm logs/frontend.pid
fi

# Backup: Kill by port
lsof -ti:8000 | xargs kill -9 2>/dev/null
lsof -ti:8080 | xargs kill -9 2>/dev/null

echo "✅ All services stopped"
```

**Make it executable:**
```bash
chmod +x stop-server.sh
```

#### Step 7.4: Start Everything!

```bash
cd ~/ocr-system
./start-server.sh
```

**You should see:**
```
🚀 Starting OCR System...
📡 Starting Backend API...
Backend started with PID: 12345
🌐 Starting Frontend...
Frontend started with PID: 12346

✅ All services started!

📍 Access Points:
   Frontend:  http://54.123.45.67:8080
   Backend:   http://54.123.45.67:8000
   API Docs:  http://54.123.45.67:8000/docs
```

#### Step 7.5: Verify Services

```bash
# Check if processes are running
ps aux | grep -E "(uvicorn|http.server)" | grep -v grep

# Check ports
sudo lsof -i :8000  # Backend
sudo lsof -i :8080  # Frontend
sudo lsof -i :11434 # Ollama

# Test backend
curl http://localhost:8000/

# View logs
tail -f logs/backend.log  # Press Ctrl+C to exit
```

---

## Accessing Your Application

### 🌐 From Your Browser

1. **Get your EC2 public IP** (from AWS Console or run `curl http://checkip.amazonaws.com`)
2. **Open these URLs**:
   - Frontend: `http://YOUR-IP:8080`
   - Backend API: `http://YOUR-IP:8000`
   - API Documentation: `http://YOUR-IP:8000/docs`

Example:
- Frontend: `http://54.123.45.67:8080`
- Backend: `http://54.123.45.67:8000`

### 📱 From Mobile Device

1. Make sure your phone is connected to internet (WiFi or mobile data)
2. Open browser on your phone
3. Go to: `http://YOUR-EC2-IP:8080`
4. Upload invoice images and test!

### 🔗 Share with Others

Just share the frontend URL:
```
http://YOUR-EC2-IP:8080
```

Anyone with internet can access it!

---

## Troubleshooting

### ❌ "Connection Refused" when accessing URLs

**Check 1: Security Group**
```bash
# In AWS Console:
1. Go to EC2 → Instances
2. Select your instance
3. Click "Security" tab
4. Check "Security groups" → Click on the group name
5. Verify Inbound rules have ports 22, 8000, 8080 open
```

**Check 2: Services Running**
```bash
# SSH into server and check
sudo lsof -i :8000
sudo lsof -i :8080

# If nothing shows, restart services
cd ~/ocr-system
./stop-server.sh
./start-server.sh
```

### ❌ Backend Shows Errors in Logs

```bash
# View full backend log
tail -100 logs/backend.log

# Common issues:

# 1. Module not found
pip3 install -r backend/requirements.txt

# 2. Ollama not responding
sudo systemctl status ollama
sudo systemctl restart ollama

# 3. Permission denied on folders
chmod -R 755 data logs
```

### ❌ Ollama Models Not Loading

```bash
# Check Ollama service
sudo systemctl status ollama

# Restart Ollama
sudo systemctl restart ollama

# Re-pull models
ollama pull minicpm-v
ollama pull llama3.2

# Check models
ollama list
```

### ❌ Slow Performance

**Check memory usage:**
```bash
free -h
htop  # Press 'q' to exit
```

If memory is full:
1. Use a larger instance type (t2.xlarge with 16 GB RAM)
2. Or use smaller Ollama models

### ❌ Can't SSH into Server

```bash
# Check key permissions
chmod 400 ~/.ssh/ocr-demo-key.pem

# Check your IP hasn't changed
curl http://checkip.amazonaws.com

# Update security group if your IP changed
# AWS Console → EC2 → Security Groups → Edit inbound rules
```

---

## Cost Management

### 💰 Estimated Costs (for demonstration)

**Instance Costs (t2.large):**
- **Hourly**: ~$0.10/hour
- **Daily** (if running 24/7): ~$2.40/day
- **Monthly** (24/7): ~$70/month

**Storage (30 GB gp3 SSD):**
- ~$2.40/month

**Data Transfer:**
- First 100 GB/month: Free
- Demo usage: Typically < $1/month

**Total for Demo (running 8 hours/day for 1 week):**
- Instance: 8 hours × 7 days × $0.10 = ~$5.60
- Storage: ~$0.60
- **Total: ~$6-7 for one week of demo**

### 💡 Cost-Saving Tips

1. **Stop instance when not in use:**
   ```bash
   # In AWS Console:
   - Select your instance
   - Instance State → Stop instance
   - You'll only pay for storage (~$2.40/month)
   - To resume: Instance State → Start instance
   ```

2. **Set up billing alerts:**
   - AWS Console → Billing Dashboard
   - Create alert for > $10 spending
   - Get email when costs exceed threshold

3. **Use Spot Instances (Advanced):**
   - 70-90% cheaper than on-demand
   - Can be interrupted with 2-minute notice
   - Good for demos, not production

4. **Terminate when done:**
   - Completely delete instance to stop all charges
   - Backup your data first!

---

## Stopping & Cleanup

### 🛑 Stop Services (Keep EC2 Running)

```bash
# SSH into your EC2 server
cd ~/ocr-system
./stop-server.sh
```

### ⏸️ Stop EC2 Instance (Save Money)

**This stops the server but keeps data:**

1. AWS Console → EC2 → Instances
2. Select `ocr-demo-server`
3. **Instance State** → **Stop instance**
4. ✅ You now only pay for storage (~$2.40/month)

**To restart later:**
1. **Instance State** → **Start instance**
2. ⚠️ Public IP will change! Update frontend files with new IP
3. SSH into server and run `./start-server.sh`

### 🗑️ Complete Cleanup (Delete Everything)

**⚠️ WARNING: This permanently deletes everything!**

1. **Backup any important data first**
   ```bash
   # Download logs or results from EC2 to local
   scp -i ~/.ssh/ocr-demo-key.pem ubuntu@54.123.45.67:~/ocr-system/logs/*.log ~/Desktop/
   ```

2. **Terminate Instance:**
   - AWS Console → EC2 → Instances
   - Select `ocr-demo-server`
   - **Instance State** → **Terminate instance**
   - Type "terminate" to confirm
   - Wait 5 minutes for complete termination

3. **Delete Security Group (Optional):**
   - EC2 → Security Groups
   - Select `ocr-demo-security-group`
   - Actions → Delete security group

4. **Delete Key Pair (Optional):**
   - EC2 → Key Pairs
   - Select `ocr-demo-key`
   - Actions → Delete

**You're now back to $0/month AWS charges!** ✅

---

## Advanced Options (Optional)

### 🔐 Set Up HTTPS with Free SSL

Use **Caddy** as a reverse proxy with automatic HTTPS:

```bash
sudo apt install -y debian-keyring debian-archive-keyring apt-transport-https
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | sudo gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | sudo tee /etc/apt/sources.list.d/caddy-stable.list
sudo apt update
sudo apt install caddy
```

**Configure Caddyfile** (requires domain name):
```bash
sudo nano /etc/caddy/Caddyfile
```

```
ocr-demo.yourdomain.com {
    reverse_proxy localhost:8080
}

api.ocr-demo.yourdomain.com {
    reverse_proxy localhost:8000
}
```

### ⚡ Auto-Start on Boot

```bash
# Create systemd service for backend
sudo nano /etc/systemd/system/ocr-backend.service
```

```ini
[Unit]
Description=OCR Backend API
After=network.target ollama.service

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/ocr-system/backend
ExecStart=/usr/bin/python3 -m uvicorn api:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start
sudo systemctl enable ocr-backend
sudo systemctl start ocr-backend
sudo systemctl status ocr-backend
```

### 📊 Set Up Monitoring

```bash
# Install htop for resource monitoring
sudo apt install -y htop

# Run to see real-time resource usage
htop
```

---

## 🎓 Summary

**What You've Accomplished:**

✅ Created an AWS account
✅ Launched an EC2 instance
✅ Installed all dependencies (Python, Ollama, models)
✅ Uploaded your OCR system
✅ Configured networking and security
✅ Deployed backend and frontend
✅ Made your app accessible from anywhere on the internet!

**Your Live App:**
- Frontend: `http://YOUR-IP:8080`
- Backend: `http://YOUR-IP:8000/docs`

**Key Files on Server:**
- Project: `~/ocr-system/`
- Start: `~/ocr-system/start-server.sh`
- Stop: `~/ocr-system/stop-server.sh`
- Logs: `~/ocr-system/logs/`

**Next Steps:**
- Share the frontend URL with others for demo
- Monitor costs in AWS Billing Dashboard
- Stop instance when not presenting to save money
- Consider adding HTTPS and custom domain for production

---

## 📞 Need Help?

**Common Commands Quick Reference:**

```bash
# Connect to server
ssh -i ~/.ssh/ocr-demo-key.pem ubuntu@YOUR-IP

# Start services
cd ~/ocr-system && ./start-server.sh

# Stop services
cd ~/ocr-system && ./stop-server.sh

# View logs
tail -f ~/ocr-system/logs/backend.log
tail -f ~/ocr-system/logs/frontend.log

# Check if running
ps aux | grep -E "(uvicorn|http.server)"
sudo lsof -i :8000
sudo lsof -i :8080

# Restart Ollama
sudo systemctl restart ollama

# Check server IP
curl http://checkip.amazonaws.com
```

**AWS Console Quick Links:**
- [EC2 Dashboard](https://console.aws.amazon.com/ec2/)
- [Billing Dashboard](https://console.aws.amazon.com/billing/)
- [Cost Explorer](https://console.aws.amazon.com/cost-management/)

---

**🎉 Congratulations on deploying your OCR system to AWS!**
