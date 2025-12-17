
import psycopg2
from fpdf import FPDF
from pathlib import Path
from datetime import datetime

# Database Credentials
DB_PARAMS = {
    "host": "localhost",
    "database": "postgres",
    "user": "postgres",
    "password": "payas@2000"
}

OUTPUT_PDF_DIR = Path(__file__).parent / "reports"
OUTPUT_PDF_TEMPLATE = "confidence_report_{}.pdf"  # Will be formatted with timestamp

class PDFReport(FPDF):
    def header(self):
        """Header for each page"""
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, 'OCR Extraction Confidence Report', 0, 1, 'C')
        self.set_font('Arial', 'I', 10)
        self.cell(0, 5, f'Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 0, 1, 'C')
        self.ln(5)
    
    def footer(self):
        """Footer for each page"""
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def generate_pdf_report():
    """Generate PDF report from database"""
    try:
        # Connect to database
        conn = psycopg2.connect(**DB_PARAMS)
        cur = conn.cursor()
        
        # Fetch data
        cur.execute("""
            SELECT id, file_path, score 
            FROM json_confidence_scores 
            ORDER BY score DESC
        """)
        rows = cur.fetchall()
        
        if not rows:
            print("No data found in database. Run calculate_extraction.py first.")
            return
        
        # Calculate statistics
        total_files = len(rows)
        avg_score = sum(row[2] for row in rows) / total_files
        highest_score = max(row[2] for row in rows)
        lowest_score = min(row[2] for row in rows)
        
        # Create PDF
        pdf = PDFReport()
        pdf.add_page()
        
        # Summary Section
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, 'Summary Statistics', 0, 1)
        pdf.set_font('Arial', '', 11)
        pdf.cell(0, 7, f'Total Files Processed: {total_files}', 0, 1)
        pdf.cell(0, 7, f'Average Confidence Score: {avg_score:.2f}%', 0, 1)
        pdf.cell(0, 7, f'Highest Score: {highest_score:.2f}%', 0, 1)
        pdf.cell(0, 7, f'Lowest Score: {lowest_score:.2f}%', 0, 1)
        pdf.ln(10)
        
        # Table Header
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'Detailed Confidence Scores', 0, 1)
        
        # Table column widths
        col_widths = [15, 100, 30]
        
        # Table header
        pdf.set_font('Arial', 'B', 10)
        pdf.set_fill_color(200, 220, 255)
        pdf.cell(col_widths[0], 8, 'ID', 1, 0, 'C', True)
        pdf.cell(col_widths[1], 8, 'File Path', 1, 0, 'C', True)
        pdf.cell(col_widths[2], 8, 'Score (%)', 1, 1, 'C', True)
        
        # Table rows
        pdf.set_font('Arial', '', 9)
        for row in rows:
            row_id, file_path, score = row
            
            # Extract just filename for readability
            filename = file_path.split('/')[-1]
            
            # Color code based on score
            if score >= 80:
                pdf.set_fill_color(144, 238, 144)  # Light green
            elif score >= 60:
                pdf.set_fill_color(255, 255, 153)  # Light yellow
            else:
                pdf.set_fill_color(255, 182, 193)  # Light red
            
            pdf.cell(col_widths[0], 7, str(row_id), 1, 0, 'C', True)
            pdf.cell(col_widths[1], 7, filename, 1, 0, 'L', True)
            pdf.cell(col_widths[2], 7, f'{score:.2f}', 1, 1, 'C', True)
        
        # Legend
        pdf.ln(10)
        pdf.set_font('Arial', 'B', 11)
        pdf.cell(0, 7, 'Score Legend:', 0, 1)
        pdf.set_font('Arial', '', 10)
        
        pdf.set_fill_color(144, 238, 144)
        pdf.cell(20, 6, '', 1, 0, 'C', True)
        pdf.cell(0, 6, ' >= 80% - Excellent', 0, 1)
        
        pdf.set_fill_color(255, 255, 153)
        pdf.cell(20, 6, '', 1, 0, 'C', True)
        pdf.cell(0, 6, ' 60-79% - Good', 0, 1)
        
        pdf.set_fill_color(255, 182, 193)
        pdf.cell(20, 6, '', 1, 0, 'C', True)
        pdf.cell(0, 6, ' < 60% - Needs Review', 0, 1)
        
        # Save PDF with timestamp
        OUTPUT_PDF_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_filename = OUTPUT_PDF_TEMPLATE.format(timestamp)
        pdf_path = OUTPUT_PDF_DIR / pdf_filename
        
        pdf.output(str(pdf_path))
        print(f"✅ PDF report generated successfully: {pdf_path}")
        
        conn.close()
        return str(pdf_path)
        
    except Exception as e:
        print(f"Error generating PDF report: {e}")

if __name__ == "__main__":
    generate_pdf_report()
