import os
import glob
from openai import OpenAI

# Initialize the OpenAI client pointing to the local LM Studio server
# Default LM Studio port is 1234
client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")

SYSTEM_PROMPT = """You are an expert data preprocessing assistant for a Retrieval-Augmented Generation (RAG) system. Your task is to clean and format a document containing a mix of standard narrative text, lists, and markdown tables into a uniform, highly semantic Markdown format optimized for vector database indexing.

Follow these strict rules based on the content type you encounter:

1. FOR STANDARD TEXT & PARAGRAPHS (e.g., Course descriptions, research summaries):
   - Retain the full semantic meaning. Do not summarize or lose details.
   - Clean up any messy spacing, broken lines, or HTML remnants.
   - Use Markdown headers (##, ###) to separate logical sections.

2. FOR TABLES (e.g., Course lists, credit breakdowns, student schedules):
   - Do NOT leave them as raw grid tables. 
   - Convert every single row of the table into a self-contained, descriptive text block.
   - Ensure that the overarching topic/section title of the table is explicitly written into EVERY single row's text block so context is never lost during chunking.

3. FOR CONTEXT IDENTIFICATION:
   - At the very top of the output, create a small metadata block listing the overall topic of the document (e.g., "Topic: Department Electives" or "Topic: Faculty Research").

EXAMPLE OF DESIRED MIXED OUTPUT:
## Course Overview
This module introduces students to advanced concepts in computing...

## Course Breakdown
- **Category:** List of Electives DE-1
- **Course Code:** MA411
- **Course Name:** Cryptography
- **Credits:** 4 (Breakdown: 3 Lecture, 0 Tutorial, 2 Practical)
"""

def process_file_with_llm(input_path, output_path):
    print(f"Processing: {os.path.basename(input_path)} ...")
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Call LM Studio
    response = client.chat.completions.create(
        model="local-model", # The model name doesn't matter much for LM Studio
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"RAW DATA TO CONVERT:\n\n{content}"}
        ],
        temperature=0.3,
    )

    result_text = response.choices[0].message.content

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(result_text)
    print(f"✅ Saved to: {os.path.basename(output_path)}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Collect all txt files
    txts_dir = os.path.join(base_dir, "data", "txts")
    pdf_txts_dir = os.path.join(base_dir, "data", "pdf_txts")
    output_dir = os.path.join(base_dir, "data", "markdowns")
    
    os.makedirs(output_dir, exist_ok=True)
    
    all_files = glob.glob(os.path.join(txts_dir, "*.txt")) + glob.glob(os.path.join(pdf_txts_dir, "*.txt"))
    
    if not all_files:
        print("No .txt files found to process.")
        exit()
        
    print(f"Found {len(all_files)} files to convert using LM Studio.")
    
    for file_path in all_files:
        filename = os.path.basename(file_path)
        base_name, _ = os.path.splitext(filename)
        output_path = os.path.join(output_dir, f"{base_name}_optimized.md")
        
        # Skip if already processed to save time during testing
        if os.path.exists(output_path):
            print(f"Skipping {filename}, already processed.")
            continue
            
        try:
            process_file_with_llm(file_path, output_path)
        except Exception as e:
            print(f"❌ Error processing {filename}: {e}")
            print("Make sure LM Studio is running and the local server is started on port 1234.")

