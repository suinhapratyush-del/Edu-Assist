import os
import glob
import trafilatura

def parse_html_files(html_dir, output_dir):
    """
    Parses HTML files using trafilatura and saves the extracted text to separate .txt files.
    """
    # Create the output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Find all HTML files
    html_files = glob.glob(os.path.join(html_dir, "*.html"))
    if not html_files:
        print(f"No HTML files found in {html_dir}")
        return

    print(f"Found {len(html_files)} HTML files. Processing...")
    
    for html_path in html_files:
        filename = os.path.basename(html_path)
        base_name, _ = os.path.splitext(filename)
        output_path = os.path.join(output_dir, f"{base_name}.txt")
        
        # Read the HTML content
        with open(html_path, 'r', encoding='utf-8') as f:
            html_content = f.read()
            
        # Extract main text using trafilatura
        # include_links=True can be useful, but default is good for pure text.
        text = trafilatura.extract(html_content)
        
        if text:
            with open(output_path, 'w', encoding='utf-8') as out_f:
                out_f.write(text)
            print(f"✅ Extracted text from {filename} -> {base_name}.txt")
        else:
            print(f"⚠️ Could not extract text from {filename}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    html_dir = os.path.join(base_dir, "data", "htmls")
    output_dir = os.path.join(base_dir, "data", "txts")
    
    parse_html_files(html_dir, output_dir)
