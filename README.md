![PDF Structure Extractor — Offline detection of document titles and heading levels](docs/cover.svg)

# High-Performance PDF Structure Extractor

**Turn a folder of PDFs into searchable outlines.** Each output file contains a title and a sequence of H1, H2 and H3 headings with page numbers. The extractor reads typography directly, so it can work on text PDFs with no bookmarks, trained model or network connection.

Built for **Adobe India Hackathon · Challenge 1A**.

[Quick start](#quick-start) · [Architecture](#architecture) · [Data flow](#data-flow) · [Example output](#example-output) · [Sample results](#sample-results) · [Limitations](#limitations)

## Quick start

Choose **Python** for one document or **Docker** for a folder. Both paths use the same [extraction code](process_pdfs.py).

```bash
git clone https://github.com/harshh917/High-Performance-PDF-Structure-Extractor.git
cd High-Performance-PDF-Structure-Extractor
```

### One file with Python

Use Python 3.10 or 3.11 and run these commands from the repository root.

```bash
python -m pip install -r requirements.txt
python -c "from pathlib import Path; from process_pdfs import process_single_pdf; import json; print(json.dumps(process_single_pdf(Path('sample_pdfs/E0CCG5S239.pdf')), indent=2, ensure_ascii=False))"
```

For reuse in an application, pass a `pathlib.Path` to `process_single_pdf`. It returns a dictionary and leaves file writing to the caller.

```python
from pathlib import Path
import json
from process_pdfs import process_single_pdf

source = Path("sample_pdfs/E0CCG5S239.pdf")
result = process_single_pdf(source)
Path("outline.json").write_text(
    json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
)
```

### Batch processing with Docker

Build the [Linux AMD64 image](Dockerfile) once. The build downloads Python dependencies. The processing step runs with networking disabled. Write results to a fresh `generated` directory to preserve the reference files in [output/](output/).

```bash
docker build --platform linux/amd64 -t pdf-processor .
```

**macOS or Linux**

```bash
mkdir -p generated
docker run --rm --platform linux/amd64 --network none \
  -v "$PWD/sample_pdfs:/app/input:ro" \
  -v "$PWD/generated:/app/output" pdf-processor
```

**Windows PowerShell**

```powershell
New-Item -ItemType Directory -Force generated | Out-Null
docker run --rm --platform linux/amd64 --network none -v "${PWD}/sample_pdfs:/app/input:ro" -v "${PWD}/generated:/app/output" pdf-processor
```

For your own batch, replace the host path to `sample_pdfs` with your input directory. The container scans only top-level `*.pdf` files and writes `<filename-stem>.json`. Files of the same name in the output directory are overwritten.

## Architecture

![The batch runner sends PDF words through line grouping and document-wide size analysis to produce JSON](docs/architecture.svg)

| Stage | Implementation | Output |
| --- | --- | --- |
| Discover | `main()` scans `/app/input` | One input path per PDF |
| Read | `pdfplumber` extracts words with size and font name using x and y tolerances of 2 | Text and page coordinates |
| Group | `group_lines()` groups words by rounded top coordinate and sorts each group by `x0` | Lines in top-to-bottom, left-to-right order |
| Infer | `process_single_pdf()` records the first word’s size for each line across all pages | Body size and a map from larger sizes to heading levels |
| Export | `main()` writes indented UTF-8 JSON with `ensure_ascii=False` | One title and one flat outline per successful file |

The extractor reads pages once, then classifies the collected lines after it knows the document-wide font distribution. It keeps line records in memory for the current document and processes files sequentially.

## Data flow

![Worked font-size example with 11 pt body text, a strict 12 pt cutoff and four heading entries](docs/data-flow.svg)

### How a heading gets its level

The most frequent **line size** is the estimated body size. Every line gets one vote, regardless of how many words it contains. On the supported Python versions, `statistics.mode` returns the first encountered mode when frequencies tie.

```text
candidate sizes = unique line sizes strictly greater than body size + 1 pt
largest candidate        → H1
second largest candidate → H2
all remaining candidates → H3
```

The size map determines the level, while document order determines the sequence. A smaller heading can appear before the first H1. That first H1 becomes the title and stays in the outline. If no H1 qualifies, the filename stem becomes the title.

## Example output

[Input PDF](sample_pdfs/E0CCG5S239.pdf) → [Reference JSON](output/E0CCG5S239.json)

```json
{
  "title": "Application form for grant of LTC advance",
  "outline": [
    {
      "level": "H1",
      "text": "Application form for grant of LTC advance",
      "page": 1
    }
  ]
}
```

| Field | Type | Meaning |
| --- | --- | --- |
| `title` | string | First H1 text or input filename stem |
| `outline` | array | Heading entries in reading order. Can be empty. |
| `level` | string | `H1`, `H2` or `H3` |
| `text` | string | Extracted words on the line joined with spaces |
| `page` | integer | One-based PDF page number |

## Sample results

All five bundled samples reproduced the checked-in JSON in both a local Python 3.11 run with pdfplumber 0.11.7 and a Docker run with `--network none`. The counts below are **detected outline entries**. They measure output volume, not extraction accuracy.

| Input | Reference | Entries |
| --- | --- | ---: |
| [LTC application](sample_pdfs/E0CCG5S239.pdf) | [JSON](output/E0CCG5S239.json) | 1 |
| [Foundation Level Extensions](sample_pdfs/E0CCG5S312%20%281%29.pdf) | [JSON](output/E0CCG5S312%20%281%29.json) | 33 |
| [Request for proposal](sample_pdfs/E0H1CM114.pdf) | [JSON](output/E0H1CM114.json) | 10 |
| [STEM pathways flyer](sample_pdfs/STEMPathwaysFlyer.pdf) | [JSON](output/STEMPathwaysFlyer.json) | 104 |
| [Party invitation](sample_pdfs/TOPJUMP-PARTY-INVITATION-20161003-V01.pdf) | [JSON](output/TOPJUMP-PARTY-INVITATION-20161003-V01.json) | 3 |

### Verify a batch

After the Docker command, run this Python snippet from the repository root. It compares parsed JSON values, so indentation and line endings do not affect the result.

```python
import json
from pathlib import Path

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

for pdf in sorted(Path("sample_pdfs").glob("*.pdf")):
    name = pdf.stem + ".json"
    actual = read(Path("generated") / name)
    expected = read(Path("output") / name)
    assert actual == expected, f"Mismatch in {name}"
    print(f"PASS  {name}  ({len(actual['outline'])} entries)")
```

## Limitations

| What you see | Why it happens |
| --- | --- |
| Filename as the title and no headings | A scan has no extractable text, or no size clears the threshold. Image-only PDFs require OCR upstream. |
| Repeated letters in the title | Overlapping text can survive word extraction. The [proposal sample](output/E0H1CM114.json) demonstrates this. |
| Decorative text classified as headings | The algorithm uses size. Large labels, dividers and repeated headers can qualify. |
| Missing headings | Bold body-size text does not qualify. On mixed-size lines the first word controls classification. |
| Columns merged into a line | Words sharing a rounded vertical coordinate are grouped even if they belong to different columns. |

### Troubleshooting

- **Zero files found** — Check the input mount and lowercase `.pdf` extension. Running `python process_pdfs.py` directly uses the container paths too.
- **Missing JSON** — Inspect the console for the filename and error. The batch catches individual failures and continues, so a successful process exit alone does not prove every file was written.
- **Different output after reinstalling** — [requirements.txt](requirements.txt) leaves pdfplumber unpinned. Record the installed version when comparing runs.

For a meaningful performance benchmark, report document count, page count, hardware, runtime and peak memory together. The sample comparison above only verifies reproducibility.
