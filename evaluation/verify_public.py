
import json
import re
import sys

from pathlib import Path
from collections import Counter


ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))

from prepare_dataset import ExpectedAnalysis
from validators import validate_email_input


PUBLIC_DIR = ROOT / "public"

DATASETS = {
    "approved_dataset.jsonl": 16,
    "deal_benchmark.jsonl": 12
}

PATTERNS = {
    "email_address": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),
    "url": re.compile(
        r"(?:https?://|www\.)[^\s\"<>]+",
        re.IGNORECASE
    ),
    "possible_phone": re.compile(
        r"(?<!\w)\+?\d(?:[\s().-]*\d){9,14}(?!\w)"
    ),
    "social_handle": re.compile(
        r"(?<!\w)@[A-Za-z0-9_.]+"
    )
}

# Manually reviewed privacy screening exceptions
APPROVED_EXCEPTIONS = {
    ("CI-039", "possible_phone", "120000000.0"):
        "Verified VND compensation amount",

    ("CI-059", "social_handle", "@CreatorJ"):
        "Synthetic anonymized creator handle"
}


def main():

    total_records = 0
    all_flags = []
    all_ids = set()

    for filename, expected_count in DATASETS.items():

        path = PUBLIC_DIR / filename

        records = [
            json.loads(line)
            for line in path.read_text(
                encoding="utf-8-sig"
            ).splitlines()
            if line.strip()
        ]

        if len(records) != expected_count:
            raise ValueError(
                f"Unexpected record count: {filename}"
            )

        classifications = Counter()

        for record in records:

            record_id = record["record_id"]

            if record_id in all_ids:
                raise ValueError(
                    f"Duplicate record ID: {record_id}"
                )

            all_ids.add(record_id)

            email = record["input"]

            validate_email_input(
                email["subject"],
                email["sender"],
                email["body"]
            )

            expected = ExpectedAnalysis.model_validate(
                record["expected"]
            )

            classifications[expected.classification] += 1

            content = json.dumps(
                {
                    "input": email,
                    "expected": record["expected"]
                },
                ensure_ascii=False
            )

            for category, pattern in PATTERNS.items():

                for match in pattern.finditer(content):

                    exception_key = (
                        record_id,
                        category,
                        match.group(0)
                    )

                    if exception_key in APPROVED_EXCEPTIONS:
                        print(
                            f"  Reviewed exception: {record_id} | "
                            f"{APPROVED_EXCEPTIONS[exception_key]}"
                        )
                        continue

                    all_flags.append({
                        "record_id": record_id,
                        "category": category,
                        "value": match.group(0)
                    })

        total_records += len(records)

        print(f"\nDataset: {filename}")
        print(f"Records: {len(records)}")
        print("Schema validation: PASSED")
        print("Classification distribution:")

        for label, count in classifications.items():
            print(f"  {label}: {count}")

    print("\nPUBLIC DATASET VERIFICATION")
    print("-" * 40)
    print(f"Total records: {total_records}")
    print(f"Unique record IDs: {len(all_ids)}")
    print(f"Potential privacy flags: {len(all_flags)}")

    for flag in all_flags:
        print(
            f"{flag['record_id']} | "
            f"{flag['category']} | "
            f"{flag['value']}"
        )

    if all_flags:
        print("\nManual review required.")
        return 1

    print("\nAutomated privacy screening: PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
