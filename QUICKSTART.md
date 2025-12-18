# OCR Invoice Processing System - Quick Start Guide

## 🚀 Quick Start (Automated)

### Using the Startup Script

```bash
# Make scripts executable (first time only)
chmod +x start.sh stop.sh

# Start all services
./start.sh

# Stop all services
./stop.sh
```

---

## 📋 Manual Start Commands

If you prefer to start services manually or need to troubleshoot:

### 1. Start Docker Services (Odoo + CRM)

```bash
# Start Odoo and its PostgreSQL database
docker-compose up -d

# Wait for services to initialize (30 seconds)
sleep 30

# Verify containers are running
docker-compose ps

# View logs
docker-compose logs -f
```

### 2. Start PostgreSQL (for Reports)

```bash
# macOS (Homebrew)
brew services start postgresql

# Linux
sudo service postgresql start

# Verify it's running
lsof -i :5432
```

### 3. Start Ollama

```bash
# Start Ollama server
ollama serve

# In a new terminal, verify models are available
ollama list

# If models are missing, pull them:
ollama pull minicpm-v
ollama pull llama3.2
```

### 4. Start Backend (FastAPI)

```bash
cd /Users/pranshugupta/Desktop/ocr-system

# Start backend server
python3 -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload

# Verify it's running
curl http://localhost:8000/
```

### 5. Start Frontend

```bash
# In a new terminal
cd /Users/pranshugupta/Desktop/ocr-system/frontend

# Start HTTP server
python3 -m http.server 8080

# Verify it's accessible
open http://localhost:8080
```

---

## 🔍 Verification Commands

After starting all services, verify they're running:

```bash
# Check Docker services
docker-compose ps
docker ps | grep odoo

# Check all ports
lsof -i :5432  # PostgreSQL (reports)
lsof -i :11434 # Ollama
lsof -i :8000  # Backend
lsof -i :8069  # Odoo CRM
lsof -i :8080  # Frontend

# Test backend API
curl http://localhost:8000/

# Test Odoo (should show login page)
curl -I http://localhost:8069/

# Check Ollama models
ollama list
```

---

## 📡 Service Endpoints

| Service | URL | Purpose |
|---------|-----|---------|
| Frontend | http://localhost:8080 | Main web interface |
| Backend API | http://localhost:8000 | REST API |
| API Docs | http://localhost:8000/docs | Interactive API documentation |
| **Odoo CRM** | http://localhost:8069 | CRM system (admin/admin) |
| Ollama | http://localhost:11434 | AI models (internal) |
| PostgreSQL | localhost:5432 | Database for reports (internal) |
| Odoo DB | Docker internal | Odoo's PostgreSQL (internal) |

---

## 🎯 API Endpoints

### Upload Invoice
```bash
POST http://localhost:8000/api/uploadInvoice

# Example with curl:
curl -X POST "http://localhost:8000/api/uploadInvoice" \
  -F "file=@invoice.pdf"
```

### Get Invoice Data
```bash
GET http://localhost:8000/api/getInvoiceData/{file_id}

# Example:
curl "http://localhost:8000/api/getInvoiceData/1"
```

### Submit Edited Data
```bash
PUT http://localhost:8000/api/SubmitData/{file_id}

# Example:
curl -X PUT "http://localhost:8000/api/SubmitData/1" \
  -H "Content-Type: application/json" \
  -d @edited_data.json
```

---

## 📂 Project Structure

```
ocr-system/
├── api.py                 # Main FastAPI application
├── start.sh              # Automated startup script
├── stop.sh               # Stop all services
├── requirements.txt      # Python dependencies
├── config/
│   └── settings.py       # Configuration
├── core/
│   ├── image_parser.py   # OCR extraction
│   ├── mapper.py         # JSON mapping
│   └── main_controller.py
├── frontend/
│   ├── index.html        # Upload page
│   ├── upload.js         # Upload logic
│   └── edit/
│       └── index.html    # Edit page
├── data/
│   ├── input/           # Uploaded files
│   ├── ocr_output/      # Extracted text
│   ├── json_output/     # Mapped JSON
│   └── processed/       # Archived files
└── report_db/
    ├── calculate_extraction.py
    ├── generate_pdf_report.py
    └── reports/         # Generated PDF reports
```

---

## 🔧 Troubleshooting

### Port Already in Use

```bash
# Kill process on specific port
lsof -ti:8000 | xargs kill -9  # Backend
lsof -ti:8080 | xargs kill -9  # Frontend
```

### Ollama Not Responding

```bash
# Stop and restart Ollama
pkill -f "ollama serve"
ollama serve
```

### PostgreSQL Connection Error

```bash
# Check if PostgreSQL is running
brew services list | grep postgresql

# Restart PostgreSQL
brew services restart postgresql
```

### Backend Import Errors

```bash
# Install/update dependencies
pip3 install -r requirements.txt
```

### Frontend 404 Errors

Make sure you're running the HTTP server from the `frontend/` directory:
```bash
cd frontend
python3 -m http.server 8080
```

---

## 📊 Monitoring Logs

### Backend Logs
```bash
tail -f logs/backend.log
```

### Frontend Logs
```bash
tail -f logs/frontend.log
```

### Real-time API Calls
The backend with `--reload` flag shows live requests in the terminal.

---

## 🛑 Shutting Down

### Using Stop Script
```bash
./stop.sh
```

### Manually
```bash
# Stop backend
pkill -f "uvicorn api:app"

# Stop frontend
pkill -f "http.server 8080"

# Optional: Stop PostgreSQL
brew services stop postgresql

# Optional: Stop Ollama
pkill -f "ollama serve"
```

---

## 🔐 Environment Variables (Optional)

For production or custom configurations:

```bash
# Create .env file
export ODOO_HOST=localhost
export ODOO_PORT=8069
export ODOO_DB=ocr_crm
export ODOO_USER=admin
export ODOO_PASSWORD=your_password

export DB_HOST=localhost
export DB_NAME=postgres
export DB_USER=postgres
export DB_PASSWORD=your_db_password
```

---

## 📚 Additional Commands

### Database Management

```bash
# View confidence scores
python3 report_db/view_data.py

# Generate PDF report manually
python3 report_db/generate_pdf_report.py

# Calculate extraction scores
python3 report_db/calculate_extraction.py
```

### Development

```bash
# Run with auto-reload (development)
python3 -m uvicorn api:app --reload

# Run without auto-reload (production-like)
python3 -m uvicorn api:app --host 0.0.0.0 --port 8000
```

---

## ✅ Success Indicators

When everything is running correctly, you should see:

1. ✅ Backend terminal shows: `Application startup complete`
2. ✅ Frontend terminal shows: `Serving HTTP on :: port 8080`
3. ✅ `curl http://localhost:8000/` returns API info
4. ✅ Browser at `http://localhost:8080` shows upload page
5. ✅ `ollama list` shows `minicpm-v` and `llama3.2`

---

## 🎉 You're Ready!

Open http://localhost:8080 in your browser and start processing invoices!
