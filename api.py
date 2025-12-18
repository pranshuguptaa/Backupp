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
from report_db.calculate_extraction import setup_database, process_files
from report_db.generate_pdf_report import generate_pdf_report
from config.settings import INPUT_DIR, OCR_OUTPUT_DIR, JSON_OUTPUT_DIR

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

# Counter file to track the next ID
COUNTER_FILE = Path(__file__).parent / "data" / ".file_counter"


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
    3. Map to JSON structure
    4. Calculate confidence score
    5. Store in database
    
    Returns:
        HTTP 200 OK with file ID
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
            cur = conn.cursor()
            json_file_path = str((JSON_OUTPUT_DIR / f"{file_id}.json").resolve())
            cur.execute("SELECT score FROM json_confidence_scores WHERE file_path = %s", (json_file_path,))
            result = cur.fetchone()
            confidence_score = float(result[0]) if result else 0.0
            logger.info(f"Retrieved confidence score: {confidence_score}%")
            
            # Generate PDF report
            report_path = generate_pdf_report()
            if report_path:
                logger.info(f"✓ PDF report generated: {report_path}")
        except Exception as e:
            logger.error(f"Error in score calculation: {e}")
            confidence_score = 0.0
            conn.close()
        
        logger.info(f"Pipeline completed for file ID: {file_id}")
        
        # Return HTTP 200 OK with file ID and confidence score
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "message": "Processing completed successfully",
                "file_id": file_id,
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
async def get_json(file_id: int):
    """
    API 2: Get JSON file by ID
    
    Args:
        file_id: Numeric ID of the file
    
    Returns:
        JSON data from the processed file
    """
    try:
        # Construct JSON filename
        json_filename = f"{file_id}.json"
        json_path = JSON_OUTPUT_DIR / json_filename
        
        if not json_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"JSON file not found for ID: {file_id}"
            )
        
        # Read JSON file
        async with aiofiles.open(json_path, 'r', encoding='utf-8') as f:
            json_content = await f.read()
            data = json.loads(json_content)
        
        logger.info(f"Retrieved JSON for file ID: {file_id}")
        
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
async def edit_json(file_id: int, updated_data: dict = Body(...)):
    """
    API 3: Edit JSON file
    
    Args:
        file_id: Numeric ID of the file
        updated_data: Updated JSON data
    
    Returns:
        HTTP 200 OK
    """
    try:
        # Construct JSON filename
        json_filename = f"{file_id}.json"
        json_path = JSON_OUTPUT_DIR / json_filename
        
        if not json_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"JSON file not found for ID: {file_id}"
            )
        
        # Write updated JSON
        async with aiofiles.open(json_path, 'w', encoding='utf-8') as f:
            await f.write(json.dumps(updated_data, indent=2, ensure_ascii=False))
        
        logger.info(f"Updated JSON for file ID: {file_id}")
        
        # Return HTTP 200 OK
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "JSON updated successfully"}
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
