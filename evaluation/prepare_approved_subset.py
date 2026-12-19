
import json
import sys
from pathlib import Path
from collections import Counter

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from prepare_dataset import ExpectedAnalysis

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data" / "combined_dataset.jsonl"
REVIEW_FILE = BASE_DIR / "human_review.json"
OUTPUT_FILE = BASE_DIR / "data" / "approved_dataset.jsonl"


def prepare_approved_subset():
    with REVIEW_FILE.open("r", encoding="utf-8-sig") as file:
        reviews = json.load(file)

    with INPUT_FILE.open("r", encoding="utf-8-sig") as file:
        records = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    approved = []

    for record in records:
        record_id = record["record_id"]

        if reviews[record_id]["status"] != "approved":
            continue

        ExpectedAnalysis.model_validate(record["expected"])
        approved.append(record)

    if len(approved) != 16:
        raise ValueError(
            f"Expected 16 approved records, found {len(approved)}"
        )

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for record in approved:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    print("\nAPPROVED DATASET SUMMARY")
    print("-" * 40)
    print(f"Original records: {len(records)}")
    print(f"Approved records: {len(approved)}")

    print("\nClassification distribution:")

    distribution = Counter(
        record["expected"]["classification"]
        for record in approved
    )

    for category, count in sorted(distribution.items()):
        print(f"  {category}: {count}")

    print(f"\nOutput: {OUTPUT_FILE}")


if __name__ == "__main__":
    prepare_approved_subset()
