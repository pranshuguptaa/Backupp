from fpdf import FPDF
import re

class PDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 15)
        self.cell(0, 10, 'Project Reference Documentation', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

    def chapter_title(self, label):
        self.set_font('Helvetica', 'B', 16)
        self.set_message('header1', label)
        self.cell(0, 10, label, 0, 1, 'L')
        self.ln(4)
    
    def chapter_subtitle(self, label):
        self.set_font('Helvetica', 'B', 14)
        self.cell(0, 10, label, 0, 1, 'L')
        self.ln(2)
        
    def chapter_subsubtitle(self, label):
        self.set_font('Helvetica', 'B', 12)
        self.cell(0, 10, label, 0, 1, 'L')
        self.ln(2)

    def chapter_body(self, text):
        self.set_font('Helvetica', '', 11)
        self.multi_cell(0, 6, text)
        self.ln()

    def bullet_point(self, text):
        self.set_font('Helvetica', '', 11)
        self.cell(10) # Indent
        self.multi_cell(0, 6, f"{chr(149)} {text}")
        
    def set_message(self, kind, text):
        # Helper to set colors/fonts based on content type if needed
        if kind == 'header1':
            self.set_text_color(0, 51, 102) # Dark Blue
        else:
            self.set_text_color(0, 0, 0)

def parse_markdown_to_pdf(input_file, output_file):
    pdf = PDF()
    pdf.add_page()
    
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    for line in lines:
        line = line.strip()
        if not line:
            pdf.ln(2)
            continue
            
        # Headers
        if line.startswith('## '):
            pdf.set_text_color(0, 51, 102)
            pdf.chapter_title(line[3:])
            pdf.set_text_color(0)
        elif line.startswith('### '):
            pdf.set_text_color(50, 50, 50)
            pdf.chapter_subtitle(line[4:])
            pdf.set_text_color(0)
        elif line.startswith('#### '):
            pdf.chapter_subsubtitle(line[5:])
            
        # Bullet points
        elif line.startswith('* ') or line.startswith('- '):
            clean_line = line[2:]
            # basic bold handling **text**
            clean_line = clean_line.replace('**', '') 
            pdf.bullet_point(clean_line)
            
        # Table row (basic handling)
        elif line.startswith('|'):
            pdf.set_font('Courier', '', 10)
            pdf.multi_cell(0, 5, line)
            pdf.set_font('Helvetica', '', 11)
            
        # Normal text
        else:
            # Handle bolding inside text roughly by just removing markers for cleanliness
            # or handling it properly would require segmenting. 
            # For this simple script, we'll just strip the bold markers to look clean.
            clean_line = line.replace('**', '')
            clean_line = clean_line.replace('`', '"') # Replace code ticks with quotes
            pdf.chapter_body(clean_line)
            
    pdf.output(output_file)
    print(f"Successfully generated {output_file}")

if __name__ == "__main__":
    import sys
    import os
    
    # Path handling
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_md = os.path.join(project_root, 'project_report.md')
    output_pdf = os.path.join(project_root, 'project_summary.pdf')
    
    if not os.path.exists(input_md):
        print(f"Error: {input_md} not found!")
        sys.exit(1)
        
    parse_markdown_to_pdf(input_md, output_pdf)
