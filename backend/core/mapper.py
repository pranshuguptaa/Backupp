"""
Invoice Mapper - Maps raw OCR text to structured JSON
Uses Ollama + Llama for intelligent field extraction
"""

import json
import logging
import requests
from typing import Dict, Any, Optional
from pathlib import Path

from config.settings import MAPPER_CONFIG, JSON_OUTPUT_DIR
from utils.file_utils import sanitize_filename, get_unique_filename, extract_order_number

logger = logging.getLogger(__name__)


class InvoiceMapper:
    """
    Maps raw invoice text to structured JSON using Llama LLM
    """
    
    def __init__(self, model_name: str = None):
        """
        Initialize Invoice Mapper
        
        Args:
            model_name: Ollama model name (default from config)
        """
        self.model_name = model_name or MAPPER_CONFIG["model_name"]
        self.ollama_url = MAPPER_CONFIG["ollama_url"]
        self.temperature = MAPPER_CONFIG["temperature"]
        
        # Load schema from invoice_schema.json
        schema_path = Path(__file__).parent.parent / "invoice_schema.json"
        with open(schema_path, 'r') as f:
            self.schema = json.load(f)
        
        logger.info(f"InvoiceMapper initialized with model: {self.model_name}")
    
    def _repair_json(self, json_str: str) -> str:
        """Attempt to repair common JSON formatting issues"""
        import re
        
        # Remove any trailing commas before closing brackets/braces
        json_str = re.sub(r',(\s*[}\]])', r'\1', json_str)
        
        # Ensure proper closure - count opening and closing braces
        open_braces = json_str.count('{')
        close_braces = json_str.count('}')
        if open_braces > close_braces:
            json_str += '}' * (open_braces - close_braces)
        
        # Ensure proper closure - count opening and closing brackets
        open_brackets = json_str.count('[')
        close_brackets = json_str.count(']')
        if open_brackets > close_brackets:
            json_str += ']' * (open_brackets - close_brackets)
        
        return json_str
    
    def _build_prompt(self, raw_text: str) -> str:
        """Build prompt for Llama using the loaded schema"""
        # Convert schema to pretty JSON string for prompt
        schema_str = json.dumps(self.schema, indent=2)
        
        return f"""You are an expert invoice data extractor. Extract structured information from this invoice text.

Invoice Text:
{raw_text}

--------------------------------------------------------------------------------
CRITICAL EXTRACTION RULES (Read Carefully):
1. **INTELLIGENT HEADER INFERENCE**: Text extraction often loses table headers. You must INFER them.
   - Example input: "1  Drill Machine  2  500.00" -> This is a line item (Sr No, Item, Qty, Amount).
   - Example input: "Tools Corp  GSTIN: 24ABC..." -> This is Vendor Details.

2. **HANDLE MERGED/NOISY TEXT**:
   - OCR often merges columns (e.g. "3,805.00%618490" or "500.00100.00"). You must SPLIT these intelligently.
   - Example: "3,805.00%618490" -> This is likely "3,805.00" (Amount) and "618490" (Something else).
   - Example: "Total 4,490.00" -> Extract "4490.00" as number.

3. **FIELD MAPPING IMPLICATIONS**:
   - "Invoice No", "Bill No", "Memo No" -> map to `order_no`
   - "Party Name", "M/s..." -> map to `buyer_name` (if it looks like the customer)
   - "Total", "Grand Total", "Net Amount" -> map to `financials.total_bill`

4. **DATA TYPE ENFORCEMENT**:
   - **Amounts/Qty**: MUST be numbers. Remove 'Rs', '$', ',', spaces. (e.g. "1,200.00" -> 1200.00)
   - **Dates**: Convert to YYYY-MM-DD. (e.g. "25/12/2023" -> "2023-12-25")
   - **Strings**: Fix capitalization (e.g. "invoice" -> "Invoice").

--------------------------------------------------------------------------------
FEW-SHOT EXAMPLES (How to handle bad data):

[Example 1 - Merged Columns]
Input: "1 Hammer 2 50.00100.00"
Output Line Item: {{ "product_name": "Hammer", "quantity": 2, "total_value": 100.00 }}

[Example 2 - Floating Tax Info]
Input: "Taxable 500.00  CGST 9% 45.00  SGST 9% 45.00"
Output Financials: {{ "tax_details": {{ "cgst": 45.00, "sgst": 45.00 }} }}

--------------------------------------------------------------------------------
REQUIRED JSON STRUCTURE:
{schema_str}

FINAL CHECKLIST:
1. Return ONLY valid parseable JSON.
2. NO Markdown (do not use ```json).
3. NO Trailing commas.
4. Use `null` for missing fields.
5. All keys must match the schema exactly.

JSON OUTPUT:"""
    
    def map_text_to_json(self, raw_text: str, max_retries: int = 2) -> Optional[Dict[str, Any]]:
        """
        Map raw OCR text to structure JSON with retry logic
        
        Args:
            raw_text: Raw invoice text from OCR
            max_retries: Maximum number of retry attempts
            
        Returns:
            Structured invoice data as dictionary
        """
        for attempt in range(max_retries + 1):
            try:
                prompt = self._build_prompt(raw_text)
                
                # Call Ollama API with increased token limit
                payload = {
                    "model": self.model_name,
                    "prompt": prompt,
                    "temperature": self.temperature,
                    "stream": False,
                    "options": {
                        "num_predict": 6000,  # Optimized for speed while handling large invoices
                        "num_ctx": 6000       # Match context window
                    }
                }
                
                if attempt > 0:
                    logger.info(f"Retry attempt {attempt}/{max_retries}...")
                else:
                    logger.info("Mapping text with Llama...")
                
                response = requests.post(
                    f"{self.ollama_url}/api/generate",
                    json=payload,
                    timeout=180  # Increased timeout for larger responses
                )
                
                if response.status_code != 200:
                    logger.error(f"Ollama API error: {response.status_code}")
                    if attempt < max_retries:
                        continue
                    return None
                
                result = response.json()
                result_text = result.get("response", "").strip()
                
                # Extract JSON from response (handle markdown code blocks)
                if '```json' in result_text:
                    result_text = result_text.split('```json')[1].split('```')[0].strip()
                elif '```' in result_text:
                    result_text = result_text.split('```')[1].split('```')[0].strip()
                
                # Try to repair common JSON issues
                result_text = self._repair_json(result_text)
                
                # Attempt to parse JSON
                structured_data = json.loads(result_text)
                
                logger.info("✓ Mapping successful")
                return structured_data
            
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON (attempt {attempt + 1}/{max_retries + 1}): {e}")
                
                # Log more details for debugging
                if 'result_text' in locals():
                    logger.error(f"Problematic JSON at line {e.lineno}, column {e.colno}")
                    # Show the area around the error
                    lines = result_text.split('\n')
                    if e.lineno <= len(lines):
                        error_line = lines[e.lineno - 1]
                        logger.error(f"Error line: {error_line}")
                        if e.lineno > 1:
                            logger.error(f"Previous line: {lines[e.lineno - 2]}")
                
                # If this is the last attempt, give up
                if attempt >= max_retries:
                    logger.error(f"All retry attempts exhausted. Response length: {len(result_text) if 'result_text' in locals() else 0}")
                    # Save failed response for debugging
                    if 'result_text' in locals():
                        # Use a sanitized version of raw_text for filename if it's too long
                        debug_filename_stem = Path(raw_text[:50].replace('\n', '_').replace('/', '_').replace('\\', '_')).stem
                        debug_path = JSON_OUTPUT_DIR / f"failed_parse_{debug_filename_stem}.txt"
                        with open(debug_path, 'w') as f:
                            f.write(result_text)
                        logger.error(f"Failed response saved to: {debug_path}")
                    return None
                
                # Otherwise, retry with slightly higher temperature for variation
                self.temperature = min(0.3, self.temperature + 0.05)
                continue
            
            except Exception as e:
                logger.error(f"Mapping failed: {e}")
                if attempt >= max_retries:
                    return None
                continue
        
        return None
    
    def process_text_file(self, text_path: Path, save_output: bool = True) -> Optional[Dict]:
        """
        Process text file and map to JSON
        
        Args:
            text_path: Path to OCR text file
            save_output: Whether to save JSON output
            
        Returns:
            Structured data or None
        """
        try:
            # Read text file
            with open(text_path, 'r', encoding='utf-8') as f:
                raw_text = f.read()
            
            logger.info(f"Processing: {text_path.name}")
            
            # Map to JSON
            structured_data = self.map_text_to_json(raw_text)
            
            if not structured_data:
                return None
            
            if save_output:
                # Extract order number from the mapped data
                order_no = extract_order_number(structured_data)
                
                # Generate filename based on order number or fallback
                if order_no:
                    # Sanitize the order number for use as filename
                    base_filename = sanitize_filename(order_no)
                    logger.info(f"Using order number as filename: {base_filename}")
                else:
                    # Ultimate fallback: use the original numeric ID from text filename
                    base_filename = text_path.stem.replace('_data', '')
                    logger.warning(f"No order number found, using fallback filename: {base_filename}")
                
                # Ensure filename is unique
                output_filename = get_unique_filename(JSON_OUTPUT_DIR, base_filename, '.json')
                output_path = JSON_OUTPUT_DIR / output_filename
                
                # Save JSON file
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(structured_data, f, indent=2, ensure_ascii=False)
                
                logger.info(f"✓ Saved to {output_filename}")
            
            return structured_data
        
        except Exception as e:
            logger.error(f"Error processing {text_path.name}: {e}")
            return None
    
    def batch_process(self, text_dir: Path) -> dict:
        """
        Process all text files in directory
        
        Args:
            text_dir: Directory containing OCR text files
            
        Returns:
            Processing results summary
        """
        text_files = list(text_dir.glob("*.txt"))
        
        if not text_files:
            logger.warning(f"No text files found in {text_dir}")
            return {"total": 0, "successful": 0, "failed": 0}
        
        logger.info(f"Found {len(text_files)} text files to process")
        
        results = {"total": len(text_files), "successful": 0, "failed": 0, "details": []}
        
        for text_path in text_files:
            try:
                data = self.process_text_file(text_path)
                
                if data:
                    results["successful"] += 1
                    results["details"].append({
                        "file": text_path.name,
                        "status": "success",
                        "invoice_number": data.get("invoice_number", "Unknown")
                    })
                else:
                    results["failed"] += 1
                    results["details"].append({
                        "file": text_path.name,
                        "status": "failed"
                    })
            
            except Exception as e:
                results["failed"] += 1
                results["details"].append({
                    "file": text_path.name,
                    "status": "failed",
                    "error": str(e)
                })
        
        logger.info(f"Batch complete: {results['successful']}/{results['total']} successful")
        return results


# CLI usage
if __name__ == "__main__":
    import sys
    from config.settings import OCR_OUTPUT_DIR
    
    mapper = InvoiceMapper()
    
    if len(sys.argv) > 1:
        # Process specific file
        text_path = Path(sys.argv[1])
        data = mapper.process_text_file(text_path)
        if data:
            print(f"✓ Mapped invoice: {data.get('invoice_number')}")
    else:
        # Batch process
        results = mapper.batch_process(OCR_OUTPUT_DIR)
        print(f"\nResults: {results['successful']}/{results['total']} successful")
