import os
import glob
import pdfplumber

def clean_cell(cell):
    """Clean newlines and spaces from table cells so they don't break markdown tables."""
    if cell is None:
        return ""
    return str(cell).replace('\n', ' ').replace('\r', '').strip()

def parse_pdf_files(pdf_dir, output_dir):
    """
    Parses PDF files using pdfplumber, extracts text and tables,
    and saves them in Markdown tabular format in separate .txt files.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    pdf_files = glob.glob(os.path.join(pdf_dir, "*.pdf"))
    if not pdf_files:
        print(f"No PDF files found in {pdf_dir}")
        return

    print(f"Found {len(pdf_files)} PDF files. Processing...")
    
    for pdf_path in pdf_files:
        filename = os.path.basename(pdf_path)
        base_name, _ = os.path.splitext(filename)
        output_path = os.path.join(output_dir, f"{base_name}.txt")
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                with open(output_path, 'w', encoding='utf-8') as out_f:
                    out_f.write(f"# Document: {filename}\n\n")
                    
                    for i, page in enumerate(pdf.pages):
                        out_f.write(f"## Page {i+1}\n\n")
                        
                        # Extract text
                        text = page.extract_text()
                        if text:
                            # Write raw text (excluding text that is inside tables as much as possible, 
                            # but simple extract_text includes it. That's fine for context).
                            out_f.write(text + "\n\n")
                        
                        # Extract tables
                        tables = page.extract_tables()
                        for t_idx, table in enumerate(tables):
                            if not table:
                                continue
                            
                            out_f.write(f"### Table {t_idx+1}\n\n")
                            for row_idx, row in enumerate(table):
                                # Clean cells
                                cleaned_row = [clean_cell(cell) for cell in row]
                                row_str = "| " + " | ".join(cleaned_row) + " |"
                                out_f.write(row_str + "\n")
                                
                                # Add markdown separator after header
                                if row_idx == 0:
                                    separator = "| " + " | ".join(["---"] * len(row)) + " |"
                                    out_f.write(separator + "\n")
                            
                            out_f.write("\n")
                            
            print(f"✅ Extracted tables and text from {filename} -> {base_name}.txt")
            
        except Exception as e:
            print(f"❌ Error processing {filename}: {e}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pdf_dir = os.path.join(base_dir, "data", "pdfs")
    output_dir = os.path.join(base_dir, "data", "pdf_txts")
    
    parse_pdf_files(pdf_dir, output_dir)
