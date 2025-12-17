# OCR System

Invoice processing pipeline with OCR, intelligent mapping, and CRM integration.

## Features

- **Image Parser**: Extract text from invoice images using Ollama vision models
- **Invoice Mapper**: Convert raw text to structured JSON using Llama LLM  
- **CRM Connector**: Automatically sync invoices to Odoo CRM
- **Automated Pipeline**: Complete end-to-end processing

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Settings

Edit `config/settings.py`:
- Ollama URL
- CRM credentials
- Processing options

### 3. Process Invoices

```bash
# Process all images in data/input/
python main.py

# Process specific image
python main.py path/to/invoice.jpg

# Check system status
python main.py --status
```

## Directory Structure

```
ocr-system/
├── config/
│   └── settings.py          # All configuration
├── core/
│   ├── image_parser.py      # OCR extraction
│   ├── mapper.py            # JSON mapping
│   ├── crm_connector.py     # Odoo integration
│   └── main_controller.py   # Pipeline orchestrator
├── data/
│   ├── input/               # Put images here
│   ├── ocr_output/          # Extracted text
│   ├── json_output/         # Mapped JSON
│   └── processed/           # Archived images
├── main.py                  # Entry point
└── requirements.txt
```

## Usage Examples

### Basic Processing
```bash
# Drop images in data/input/
cp invoice1.jpg data/input/
cp invoice2.jpg data/input/

# Run pipeline
python main.py
```

### Individual Components

```python
from core import ImageParser, InvoiceMapper, CRMConnector

# Use OCR only
parser = ImageParser()
text = parser.process_image(Path("invoice.jpg"))

# Use mapper only
mapper = InvoiceMapper()
data = mapper.process_text_file(Path("invoice_data.txt"))

# Use CRM only
crm = CRMConnector()
crm.sync_json_file(Path("invoice.json"))
```

## Configuration

All settings in `config/settings.py`:

- **OCR_CONFIG**: Model, Ollama URL, temperature
- **MAPPER_CONFIG**: Llama model settings
- **CRM_CONFIG**: Odoo connection details
- **PROCESSING_CONFIG**: Auto-archive, auto-sync options

## Pipeline Flow

```
Image → ImageParser → Text File
             ↓
        InvoiceMapper → JSON File
             ↓
       CRMConnector → Odoo CRM
             ↓
        Archive Image
```

## Requirements

- Python 3.8+
- Ollama running locally
- Odoo CRM (optional, for sync feature)

## License

MIT
