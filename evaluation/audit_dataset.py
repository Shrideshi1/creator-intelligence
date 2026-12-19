import json
import re
from collections import Counter
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = (
    BASE_DIR / "data" / "normalized_dataset.jsonl"
)

REPORT_FILE = (
    BASE_DIR / "results" / "dataset_audit.json"
)


EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

URL_PATTERN = re.compile(
    r"https?://[^\s<>]+|www\.[^\s<>]+",
    re.IGNORECASE
)

PHONE_PATTERN = re.compile(
    r"(?<!\d)(?:\+?1[\s.-]?)?"
    r"(?:\(\d{3}\)|\d{3})"
    r"[\s.-]?\d{3}[\s.-]?\d{4}(?!\d)"
)


def audit_dataset():

    classifications = Counter()
    risk_levels = Counter()
    record_ids = Counter()

    privacy_flags = []
    formatting_flags = []
    label_flags = []

    total = 0

    with DATA_FILE.open(
        "r", encoding="utf-8"
    ) as file:

        for line in file:

            if not line.strip():
                continue

            record = json.loads(line)

            total += 1

            record_id = record["record_id"]
            prompt = record["prompt"]
            expected = record["expected"]

            classification = expected["classification"]
            risk_level = expected["risk_level"]
            action = expected["recommended_action"]

            classifications[classification] += 1
            risk_levels[risk_level] += 1
            record_ids[record_id] += 1

            # Privacy and potentially unsafe content.
            emails = EMAIL_PATTERN.findall(prompt)
            urls = URL_PATTERN.findall(prompt)
            phones = PHONE_PATTERN.findall(prompt)

            if emails or urls or phones:

                privacy_flags.append({
                    "record_id": record_id,
                    "email_count": len(emails),
                    "url_count": len(urls),
                    "possible_phone_count": len(phones)
                })

            # Check expected email input structure.
            missing_headers = []

            for header in ["Subject", "Sender", "Body"]:

                pattern = (
                    rf"^\s*{header}\s*:"
                )

                if not re.search(
                    pattern,
                    prompt,
                    flags=re.IGNORECASE | re.MULTILINE
                ):
                    missing_headers.append(header)

            if missing_headers:

                formatting_flags.append({
                    "record_id": record_id,
                    "missing_standard_headers": (
                        missing_headers
                    )
                })

            # Check consistency with application policy.
            issues = []

            if classification == "suspected_scam":

                if action != "verify_sender":
                    issues.append(
                        "Scam action should be verify_sender"
                    )

                if risk_level != "high":
                    issues.append(
                        "Scam risk should be high"
                    )

                if expected["priority"] != "high":
                    issues.append(
                        "Scam priority should be high"
                    )

            if classification == "spam":

                if action != "ignore":
                    issues.append(
                        "Spam action should be ignore"
                    )

            if classification in [
                "spam",
                "suspected_scam",
                "other"
            ]:

                if expected["missing_fields"]:
                    issues.append(
                        "Missing fields should be empty"
                    )

            if issues:

                label_flags.append({
                    "record_id": record_id,
                    "classification": classification,
                    "issues": issues
                })

    categories = [
        "brand_deal",
        "negotiation",
        "follow_up",
        "spam",
        "suspected_scam",
        "other"
    ]

    report = {
        "total_records": total,

        "classification_distribution": {
            category: classifications[category]
            for category in categories
        },

        "risk_distribution": dict(risk_levels),

        "duplicate_record_ids": [
            record_id
            for record_id, count in record_ids.items()
            if count > 1
        ],

        "privacy_flagged_records": len(privacy_flags),
        "formatting_flagged_records": len(formatting_flags),
        "label_flagged_records": len(label_flags),

        "privacy_flags": privacy_flags,
        "formatting_flags": formatting_flags,
        "label_flags": label_flags
    }

    REPORT_FILE.parent.mkdir(
        parents=True, exist_ok=True
    )

    with REPORT_FILE.open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(report, file, indent=4)

    print("\nCREATOR INTELLIGENCE")
    print("Dataset Audit Report")
    print("=" * 50)
    print(json.dumps(report, indent=4))

    print("\nReport saved to:")
    print(REPORT_FILE)


if __name__ == "__main__":
    audit_dataset()
