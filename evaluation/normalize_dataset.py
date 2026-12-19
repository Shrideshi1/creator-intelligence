import json
from pathlib import Path

from evaluation.prepare_dataset import (
    ExpectedAnalysis,
    parse_completion
)


BASE_DIR = Path(__file__).resolve().parent

RAW_FILE = (
    BASE_DIR / "data" / "creator_email_eval_suite.jsonl"
)

OUTPUT_FILE = (
    BASE_DIR / "data" / "normalized_dataset.jsonl"
)

AUDIT_FILE = (
    BASE_DIR / "results" / "normalization_report.json"
)


# Corrections based on original email evidence.
CORRECTIONS = {
    9: "Exclusive rights to the story for 12 months",
    18: "Exclusive usage rights for 6 months across all social channels",
    53: "Exclusive content rights for 6 months post-campaign"
}


def normalize_dataset():

    normalized_records = []
    changes = []
    errors = []
    total = 0

    with RAW_FILE.open(
        "r", encoding="utf-8-sig"
    ) as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            total += 1

            try:
                record = json.loads(line)

                completion = parse_completion(
                    record["enhanced_completion"]
                )

                details = completion["deal_details"]

                if line_number in CORRECTIONS:

                    if details["exclusivity"] is not True:
                        raise ValueError(
                            "Unexpected original exclusivity value"
                        )

                    old_exclusivity = details["exclusivity"]
                    old_usage_rights = details["usage_rights"]

                    details["exclusivity"] = None

                    details["usage_rights"] = CORRECTIONS[
                        line_number
                    ]

                    changes.append({
                        "source_line": line_number,
                        "original_exclusivity": old_exclusivity,
                        "normalized_exclusivity": None,
                        "original_usage_rights": old_usage_rights,
                        "normalized_usage_rights": (
                            details["usage_rights"]
                        ),
                        "reason": (
                            "Email specifies exclusive content "
                            "rights, not creator exclusivity"
                        )
                    })

                expected = ExpectedAnalysis.model_validate(
                    completion
                )

                normalized_records.append({
                    "record_id": f"CI-{line_number:03d}",
                    "source_line": line_number,
                    "prompt": record["enhanced_prompt"],
                    "expected": expected.model_dump(mode="json")
                })

            except Exception as error:

                errors.append({
                    "source_line": line_number,
                    "error_type": type(error).__name__
                })

    with OUTPUT_FILE.open(
        "w", encoding="utf-8"
    ) as file:

        for record in normalized_records:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    report = {
        "total_records": total,
        "valid_records": len(normalized_records),
        "invalid_records": len(errors),
        "corrected_records": len(changes),
        "changes": changes,
        "errors": errors
    }

    AUDIT_FILE.parent.mkdir(
        parents=True, exist_ok=True
    )

    with AUDIT_FILE.open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(report, file, indent=4)

    print("\nCREATOR INTELLIGENCE")
    print("Dataset Normalization Report")
    print("=" * 50)
    print(json.dumps(report, indent=4))

    print("\nNormalized dataset:")
    print(OUTPUT_FILE)

    print("\nAudit report:")
    print(AUDIT_FILE)


if __name__ == "__main__":
    normalize_dataset()
