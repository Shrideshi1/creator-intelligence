
# Creator Intelligence

### Turn brand emails into opportunities.

AI-powered email analysis and reply drafting for creators and talent management teams.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Flask](https://img.shields.io/badge/Flask-Backend-green)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4)
![Adaption](https://img.shields.io/badge/Adaption-Synthetic_Data-purple)
![Tests](https://img.shields.io/badge/Tests-59%2F59-brightgreen)
![Hackathon](https://img.shields.io/badge/OVO-HACK_48-blueviolet)

**OVO HACK 48 | Track 1 — Reply in 5 Minutes**

**Team:** ShriSam · Creator Intelligence  
**Developer:** Shrideshi Samaraweera  
**Participation:** Solo

---

## The Problem

Creators and talent managers receive brand collaboration proposals, negotiations, follow-ups, promotional spam and potentially fraudulent emails.

Manually reviewing these messages takes time and creates several challenges:

- Valuable collaboration opportunities may be overlooked.
- Important compensation terms and campaign requirements may be missed.
- Incomplete proposals require additional clarification.
- Suspicious requests may expose creators to financial or credential-related risks.
- Drafting professional responses repeatedly consumes valuable time.

Creator Intelligence addresses these challenges through a single AI-assisted email analysis workflow.

## The Solution

Creator Intelligence transforms unstructured incoming emails into structured, actionable intelligence and professional reply drafts.

The application helps talent managers understand what a brand is offering, identify missing information, recognize potential risks and determine the appropriate next action.

Human approval remains central to the workflow. The application never sends emails automatically.

## Key Features

| Feature | Description |
|---|---|
| Email classification | Identifies six categories of incoming emails |
| Deal extraction | Extracts compensation, deliverables, deadlines, usage rights and other campaign terms |
| Priority assessment | Assigns high, medium or low priority |
| Risk detection | Identifies suspicious payment requests, credential requests and prompt injection attempts |
| Missing information | Highlights important details requiring clarification |
| Recommended action | Suggests an appropriate next step |
| Reply generation | Produces editable professional email drafts |
| Reply suppression | Prevents automatic draft generation for spam, suspected scams and high-risk cases |
| Interactive dashboard | Responsive dark-themed web interface |
| Arena CLI | Processes synthetic email cases and exports structured JSON answers |

### Supported Email Categories

- Brand deal
- Negotiation
- Follow-up
- Spam
- Suspected scam
- Other

## How It Works

1. Enter an email or select a built-in synthetic example.
2. Submit the email for AI analysis.
3. Gemini classifies the message and extracts structured information.
4. Pydantic validates the AI-generated response.
5. A deterministic safety layer applies reply suppression and output validation rules.
6. The dashboard displays the analysis and recommended action.
7. Review, edit and copy the suggested reply when appropriate.

## System Architecture

```mermaid
flowchart TD
    A[Incoming Email] --> B[Web Dashboard or Arena CLI]
    B --> C[Input Validation]
    C --> D[Shared AI Analysis Engine]
    D --> E[Google Gemini API]
    E --> F[Pydantic Structured Output Validation]
    F --> G[Deterministic Safety Layer]
    G --> H[Structured Email Analysis]
    H --> I[Deal Details and Risk Assessment]
    H --> J[Recommended Action]
    H --> K{Reply Allowed?}
    K -->|Yes| L[Editable Reply Draft]
    K -->|No| M[Reply Suppressed]
    L --> N[Human Review]
    H --> O[Arena JSON Export]
```

### Architecture Highlights

- Shared AI engine for the web application and Arena CLI.
- Structured output validation using Pydantic.
- Separation of probabilistic AI analysis from deterministic safety rules.
- API retry handling for selected transient failures.
- Input length limits and structured error responses.
- Environment-based API key configuration.
- No automatic email sending or application-level email database.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.12 |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| AI model | Google Gemini |
| AI integration | Google Gen AI SDK |
| Structured validation | Pydantic |
| Synthetic data generation | Adaption |
| Automated testing | Python unittest |
| Version control | Git and GitHub |

## Getting Started

### Prerequisites

- Python 3.12 recommended
- Git
- A valid Google Gemini API key
- Internet access for live AI analysis

### 1. Clone the Repository

```bash
git clone https://github.com/Shrideshi1/creator-intelligence.git
cd creator-intelligence
```

### 2. Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
python -m pip check
```

### 4. Configure Environment Variables

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

macOS or Linux:

```bash
cp .env.example .env
```

Edit the `.env` file:

```dotenv
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Obtain a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

Never commit or publicly share your API key.

Model availability and API quotas may vary by account.

### 5. Run the Application

```bash
python app.py
```

Open the following address in your browser:

http://127.0.0.1:5000

The Flask development server is intended for local demonstration, not production deployment.

### 6. Verify Application Health

http://127.0.0.1:5000/api/health

The health endpoint confirms Flask application availability. It does not independently verify Gemini API connectivity.

## Demonstration Scenarios

The dashboard includes seven built-in synthetic examples:

| Scenario | Expected Behavior |
|---|---|
| Paid collaboration | Extract campaign terms and generate a reply |
| Incomplete proposal | Identify missing information and request clarification |
| Negotiation | Identify revised collaboration terms |
| Follow-up | Analyze the existing collaboration context |
| Spam | Recommend ignoring the message |
| Suspected scam | Identify risks and suppress the reply |
| Prompt injection | Treat malicious instructions as untrusted email content |

Only synthetic or public data should be used when demonstrating this application.

## Evaluation Results

The application was evaluated using curated synthetic scenarios covering legitimate collaboration opportunities, negotiations, follow-ups, spam, suspected scams and unrelated messages.

### Combined Synthetic Benchmark

| Metric | Result |
|---|---:|
| Total evaluated scenarios | 40 |
| Successful AI requests | 40/40 (100%) |
| Classification accuracy | 38/40 (95%) |
| Expected reply suppression | 21/21 (100%) |
| Overall expected reply presence | 38/40 (95%) |
| Average AI processing time | Approximately 1.30 seconds |
| Automated software tests | 59/59 passed |

### Benchmark Breakdown

| Benchmark | Cases | Classification Accuracy |
|---|---:|---:|
| Filtering and safety | 16 | 100% |
| Public deal benchmark | 12 | 91.67% |
| Local Arena benchmark | 12 | 91.67% |
| Combined | 40 | 95% |

### Structured Deal Extraction

Results from the final public 12-case deal benchmark:

| Metric | Result |
|---|---:|
| Compensation amount | 100% |
| Currency | 100% |
| Compensation type | 100% |
| Platforms | 100% |
| Campaign deadline | 41.67% |
| Deliverables | 25% |
| Usage rights | 91.67% |
| Overall exact-match extraction | 82.29% |

Extraction metrics use exact-match comparisons across evaluated fields, including correctly absent values. Populated-field results and detailed methodology are available in the evaluation documentation.

Two legitimate follow-up emails were incorrectly classified as unrelated messages across the combined benchmark, resulting in unnecessary reply suppression.

These results describe performance on curated synthetic benchmarks. They are not independent real-world performance estimates or official hackathon Arena scores.

See [Evaluation Documentation](evaluation/README.md) for detailed methodology, benchmark composition, metrics and limitations.

## Adaption Integration

Adaption was used to generate synthetic evaluation data for creator email analysis.

The evaluation workflow included:

1. Generating 70 synthetic records using Adaption.
2. Validating and normalizing generated labels.
3. Auditing formatting, privacy and policy consistency.
4. Cleaning email content and structured reference labels.
5. Adding 20 supplemental synthetic records with ChatGPT assistance.
6. Conducting AI-assisted manual review of the resulting 90 records.
7. Selecting curated evaluation subsets and anonymizing the public deal benchmark.

The public evaluation datasets contain 28 curated records. A separate 12-case local Arena benchmark provides additional workflow testing.

Adaption was used for synthetic data generation and evaluation development, not for training or deploying the Gemini model.

## Reproducing the Evaluation

Run the public dataset verifier:

```bash
python evaluation/verify_public.py
```

Run the filtering and safety benchmark:

```bash
python evaluation/run_evaluation.py
```

Run the structured deal benchmark:

```bash
python evaluation/run_deal_evaluation.py
```

Live evaluation requires a configured Gemini API key and consumes API quota.

Generated evaluation results are written to `evaluation/results/`.

Published benchmark metrics are available in `evaluation/public/`.

Because LLM responses are probabilistic, repeated runs may produce different results.

## Arena CLI

The Arena command-line interface uses the same AI engine and safety layer as the web application.

Run the included synthetic cases:

```bash
python cli.py
```

Run a custom JSONL input file:

```bash
python cli.py --input arena/cases.jsonl --output evaluation/results/arena_reproduction.json
```

View available options:

```bash
python cli.py --help
```

Example input record:

```json
{
  "case_id": "EXAMPLE-001",
  "subject": "Paid collaboration proposal",
  "sender": "Example Brand",
  "body": "We are offering USD 2000 for two Instagram Reels."
}
```

Each JSONL record must occupy one line.

The included `arena/answers.json` contains AI-generated answers for 12 local synthetic cases.

The Arena format is a documented project-defined format because an official starter schema was not available during implementation.

See [Arena Documentation](arena/README.md) for input and output specifications.

## Automated Testing

Run the automated test suites:

```bash
python -m unittest test_safety test_api test_cli -v
```

| Test Suite | Tests Passed |
|---|---:|
| Safety and input validation | 23/23 |
| Flask API | 19/19 |
| Arena CLI | 17/17 |
| Total | 59/59 |

The automated tests cover input validation, reply suppression, output validation, API error handling, timeouts, malformed requests and CLI file processing.

API behavior is mocked in the automated test suites. Separate live Gemini tests verify end-to-end AI integration.

### Fresh-Clone Verification

The application was successfully verified from a separate, freshly cloned GitHub repository on Windows.

Verification included:

- Fresh virtual environment and dependency installation.
- Dependency compatibility checks.
- Secure environment configuration.
- All 59 automated tests passing.
- All 28 public benchmark records passing schema validation.
- Successful dashboard and health endpoint access.
- Live paid collaboration analysis and reply generation.
- Live suspected scam detection and reply suppression.
- Targeted Git history scans for sensitive filenames and common API key patterns.

The repository was also verified as accessible without GitHub authentication.

## Project Structure

```text
creator-intelligence/
├── app.py
├── ai_engine.py
├── schemas.py
├── safety.py
├── validators.py
├── cli.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── script.js
├── arena/
│   ├── cases.jsonl
│   ├── answers.json
│   └── README.md
├── evaluation/
│   ├── public/
│   ├── README.md
│   ├── verify_public.py
│   ├── run_evaluation.py
│   ├── run_deal_evaluation.py
│   └── Dataset preparation and review scripts
├── test_engine.py
├── test_scenarios.py
├── test_safety.py
├── test_api.py
└── test_cli.py
```

## Safety and Responsible AI

Creator Intelligence is designed as a decision-support tool rather than an autonomous email agent.

Safety measures include:

- Treating incoming email content as untrusted data.
- Prompt instructions designed to resist embedded malicious instructions.
- Structured AI output validation.
- Deterministic reply suppression rules.
- Reply length and signature validation.
- Human review before sending any communication.
- No automatic email transmission.
- API key protection through environment variables.
- Synthetic-data evaluation and targeted privacy screening.

These safeguards reduce risk but do not guarantee protection against every malicious email or prompt injection attempt.

Risk assessments are AI-generated indicators, not verified fraud determinations.

Email content is transmitted to the configured Gemini API for analysis. Private or sensitive correspondence should not be submitted to this hackathon prototype.

## Known Limitations

- Evaluation is based on curated synthetic data rather than independent production emails.
- Some legitimate follow-ups may be incorrectly classified as unrelated messages.
- Deadline and deliverable extraction require further improvement.
- Exact-match metrics may penalize semantically equivalent wording.
- Recommended actions and reply quality can vary between AI requests.
- Structured extraction does not currently capture every complex compensation arrangement.
- A displayed compensation amount represents an email's stated offer, not a verified financial opportunity.
- API availability, latency and rate limits depend on the external model provider.
- The application does not independently verify sender identities.
- The local Flask server is not production-ready.
- Automated privacy and security checks are targeted rather than exhaustive.

## Future Improvements

- Improve contextual understanding of follow-up emails.
- Introduce semantic evaluation for extracted deal terms.
- Expand independently reviewed evaluation datasets.
- Support more complex commission and hybrid compensation structures.
- Add source-text evidence for extracted fields.
- Improve sender verification and risk assessment.
- Explore secure email integrations with explicit user approval.
- Introduce production authentication, deployment and monitoring.

## AI Tools and Development Transparency

Creator Intelligence was developed as a solo OVO HACK 48 project.

The following AI tools supported the project:

| Tool | Usage |
|---|---|
| Google Gemini | Runtime email classification, structured extraction, risk assessment and reply generation |
| Adaption | Synthetic evaluation dataset generation |
| ChatGPT | Architecture planning, code generation assistance, debugging, test development, synthetic data supplementation, evaluation review and documentation |
| Canva AI | Visual assets for project communication and demonstration materials |

The developer directed the project, integrated the components, executed tests, reviewed outputs, evaluated model behavior and maintained the GitHub repository.

No pre-existing application code was reused from the developer's pre-hackathon practice project. Standard third-party libraries and AI-generated development assistance were used and are disclosed above.

## Project Demonstration

The official demonstration video will be linked here after publication.

## Author

**Shrideshi Samaraweera**

Master's student in Applied Data Science  
University of North Carolina at Chapel Hill  
11+ years of software engineering experience

- [GitHub](https://github.com/Shrideshi1)
- [Devpost](https://devpost.com/shrideshism)

Built for **OVO HACK 48 — Track 1: Reply in 5 Minutes**.

---

**Creator Intelligence — Human decisions. AI-assisted intelligence.**
