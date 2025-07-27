# process_pdfs.py - UPGRADED VERSION

import os
import json
import pdfplumber
from collections import Counter
from pathlib import Path
import statistics

# --------- 1. Helper Function: Group words into lines ---------
def group_lines(page, tolerance=2):
    """Groups words on a page into lines based on their vertical position."""
    lines = {}
    for word in page.extract_words(x_tolerance=tolerance, y_tolerance=tolerance, extra_attrs=["size", "fontname"]):
        # Round the vertical position to group words on the same line
        top_pos = round(word["top"])
        if top_pos not in lines:
            lines[top_pos] = []
        lines[top_pos].append(word)
    
    # Sort words in each line by their horizontal position
    for top_pos in lines:
        lines[top_pos].sort(key=lambda w: w["x0"])
        
    # Return sorted lines
    sorted_lines = sorted(lines.items(), key=lambda item: item[0])
    return sorted_lines

# --------- 2. Main Processing Function ---------
def process_single_pdf(pdf_path):
    """
    Extracts the title and a structured outline (H1, H2, H3) from a PDF.
    """
    with pdfplumber.open(pdf_path) as pdf:
        all_font_sizes = []
        all_lines = []

        # First, gather all lines and font sizes from the entire document
        for page in pdf.pages:
            lines_on_page = group_lines(page)
            for _, words in lines_on_page:
                if words:
                    # Use the size of the first word as representative for the line
                    line_text = " ".join(w["text"] for w in words)
                    line_size = words[0]["size"]
                    all_lines.append({"text": line_text, "size": line_size, "page": page.page_number})
                    all_font_sizes.append(line_size)

        if not all_font_sizes:
            return {"title": pdf_path.stem, "outline": []}

        # --- Heuristic to find heading font sizes ---
        # 1. Find the most common font size, assume it's body text
        try:
            body_size = statistics.mode(all_font_sizes)
        except statistics.StatisticsError:
            # If no single mode, use the median size
            body_size = statistics.median(all_font_sizes)

        # 2. Find unique font sizes larger than the body text
        unique_sizes = sorted(list(set(s for s in all_font_sizes if s > body_size + 1)), reverse=True)
        
        # 3. Assign H1, H2, H3 based on the sorted list of large fonts
        size_to_level = {}
        if len(unique_sizes) >= 1:
            size_to_level[unique_sizes[0]] = "H1"
        if len(unique_sizes) >= 2:
            size_to_level[unique_sizes[1]] = "H2"
        if len(unique_sizes) >= 3:
            # For H3, we can be a bit more lenient
            h3_candidates = [s for s in unique_sizes[2:] if s > body_size + 0.5]
            for size in h3_candidates:
                size_to_level[size] = "H3"

        # --- Extract title and outline ---
        title = pdf_path.stem # Default title
        outline = []
        found_title = False

        for line in all_lines:
            font_size = line["size"]
            text = line["text"]
            
            if font_size in size_to_level:
                level = size_to_level[font_size]
                
                # The first H1 found is likely the title
                if level == "H1" and not found_title:
                    title = text
                    found_title = True
                
                outline.append({
                    "level": level,
                    "text": text,
                    "page": line["page"]
                })

        return {"title": title, "outline": outline}

# --------- 3. Main Orchestrator ---------
def main():
    input_dir = Path("/app/input")
    output_dir = Path("/app/output")
    output_dir.mkdir(exist_ok=True)

    print(f"Scanning for PDFs in {input_dir}...")
    pdf_files = list(input_dir.glob("*.pdf"))
    print(f"Found {len(pdf_files)} PDF(s) to process.")

    for pdf_file in pdf_files:
        print(f"Processing {pdf_file.name}...")
        try:
            result = process_single_pdf(pdf_file)
            
            # Write the output JSON file
            output_file = output_dir / f"{pdf_file.stem}.json"
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"✅ Successfully created {output_file.name}")

        except Exception as e:
            print(f"❌ Failed to process {pdf_file.name}: {e}")

if __name__ == "__main__":
    main()
