import json
import re
from pathlib import Path
from collections import Counter

from evaluation.prepare_dataset import ExpectedAnalysis
from evaluation.audit_dataset import (
    EMAIL_PATTERN,
    URL_PATTERN,
    PHONE_PATTERN
)
from validators import validate_email_input


BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data" / "normalized_dataset.jsonl"
OUTPUT_FILE = BASE_DIR / "data" / "cleaned_dataset.jsonl"
REPORT_FILE = BASE_DIR / "results" / "cleaning_report.json"


SCAM_ACTION_CORRECTIONS = {
    "CI-008",
    "CI-022",
    "CI-025",
    "CI-055",
    "CI-058"
}


HEADER_PATTERN = re.compile(
    r"^\s*(Email[\s-]*ID|Subject|Sender|From|To|Body)"
    r"\s*:\s*(.*)$",
    re.IGNORECASE
)


def parse_email(prompt):
    """Convert different email formats into standard fields."""

    subject = ""
    sender = ""
    recipient = ""
    body_lines = []

    body_started = False

    for line in prompt.splitlines():

        if body_started:
            body_lines.append(line)
            continue

        if not line.strip():
            continue

        match = HEADER_PATTERN.match(line)

        if match:
            header = match.group(1).lower()
            value = match.group(2).strip()

            if header == "subject":
                subject = value

            elif header in ["sender", "from"]:
                sender = value

            elif header == "to":
                recipient = value

            elif header == "body":
                body_started = True

                if value:
                    body_lines.append(value)

            continue

        body_started = True
        body_lines.append(line)

    body = "\n".join(body_lines).strip()

    if recipient:
        body = f"To: {recipient}\n\n{body}"

    return subject, sender, body


def sanitize_text(text, counters):
    """Replace contact details with nonfunctional placeholders."""

    def replace_email(match):
        counters["email_replacements"] += 1

        address = match.group(0)
        domain = address.rsplit("@", 1)[1].lower()

        # Preserve domain spelling as a potential risk signal,
        # but make the resulting address nonfunctional.
        return f"contact@{domain}.invalid"

    def replace_url(match):
        counters["url_replacements"] += 1

        return "[REDACTED_URL]"

    def replace_phone(match):
        counters["possible_phone_replacements"] += 1

        return "[REDACTED_PHONE]"

    text = URL_PATTERN.sub(replace_url, text)
    text = EMAIL_PATTERN.sub(replace_email, text)
    text = PHONE_PATTERN.sub(replace_phone, text)

    return text


def sanitize_structure(value, counters):
    """Sanitize strings inside nested reference labels."""

    if isinstance(value, str):
        return sanitize_text(value, counters)

    if isinstance(value, list):
        return [
            sanitize_structure(item, counters)
            for item in value
        ]

    if isinstance(value, dict):
        return {
            key: sanitize_structure(item, counters)
            for key, item in value.items()
        }

    return value


def clean_dataset():

    cleaned_records = []
    errors = []
    changes = []

    counters = Counter()
    classifications = Counter()

    total = 0

    with INPUT_FILE.open(
        "r", encoding="utf-8"
    ) as file:

        for line in file:

            if not line.strip():
                continue

            total += 1

            record = json.loads(line)
            record_id = record["record_id"]

            try:

                local_counts = Counter()

                subject, sender, body = parse_email(
                    record["prompt"]
                )

                subject = sanitize_text(
                    subject, local_counts
                )

                sender = sanitize_text(
                    sender, local_counts
                )

                body = sanitize_text(
                    body, local_counts
                )

                subject, sender, body = validate_email_input(
                    subject, sender, body
                )

                expected = sanitize_structure(
                    record["expected"],
                    local_counts
                )

                action_changed = False

                if record_id in SCAM_ACTION_CORRECTIONS:

                    if expected["classification"] != "suspected_scam":
                        raise ValueError(
                            "Unexpected classification"
                        )

                    if expected["recommended_action"] != "ignore":
                        raise ValueError(
                            "Unexpected original action"
                        )

                    expected["recommended_action"] = (
                        "verify_sender"
                    )

                    action_changed = True

                validated = ExpectedAnalysis.model_validate(
                    expected
                )

                cleaned_records.append({
                    "record_id": record_id,
                    "source_line": record["source_line"],
                    "source": "adaption_synthetic",
                    "input": {
                        "subject": subject,
                        "sender": sender,
                        "body": body
                    },
                    "expected": validated.model_dump(
                        mode="json"
                    )
                })

                classifications[
                    validated.classification
                ] += 1

                counters.update(local_counts)

                if local_counts or action_changed:

                    changes.append({
                        "record_id": record_id,
                        "sanitization": dict(local_counts),
                        "action_corrected": action_changed
                    })

            except Exception as error:

                errors.append({
                    "record_id": record_id,
                    "error_type": type(error).__name__
                })

    with OUTPUT_FILE.open(
        "w", encoding="utf-8"
    ) as file:

        for record in cleaned_records:

            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                ) + "\n"
            )

    report = {
        "total_records": total,
        "cleaned_records": len(cleaned_records),
        "failed_records": len(errors),

        "classification_distribution": dict(
            classifications
        ),

        "sanitization_counts": dict(counters),

        "scam_actions_corrected": sum(
            item["action_corrected"]
            for item in changes
        ),

        "empty_subjects": sum(
            not record["input"]["subject"]
            for record in cleaned_records
        ),

        "empty_senders": sum(
            not record["input"]["sender"]
            for record in cleaned_records
        ),

        "changes": changes,
        "errors": errors
    }

    REPORT_FILE.parent.mkdir(
        parents=True, exist_ok=True
    )

    with REPORT_FILE.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=4)

    print("\nCREATOR INTELLIGENCE")
    print("Dataset Cleaning Report")
    print("=" * 50)
    print(json.dumps(report, indent=4))

    print("\nCleaned dataset:")
    print(OUTPUT_FILE)

    print("\nAudit report:")
    print(REPORT_FILE)


if __name__ == "__main__":
    clean_dataset()
