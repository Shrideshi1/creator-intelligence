import json
from pathlib import Path

from evaluation.prepare_dataset import parse_completion


RAW_FILE = (
    Path(__file__).resolve().parent
    / "data"
    / "creator_email_eval_suite.jsonl"
)

INVALID_LINES = {9, 18, 53}


with RAW_FILE.open("r", encoding="utf-8-sig") as file:

    for line_number, line in enumerate(file, start=1):

        if line_number not in INVALID_LINES:
            continue

        record = json.loads(line)

        completion = parse_completion(
            record["enhanced_completion"]
        )

        exclusivity = completion["deal_details"]["exclusivity"]

        print("\n" + "=" * 50)
        print(f"Record line: {line_number}")
        print(f"Data type: {type(exclusivity).__name__}")

        print("Exclusivity value:")
        print(json.dumps(exclusivity, indent=4))

        print("=" * 50)
