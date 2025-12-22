"""
File utilities for invoice JSON management
Handles filename sanitization, uniqueness, and file lookup
"""

import re
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


def sanitize_filename(name: str, max_length: int = 100) -> str:
    """
    Sanitize a string to make it safe for use as a filename
    
    Args:
        name: Original filename or identifier
        max_length: Maximum length for the sanitized filename
        
    Returns:
        Sanitized filename string
    """
    if not name or not name.strip():
        # Return timestamp if empty
        return f"invoice_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Remove or replace problematic characters
    # Replace spaces with underscores
    sanitized = name.strip()
    
    # Replace filesystem-unsafe characters with underscores
    # Windows: < > : " / \ | ? *
    # Unix: /
    unsafe_chars = r'[<>:"/\\|?*\n\r\t]'
    sanitized = re.sub(unsafe_chars, '_', sanitized)
    
    # Remove any leading/trailing dots or spaces (Windows issue)
    sanitized = sanitized.strip('. ')
    
    # Replace multiple consecutive underscores with a single one
    sanitized = re.sub(r'_+', '_', sanitized)
    
    # Truncate if too long (leave room for extension)
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    # Ensure we still have a valid name after all processing
    if not sanitized:
        sanitized = f"invoice_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    return sanitized


def get_unique_filename(directory: Path, base_name: str, extension: str = '.json') -> str:
    """
    Generate a unique filename by appending a counter if file exists
    
    Args:
        directory: Directory where the file will be saved
        base_name: Base filename (without extension)
        extension: File extension (default: .json)
        
    Returns:
        Unique filename with extension
    """
    # Ensure extension starts with a dot
    if not extension.startswith('.'):
        extension = f'.{extension}'
    
    # First try: base name as-is
    filename = f"{base_name}{extension}"
    filepath = directory / filename
    
    if not filepath.exists():
        return filename
    
    # File exists, append counter
    counter = 1
    while True:
        filename = f"{base_name}_{counter}{extension}"
        filepath = directory / filename
        
        if not filepath.exists():
            return filename
        
        counter += 1
        
        # Safety limit to prevent infinite loops
        if counter > 1000:
            # Use timestamp as ultimate fallback
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
            filename = f"{base_name}_{timestamp}{extension}"
            return filename


def find_json_file(identifier: str, json_dir: Path) -> Optional[Path]:
    """
    Find a JSON file by identifier (filename or order_no within the file)
    
    Args:
        identifier: Either a filename (without .json) or an order_no to search for
        json_dir: Directory containing JSON files
        
    Returns:
        Path to the JSON file if found, None otherwise
    """
    # Strategy 1: Try direct filename match
    direct_path = json_dir / f"{identifier}.json"
    if direct_path.exists():
        logger.debug(f"Found JSON file by direct match: {direct_path.name}")
        return direct_path
    
    # Strategy 2: Search within JSON content for matching order_no
    logger.debug(f"Direct match failed, searching JSON content for: {identifier}")
    
    try:
        for json_file in json_dir.glob("*.json"):
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                # Check if order_no matches
                invoice_info = data.get('invoice_info', {})
                order_no = invoice_info.get('order_no', '')
                
                if order_no and str(order_no).strip() == str(identifier).strip():
                    logger.debug(f"Found JSON file by order_no search: {json_file.name}")
                    return json_file
                    
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Error reading {json_file.name}: {e}")
                continue
    
    except Exception as e:
        logger.error(f"Error searching for JSON file: {e}")
    
    logger.debug(f"No JSON file found for identifier: {identifier}")
    return None


def extract_order_number(invoice_data: Dict[str, Any]) -> Optional[str]:
    """
    Extract order number from invoice data with fallback logic
    
    Args:
        invoice_data: Structured invoice data dictionary
        
    Returns:
        Order number string or None if not found
    """
    # Primary: Extract from invoice_info.order_no
    invoice_info = invoice_data.get('invoice_info', {})
    order_no = invoice_info.get('order_no')
    
    if order_no and str(order_no).strip():
        return str(order_no).strip()
    
    # Fallback 1: Try to create from invoice_date + company_name
    invoice_date = invoice_info.get('invoice_date', '')
    company_details = invoice_data.get('company_details', {})
    company_name = company_details.get('company_name', '')
    
    if invoice_date and company_name:
        # Create identifier like "CompanyName_2024-12-22"
        sanitized_company = sanitize_filename(company_name, max_length=30)
        fallback_id = f"{sanitized_company}_{invoice_date}"
        logger.warning(f"order_no missing, using fallback: {fallback_id}")
        return fallback_id
    
    # Fallback 2: Use just the date if available
    if invoice_date:
        fallback_id = f"invoice_{invoice_date}"
        logger.warning(f"order_no and company missing, using date fallback: {fallback_id}")
        return fallback_id
    
    # No usable identifier found
    logger.warning("No order_no, invoice_date, or company_name found in invoice data")
    return None
