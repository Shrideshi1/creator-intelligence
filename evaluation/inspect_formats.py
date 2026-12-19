import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = (
    BASE_DIR / "data" / "normalized_dataset.jsonl"
)

AUDIT_FILE = (
    BASE_DIR / "results" / "dataset_audit.json"
)


with AUDIT_FILE.open("r", encoding="utf-8") as file:
    audit = json.load(file)


flagged_ids = {
    item["record_id"]
    for item in audit["formatting_flags"]
}


with DATA_FILE.open("r", encoding="utf-8") as file:

    for line in file:

        if not line.strip():
            continue

        record = json.loads(line)

        if record["record_id"] not in flagged_ids:
            continue

        prompt = record["prompt"]

        print("\n" + "=" * 60)
        print("Record:", record["record_id"])
        print("Classification:", record["expected"]["classification"])
        print("-" * 60)

        print(prompt[:350])

        print("=" * 60)
