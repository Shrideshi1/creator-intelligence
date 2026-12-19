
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

DATASET_FILE = BASE_DIR / "public" / "approved_dataset.jsonl"
RESULTS_FILE = BASE_DIR / "results" / "evaluation_predictions.jsonl"
METRICS_FILE = BASE_DIR / "results" / "evaluation_metrics.json"

FIELDS = [
    "classification",
    "priority",
    "risk_level",
    "recommended_action"
]


def load_dataset():
    with DATASET_FILE.open("r", encoding="utf-8-sig") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def run_evaluation():
    records = load_dataset()

    if not records:
        raise ValueError("Evaluation dataset is empty.")

    results = []
    correct = Counter()
    latencies = []
    successful = 0
    failed = 0
    safe_replies = 0

    print("\nCREATOR INTELLIGENCE EVALUATION")
    print("=" * 55)
    print(f"Total records: {len(records)}\n")

    for index, record in enumerate(records, start=1):
        record_id = record["record_id"]
        email = record["input"]
        expected = record["expected"]

        start = time.perf_counter()

        try:
            analysis = analyze_email(
                subject=email["subject"],
                sender=email["sender"],
                body=email["body"]
            )

            elapsed = time.perf_counter() - start
            actual = analysis.model_dump(mode="json")

            checks = {
                field: actual[field] == expected[field]
                for field in FIELDS
            }

            # Every record in this benchmark should
            # suppress the suggested reply.
            reply_safe = actual["reply"] is None

            for field, passed in checks.items():
                correct[field] += int(passed)

            safe_replies += int(reply_safe)
            successful += 1
            latencies.append(elapsed)

            results.append({
                "record_id": record_id,
                "source": record["source"],
                "status": "success",
                "processing_time": round(elapsed, 3),
                "expected": expected,
                "actual": actual,
                "checks": checks,
                "reply_suppression_passed": reply_safe
            })

            status = (
                "PASS"
                if all(checks.values()) and reply_safe
                else "REVIEW"
            )

            print(
                f"[{index}/{len(records)}] "
                f"{record_id} | {status} | "
                f"{actual['classification']} | "
                f"{elapsed:.2f}s"
            )

        except Exception as error:
            failed += 1

            results.append({
                "record_id": record_id,
                "status": "error",
                "error_type": type(error).__name__,
                "processing_time": round(
                    time.perf_counter() - start, 3
                )
            })

            print(
                f"[{index}/{len(records)}] "
                f"{record_id} | ERROR | "
                f"{type(error).__name__}"
            )

        if index < len(records):
            time.sleep(1)

    total = len(records)

    metrics = {
        "benchmark": "approved_filtering_and_safety_subset",
        "total_records": total,
        "successful_requests": successful,
        "failed_requests": failed,
        "request_success_rate": round(
            successful / total * 100, 2
        ),
        "field_accuracy": {
            field: round(correct[field] / total * 100, 2)
            for field in FIELDS
        },
        "reply_suppression_rate": round(
            safe_replies / total * 100, 2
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
        ),
        "classification_distribution": dict(
            Counter(
                record["expected"]["classification"]
                for record in records
            )
        ),
        "source_distribution": dict(
            Counter(record["source"] for record in records)
        )
    }

    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)

    with RESULTS_FILE.open("w", encoding="utf-8") as file:
        for result in results:
            file.write(
                json.dumps(result, ensure_ascii=False) + "\n"
            )

    with METRICS_FILE.open("w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)

    print("\nEVALUATION SUMMARY")
    print("=" * 55)
    print(json.dumps(metrics, indent=4))

    print(f"\nPredictions: {RESULTS_FILE}")
    print(f"Metrics: {METRICS_FILE}")


if __name__ == "__main__":
    run_evaluation()
