"""
Consolidated Settings for OCR System
All configuration in one place
"""

import os
from pathlib import Path

# Base paths - Docker-aware configuration
# Check if running in Docker (mounted volume exists at /app/data)
if Path("/app/data").exists():
    DATA_DIR = Path("/app/data")
    BASE_DIR = Path("/app")
else:
    # Local development - use root level data folder
    BASE_DIR = Path(__file__).parent.parent.parent  # backend/config/settings.py -> ocr-system/
    DATA_DIR = BASE_DIR / "data"

# Data directories
INPUT_DIR = DATA_DIR / "input"
OCR_OUTPUT_DIR = DATA_DIR / "ocr_output"
JSON_OUTPUT_DIR = DATA_DIR / "json_output"
PROCESSED_DIR = DATA_DIR / "processed"

# Ensure directories exist
for directory in [INPUT_DIR, OCR_OUTPUT_DIR, JSON_OUTPUT_DIR, PROCESSED_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# OCR Configuration
OCR_CONFIG = {
    "model_name": "minicpm-v",  # Ollama model for OCR
    "ollama_url": os.getenv("OLLAMA_URL", "http://localhost:11434"),
    "temperature": 0.1,  # Low temperature for deterministic output
    "max_retries": 3,
}

# Mapper Configuration
MAPPER_CONFIG = {
    "model_name": "llama3.2",  # Llama model for mapping
    "ollama_url": os.getenv("OLLAMA_URL", "http://localhost:11434"),
    "temperature": 0.1,
    "schema_path": None,  # Optional: path to JSON schema
}

# CRM Configuration
CRM_CONFIG = {
    "enabled": True,
    "host": os.getenv("ODOO_HOST", "localhost"),
    "port": int(os.getenv("ODOO_PORT", "8069")),
    "database": os.getenv("ODOO_DB", "ocr_crm"),  # Match docker-compose postgres DB
    "username": os.getenv("ODOO_USER", "admin"),
    "password": os.getenv("ODOO_PASSWORD", "admin"),
}

# Processing Settings
PROCESSING_CONFIG = {
    "auto_archive": True,  # Move processed images to processed/
    "auto_sync_crm": True,  # Automatically sync to CRM
    "batch_size": 10,  # Process images in batches
}

# Logging
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
}
