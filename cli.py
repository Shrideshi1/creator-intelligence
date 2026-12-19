
import argparse
import json
import sys
import time
from pathlib import Path

from validators import validate_email_input


PROJECT_ROOT = Path(__file__).resolve().parent

DEFAULT_INPUT = PROJECT_ROOT / "arena" / "cases.jsonl"
DEFAULT_OUTPUT = PROJECT_ROOT / "arena" / "answers.json"


def load_cases(input_path):
    cases = []
    seen_ids = set()

    with input_path.open(
        "r", encoding="utf-8-sig"
    ) as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                case = json.loads(line)

                if not isinstance(case, dict):
                    raise ValueError(
                        "Each case must be a JSON object."
                    )

                case_id = case.get("case_id")

                if not isinstance(case_id, str):
                    raise ValueError(
                        "case_id must be a string."
                    )

                case_id = case_id.strip()

                if not case_id:
                    raise ValueError(
                        "case_id cannot be empty."
                    )

                if case_id in seen_ids:
                    raise ValueError(
                        "Duplicate case_id."
                    )

                subject, sender, body = validate_email_input(
                    case.get("subject", ""),
                    case.get("sender", ""),
                    case.get("body", "")
                )

                seen_ids.add(case_id)

                cases.append({
                    "case_id": case_id,
                    "subject": subject,
                    "sender": sender,
                    "body": body
                })

            except (ValueError, TypeError) as error:
                raise ValueError(
                    f"Invalid input at line {line_number}: "
                    f"{error}"
                ) from error

    if not cases:
        raise ValueError("Input contains no cases.")

    return cases


def process_case(case, analyze_email):
    start = time.perf_counter()

    try:
        analysis = analyze_email(
            subject=case["subject"],
            sender=case["sender"],
            body=case["body"]
        )

        elapsed = time.perf_counter() - start

        return {
            "case_id": case["case_id"],
            "status": "success",
            "processing_time_seconds": round(elapsed, 3),
            "answer": analysis.model_dump(mode="json")
        }

    except Exception as error:
        elapsed = time.perf_counter() - start

        return {
            "case_id": case["case_id"],
            "status": "error",
            "processing_time_seconds": round(elapsed, 3),
            "error_type": type(error).__name__,
            "answer": None
        }


def save_answers(answers, output_path):
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_path = output_path.with_name(
        output_path.name + ".tmp"
    )

    with temporary_path.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(
            answers,
            file,
            indent=4,
            ensure_ascii=False
        )

        file.write("\n")

    temporary_path.replace(output_path)


def main():
    parser = argparse.ArgumentParser(
        description=(
            "Creator Intelligence: "
            "AI-powered creator email analysis."
        )
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help="Path to JSONL email cases."
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Path to JSON predictions."
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=1.0,
        help="Delay between API requests in seconds."
    )

    args = parser.parse_args()

    if not 0 <= args.delay <= 60:
        parser.error(
            "--delay must be between 0 and 60 seconds."
        )

    if args.input.resolve() == args.output.resolve():
        parser.error(
            "Input and output paths must be different."
        )

    try:
        cases = load_cases(args.input)

        from ai_engine import analyze_email

    except Exception as error:
        print(
            f"Initialization failed: {type(error).__name__}",
            file=sys.stderr
        )

        if isinstance(error, ValueError):
            print(str(error), file=sys.stderr)

        return 1

    print("\nCREATOR INTELLIGENCE — ARENA")
    print("=" * 55)
    print(f"Input: {args.input}")
    print(f"Cases: {len(cases)}\n")

    answers = []

    for index, case in enumerate(cases, start=1):

        result = process_case(case, analyze_email)
        answers.append(result)

        if result["status"] == "success":

            classification = result["answer"]["classification"]

            print(
                f"[{index}/{len(cases)}] "
                f"{case['case_id']} | "
                f"{classification} | "
                f"{result['processing_time_seconds']:.2f}s"
            )

        else:
            print(
                f"[{index}/{len(cases)}] "
                f"{case['case_id']} | ERROR | "
                f"{result['error_type']}"
            )

        if index < len(cases):
            time.sleep(args.delay)

    try:
        save_answers(answers, args.output)

    except OSError as error:
        print(
            f"Unable to save output: "
            f"{type(error).__name__}",
            file=sys.stderr
        )

        return 1

    successful = sum(
        answer["status"] == "success"
        for answer in answers
    )

    failed = len(answers) - successful

    print("\nARENA SUMMARY")
    print("=" * 55)
    print(f"Total cases: {len(answers)}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")
    print(f"Output: {args.output}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
