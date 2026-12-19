# Creator Intelligence - Evaluation and Reproducibility

## 1. Overview

Creator Intelligence evaluates incoming creator partnership emails using Gemini structured outputs, Pydantic validation and deterministic safety safeguards.

The evaluation framework measures classification, deal extraction, risk assessment, recommended actions, reply generation and processing latency.

All benchmark emails are synthetic. No private creator correspondence was intentionally used.

## 2. Dataset Development

Adaption was used to generate an initial dataset of 70 synthetic email scenarios.

The dataset preparation pipeline included:

- Schema validation
- Normalization of three invalid records
- Email structure parsing
- Contact information and URL sanitization
- Reference-label consistency checks
- Duplicate detection
- Twenty supplemental ChatGPT-assisted synthetic scenarios
- AI-assisted manual review

The resulting 90-record candidate dataset was reviewed before benchmark selection.

The final public evaluation contains 28 selected records. A separate 12-case Arena-style benchmark provides additional functional evaluation.

These are curated development benchmarks, not independent blind test datasets.

## 3. Public Benchmarks

| Benchmark | Records | Source |
|---|---:|---|
| Filtering and safety | 16 | 1 Adaption, 15 supplemental synthetic cases |
| Legitimate deals | 12 | Adaption, with reviewed reference labels and anonymized identities |
| Arena-style cases | 12 | ChatGPT-assisted synthetic scenarios |
| Total | 40 | Synthetic |

### Filtering and Safety Distribution

| Classification | Records |
|---|---:|
| Spam | 9 |
| Other | 6 |
| Suspected scam | 1 |

### Legitimate Deal Distribution

| Classification | Records |
|---|---:|
| Brand deal | 6 |
| Negotiation | 3 |
| Follow-up | 3 |

The public datasets are stored in `evaluation/public/`.

## 4. Reproduce the Evaluation

From the repository root, create and activate a Python virtual environment, install the dependencies from `requirements.txt`, and configure `.env` using `.env.example`.

A valid Gemini API key and access to the configured model are required for live evaluation.

Validate the public datasets:

```bash
python evaluation/verify_public.py
```

Run the filtering and safety benchmark:

```bash
python evaluation/run_evaluation.py
```

Run the legitimate deal benchmark:

```bash
python evaluation/run_deal_evaluation.py
```

Run the Arena-style benchmark:

```bash
python cli.py
```

Run the automated software tests:

```bash
python -m unittest test_safety test_api test_cli -v
```

The evaluation runners automatically create the local results directory.

Live evaluation outputs are written to `evaluation/results/`. These local outputs are excluded from version control.

Published metrics represent recorded benchmark runs and may differ from subsequent executions.

## 5. Final Evaluation Results

| Metric | Filtering | Legitimate deals | Arena-style |
|---|---:|---:|---:|
| Records | 16 | 12 | 12 |
| Correct classifications | 16 | 11 | 11 |
| Classification accuracy | 100% | 91.67% | 91.67% |
| Successful API requests | 16/16 | 12/12 | 12/12 |
| Average latency | 1.098s | 1.371s | 1.509s |

### Combined Results

- Classification accuracy: 38/40 (95%)
- Successful API requests: 40/40 (100%)
- Expected reply suppression: 21/21 (100%)
- Overall reply-presence accuracy: 38/40 (95%)
- Weighted average processing latency: approximately 1.303 seconds
- Automated software tests: 59/59 passed

Two legitimate follow-up messages were incorrectly classified and suppressed.

The Arena-style cases are a locally defined benchmark and do not represent an official organizer-provided Arena score.

## 6. Legitimate Deal Extraction

The final public deal benchmark achieved 79/96 correct field comparisons, or 82.29% overall exact-match extraction.

| Field | Overall exact match | Populated reference match |
|---|---:|---:|
| Compensation amount | 100% | 9/9 |
| Currency | 100% | 9/9 |
| Compensation type | 100% | 9/9 |
| Campaign deadline | 41.67% | 0/6 |
| Platforms | 100% | 4/4 |
| Deliverables | 25% | 3/12 |
| Usage rights | 91.67% | 1/2 |
| Exclusivity | 100% | N/A |

Additional results:

- Risk-level accuracy: 100%
- Priority accuracy: 75%
- Recommended-action accuracy: 33.33%
- Complete reply-format pass rate: 91.67%

Overall extraction includes matching empty fields. Populated-reference results are reported separately to avoid overstating extraction quality.

Exact-match scoring does not establish semantic equivalence between differently worded answers.

## 7. Prompt Engineering Experiment

An additional prompt refinement experiment was conducted on the original 12-case deal benchmark.

| Metric | Original baseline | Refined prompt | Anonymized public benchmark |
|---|---:|---:|---:|
| Classification | 100% | 100% | 91.67% |
| Risk level | 100% | 100% | 100% |
| Priority | 83.33% | 75% | 75% |
| Recommended action | 75% | 58.33% | 33.33% |
| Extraction exact match | 82.29% | 80.21% | 82.29% |
| Reply-format compliance | 100% | 100% | 91.67% |
| Average latency | 2.414s | 1.380s | 1.371s |

The refined prompt did not improve overall extraction and introduced regressions in other metrics. The original AI engine was therefore restored.

The anonymized public benchmark was subsequently evaluated using the restored engine.

These comparisons are descriptive. Each experiment represents a single run, and the anonymized benchmark uses modified inputs. The results do not establish causal performance improvements.

Historical aggregate metrics are retained for transparency. The original private working datasets are not published, so the historical experiments cannot be reproduced exactly using the public files.

## 8. Privacy and Safety

Public dataset preparation included:

- Synthetic email generation
- Identity replacement
- Contact information and URL sanitization
- Schema and unique-ID verification
- Automated privacy screening
- Review of potential false-positive privacy flags

The public dataset verifier reported 28 valid records, 28 unique IDs and zero unresolved automated privacy flags.

Two reviewed exceptions were retained: a VND compensation amount and a synthetic anonymized creator handle.

Automated screening does not guarantee complete anonymity.

The application suppresses replies for designated unsafe or irrelevant messages. Generated replies require human review and are never automatically sent.

## 9. Known Limitations

- Small, curated synthetic benchmarks
- AI-assisted reference labels rather than independent expert annotations
- Potential selection bias during benchmark preparation
- Weak recommended-action accuracy
- Inconsistent recognition of legitimate follow-up messages
- Limited exact-match performance on deadlines and deliverables
- No populated exclusivity references in the deal benchmark
- Reply-format checks do not establish factual or semantic correctness
- Model output and processing latency may vary between executions
- Automated safety safeguards do not guarantee detection of every malicious email

The results demonstrate prototype behavior on the selected scenarios, not production-level reliability or generalization.

## 10. Future Improvements

- Independent human-labeled evaluation datasets
- Better follow-up classification and contextual reply generation
- Deterministic recommended-action rules
- Structured deadline and milestone extraction
- More granular deliverable and compensation schemas
- Semantic extraction evaluation
- Larger and more diverse safety benchmarks
- Repeated experiments to measure output variability

## 11. AI Tool Disclosure

- Gemini: email classification, structured deal extraction, risk assessment and reply generation.
- Adaption: synthetic evaluation dataset generation.
- ChatGPT: development assistance, prompt engineering, synthetic scenario preparation, test development, reference-label review and documentation assistance.

The project was implemented, executed, tested and reviewed by the hackathon participant with AI assistance.