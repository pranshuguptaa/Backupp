"""
Image Parser - OCR extraction from invoices
Consolidates OCR functionality using Ollama
"""

import logging
import time
from pathlib import Path
from typing import Optional
import requests
import base64
from PIL import Image
import io

from config.settings import OCR_CONFIG, OCR_OUTPUT_DIR

logger = logging.getLogger(__name__)


class ImageParser:
    """
    Extracts text from invoice images using Ollama vision models
    """
    
    def __init__(self, model_name: str = None, ollama_url: str = None):
        """
        Initialize Image Parser
        
        Args:
            model_name: Ollama model name (default from config)
            ollama_url: Ollama API URL (default from config)
        """
        self.model_name = model_name or OCR_CONFIG["model_name"]
        self.ollama_url = ollama_url or OCR_CONFIG["ollama_url"]
        self.temperature = OCR_CONFIG["temperature"]
        self.max_retries = OCR_CONFIG["max_retries"]
        
        logger.info(f"ImageParser initialized with model: {self.model_name}")
    
    def _encode_image(self, image_path: Path) -> str:
        """Encode image to base64"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def _validate_image(self, image_path: Path) -> bool:
        """Validate image file"""
        if not image_path.exists():
            logger.error(f"Image not found: {image_path}")
            return False
        
        try:
            with Image.open(image_path) as img:
                img.verify()
            return True
        except Exception as e:
            logger.error(f"Invalid image {image_path}: {e}")
            return False
    
    def extract_text(self, image_path: Path) -> Optional[str]:
        """
        Extract text from invoice image
        
        Args:
            image_path: Path to image file
            
        Returns:
            Extracted text or None if failed
        """
        if not self._validate_image(image_path):
            return None
        
        try:
            # Encode image
            image_base64 = self._encode_image(image_path)
            
            # Prepare Ollama request
            payload = {
                "model": self.model_name,
                "prompt": "Extract all text from this invoice image. Include all visible text, numbers, dates, and details. Return only the extracted text without any additional commentary.",
                "images": [image_base64],
                "temperature": self.temperature,
                "stream": False
            }
            
            # Call Ollama API
            logger.info(f"Extracting text from {image_path.name}...")
            start_time = time.time()
            
            for attempt in range(self.max_retries):
                try:
                    response = requests.post(
                        f"{self.ollama_url}/api/generate",
                        json=payload,
                        timeout=300  # Increased for CPU-based processing
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        extracted_text = result.get("response", "").strip()
                        
                        duration = time.time() - start_time
                        logger.info(f"✓ Text extracted in {duration:.2f}s")
                        
                        return extracted_text
                    else:
                        logger.warning(f"Attempt {attempt + 1} failed: {response.status_code}")
                
                except requests.exceptions.RequestException as e:
                    logger.warning(f"Attempt {attempt + 1} failed: {e}")
                    if attempt < self.max_retries - 1:
                        time.sleep(2)
            
            logger.error(f"Failed to extract text after {self.max_retries} attempts")
            return None
            
        except Exception as e:
            logger.error(f"Error extracting text: {e}")
            return None
    
    def process_image(self, image_path: Path, save_output: bool = True) -> Optional[str]:
        """
        Process image and optionally save extracted text
        
        Args:
            image_path: Path to image
            save_output: Whether to save text to file
            
        Returns:
            Extracted text or None
        """
        text = self.extract_text(image_path)
        
        if text and save_output:
            # Save to output directory
            output_filename = f"{image_path.stem}_data.txt"
            output_path = OCR_OUTPUT_DIR / output_filename
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text)
            
            logger.info(f"✓ Saved OCR output to {output_filename}")
        
        return text
    
    def batch_process(self, image_dir: Path) -> dict:
        """
        Process all images in a directory
        
        Args:
            image_dir: Directory containing images
            
        Returns:
            Dictionary with processing results
        """
        image_extensions = {'.jpg', '.jpeg', '.png', '.pdf', '.tiff', '.bmp'}
        image_files = [
            f for f in image_dir.iterdir() 
            if f.is_file() and f.suffix.lower() in image_extensions
        ]
        
        if not image_files:
            logger.warning(f"No images found in {image_dir}")
            return {"total": 0, "successful": 0, "failed": 0}
        
        logger.info(f"Found {len(image_files)} images to process")
        
        results = {"total": len(image_files), "successful": 0, "failed": 0, "details": []}
        
        for image_path in image_files:
            try:
                text = self.process_image(image_path)
                
                if text:
                    results["successful"] += 1
                    results["details"].append({
                        "file": image_path.name,
                        "status": "success",
                        "output": f"{image_path.stem}_data.txt"
                    })
                else:
                    results["failed"] += 1
                    results["details"].append({
                        "file": image_path.name,
                        "status": "failed",
                        "error": "No text extracted"
                    })
            
            except Exception as e:
                results["failed"] += 1
                results["details"].append({
                    "file": image_path.name,
                    "status": "failed",
                    "error": str(e)
                })
                logger.error(f"Error processing {image_path.name}: {e}")
        
        logger.info(f"Batch complete: {results['successful']}/{results['total']} successful")
        return results


# CLI usage
if __name__ == "__main__":
    import sys
    from config.settings import INPUT_DIR
    
    parser = ImageParser()
    
    if len(sys.argv) > 1:
        # Process specific file
        image_path = Path(sys.argv[1])
        text = parser.process_image(image_path)
        if text:
            print(f"Extracted {len(text)} characters")
    else:
        # Batch process
        results = parser.batch_process(INPUT_DIR)
        print(f"\nResults: {results['successful']}/{results['total']} successful")
