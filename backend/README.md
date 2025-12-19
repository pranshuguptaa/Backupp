# Backend

This folder contains all the backend code for the OCR Invoice Processing system.

## Structure

```
backend/
├── api.py                    # Main FastAPI application
├── requirements.txt          # Python dependencies
├── config/                   # Configuration settings
│   └── settings.py          # Centralized configuration
├── core/                    # Core processing logic
│   ├── image_parser.py      # OCR extraction
│   ├── mapper.py            # JSON mapping
│   ├── crm_connector.py     # CRM integration
│   └── main_controller.py   # Pipeline controller
└── report_db/               # Database & reporting
    ├── calculate_extraction.py  # Score calculation
    ├── generate_pdf_report.py   # PDF generation
    └── view_data.py             # Data viewing
```

## Running the Backend

### From Project Root

```bash
cd backend
python3 -m uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

### Using Start Script

```bash
# From project root
./start.sh
```

The start script automatically runs the backend from the `backend/` folder.

## API Endpoints

- `GET /` - API information
- `POST /api/uploadInvoice` - Upload and process invoice
- `GET /api/getInvoiceData/{file_id}` - Get processed JSON data
- `PUT /api/SubmitData/{file_id}` - Update invoice data

See `/docs` for interactive API documentation when running.

## Dependencies

Install Python dependencies:

```bash
cd backend
pip3 install -r requirements.txt
```

## Data Directory

The backend accesses the `data/` folder in the project root:
- `data/input/` - Uploaded files
- `data/ocr_output/` - Extracted text
- `data/json_output/` - Mapped JSON files
- `data/processed/` - Archived files

## Configuration

Edit `config/settings.py` to configure:
- OCR model settings
- Mapper model settings
- CRM connection details
- Processing options
