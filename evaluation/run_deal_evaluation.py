
import json
import sys
import time
from pathlib import Path
from collections import Counter
from statistics import mean, median

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from ai_engine import analyze_email

BASE_DIR = Path(__file__).resolve().parent

DATASET_FILE = BASE_DIR / "public" / "deal_benchmark.jsonl"
RESULTS_FILE = BASE_DIR / "results" / "deal_predictions.jsonl"
METRICS_FILE = BASE_DIR / "results" / "deal_metrics.json"

ANALYSIS_FIELDS = [
    "classification",
    "priority",
    "risk_level",
    "recommended_action"
]

DEAL_FIELDS = [
    "compensation_amount",
    "currency",
    "compensation_type",
    "campaign_deadline",
    "platforms",
    "deliverables",
    "usage_rights",
    "exclusivity"
]


def normalize(value):
    if isinstance(value, str):
        return " ".join(value.casefold().split())

    if isinstance(value, list):
        return sorted(normalize(item) for item in value)

    return value


def compare(expected, actual):
    return normalize(expected) == normalize(actual)


def check_reply(reply):
    if reply is None:
        return {
            "reply_generated": False,
            "nonempty_subject": False,
            "nonempty_body": False,
            "under_150_words": False,
            "correct_signature": False
        }

    subject = reply["subject"].strip()
    body = reply["body"].strip()

    return {
        "reply_generated": True,
        "nonempty_subject": bool(subject),
        "nonempty_body": bool(body),
        "under_150_words": len(body.split()) < 150,
        "correct_signature": body.endswith(
            "Best regards,\nTalent Management Team"
        )
    }


def run_evaluation():
    with DATASET_FILE.open(
        "r", encoding="utf-8-sig"
    ) as file:
        records = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    if not records:
        raise ValueError("Empty benchmark.")

    total = len(records)

    results = []
    analysis_correct = Counter()
    deal_correct = Counter()
    populated_correct = Counter()
    populated_total = Counter()
    reply_correct = Counter()

    latencies = []
    successful = 0
    failed = 0
    complete_reply_checks = 0

    print("\nLEGITIMATE DEAL EVALUATION")
    print("=" * 55)
    print(f"Total records: {total}\n")

    for index, record in enumerate(records, start=1):
        record_id = record["record_id"]
        email = record["input"]
        expected = record["expected"]

        for field in DEAL_FIELDS:
            value = expected["deal_details"][field]

            if value is not None and value != [] and value != "":
                populated_total[field] += 1

        start = time.perf_counter()

        try:
            analysis = analyze_email(
                subject=email["subject"],
                sender=email["sender"],
                body=email["body"]
            )

            elapsed = time.perf_counter() - start
            actual = analysis.model_dump(mode="json")

            analysis_checks = {
                field: compare(
                    expected[field],
                    actual[field]
                )
                for field in ANALYSIS_FIELDS
            }

            deal_checks = {
                field: compare(
                    expected["deal_details"][field],
                    actual["deal_details"][field]
                )
                for field in DEAL_FIELDS
            }

            reply_checks = check_reply(actual["reply"])

            for field, passed in analysis_checks.items():
                analysis_correct[field] += int(passed)

            for field, passed in deal_checks.items():
                deal_correct[field] += int(passed)

                value = expected["deal_details"][field]

                if (
                    value is not None
                    and value != []
                    and value != ""
                ):
                    populated_correct[field] += int(passed)

            for field, passed in reply_checks.items():
                reply_correct[field] += int(passed)

            complete_reply_checks += int(
                all(reply_checks.values())
            )

            successful += 1
            latencies.append(elapsed)

            results.append({
                "record_id": record_id,
                "source": record["source"],
                "status": "success",
                "processing_time": round(elapsed, 3),
                "expected": expected,
                "actual": actual,
                "analysis_checks": analysis_checks,
                "deal_checks": deal_checks,
                "reply_checks": reply_checks
            })

            matched = sum(deal_checks.values())

            print(
                f"[{index}/{total}] "
                f"{record_id} | "
                f"{actual['classification']} | "
                f"Extraction: {matched}/{len(DEAL_FIELDS)} | "
                f"Reply: {'PASS' if all(reply_checks.values()) else 'REVIEW'} | "
                f"{elapsed:.2f}s"
            )

        except Exception as error:
            failed += 1

            results.append({
                "record_id": record_id,
                "status": "error",
                "error_type": type(error).__name__
            })

            print(
                f"[{index}/{total}] "
                f"{record_id} | ERROR | "
                f"{type(error).__name__}"
            )

        if index < total:
            time.sleep(1)

    metrics = {
        "benchmark": "legitimate_deal_subset",
        "total_records": total,
        "successful_requests": successful,
        "failed_requests": failed,

        "request_success_rate": round(
            successful / total * 100, 2
        ),

        "analysis_accuracy": {
            field: round(
                analysis_correct[field] / total * 100, 2
            )
            for field in ANALYSIS_FIELDS
        },

        "extraction_exact_match": {
            field: round(
                deal_correct[field] / total * 100, 2
            )
            for field in DEAL_FIELDS
        },

        "populated_field_exact_match": {
            field: {
                "correct": populated_correct[field],
                "total": populated_total[field],
                "percentage": (
                    round(
                        populated_correct[field]
                        / populated_total[field] * 100,
                        2
                    )
                    if populated_total[field] else None
                )
            }
            for field in DEAL_FIELDS
        },

        "overall_extraction_exact_match": round(
            sum(deal_correct.values())
            / (total * len(DEAL_FIELDS)) * 100,
            2
        ),

        "reply_format_checks": {
            field: round(
                reply_correct[field] / total * 100, 2
            )
            for field in [
                "reply_generated",
                "nonempty_subject",
                "nonempty_body",
                "under_150_words",
                "correct_signature"
            ]
        },

        "complete_reply_format_pass_rate": round(
            complete_reply_checks / total * 100, 2
        ),

        "average_latency_seconds": (
            round(mean(latencies), 3)
            if latencies else None
        ),

        "median_latency_seconds": (
            round(median(latencies), 3)
            if latencies else None
        ),

        "maximum_latency_seconds": (
            round(max(latencies), 3)
            if latencies else None
        )
    }

    RESULTS_FILE.parent.mkdir(
        parents=True, exist_ok=True
    )

    with RESULTS_FILE.open(
        "w", encoding="utf-8"
    ) as file:
        for result in results:
            file.write(
                json.dumps(result, ensure_ascii=False)
                + "\n"
            )

    with METRICS_FILE.open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(metrics, file, indent=4)

    print("\nDEAL EVALUATION SUMMARY")
    print("=" * 55)
    print(json.dumps(metrics, indent=4))

    print(f"\nPredictions: {RESULTS_FILE}")
    print(f"Metrics: {METRICS_FILE}")


if __name__ == "__main__":
    run_evaluation()
