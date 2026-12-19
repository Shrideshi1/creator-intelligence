import argparse
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "data" / "combined_dataset.jsonl"

REVIEW_FILE = BASE_DIR / "results" / "human_review.json"


def load_records():

    with DATA_FILE.open("r", encoding="utf-8") as file:

        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def display_record(record):

    email = record["input"]

    print("\n" + "=" * 70)

    print("Record ID:", record["record_id"])
    print("Source:", record["source"])

    print("-" * 70)

    print("Subject:", email["subject"])
    print("Sender:", email["sender"])

    print("\nEMAIL BODY:\n")
    print(email["body"])

    print("\nEXPECTED ANALYSIS:\n")

    print(json.dumps(
        record["expected"],
        indent=4,
        ensure_ascii=False
    ))

    print("=" * 70)


def load_review():

    if not REVIEW_FILE.exists():
        return {}

    with REVIEW_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_review(review):

    REVIEW_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with REVIEW_FILE.open("w", encoding="utf-8") as file:

        json.dump(
            review,
            file,
            indent=4,
            ensure_ascii=False
        )


def review_records(records):

    review = load_review()

    for record in records:

        record_id = record["record_id"]

        if record_id in review:
            continue

        display_record(record)

        print("\nREVIEW CHECKLIST")
        print("1. Email content is complete and readable.")
        print("2. No private or identifying information.")
        print("3. Classification matches the email.")
        print("4. Risk and priority are reasonable.")
        print("5. Deal details are supported by the email.")
        print("6. Missing fields and action are appropriate.")

        print("\n[A] Approve")
        print("[F] Flag for correction")
        print("[E] Exclude")
        print("[S] Skip")
        print("[Q] Save and quit")

        while True:

            decision = input(
                "\nDecision: "
            ).strip().lower()

            if decision in ["a", "f", "e", "s", "q"]:
                break

            print("Please enter A, F, E, S or Q.")

        if decision == "q":
            break

        if decision == "s":
            continue

        status_map = {
            "a": "approved",
            "f": "flagged",
            "e": "excluded"
        }

        notes = input(
            "Review notes (optional): "
        ).strip()

        review[record_id] = {
            "status": status_map[decision],
            "notes": notes
        }

        save_review(review)

    valid_ids = {
        record["record_id"]
        for record in records
    }

    current_review = {
        record_id: result
        for record_id, result in review.items()
        if record_id in valid_ids
    }

    summary = {
        "total_records": len(records),

        "reviewed": len(current_review),

        "approved": sum(
            result["status"] == "approved"
            for result in current_review.values()
        ),

        "flagged": sum(
            result["status"] == "flagged"
            for result in current_review.values()
        ),

        "excluded": sum(
            result["status"] == "excluded"
            for result in current_review.values()
        ),

        "pending": len(records) - len(current_review)
    }

    print("\nHUMAN REVIEW SUMMARY")
    print(json.dumps(summary, indent=4))


def main():

    parser = argparse.ArgumentParser(
        description="Review synthetic evaluation records"
    )

    parser.add_argument(
        "--ids",
        nargs="+",
        help="Display specific record IDs"
    )

    parser.add_argument(
        "--review",
        action="store_true",
        help="Start or resume interactive human review"
    )

    args = parser.parse_args()

    records = load_records()

    if args.ids:

        requested_ids = set(args.ids)

        found_ids = set()

        for record in records:

            if record["record_id"] in requested_ids:

                display_record(record)

                found_ids.add(record["record_id"])

        missing_ids = requested_ids - found_ids

        if missing_ids:
            print("Unknown IDs:", sorted(missing_ids))

    elif args.review:

        review_records(records)

    else:

        parser.print_help()


if __name__ == "__main__":
    main()
