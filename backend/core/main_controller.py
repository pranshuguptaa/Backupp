"""
Main Controller - Orchestrates the entire invoice processing pipeline
OCR → Mapper → CRM
"""

import logging
from pathlib import Path
from typing import Dict, List
import shutil
import sys

from .image_parser import ImageParser
from .mapper import InvoiceMapper
from .crm_connector import CRMConnector
from config.settings import (
    INPUT_DIR, OCR_OUTPUT_DIR, JSON_OUTPUT_DIR, PROCESSED_DIR,
    PROCESSING_CONFIG, LOGGING_CONFIG
)
from utils.file_utils import sanitize_filename, find_json_file, extract_order_number

# Import report_db for confidence scoring and PDF generation
sys.path.insert(0, str(Path(__file__).parent.parent))
try:
    from report_db import setup_database, process_files, generate_pdf_report
    REPORT_DB_AVAILABLE = True
except ImportError:
    REPORT_DB_AVAILABLE = False
    logger.warning("report_db module not available - reports will be skipped")

# Setup logging
logging.basicConfig(
    level=getattr(logging, LOGGING_CONFIG["level"]),
    format=LOGGING_CONFIG["format"]
)

logger = logging.getLogger(__name__)


class MainController:
    """
    Main orchestrator for invoice processing pipeline
    """
    
    def __init__(self):
        """Initialize controller with all components"""
        logger.info("Initializing OCR System...")
        
        self.image_parser = ImageParser()
        self.mapper = InvoiceMapper()
        self.crm = CRMConnector() if PROCESSING_CONFIG["auto_sync_crm"] else None
        
        self.auto_archive = PROCESSING_CONFIG["auto_archive"]
        
        logger.info("✓ System initialized")
    
    def process_single_invoice(self, image_path: Path) -> Dict:
        """
        Process single invoice through complete pipeline
        
        Args:
            image_path: Path to invoice image
            
        Returns:
            Processing result dictionary
        """
        logger.info(f"\n{'='*70}")
        logger.info(f"Processing: {image_path.name}")
        logger.info(f"{'='*70}\n")
        
        result = {
            "file": image_path.name,
            "ocr": False,
            "mapper": False,
            "crm": False,
            "order_no": None
        }
        
        try:
            # Step 1: OCR - Extract text
            logger.info("Step 1: Extracting text (OCR)...")
            ocr_text = self.image_parser.process_image(image_path, save_output=True)
            
            if not ocr_text:
                logger.error("✗ OCR failed")
                return result
            
            result["ocr"] = True
            logger.info(f"✓ Extracted {len(ocr_text)} characters")
            
            # Step 2: Mapper - Convert to JSON
            logger.info("Step 2: Mapping to structured JSON...")
            text_filename = f"{image_path.stem}_data.txt"
            text_path = OCR_OUTPUT_DIR / text_filename
            
            invoice_data = self.mapper.process_text_file(text_path, save_output=True)
            
            if not invoice_data:
                logger.error("✗ Mapping failed")
                return result
            
            result["mapper"] = True
            
            # Extract order_no from nested structure
            invoice_info = invoice_data.get("invoice_info", {})
            result["order_no"] = invoice_info.get("order_no", "Unknown")
            
            logger.info(f"✓ Mapped invoice: {result['order_no']}")
            
            # Step 3: CRM - Sync to Odoo
            if self.crm and self.crm.connected:
                logger.info("Step 3: Syncing to CRM...")
                
                # Find the JSON file using the order number
                order_no = result['order_no']
                if order_no and order_no != "Unknown":
                    sanitized_order = sanitize_filename(order_no)
                    json_file = find_json_file(sanitized_order, JSON_OUTPUT_DIR)
                else:
                    # Fallback to numeric ID
                    json_file = find_json_file(image_path.stem, JSON_OUTPUT_DIR)
                
                if json_file:
                    sync_result = self.crm.sync_json_file(json_file)
                    
                    if sync_result.get('success'):
                        result["crm"] = True
                        logger.info(f"✓ Synced to CRM (Partner ID: {sync_result.get('partner_id')})")
                    else:
                        logger.warning("✗ CRM sync failed")
                else:
                    logger.warning(f"✗ JSON file not found for CRM sync: {order_no}")
            else:
                logger.info("Step 3: CRM sync skipped (disabled or not connected)")
            
            # Step 4: Archive image
            if self.auto_archive:
                archive_path = PROCESSED_DIR / image_path.name
                shutil.move(str(image_path), str(archive_path))
                logger.info(f"✓ Archived to {PROCESSED_DIR.name}/")
            
            logger.info(f"\n{'='*70}")
            logger.info(f"✓ COMPLETE: {image_path.name}")
            logger.info(f"{'='*70}\n")
            
            return result
        
        except Exception as e:
            logger.error(f"✗ Error processing {image_path.name}: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return result
    
    
    def process_all_invoices(self) -> Dict:
        """
        Process all invoices in input directory
        
        Returns:
            Processing results summary
        """
        # Find all image files
        image_extensions = {'.jpg', '.jpeg', '.png', '.pdf', '.tiff', '.bmp'}
        image_files = [
            f for f in INPUT_DIR.iterdir()
            if f.is_file() and f.suffix.lower() in image_extensions
        ]
        
        if not image_files:
            logger.warning(f"No images found in {INPUT_DIR}")
            return {"total": 0, "successful": 0, "failed": 0}
        
        logger.info(f"\n{'='*70}")
        logger.info(f"BATCH PROCESSING: {len(image_files)} invoices")
        logger.info(f"{'='*70}\n")
        
        results = {
            "total": len(image_files),
            "successful": 0,
            "failed": 0,
            "details": []
        }
        
        for image_path in image_files:
            result = self.process_single_invoice(image_path)
            
            # Count as successful if at least OCR and Mapper worked
            if result["ocr"] and result["mapper"]:
                results["successful"] += 1
            else:
                results["failed"] += 1
            
            results["details"].append(result)
        
        # Print summary
        logger.info(f"\n{'='*70}")
        logger.info("BATCH PROCESSING SUMMARY")
        logger.info(f"{'='*70}\n")
        logger.info(f"Total: {results['total']}")
        logger.info(f"✓ Successful: {results['successful']}")
        logger.info(f"✗ Failed: {results['failed']}")
        
        # Show order numbers
        if results["successful"] > 0:
            logger.info("\nProcessed Invoices:")
            for detail in results["details"]:
                if detail["mapper"]:
                    status = "✓"
                    crm_status = " [CRM✓]" if detail.get("crm") else ""
                    logger.info(f"  {status} {detail['order_no']}{crm_status}")
        
        logger.info(f"\n{'='*70}\n")
        
        # Step 5: Generate Confidence Report (after batch processing)
        if results["successful"] > 0 and REPORT_DB_AVAILABLE:
            try:
                logger.info(f"\n{'='*70}")
                logger.info("GENERATING CONFIDENCE REPORT")
                logger.info(f"{'='*70}\n")
                
                # Calculate confidence scores
                logger.info("Calculating confidence scores...")
                conn = setup_database()
                if conn:
                    process_files(conn)
                    conn.close()
                    logger.info("✓ Confidence scores calculated")
                    
                    # Generate PDF report
                    logger.info("Generating PDF report...")
                    pdf_path = generate_pdf_report()
                    if pdf_path:
                        logger.info(f"✓ PDF report saved: {pdf_path}")
                        results["report_pdf"] = pdf_path
                    else:
                        logger.warning("✗ PDF generation failed")
                else:
                    logger.warning("✗ Database connection failed - report skipped")
                    
                logger.info(f"\n{'='*70}\n")
            except Exception as e:
                logger.warning(f"Report generation failed: {e}")
                # Don't fail the entire batch if reporting fails
        
        return results

    
    def get_status(self) -> Dict:
        """
        Get current system status
        
        Returns:
            Status dictionary
        """
        return {
            "components": {
                "image_parser": "✓ Ready",
                "mapper": "✓ Ready",
                "crm": "✓ Connected" if (self.crm and self.crm.connected) else "✗ Disabled/Not Connected"
            },
            "directories": {
                "input": str(INPUT_DIR),
                "ocr_output": str(OCR_OUTPUT_DIR),
                "json_output": str(JSON_OUTPUT_DIR),
                "processed": str(PROCESSED_DIR)
            },
            "config": {
                "auto_archive": self.auto_archive,
                "auto_sync_crm": PROCESSING_CONFIG["auto_sync_crm"]
            }
        }


# CLI usage
if __name__ == "__main__":
    import sys
    
    controller = MainController()
    
    if len(sys.argv) > 1:
        # Process specific file
        image_path = Path(sys.argv[1])
        result = controller.process_single_invoice(image_path)
        print(f"\nResult: {result}")
    else:
        # Process all files in input directory
        results = controller.process_all_invoices()
        print(f"\nProcessed: {results['successful']}/{results['total']} invoices")
