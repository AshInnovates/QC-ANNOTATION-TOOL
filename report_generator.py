"""
report_generator.py
Combines validation results and duplicate-detection results into a
single CSV report and a printed console summary -- the kind of QC
report an annotation lead would review before a batch enters training.
"""

from pathlib import Path
import pandas as pd


def build_report(validation_results: list[dict], duplicate_groups: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(validation_results)

    # map each file to its duplicate group id (if any)
    dup_map = {}
    for group_id, group in enumerate(duplicate_groups, start=1):
        for f in group["files"]:
            dup_map[f] = group_id

    df["duplicate_group"] = df["file"].map(dup_map)
    df["is_duplicate"] = df["duplicate_group"].notna()

    # final status column: reject reason takes priority over duplicate flag
    def status(row):
        if not row["valid"]:
            return f"REJECTED: {row['reason']}"
        if row["is_duplicate"]:
            return "REJECTED: duplicate"
        return "PASSED"

    df["status"] = df.apply(status, axis=1)
    return df


def save_report(df: pd.DataFrame, output_path: Path):
    df.to_csv(output_path, index=False)


def print_summary(df: pd.DataFrame):
    total = len(df)
    passed = (df["status"] == "PASSED").sum()
    rejected = total - passed

    print("=" * 50)
    print("QC SUMMARY")
    print("=" * 50)
    print(f"Total images scanned : {total}")
    print(f"Passed               : {passed}")
    print(f"Rejected             : {rejected}")
    print("-" * 50)
    if rejected:
        print("Rejection breakdown:")
        print(df[df["status"] != "PASSED"]["status"].value_counts().to_string())
    print("=" * 50)
