"""
main.py
CLI entry point for the Annotation Dataset QC Tool.

Usage:
    python main.py --folder ./images --output report.csv
    python main.py --folder ./images --threshold 8
"""

import argparse
from pathlib import Path

from validator import validate_folder
from duplicate_detector import find_duplicates
from report_generator import build_report, save_report, print_summary


def main():
    parser = argparse.ArgumentParser(
        description="QC tool for image annotation datasets: validates images "
                    "and flags duplicates/near-duplicates before they enter a "
                    "training pipeline."
    )
    parser.add_argument("--folder", required=True, help="Path to folder of images")
    parser.add_argument("--output", default="qc_report.csv", help="Path to save CSV report")
    parser.add_argument(
        "--threshold", type=int, default=5,
        help="Perceptual hash distance threshold for duplicate detection (default: 5)"
    )
    args = parser.parse_args()

    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"Error: '{folder}' is not a valid directory.")
        return

    print(f"Scanning folder: {folder}")
    validation_results = validate_folder(folder)
    print(f"Validated {len(validation_results)} images.")

    duplicate_groups = find_duplicates(folder, threshold=args.threshold)
    print(f"Found {len(duplicate_groups)} duplicate group(s).")

    report_df = build_report(validation_results, duplicate_groups)
    save_report(report_df, Path(args.output))
    print(f"Report saved to: {args.output}")

    print_summary(report_df)


if __name__ == "__main__":
    main()
