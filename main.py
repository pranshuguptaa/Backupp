#!/usr/bin/env python3
"""
OCR System - Invoice Processing Pipeline
Main entry point

Usage:
    python main.py                    # Process all images in data/input/
    python main.py path/to/image.jpg  # Process specific image
    python main.py --status           # Show system status
"""

import sys
import argparse
from pathlib import Path

# Add core to path
sys.path.insert(0, str(Path(__file__).parent))

from core import MainController


def main():
    parser = argparse.ArgumentParser(
        description='OCR System - Invoice Processing Pipeline',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument(
        'image',
        nargs='?',
        help='Path to specific image file to process'
    )
    parser.add_argument(
        '--status',
        action='store_true',
        help='Show system status'
    )
    
    args = parser.parse_args()
    
    # Initialize controller
    controller = MainController()
    
    if args.status:
        # Show status
        status = controller.get_status()
        
        print("\n" + "="*70)
        print("OCR SYSTEM STATUS")
        print("="*70 + "\n")
        
        print("Components:")
        for name, status_str in status["components"].items():
            print(f"  • {name}: {status_str}")
        
        print("\nDirectories:")
        for name, path in status["directories"].items():
            print(f"  • {name}: {path}")
        
        print("\nConfiguration:")
        for name, value in status["config"].items():
            print(f"  • {name}: {value}")
        
        print()
    
    elif args.image:
        # Process specific image
        image_path = Path(args.image)
        if not image_path.exists():
            print(f"Error: Image not found: {args.image}")
            sys.exit(1)
        
        result = controller.process_single_invoice(image_path)
        
        if result["ocr"] and result["mapper"]:
            print(f"\n✓ Successfully processed: {result['order_no']}")
            sys.exit(0)
        else:
            print(f"\n✗ Processing failed")
            sys.exit(1)
    
    else:
        # Process all images in input directory
        results = controller.process_all_invoices()
        
        if results["successful"] > 0:
            print(f"\n✓ Successfully processed {results['successful']}/{results['total']} invoices")
            sys.exit(0)
        else:
            print(f"\n✗ No invoices processed successfully")
            sys.exit(1)


if __name__ == "__main__":
    main()
