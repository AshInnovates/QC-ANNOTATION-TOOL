# Annotation Dataset QC Tool

A Python CLI tool that automates quality-control checks on an image dataset
before it enters an annotation/training pipeline -- inspired by real QC work
done during a generative-AI data annotation internship (validating images,
flagging duplicates, and rejecting invalid pairs before they reach a model).

## What it does

Given a folder of images, the tool:

1. **Validates every image**
   - Confirms the file actually opens (catches corrupted/truncated files)
   - Checks format is one of JPEG / PNG / WEBP
   - Checks minimum resolution (128x128 by default)

2. **Detects duplicates and near-duplicates**
   - Uses perceptual hashing (`imagehash.phash`) instead of exact byte
     comparison, so it catches resaves, recompressions, and minor edits --
     not just identical files
   - Groups matches within a configurable similarity threshold

3. **Generates a QC report**
   - Combines validation + duplicate results into a single CSV
   - Marks each image `PASSED` or `REJECTED: <reason>`
   - Prints a console summary (totals, pass/reject counts, rejection breakdown)

## Project structure

```
qc_tool/
├── main.py                 # CLI entry point
├── validator.py             # per-image validation (corruption, format, size)
├── duplicate_detector.py    # perceptual-hash duplicate detection
├── report_generator.py      # builds CSV report + console summary
├── requirements.txt
├── sample_images/           # sample test images (see Testing below)
└── README.md
```

## Setup

```bash
pip install -r requirements.txt
```

Requires Python 3.9+ (uses `list[dict]` type hints).

## Usage

```bash
python main.py --folder ./sample_images --output qc_report.csv
```

Optional flags:

| Flag          | Default        | Description                                      |
|---------------|----------------|---------------------------------------------------|
| `--folder`    | (required)     | Path to the folder of images to scan               |
| `--output`    | `qc_report.csv`| Path to save the CSV report                        |
| `--threshold` | `5`            | Hamming distance cutoff for duplicate detection (lower = stricter) |

Example output:

```
Scanning folder: sample_images
Validated 6 images.
Found 1 duplicate group(s).
Report saved to: qc_report.csv
==================================================
QC SUMMARY
==================================================
Total images scanned : 6
Passed               : 0
Rejected             : 6
--------------------------------------------------
Rejection breakdown:
REJECTED: duplicate                     4
REJECTED: below_minimum_dimensions      1
REJECTED: corrupt_or_unreadable         1
==================================================
```

## Testing

`sample_images/` contains a small hand-built test set covering each rejection
case: a valid image, an exact duplicate, a near-duplicate, an undersized
image, and a corrupted file.

Note: the sample images are flat, single-color test swatches. Perceptual
hashing relies on texture/detail to tell images apart, so solid-color
swatches of *any* color can hash as near-identical to each other -- this is
expected behavior of `phash` on synthetic flat images, not a bug. Real
photographs (with actual texture, edges, and detail) will hash distinctly
unless they are genuinely similar.

## Possible extensions

- Recursive folder scanning (subdirectories)
- Multiprocessing for large datasets (thousands of images)
- NSFW/content-safety flagging via a lightweight classifier
- Web UI (Flask/Streamlit) instead of CLI
- Config file support instead of only CLI flags

## Why this project

This tool mirrors real QC responsibilities from an image annotation
internship (flagging duplicates, rejecting invalid pairs, maintaining
dataset integrity) but turns that manual process into an automated,
testable Python tool -- demonstrating file handling, image processing,
data analysis (pandas), and CLI tool design.
