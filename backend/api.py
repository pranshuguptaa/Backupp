"""
FastAPI Application for OCR Invoice Processing
Three endpoints: Upload & Process, Get JSON, Edit JSON
"""

import json
import logging
import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, UploadFile, HTTPException, status, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import aiofiles

from core.image_parser import ImageParser
from core.mapper import InvoiceMapper
from core.crm_connector import CRMConnector
from report_db.calculate_extraction import setup_database, process_files
from report_db.generate_pdf_report import generate_pdf_report
from config.settings import INPUT_DIR, OCR_OUTPUT_DIR, JSON_OUTPUT_DIR, DATA_DIR, PROCESSING_CONFIG
from utils.file_utils import sanitize_filename, get_unique_filename, find_json_file, extract_order_number

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="OCR Invoice Processing API",
    description="API for processing invoice images with auto-incrementing numeric IDs",
    version="2.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize processing components
image_parser = ImageParser()
invoice_mapper = InvoiceMapper()
crm_connector = CRMConnector() if PROCESSING_CONFIG["auto_sync_crm"] else None

# Counter file to track the next ID
COUNTER_FILE = DATA_DIR / ".file_counter"


def get_next_file_id() -> int:
    """
    Get the next auto-incrementing file ID
    
    Returns:
        Next available file ID
    """
    COUNTER_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    if not COUNTER_FILE.exists():
        # Initialize counter
        with open(COUNTER_FILE, 'w') as f:
            f.write('1')
        return 1
    
    # Read current counter
    with open(COUNTER_FILE, 'r') as f:
        current_id = int(f.read().strip())
    
    # Increment and save
    next_id = current_id + 1
    with open(COUNTER_FILE, 'w') as f:
        f.write(str(next_id))
    
    return current_id


@app.post("/api/upload-process")
async def upload_and_process(file: UploadFile = File(...)):
    """
    API 1: Upload file, process through pipeline, store results
    
    Process:
    1. Save file with auto-incrementing numeric name
    2. Extract text via OCR
    3. Map to JSON structure (saved with invoice/order number as filename)
    4. Calculate confidence score
    5. Store in database
    
    Returns:
        HTTP 200 OK with file ID and invoice number
    """
    try:
        # Get next file ID
        file_id = get_next_file_id()
        
        # Get file extension from uploaded file
        original_ext = Path(file.filename).suffix.lower()
        if not original_ext:
            original_ext = '.png'  # Default extension
        
        # Create filename: just the number with extension (e.g., "1.png", "2.pdf")
        filename = f"{file_id}{original_ext}"
        file_path = INPUT_DIR / filename
        
        logger.info(f"Processing new file with ID: {file_id}")
        
        # Save uploaded file
        content = await file.read()
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
        
        logger.info(f"File saved: {filename}")
        
        # Step 1: OCR - Extract text
        logger.info("Step 1/3: OCR extraction...")
        extracted_text = image_parser.process_image(file_path, save_output=True)
        
        if not extracted_text:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="OCR extraction failed"
            )
        
        logger.info(f"✓ OCR complete")
        
        # Step 2: Mapping - Convert to JSON
        logger.info("Step 2/3: JSON mapping...")
        text_filename = f"{file_id}_data.txt"
        text_path = OCR_OUTPUT_DIR / text_filename
        
        mapped_data = invoice_mapper.process_text_file(text_path, save_output=True)
        
        if not mapped_data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="JSON mapping failed"
            )
        
        logger.info("✓ Mapping complete")
        
        # Extract invoice number from mapped data
        invoice_number = extract_order_number(mapped_data)
        if invoice_number:
            sanitized_invoice = sanitize_filename(invoice_number)
            logger.info(f"Invoice number: {invoice_number} (filename: {sanitized_invoice})")
        else:
            sanitized_invoice = str(file_id)
            logger.warning(f"No invoice number found, using file_id: {file_id}")
        
        # Step 3: Calculate confidence score and store in database
        logger.info("Step 3/3: Calculating confidence score...")
        
        conn = setup_database()
        if not conn:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Database connection failed"
            )
        
        
        confidence_score = 0.0
        try:
            # Process the JSON file - this calculates, stores, and COMMITS the score
            process_files(conn, input_folder=JSON_OUTPUT_DIR)
            logger.info("✓ Score calculated and stored in database")
            
            # NOW retrieve the score that was just committed
            # Find the actual JSON file that was created (using invoice number)
            json_file = find_json_file(sanitized_invoice, JSON_OUTPUT_DIR)
            if json_file:
                json_file_path = str(json_file.resolve())
                cur = conn.cursor()
                cur.execute("SELECT score FROM json_confidence_scores WHERE file_path = %s", (json_file_path,))
                result = cur.fetchone()
                confidence_score = float(result[0]) if result else 0.0
                logger.info(f"Retrieved confidence score: {confidence_score}%")
            else:
                logger.warning(f"JSON file not found for invoice: {sanitized_invoice}")
            
            # Generate PDF report
            report_path = generate_pdf_report()
            if report_path:
                logger.info(f"✓ PDF report generated: {report_path}")
        except Exception as e:
            logger.error(f"Error in score calculation: {e}")
            confidence_score = 0.0
            if 'conn' in locals() and conn:
                conn.close()

        # Step 4: Sync to CRM
        crm_status = "Skipped"
        if crm_connector and crm_connector.connected:
            logger.info("Step 4/4: Syncing to CRM...")
            
            # Find the JSON file using the invoice number or filename
            json_file = find_json_file(sanitized_invoice, JSON_OUTPUT_DIR)
            
            if json_file:
                sync_result = crm_connector.sync_json_file(json_file)
                
                if sync_result.get('success'):
                    crm_status = "Success"
                    logger.info(f"✓ Synced to CRM (Partner ID: {sync_result.get('partner_id')})")
                else:
                    crm_status = "Failed"
                    logger.warning("✗ CRM sync failed")
            else:
                logger.warning(f"✗ JSON file not found for CRM sync: {sanitized_invoice}")
        
        logger.info(f"Pipeline completed for file ID: {file_id}")
        
        # Return HTTP 200 OK with file ID, invoice number, and confidence score
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "Processing completed successfully",
                "file_id": file_id,
                "invoice_number": invoice_number if invoice_number else str(file_id),
                "filename": sanitized_invoice,
                "confidence_score": confidence_score
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in upload-process: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Processing error: {str(e)}"
        )


@app.get("/api/get-json/{file_id}")
async def get_json(file_id: str):
    """
    API 2: Get JSON file by ID or invoice number
    
    Args:
        file_id: Numeric ID or invoice/order number
    
    Returns:
        JSON data from the processed file
    """
    try:
        # Try to find the JSON file (supports both numeric IDs and invoice numbers)
        json_file = find_json_file(file_id, JSON_OUTPUT_DIR)
        
        if not json_file:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"JSON file not found for identifier: {file_id}"
            )
        
        # Read JSON file
        async with aiofiles.open(json_file, 'r', encoding='utf-8') as f:
            json_content = await f.read()
            data = json.loads(json_content)
        
        logger.info(f"Retrieved JSON for identifier: {file_id} (file: {json_file.name})")
        
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=data
        )
    
    except HTTPException:
        raise
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in file {file_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Invalid JSON format in file"
        )
    except Exception as e:
        logger.error(f"Error retrieving JSON for ID {file_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving JSON: {str(e)}"
        )


@app.put("/api/edit-json/{file_id}")
async def edit_json(file_id: str, updated_data: dict = Body(...)):
    """
    API 3: Edit JSON file
    
    Args:
        file_id: Numeric ID or invoice/order number
        updated_data: Updated JSON data
    
    Returns:
        HTTP 200 OK with updated filename
    """
    try:
        # Find the existing JSON file
        json_file = find_json_file(file_id, JSON_OUTPUT_DIR)
        
        if not json_file:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"JSON file not found for identifier: {file_id}"
            )
        
        original_filename = json_file.name
        
        # Extract the new order number from updated data
        new_order_no = extract_order_number(updated_data)
        
        # Determine the new filename
        if new_order_no:
            new_base_filename = sanitize_filename(new_order_no)
        else:
            # Keep the original filename if no order number
            new_base_filename = json_file.stem
        
        # Check if filename should change
        if new_base_filename != json_file.stem:
            # Order number changed, need to rename the file
            new_filename = get_unique_filename(JSON_OUTPUT_DIR, new_base_filename, '.json')
            new_json_path = JSON_OUTPUT_DIR / new_filename
            
            # Write to new file
            async with aiofiles.open(new_json_path, 'w', encoding='utf-8') as f:
                await f.write(json.dumps(updated_data, indent=2, ensure_ascii=False))
            
            # Delete old file
            json_file.unlink()
            
            logger.info(f"Renamed JSON file: {original_filename} → {new_filename}")
            result_filename = new_filename
        else:
            # Same filename, just update content
            async with aiofiles.open(json_file, 'w', encoding='utf-8') as f:
                await f.write(json.dumps(updated_data, indent=2, ensure_ascii=False))
            
            logger.info(f"Updated JSON for identifier: {file_id} (file: {original_filename})")
            result_filename = original_filename
        
        # Return HTTP 200 OK with filename info
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "JSON updated successfully",
                "filename": result_filename,
                "renamed": result_filename != original_filename
            }
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error editing JSON for ID {file_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating JSON: {str(e)}"
        )


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "OCR Invoice Processing API",
        "version": "2.0.0",
        "endpoints": {
            "upload_process": "POST /api/upload-process",
            "get_json": "GET /api/get-json/{file_id}",
            "edit_json": "PUT /api/edit-json/{file_id}",
            "docs": "/docs"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
