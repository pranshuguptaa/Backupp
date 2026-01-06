# OCR Invoice Processing System - Detailed Project Report

## 1. Executive Summary

The OCR Invoice Processing System is an automated end-to-end pipeline designed to streamline the extraction of data from invoice images, map it to a structured format, and integrate it with a CRM system. 

**Key Value Propositions:**
*   **Automation**: Reduces manual data entry.
*   **Accuracy**: Uses state-of-the-art Vision language models.
*   **Integration**: Seamlessly syncs with Odoo CRM.
*   **Quality Control**: Automated reliability usage scoring and reporting.

## 2. System Architecture

The system operates as a linear pipeline with feedback loops for quality assurance.

### Data Flow Pipeline
1.  **Input**: Invoice images are placed in the `data/input/` directory.
2.  **OCR Understanding**: The `minicpm-v` model analyzes the image visually to extract raw text.
3.  **Intelligent Mapping**: The `llama3.2` LLM processes the raw text to extract structured fields (Date, Vendor, amounts) and formats them into JSON.
4.  **Validation & Repair**: The system auto-repairs common JSON errors (missing brackets, trailing commas).
5.  **CRM Synchronization**: Validated data is pushed to the Odoo CRM via XML-RPC.
6.  **Archival**: Original images are moved to `data/processed/`.
7.  **Reporting**: Ex-post analysis calculates confidence scores and generates a PDF report.

## 3. Key Components

### 3.1 OCR Engine
*   **Technology**: Ollama `minicpm-v`
*   **Function**: Vision-to-Text conversion.
*   **Configuration**: 
    *   Temperature: 0.1 (Deterministic)
    *   Output: Raw text stream representing visual content.

### 3.2 Smart Mapper
*   **Technology**: Ollama `llama3.2`
*   **Function**: Text-to-Structure conversion.
*   **Features**:
    *   **Context-Aware**: Understands financial terminology.
    *   **Auto-Repair**: `utils/json_repair.py` handles malformed LLM outputs (re-balances braces).
    *   **Schema**: Adheres to `invoice_schema.json` standard.

### 3.3 CRM Integration
*   **Target System**: Odoo CRM (Community/Enterprise)
*   **Protocol**: XML-RPC
*   **Operations**:
    *   Checks if Vendor exists (duplicates check).
    *   Creates new Vendor Partner records.
    *   Logs invoice details in the partner's "Internal Notes".
*   **Resilience**: Graceful failure if CRM is offline; pipeline continues.

### 3.4 Quality Assurance System
*   **Database**: PostgreSQL
*   **Metrics**:
    *   **Field Completeness**: Percentage of expected fields successfully extracted.
*   **Reporting**:
    *   Batches extraction results.
    *   Generates color-coded PDF reports using `fpdf2`.
    *   Green (High Confidence), Yellow (Medium), Red (Review Needed).

## 4. Technical Stack

| Category | Technologies |
| :--- | :--- |
| **Language** | Python 3.8+ |
| **AI Models** | Ollama, Llama 3.2, Minicpm-v |
| **Web Framework** | FastAPI (Backend), Plain HTML/JS (Frontend) |
| **Database** | PostgreSQL (Reporting), Odoo Internal DB |
| **Libraries** | `requests`, `fpdf2`, `psycopg2`, `Pillow` |
| **Deployment** | Docker Compose (optional), Systemd/Shell Scripts |

## 5. Project Directory Structure

*   `core/`: Contains the business logic (ImageParser, InvoiceMapper, CRMConnector).
*   `api.py`: FastAPI application serving the REST endpoints.
*   `main.py`: CLI entry point for batch processing.
*   `frontend/`: Static web assets for the Dashboard.
*   `report_db/`: Scripts for confidence calculation and PDF generation.
*   `data/`: Storage for inputs, intermediate OCR text, JSON outputs, and processed archives.
*   `config/`: Centralized configuration (Models, paths, credentials).

## 6. API Endpoints

The system exposes a REST API via `backend/api.py`:

*   `POST /api/process`: Upload and process a single invoice.
*   `GET /api/invoices`: List processed invoices.
*   `GET /api/invoices/{filename}`: Retrieve specific invoice JSON.
*   `POST /api/confirm-details`: Submit edited/verified data to CRM.
*   `GET /health`: System health check.

## 7. Frontend Features

*   **Dashboard**: View list of recent invoices.
*   **Upload Area**: Drag-and-drop interface for new files.
*   **Editor**: Form-based view to manually correct extracted data before CRM sync.
*   **Status Indicators**: Real-time feedback on processing steps.

## 8. Conclusion

This project demonstrates a modern approach to business process automation by combining robust traditional software engineering (FastAPI, SQL) with cutting-edge Generative AI (Vision Models, LLMs). It is designed to be extensible, reliable, and user-friendly.
