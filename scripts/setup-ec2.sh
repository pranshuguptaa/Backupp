#!/bin/bash

# ========================================
# AWS EC2 Setup Script for OCR System
# ========================================
# 
# This script sets up a fresh Ubuntu EC2 instance with:
# - Docker & Docker Compose
# - NVIDIA drivers (for GPU instances)
# - Project repository
# - Required dependencies
#
# Usage:
#   1. SSH into your EC2 instance
#   2. Download this script:
#      wget https://raw.githubusercontent.com/YOUR_USERNAME/ocr-system/main/scripts/setup-ec2.sh
#   3. Make it executable:
#      chmod +x setup-ec2.sh
#   4. Run it:
#      ./setup-ec2.sh
#

set -e  # Exit on any error

echo "========================================="
echo "🚀 OCR System - EC2 Setup Script"
echo "========================================="
echo ""

# ========================================
# CHECK IF RUNNING ON EC2
# ========================================
if ! curl -s -m 5 http://169.254.169.254/latest/meta-data/instance-id > /dev/null 2>&1; then
    echo "⚠️  Warning: This doesn't appear to be an EC2 instance"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# ========================================
# DETECT INSTANCE TYPE
# ========================================
echo "🔍 Detecting instance type..."
INSTANCE_TYPE=$(curl -s http://169.254.169.254/latest/meta-data/instance-type || echo "unknown")
echo "   Instance type: $INSTANCE_TYPE"

HAS_GPU=false
if [[ $INSTANCE_TYPE == g* ]] || [[ $INSTANCE_TYPE == p* ]]; then
    HAS_GPU=true
    echo "   ✓ GPU instance detected"
else
    echo "   ✓ CPU-only instance"
fi
echo ""

# ========================================
# UPDATE SYSTEM
# ========================================
echo "📦 Updating system packages..."
sudo apt-get update -qq
sudo apt-get upgrade -y -qq
echo "   ✓ System updated"
echo ""

# ========================================
# INSTALL ESSENTIAL TOOLS
# ========================================
echo "🔧 Installing essential tools..."
sudo apt-get install -y -qq \
    curl \
    git \
    htop \
    vim \
    tmux \
    ca-certificates \
    gnupg \
    lsb-release \
    wget \
    unzip \
    jq
echo "   ✓ Essential tools installed"
echo ""

# ========================================
# INSTALL DOCKER
# ========================================
echo "🐳 Installing Docker..."

# Remove old versions
sudo apt-get remove -y docker docker-engine docker.io containerd runc 2>/dev/null || true

# Add Docker's official GPG key
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Set up the repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
sudo apt-get update -qq
sudo apt-get install -y -qq docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Add current user to docker group
sudo usermod -aG docker $USER

echo "   ✓ Docker installed: $(docker --version)"
echo ""

# ========================================
# INSTALL DOCKER COMPOSE
# ========================================
echo "🐳 Installing Docker Compose..."

DOCKER_COMPOSE_VERSION="v2.24.0"
sudo curl -L "https://github.com/docker/compose/releases/download/${DOCKER_COMPOSE_VERSION}/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
sudo ln -sf /usr/local/bin/docker-compose /usr/bin/docker-compose

echo "   ✓ Docker Compose installed: $(docker-compose --version)"
echo ""

# ========================================
# INSTALL NVIDIA DRIVERS (GPU ONLY)
# ========================================
if [ "$HAS_GPU" = true ]; then
    echo "🎮 Installing NVIDIA drivers for GPU support..."
    
    # Install NVIDIA driver
    sudo apt-get install -y -qq nvidia-driver-535 nvidia-utils-535
    
    # Install NVIDIA Container Toolkit
    distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
    curl -s -L https://nvidia.github.io/libnvidia-container/gpgkey | sudo apt-key add -
    curl -s -L https://nvidia.github.io/libnvidia-container/$distribution/libnvidia-container.list | \
        sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
    
    sudo apt-get update -qq
    sudo apt-get install -y -qq nvidia-container-toolkit
    
    # Configure Docker to use NVIDIA runtime
    sudo nvidia-ctk runtime configure --runtime=docker
    sudo systemctl restart docker
    
    echo "   ✓ NVIDIA drivers installed"
    echo "   ⚠️  Please reboot the instance for GPU support to take effect"
    echo "   Run: sudo reboot"
    echo ""
else
    echo "⏭️  Skipping NVIDIA driver installation (CPU-only instance)"
    echo ""
fi

# ========================================
# CONFIGURE GIT
# ========================================
echo "📝 Configuring Git..."
git config --global pull.rebase false
echo "   ✓ Git configured"
echo ""

# ========================================
# GENERATE SSH KEY FOR GITHUB
# ========================================
echo "🔑 Generating SSH key for GitHub..."
if [ ! -f ~/.ssh/id_ed25519 ]; then
    ssh-keygen -t ed25519 -C "ec2-ocr-system" -f ~/.ssh/id_ed25519 -N ""
    eval "$(ssh-agent -s)"
    ssh-add ~/.ssh/id_ed25519
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "📋 ADD THIS SSH KEY TO GITHUB:"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    cat ~/.ssh/id_ed25519.pub
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Go to: https://github.com/settings/keys"
    echo "Click: 'New SSH key'"
    echo "Paste the key above"
    echo ""
    read -p "Press Enter after adding the key to GitHub..."
else
    echo "   ✓ SSH key already exists"
fi
echo ""

# ========================================
# CLONE REPOSITORY
# ========================================
echo "📥 Cloning repository..."
read -p "Enter your GitHub repository URL (e.g., git@github.com:user/ocr-system.git): " REPO_URL

if [ ! -d "/home/ubuntu/ocr-system" ]; then
    cd /home/ubuntu
    git clone $REPO_URL ocr-system
    echo "   ✓ Repository cloned"
else
    echo "   ⚠️  Directory already exists, skipping clone"
    cd /home/ubuntu/ocr-system
    git pull origin main
    echo "   ✓ Repository updated"
fi
echo ""

# ========================================
# SETUP ENVIRONMENT FILE
# ========================================
echo "⚙️  Setting up environment configuration..."
cd /home/ubuntu/ocr-system

if [ ! -f .env.production ]; then
    if [ -f .env.production ]; then
        cp .env.production .env.production
        echo "   ✓ Environment file copied"
        echo "   ⚠️  Please edit .env.production and update passwords!"
    else
        echo "   ⚠️  .env.production not found in repository"
        echo "   You'll need to create it manually"
    fi
else
    echo "   ✓ Environment file already exists"
fi
echo ""

# ========================================
# CREATE REQUIRED DIRECTORIES
# ========================================
echo "📁 Creating required directories..."
mkdir -p data logs
sudo chown -R $USER:$USER data logs
echo "   ✓ Directories created"
echo ""

# ========================================
# SETUP SYSTEMD SERVICE (OPTIONAL)
# ========================================
echo "🔧 Would you like to set up auto-start on boot?"
read -p "This will make your application start automatically when EC2 starts (y/n): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    sudo tee /etc/systemd/system/ocr-system.service > /dev/null <<EOF
[Unit]
Description=OCR System Docker Compose
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/ubuntu/ocr-system
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
User=ubuntu

[Install]
WantedBy=multi-user.target
EOF

    sudo systemctl daemon-reload
    sudo systemctl enable ocr-system.service
    echo "   ✓ Auto-start configured"
else
    echo "   ⏭️  Skipping auto-start setup"
fi
echo ""

# ========================================
# FINAL INSTRUCTIONS
# ========================================
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ SETUP COMPLETE!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📝 NEXT STEPS:"
echo ""
echo "1. Edit environment variables:"
echo "   nano /home/ubuntu/ocr-system/.env.production"
echo ""
echo "2. Update passwords in .env.production"
echo ""
echo "3. Start the application:"
echo "   cd /home/ubuntu/ocr-system"
echo "   docker-compose up -d"
echo ""
if [ "$HAS_GPU" = true ]; then
    echo "⚠️  GPU INSTANCE DETECTED:"
    echo "   To enable GPU support, reboot the instance:"
    echo "   sudo reboot"
    echo ""
    echo "   After reboot, verify GPU is working:"
    echo "   nvidia-smi"
    echo ""
fi
echo "4. Check container status:"
echo "   docker-compose ps"
echo ""
echo "5. View logs:"
echo "   docker-compose logs -f"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
