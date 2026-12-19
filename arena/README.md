# Creator Intelligence - Arena Interface

## Overview

Creator Intelligence provides a command-line interface for automated creator partnership email analysis.

The CLI uses the same Gemini-powered analysis engine, Pydantic schemas, input validation and deterministic safety safeguards as the Flask web application.

## Setup

From the repository root, install the dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` and configure your Gemini API key and model.

## Run Arena Evaluation

```bash
python cli.py
```

The default input is `arena/cases.jsonl`.

The generated output is `arena/answers.json`.

Custom input and output paths are supported:

```bash
python cli.py --input arena/cases.jsonl --output arena/answers.json --delay 1
```

## Input Format

Each line must contain a JSON object with a unique case ID and email content.

```json
{"case_id":"EXAMPLE-001","subject":"Creator partnership","sender":"contact@brand.example","body":"We would like to propose a paid collaboration."}
```

## Output Format

The output is a JSON array containing:

- `case_id`: Unique input identifier.
- `status`: Success or error.
- `processing_time_seconds`: Measured processing latency.
- `answer`: Structured AI analysis, or null on failure.
- `error_type`: Exception type when processing fails.

Successful answers contain email classification, priority, summary, risk assessment, structured deal details, missing fields, recommended action and a draft reply when appropriate.

## Execution Behavior

- Validates all inputs before processing.
- Rejects duplicate case identifiers.
- Continues processing after individual API failures.
- Uses the existing API retry configuration.
- Writes results using temporary-file replacement.
- Returns exit code 0 when all cases succeed.
- Returns a nonzero exit code when execution fails.

## Local Arena Evaluation

| Metric | Result |
|---|---:|
| Synthetic cases | 12 |
| Successful requests | 12/12 |
| Classification accuracy | 91.67% |
| Average AI latency | 1.509 seconds |
| Expected unsafe or irrelevant reply suppression | 5/5 |

All predictions in `answers.json` were generated automatically by the AI engine.

The test emails are synthetic and use reserved example domains.

## Known Limitations

- Post-campaign analytics requests may be incorrectly classified as unrelated emails.
- Affiliate commission percentages are not represented by a dedicated structured field.
- Some follow-up replies may request information unnecessarily.
- AI-generated replies require human review before sending.
- Model outputs and processing times may vary between executions.
- The local benchmark is small and synthetic and does not establish real-world accuracy.

## Arena Compatibility

This interface uses a provisional, documented JSONL input and JSON output format because an official Arena schema has not been confirmed.

The included cases and results represent local evaluation, not official Arena judging results.