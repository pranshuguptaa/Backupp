"""
Report DB Module - Confidence Scoring and PDF Reporting
Provides confidence scoring for OCR extractions and PDF report generation
"""

__version__ = "1.0.0"

from .calculate_extraction import calculate_score, process_files, setup_database, count_fields
from .generate_pdf_report import generate_pdf_report

__all__ = [
    "calculate_score",
    "process_files", 
    "setup_database",
    "count_fields",
    "generate_pdf_report"
]
