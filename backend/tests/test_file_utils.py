"""
Test script for file utilities
Tests sanitization, uniqueness, and file lookup functions
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.file_utils import sanitize_filename, get_unique_filename, extract_order_number, find_json_file
from config.settings import JSON_OUTPUT_DIR

def test_sanitize_filename():
    """Test filename sanitization"""
    print("Testing sanitize_filename...")
    
    test_cases = [
        ("INV-12345", "INV-12345"),
        ("Order/Number:123", "Order_Number_123"),
        ("Invoice<>?*", "Invoice_____"),
        ("  Spaces  ", "Spaces"),
        ("Very" * 50, "Very" * 25),  # Should truncate
        ("", "invoice_"),  # Empty should return timestamp-based name
    ]
    
    for input_val, expected_pattern in test_cases:
        result = sanitize_filename(input_val)
        print(f"  '{input_val}' → '{result}'")
        
        # Basic validation
        assert '/' not in result
        assert '\\' not in result
        assert ':' not in result
        assert len(result) <= 100
    
    print("✓ sanitize_filename tests passed\n")


def test_extract_order_number():
    """Test order number extraction"""
    print("Testing extract_order_number...")
    
    # Test case 1: Valid order number
    data1 = {
        "invoice_info": {"order_no": "INV-12345"},
        "company_details": {"company_name": "Test Company"}
    }
    result1 = extract_order_number(data1)
    print(f"  With order_no: {result1}")
    assert result1 == "INV-12345"
    
    # Test case 2: No order number, use fallback
    data2 = {
        "invoice_info": {"invoice_date": "2024-12-22"},
        "company_details": {"company_name": "Test Company"}
    }
    result2 = extract_order_number(data2)
    print(f"  Without order_no (fallback): {result2}")
    assert "Test" in result2 and "2024-12-22" in result2
    
    # Test case 3: Only date
    data3 = {
        "invoice_info": {"invoice_date": "2024-12-22"},
        "company_details": {}
    }
    result3 = extract_order_number(data3)
    print(f"  Date only fallback: {result3}")
    assert "invoice_2024-12-22" in result3
    
    # Test case 4: No usable data
    data4 = {
        "invoice_info": {},
        "company_details": {}
    }
    result4 = extract_order_number(data4)
    print(f"  No data: {result4}")
    assert result4 is None
    
    print("✓ extract_order_number tests passed\n")


def test_unique_filename():
    """Test unique filename generation"""
    print("Testing get_unique_filename...")
    
    # Create a test directory
    test_dir = Path(__file__).parent / "test_temp"
    test_dir.mkdir(exist_ok=True)
    
    # First file should not have counter
    name1 = get_unique_filename(test_dir, "test_invoice", ".json")
    print(f"  First file: {name1}")
    assert name1 == "test_invoice.json"
    
    # Create the file
    (test_dir / name1).touch()
    
    # Second file should have _1
    name2 = get_unique_filename(test_dir, "test_invoice", ".json")
    print(f"  Second file: {name2}")
    assert name2 == "test_invoice_1.json"
    
    # Clean up
    (test_dir / name1).unlink()
    test_dir.rmdir()
    
    print("✓ get_unique_filename tests passed\n")


if __name__ == "__main__":
    print("=" * 60)
    print("File Utilities Test Suite")
    print("=" * 60)
    print()
    
    try:
        test_sanitize_filename()
        test_extract_order_number()
        test_unique_filename()
        
        print("=" * 60)
        print("ALL TESTS PASSED ✓")
        print("=" * 60)
    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
