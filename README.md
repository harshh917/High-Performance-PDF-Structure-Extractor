# High-Performance PDF Structure Extractor (Adobe Hackathon - Challenge 1A)

This project is a high-performance, lightweight solution for Challenge 1A of the Adobe India Hackathon. It is designed to rapidly extract structured data (title and hierarchical outline) from PDF documents, strictly adhering to all critical performance and resource constraints.

## Key Features

*   **Lightweight & Extremely Fast:** The solution uses `pdfplumber`, a lightweight library that avoids heavy ML models. This ensures it meets the **< 10-second execution** and **< 200MB size** constraints with ease.
*   **Smart Heuristic for Structure Detection:** Instead of just dumping text, the script uses a smart heuristic to identify the document's structure. It first determines the most common font size (body text) and then intelligently classifies larger fonts as H1, H2, and H3 headings.
*   **Fully Offline & Constraint-Compliant:** The entire process runs without any internet access and is optimized for the specified CPU-only environment.
*   **Fully Containerized with Docker:** The project includes a minimal `Dockerfile` for easy, one-command setup and testing, ensuring it runs perfectly in the judges' environment.

## How to Run the Solution

Ensure **Docker Desktop** is installed and running on your system.

**1. Build the Docker Image**

Open your terminal in the project's root directory and run the following command:

docker build --platform linux/amd64 -t pdf-processor .

**2. Prepare Input/Output Folders**

Make sure your project folder has the following structure:

Challenge_1a/
├── sample_pdfs/ <-- Place your input PDFs here
│ └── example.pdf
└── output/ <-- This folder will contain the JSON results

*3. Run the Container to Process PDFs**

Execute the following command in your terminal. It will mount your local folders into the container and process the PDFs.

**For Command Prompt (CMD) or Git Bash:**
docker run --rm -v "%cd%/sample_pdfs:/app/input:ro" -v "%cd%/output:/app/output" --network none pdf-processor

**For PowerShell:**

docker run --rm -v "${pwd}/sample_pdfs/:/app/input:ro" -v "${pwd}/output/:/app/output" --network none pdf-processor

After the command finishes, you will find the generated `.json` files inside your `output` folder.

## Technical Approach

The core of the solution is a Python script that leverages the `pdfplumber` library to analyze text properties.

1.  **Line Grouping:** Words are first grouped into lines based on their vertical alignment.
2.  **Font Size Analysis:** The script iterates through the entire document to find the statistical **mode** (most common font size), assuming it to be the body text.
3.  **Heading Classification:** Any font size significantly larger than the body text is classified as a heading. The largest fonts become H1, the next largest H2, and so on.
4.  **JSON Output:** The final structured data, including the title and a hierarchical outline, is written to a JSON file, conforming to the required output schema.

This heuristic-based approach is highly effective, fast, and avoids the overhead and size constraints of machine learning models.

## Conclusion

This project successfully delivers a practical, high-performance solution for Challenge 1A. By leveraging a smart, non-ML heuristic, it proves that complex document structures can be extracted efficiently while strictly adhering to the critical constraints of speed, size, and offline execution.

The final solution is:
*   **Fast & Lightweight:** Easily meets the performance and resource benchmarks.
*   **Intelligent:** Effectively identifies document hierarchy without the overhead of large models.
*   **Robust & Testable:** Fully containerized with Docker for reliable, one-command execution.

Ultimately, this project showcases a pragmatic and effective approach to building production-ready document processing systems.


