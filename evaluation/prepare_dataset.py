import json
import re
from collections import Counter
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ValidationError

from schemas import DealDetails


BASE_DIR = Path(__file__).resolve().parent

RAW_FILE = (
    BASE_DIR / "data" / "creator_email_eval_suite.jsonl"
)

RESULTS_DIR = BASE_DIR / "results"


class ExpectedAnalysis(BaseModel):
    classification: Literal[
        "brand_deal",
        "negotiation",
        "follow_up",
        "spam",
        "suspected_scam",
        "other"
    ]

    priority: Literal["high", "medium", "low"]
    risk_level: Literal["low", "medium", "high"]
    risk_indicators: list[str]
    deal_details: DealDetails
    missing_fields: list[str]

    recommended_action: Literal[
        "review_and_reply",
        "request_clarification",
        "negotiate",
        "verify_sender",
        "ignore"
    ]


def parse_completion(completion):
    """Remove Markdown fences and parse JSON."""

    if isinstance(completion, dict):
        return completion

    completion = completion.strip()

    completion = re.sub(
        r"^```(?:json)?\s*",
        "",
        completion,
        flags=re.IGNORECASE
    )

    completion = re.sub(
        r"\s*```$",
        "",
        completion
    )

    return json.loads(completion)


def validate_dataset():
    """Validate the original dataset without changing it."""

    classifications = Counter()
    risk_levels = Counter()
    compensation_types = Counter()
    actions = Counter()
    prompts = Counter()

    errors = []
    total = 0
    valid = 0

    with RAW_FILE.open(
        "r", encoding="utf-8-sig"
    ) as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            total += 1

            try:
                record = json.loads(line)

                prompt = record["enhanced_prompt"]

                if not isinstance(prompt, str) or not prompt.strip():
                    raise ValueError("Invalid email prompt")

                completion = parse_completion(
                    record["enhanced_completion"]
                )

                expected = ExpectedAnalysis.model_validate(
                    completion
                )

                classifications[expected.classification] += 1
                risk_levels[expected.risk_level] += 1

                compensation_types[
                    expected.deal_details.compensation_type
                    or "not_specified"
                ] += 1

                actions[expected.recommended_action] += 1
                prompts[prompt.strip()] += 1

                valid += 1

            except ValidationError as error:
                errors.append({
                    "line": line_number,
                    "error_type": "ValidationError",
                    "details": [
                        {
                            "field": ".".join(
                                str(part)
                                for part in item["loc"]
                            ),
                            "message": item["msg"],
                            "type": item["type"]
                        }
                        for item in error.errors()
                    ]
                })

            except Exception as error:
                errors.append({
                    "line": line_number,
                    "error_type": type(error).__name__
                })

    duplicates = sum(
        count - 1
        for count in prompts.values()
        if count > 1
    )

    report = {
        "total_records": total,
        "valid_records": valid,
        "invalid_records": total - valid,
        "exact_duplicate_prompts": duplicates,
        "classification_distribution": dict(classifications),
        "risk_distribution": dict(risk_levels),
        "compensation_distribution": dict(compensation_types),
        "recommended_actions": dict(actions),
        "validation_errors": errors
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    report_file = RESULTS_DIR / "dataset_validation.json"

    with report_file.open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(report, file, indent=4)

    print("\nCREATOR INTELLIGENCE")
    print("Dataset Validation Report")
    print("=" * 50)

    print(json.dumps(report, indent=4))

    print("\nReport saved to:")
    print(report_file)


if __name__ == "__main__":
    validate_dataset()
