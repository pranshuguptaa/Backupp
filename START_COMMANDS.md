# 🚀 OCR System - Quick Start Commands

**Complete command reference for starting all services**

---

## 📋 Prerequisites Check

```bash
# Verify all tools are installed
python3 --version    # Should show Python 3.9+
cloudflared --version # Should show cloudflared version
docker --version     # Optional: if using Docker
ollama --version     # Should show Ollama version
```

---

## 🎯 Quick Start (All-in-One)

### Option 1: Start Everything in One Terminal

```bash
# Navigate to project
cd /Users/pranshugupta/Desktop/ocr-system

# Start backend, frontend, and tunnels
./scripts/start-all-with-tunnels.sh
```

### Option 2: Start Services Separately (Recommended)

Open **3 separate terminal tabs/windows** and run these commands:

---

## 📍 Terminal 1: Backend API

```bash
# Navigate to project
cd /Users/pranshugupta/Desktop/ocr-system

# Start FastAPI backend
python3 -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload

# ✅ Backend running on http://localhost:8000
# ✅ API docs available at http://localhost:8000/docs
```

**What it does:**
- Starts FastAPI server on port 8000
- Exposes OCR processing endpoints
- Auto-reloads on code changes

---

## 📍 Terminal 2: Frontend Server

```bash
# Navigate to project
cd /Users/pranshugupta/Desktop/ocr-system

# Start frontend HTTP server
python3 -m http.server 8080 --directory frontend

# ✅ Frontend running on http://localhost:8080
```

**What it does:**
- Serves static frontend files (HTML, CSS, JS)
- Accessible at port 8080

---

## 📍 Terminal 3: Cloudflare Tunnels

### Start Frontend Tunnel

```bash
# Navigate to project
cd /Users/pranshugupta/Desktop/ocr-system

# Start tunnel for frontend
cloudflared tunnel --url http://localhost:8080
```

**Output will show:**
```
Your quick Tunnel has been created! Visit it at:
https://random-words-xyz.trycloudflare.com
```

**📱 Copy this URL** - Use it on your mobile device!

### Start Backend Tunnel (in another terminal tab)

```bash
# Navigate to project
cd /Users/pranshugupta/Desktop/ocr-system

# Start tunnel for backend (if needed)
cloudflared tunnel --url http://localhost:8000
```

**Important:** After getting the backend tunnel URL, you need to update frontend
files to use it (see Update Frontend API URL section below).

---

## 🔄 Update Frontend API URL

**After starting the backend tunnel**, update these files:

```bash
# Get the backend tunnel URL first
# Example: https://october-food-floppy.trycloudflare.com

# Update all frontend JavaScript files
nano frontend/app.js
nano frontend/upload.js
nano frontend/edit/edit.js
nano frontend/documents/documents.js

# Change this line in each file:
# FROM: const API_BASE_URL = 'http://localhost:8000';
# TO:   const API_BASE_URL = 'https://your-backend-tunnel-url.trycloudflare.com';
```

**Or use this automated script:**

```bash
# Replace with YOUR actual backend tunnel URL
BACKEND_URL="https://your-backend-tunnel-url.trycloudflare.com"

sed -i '' "s|http://localhost:8000|$BACKEND_URL|g" frontend/app.js
sed -i '' "s|http://localhost:8000|$BACKEND_URL|g" frontend/upload.js
sed -i '' "s|http://localhost:8000|$BACKEND_URL|g" frontend/edit/edit.js
sed -i '' "s|http://localhost:8000|$BACKEND_URL|g" frontend/documents/documents.js

echo "✅ Frontend API URLs updated!"
```

---

## 🛑 Stop All Services

### Stop Individual Services

```bash
# Stop backend (find and kill uvicorn)
pkill -f uvicorn

# Stop frontend server
pkill -f "python3 -m http.server"

# Stop all Cloudflare tunnels
pkill -f cloudflared
```

### Stop Everything at Once

```bash
pkill -f "uvicorn|python3 -m http.server|cloudflared"
```

---

## 📊 Check Service Status

```bash
# Check what's running
ps aux | grep -E "(uvicorn|http.server|cloudflared)" | grep -v grep

# Check specific ports
lsof -i :8000  # Backend
lsof -i :8080  # Frontend
lsof -i :11434 # Ollama

# Check backend logs
tail -f logs/backend.log

# Test backend locally
curl http://localhost:8000/

# Test frontend locally
curl http://localhost:8080/
```

---

## 🔧 Troubleshooting

### Port Already in Use

```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Kill process on port 8080
lsof -ti:8080 | xargs kill -9
```

### Backend Won't Start

```bash
# Check if Python dependencies are installed
pip3 install -r requirements.txt

# Check if Ollama is running
ollama list

# Start Ollama if needed
ollama serve
```

### Tunnel Connection Issues

```bash
# Stop all tunnels
pkill -f cloudflared

# Wait 5 seconds
sleep 5

# Start fresh tunnel
cloudflared tunnel --url http://localhost:8080
```

---

## 📱 Complete Mobile Testing Workflow

### Step 1: Start All Services

```bash
# Terminal 1: Backend
cd /Users/pranshugupta/Desktop/ocr-system
python3 -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Frontend
cd /Users/pranshugupta/Desktop/ocr-system
python3 -m http.server 8080 --directory frontend

# Terminal 3: Frontend Tunnel
cd /Users/pranshugupta/Desktop/ocr-system
cloudflared tunnel --url http://localhost:8080

# Terminal 4 (Optional): Backend Tunnel
cd /Users/pranshugupta/Desktop/ocr-system
cloudflared tunnel --url http://localhost:8000
```

### Step 2: Get URLs

From Terminal 3 output:
```
Frontend URL: https://random-frontend-url.trycloudflare.com
```

From Terminal 4 output (if started):
```
Backend URL: https://random-backend-url.trycloudflare.com
```

### Step 3: Update Frontend (if using backend tunnel)

```bash
# Update API URLs in frontend files with backend tunnel URL
# See "Update Frontend API URL" section above
```

### Step 4: Test on Mobile

1. **Open frontend URL on your phone**
2. **Upload an invoice image**
3. **Wait for processing**
4. **View results**

---

## 🎨 Development Workflow

### Hot Reload Development

```bash
# Terminal 1: Backend with auto-reload
python3 -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Frontend (manual refresh needed)
python3 -m http.server 8080 --directory frontend

# Make changes to code
# Backend auto-reloads ✓
# Frontend: refresh browser manually
```

### Local Testing (No Tunnel)

```bash
# Start backend
python3 -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload

# Start frontend
python3 -m http.server 8080 --directory frontend

# Access on same machine:
# Frontend: http://localhost:8080
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

---

## 📝 Service Endpoints Reference

### Frontend
- **Local:** http://localhost:8080
- **Tunnel:** https://your-frontend-tunnel.trycloudflare.com

### Backend API
- **Local:** http://localhost:8000
- **Tunnel:** https://your-backend-tunnel.trycloudflare.com
- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/

### Key API Endpoints
- `POST /api/upload-process` - Upload and process invoice
- `GET /api/get-json/{file_id}` - Get processed JSON
- `PUT /api/edit-json/{file_id}` - Update JSON data
- `GET /docs` - API documentation

---

## ⚡ Performance Tips

### Faster Processing
```bash
# Use GPU instance for Ollama (if available)
# Check GPU availability
nvidia-smi

# Use smaller Ollama models for faster inference
ollama pull llama3.2:1b  # Smaller, faster model
```

### Reduce Tunnel Latency
```bash
# Tunnels auto-select nearest edge server
# Mumbai edge (bom) for India users
# Check tunnel location in output
```

---

## 🔐 Security Notes

### For Production Use
- Don't use quick tunnels for production (they're temporary)
- Set up named tunnels with authentication
- Use environment variables for sensitive data
- Enable CORS properly
- Add rate limiting

### Current Setup (Development Only)
- Quick tunnels are public and temporary
- No authentication required
- Suitable for testing only
- URLs change on restart

---

## 💾 Backup Commands

### Save Current Configuration
```bash
# Export current tunnel URLs
echo "Frontend: https://your-frontend-url.trycloudflare.com" > tunnel-urls.txt
echo "Backend: https://your-backend-url.trycloudflare.com" >> tunnel-urls.txt

# Backup frontend API settings
cp frontend/app.js frontend/app.js.backup
```

### Restore Localhost URLs
```bash
# Restore frontend to use localhost
sed -i '' 's|https://.*trycloudflare.com|http://localhost:8000|g' frontend/*.js
sed -i '' 's|https://.*trycloudflare.com|http://localhost:8000|g' frontend/*/*.js
```

---

## 📊 Resource Usage

### Typical Resource Consumption
- **Backend:** ~50-100MB RAM, 10-30% CPU (idle)
- **Frontend Server:** ~10-20MB RAM, <5% CPU
- **Cloudflared:** ~20-30MB RAM per tunnel, <5% CPU
- **Ollama:** 2-8GB RAM (depends on model), 50-100% CPU during processing

### Monitor Resources
```bash
# Check memory usage
ps aux | grep -E "(uvicorn|cloudflared|ollama)"

# Monitor in real-time
htop
```

---

## 🎯 Quick Reference Card

**Start Everything:**
```bash
cd /Users/pranshugupta/Desktop/ocr-system
python3 -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload &
python3 -m http.server 8080 --directory frontend &
cloudflared tunnel --url http://localhost:8080
```

**Stop Everything:**
```bash
pkill -f "uvicorn|http.server|cloudflared"
```

**Check Status:**
```bash
ps aux | grep -E "(uvicorn|cloudflared)" | grep -v grep
```

**View Logs:**
```bash
tail -f logs/backend.log
```

---

**Last Updated:** 2025-12-22
