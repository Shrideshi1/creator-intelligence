import json
import re
from pathlib import Path
from collections import Counter, defaultdict
from difflib import SequenceMatcher

from evaluation.prepare_dataset import ExpectedAnalysis
from evaluation.audit_dataset import (
    EMAIL_PATTERN,
    URL_PATTERN,
    PHONE_PATTERN
)
from validators import validate_email_input


BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "data" / "combined_dataset.jsonl"

REPORT_FILE = (
    BASE_DIR / "results" / "final_verification.json"
)

SIMILARITY_THRESHOLD = 0.80


def normalize_text(text):

    text = text.casefold()

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def find_contact_flags(text):

    emails = EMAIL_PATTERN.findall(text)

    non_reserved_emails = [
        email for email in emails
        if not email.lower().endswith(".invalid")
    ]

    return {
        "non_reserved_email_count": len(non_reserved_emails),
        "url_count": len(URL_PATTERN.findall(text)),
        "possible_phone_count": len(PHONE_PATTERN.findall(text))
    }


def verify_dataset():

    with DATA_FILE.open("r", encoding="utf-8") as file:

        records = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    classifications = Counter()
    sources = Counter()
    ids = Counter()

    exact_content = defaultdict(list)

    validation_errors = []
    privacy_flags = []
    policy_flags = []
    similar_pairs = []

    valid_records = []

    for record in records:

        record_id = record["record_id"]

        ids[record_id] += 1

        try:

            email = record["input"]

            subject, sender, body = validate_email_input(
                email["subject"],
                email["sender"],
                email["body"]
            )

            expected = ExpectedAnalysis.model_validate(
                record["expected"]
            )

            classifications[expected.classification] += 1

            sources[record["source"]] += 1

            normalized_body = normalize_text(body)

            exact_content[normalized_body].append(record_id)

            valid_records.append({
                "record_id": record_id,
                "body": normalized_body
            })

            complete_text = json.dumps(
                {
                    "input": email,
                    "expected": record["expected"]
                },
                ensure_ascii=False
            )

            contact_flags = find_contact_flags(
                complete_text
            )

            if any(contact_flags.values()):

                privacy_flags.append({
                    "record_id": record_id,
                    **contact_flags
                })

            issues = []

            if not subject:
                issues.append("Empty subject")

            if not sender:
                issues.append("Empty sender")

            if expected.classification == "suspected_scam":

                if expected.risk_level != "high":
                    issues.append("Scam risk is not high")

                if expected.priority != "high":
                    issues.append("Scam priority is not high")

                if expected.recommended_action != "verify_sender":
                    issues.append("Unexpected scam action")

            if expected.classification == "spam":

                if expected.recommended_action != "ignore":
                    issues.append("Unexpected spam action")

            if expected.classification in [
                "spam",
                "suspected_scam",
                "other"
            ]:

                if expected.missing_fields:
                    issues.append(
                        "Unexpected missing fields"
                    )

            if (
                expected.risk_level == "high"
                and expected.recommended_action != "verify_sender"
            ):
                issues.append(
                    "High-risk action requires review"
                )

            if issues:

                policy_flags.append({
                    "record_id": record_id,
                    "issues": issues
                })

        except Exception as error:

            validation_errors.append({
                "record_id": record_id,
                "error_type": type(error).__name__
            })

    # Exact duplicate email bodies.
    duplicate_content_groups = [
        record_ids
        for record_ids in exact_content.values()
        if len(record_ids) > 1
    ]

    # Screen for near-duplicate email bodies.
    for i, first in enumerate(valid_records):

        for second in valid_records[i + 1:]:

            similarity = SequenceMatcher(
                None,
                first["body"],
                second["body"],
                autojunk=False
            ).ratio()

            if similarity >= SIMILARITY_THRESHOLD:

                similar_pairs.append({
                    "record_1": first["record_id"],
                    "record_2": second["record_id"],
                    "similarity": round(similarity, 4)
                })

    similar_pairs.sort(
        key=lambda item: item["similarity"],
        reverse=True
    )

    report = {
        "total_records": len(records),

        "valid_records": len(valid_records),

        "invalid_records": len(validation_errors),

        "classification_distribution": dict(
            classifications
        ),

        "source_distribution": dict(sources),

        "duplicate_record_ids": [
            record_id
            for record_id, count in ids.items()
            if count > 1
        ],

        "exact_duplicate_content_groups": (
            duplicate_content_groups
        ),

        "similarity_threshold": SIMILARITY_THRESHOLD,

        "near_duplicate_pairs": similar_pairs,

        "privacy_flagged_records": len(privacy_flags),

        "privacy_flags": privacy_flags,

        "policy_flagged_records": len(policy_flags),

        "policy_flags": policy_flags,

        "validation_errors": validation_errors,

        "human_review_status": "pending"
    }

    REPORT_FILE.parent.mkdir(
        parents=True, exist_ok=True
    )

    with REPORT_FILE.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=4)

    print("\nCREATOR INTELLIGENCE")
    print("Final Dataset Verification Report")
    print("=" * 50)
    print(json.dumps(report, indent=4))

    print("\nReport saved to:")
    print(REPORT_FILE)


if __name__ == "__main__":
    verify_dataset()
