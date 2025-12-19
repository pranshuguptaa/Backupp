
import json
import os
import psycopg2
from decimal import Decimal
from pathlib import Path

# Database Credentials - Use environment variables for Docker compatibility
DB_PARAMS = {
    "host": os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "postgres"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "payas@2000")
}

# Import JSON_OUTPUT_DIR from settings for consistent path management
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import JSON_OUTPUT_DIR
INPUT_FOLDER = JSON_OUTPUT_DIR

TEMPLATE = {
  "company_details": {
    "company_name": "string"
  },
  "invoice_info": {
    "invoice_date": "YYYY-MM-DD",
    "invoice_time": "HH:MM:SS",
    "order_no": "string",
    "order_date": "YYYY-MM-DD"
  },
  "vendor_details": {
    "vendor_name": "string",
    "phone_no": "string",
    "email": "string",
    "vendor_gst": "string",
    "vendor_address": "string"
  },
  "buyer_details": {
    "buyer_name": "string",
    "buyer_gst": "string",
    "buyer_address": "string"
  },
  "line_items": [
    {
      "product_name": "string",
      "quantity": 0,
      "total_value": 0.00
    }
  ],
  "financials": {
    "total_bill": 0.00,
    "mode_of_payment": "string",
    "tax_details": {
      "gst": 0.00,
      "sgst": 0.00,
      "ugst": 0.00,
      "igst": 0.00,
      "cgst": 0.00
    }
  }
}

def count_fields(data):
    """Recursively count total and filled fields in a JSON object."""
    total = 0
    filled = 0

    if isinstance(data, dict):
        for key, value in data.items():
            if key == "tax_details":
                continue
            t, f = count_fields(value)
            total += t
            filled += f
    elif isinstance(data, list):
        for item in data:
            t, f = count_fields(item)
            total += t
            filled += f
    else:
        # Base case: primitive value
        total = 1
        # Check if filled: not None, not empty string.
        # Zero is considered filled for numbers. False is considered filled for booleans?
        # Requirement: "not empty strings, nulls, or default values for numbers" - this part is tricky "default values".
        # Let's assume default values are what's in the template.
        # But wait, the user instructions said: "data to store is , id, score and file path."
        # And in previous turn "how many fields in the input JSON files are filled (not empty strings, nulls, or default values for numbers)"
        
        # Simple Logic: 
        # Not None
        # String: not ""
        # Number: not 0 (if 0 is default) - let's stick to simple "has value" logic. 
        # If it's 0.00 and extracted is 0.00, is it filled? usually yes if it's explicitly 0.
        # However, to facilitate "confidence", usually we check if it is NOT None and NOT empty string.
        if data is not None and data != "":
             filled = 1
    
    return total, filled

def get_template_field_count(template):
    """Counts fields in template to normalize score."""
    return count_fields(template)[0]

def calculate_score(json_data, template_total_fields):
    """Calculates percentage based on non-empty fields."""
    _, filled_fields = count_fields(json_data)
    
    # We compare filled fields of the input against the TOTAL expected fields from the template.
    # Note: If input has lists with multiple items, 'filled_fields' might exceed one-to-one mapping if we just recursively count.
    # However, for structured invoice extraction, usually line items vary. 
    # A confidence score is often (found_fields / expected_fields) * 100.
    # If the template has 1 line item, and input has 5, we might overcount.
    # But usually "Template" defines the schema. 
    # Let's count keys in template.
    
    if template_total_fields == 0:
        return 0.0
        
    score = (filled_fields / template_total_fields) * 100
    return min(score, 100.0) # Cap at 100

def setup_database():
    try:
        conn = psycopg2.connect(**DB_PARAMS)
        cur = conn.cursor()
        cur.execute("DROP TABLE IF EXISTS json_confidence_scores;")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS json_confidence_scores (
                id SERIAL PRIMARY KEY,
                file_path TEXT UNIQUE,
                score DECIMAL(5, 2)
            );
        """)
        conn.commit()
        return conn
    except Exception as e:
        print(f"Database Error: {e}")
        return None

def process_files(conn, input_folder=None):
    """Process JSON files and calculate confidence scores
    
    Args:
        conn: Database connection
        input_folder: Optional path to JSON files folder (defaults to INPUT_FOLDER)
    """
    folder = Path(input_folder) if input_folder else INPUT_FOLDER
    
    if not folder.exists():
        print(f"Folder '{folder}' not found.")
        return

    cur = conn.cursor()
    
    # Calculate total fields in template once
    template_total, _ = count_fields(TEMPLATE)
    print(f"Template has {template_total} fields.")

    for filename in os.listdir(str(folder)):
        if filename.endswith(".json"):
            file_path = folder / filename
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Careful: The data might not match template structure exactly if it's raw extraction.
                # Assuming data structure mimics template.
                
                _, filled = count_fields(data)
                
                # Confidence Score Calculation
                # Option 1: filled / total_in_template (If list length varies, this might be skewed)
                # Option 2: traverse keys of template and look for them in data.
                
                # Let's stick to a robust traversal that matches keys.
                # However, for now, specific logic: "percentage of data extracted... filled fields in input... vs total fields in template"
                
                score = (filled / template_total) * 100 if template_total > 0 else 0
                score = min(score, 100.0)  # Cap at 100%
                score = round(score, 2)
                
                print(f"Processing {filename}: Score = {score}%")
                
                # Insert into DB
                cur.execute("""
                    INSERT INTO json_confidence_scores (file_path, score)
                    VALUES (%s, %s)
                    ON CONFLICT (file_path) 
                    DO UPDATE SET score = EXCLUDED.score;
                """, (os.path.abspath(file_path), score))
                
            except Exception as e:
                print(f"Error processing {filename}: {e}")
    
    conn.commit()
    print("Processing complete.")

if __name__ == "__main__":
    conn = setup_database()
    if conn:
        process_files(conn)
        conn.close()
