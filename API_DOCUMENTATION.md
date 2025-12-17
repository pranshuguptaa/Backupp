# FastAPI OCR Processing - API Documentation

## Overview
Three FastAPI endpoints for OCR invoice processing with auto-incrementing numeric file IDs.

## Installation

```bash
cd d:\Mapping_Posiview\POSIVIEW_OCR_PROJECT
pip install -r requirements.txt
```

**Prerequisites:**
- Ollama running: `ollama serve`
- PostgreSQL running
- Models available: `minicpm-v` and `llama3.2`

## Running the API

```bash
uvicorn api:app --reload
```

API available at: `http://localhost:8000`  
Interactive docs: `http://localhost:8000/docs`

---

## API Endpoints

### 1. Upload Invoice 
**POST** `/api/uploadInvoice`

Uploads file, processes through complete pipeline, returns HTTP 200 OK.

**Process Flow:**
1. Auto-assigns numeric ID (1, 2, 3, ...)
2. Saves file as `{id}.{ext}` in `data/input/`
3. Extracts text → `data/ocr_output/{id}_data.txt`
4. Maps to JSON → `data/json_output/{id}_data.json`
5. Calculates confidence score → stores in database

**Request:**
```bash
curl -X POST "http://localhost:8000/api/uploadInvoice" \
  -F "file=@invoice.pdf"
```

**Response (200 OK):**
```json
{
  "message": "Processing completed successfully",
  "file_id": 1
}
```

---

### 2. Get Invoice Data
**GET** `/api/getInvoiceData/{file_id}`

Retrieves processed JSON data by file ID.

**Request:**
```bash
curl "http://localhost:8000/api/getInvoiceData/1"
```

**Response (200 OK):**
```json
{
  "company_details": {
    "company_name": "ABC Corp"
  },
  "invoice_info": {
    "invoice_date": "2024-01-15",
    ...
  },
  ...
}
```

---

### 3. Submit Data
**PUT** `/api/SubmitData/{file_id}`

Updates JSON file with new data.

**Request:**
```bash
curl -X PUT "http://localhost:8000/api/SubmitData/1" \
  -H "Content-Type: application/json" \
  -d '{
    "company_details": {
      "company_name": "Updated Corp"
    },
    ...
  }'
```

**Response (200 OK):**
```json
{
  "message": "JSON updated successfully"
}
```

---

## File Naming System

### Auto-Incrementing Numeric IDs

Files are automatically named with sequential numbers:
- First upload: `1.pdf` → `1_data.txt` → `1_data.json`
- Second upload: `2.png` → `2_data.txt` → `2_data.json`
- Third upload: `3.jpg` → `3_data.txt` → `3_data.json`

The counter is stored in `data/.file_counter` and increments with each upload.

### File Locations

| Stage | Location | Example |
|-------|----------|---------|
| Input Image | `data/input/` | `1.pdf` |
| OCR Output | `data/ocr_output/` | `1_data.txt` |
| JSON Output | `data/json_output/` | `1_data.json` |
| Database | PostgreSQL | ID=1, score=85.5 |

---

## Complete Workflow Example

### 1. Upload and Process
```bash
curl -X POST "http://localhost:8000/api/uploadInvoice" \
  -F "file=@invoice.pdf"
```

Returns: `{"message": "Processing completed successfully", "file_id": 1}`

### 2. Get Processed JSON
```bash
curl "http://localhost:8000/api/getInvoiceData/1"
```

Returns: Full JSON data

### 3. Edit JSON (if needed)
```bash
curl -X PUT "http://localhost:8000/api/SubmitData/1" \
  -H "Content-Type: application/json" \
  -d @updated_data.json
```

Returns: `{"message": "JSON updated successfully"}`

---

## Error Responses

| Status Code | Meaning |
|-------------|---------|
| 200 | Success |
| 404 | File not found |
| 500 | Processing error |

---

## Frontend Integration

### JavaScript/TypeScript Example

```javascript
// 1. Upload and process file
async function uploadInvoice(file) {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await fetch('http://localhost:8000/api/uploadInvoice', {
    method: 'POST',
    body: formData
  });
  
  const result = await response.json();
  return result.file_id;  // Returns numeric ID
}

// 2. Get JSON data
async function getInvoiceData(fileId) {
  const response = await fetch(`http://localhost:8000/api/getInvoiceData/${fileId}`);
  return await response.json();
}

// 3. Update JSON data
async function updateInvoiceData(fileId, updatedData) {
  const response = await fetch(`http://localhost:8000/api/SubmitData/${fileId}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(updatedData)
  });
  
  return await response.json();
}
```

---

## Notes

- **No Code Changes**: Existing files (`image_parser.py`, `mapper.py`, `calculate_extraction.py`) are NOT modified
- **Simple IDs**: Files use clean numeric IDs (1, 2, 3) for easy reference
- **Automatic Processing**: API 1 handles the entire pipeline automatically
- **CORS Enabled**: Ready for frontend integration from any origin
