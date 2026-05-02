# Support Triage Agent

A deterministic, terminal-based support ticket triage system built in pure Python. Processes support tickets across **HackerRank**, **Claude (Anthropic)**, and **Visa** domains — no external APIs or internet access required.

## Features

- **Safety Layer** — Detects prompt injection, social engineering, and harmful requests
- **Request Classification** — Rule-based classification into `bug`, `feature_request`, `product_issue`, or `invalid`
- **Product Area Mapping** — Keyword-based categorization (billing, fraud, assessments, API, etc.)
- **Risk Escalation** — Automatic escalation for fraud, security, outages, and high-severity issues
- **Knowledge Retrieval** — TF-IDF–style keyword matching against a built-in support corpus
- **Template Responses** — Deterministic, corpus-grounded response generation
- **Reasoning Log** — Full per-ticket reasoning trace written to `log.txt`

## Architecture

```
┌──────────────────────────────────────────────────────┐
│                    main.py (CLI)                     │
│  Read CSV → Pipeline → Write output.csv + log.txt   │
└──────────────┬───────────────────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────────────────┐
│                  utils.py (Pipeline)                 │
│                                                      │
│  1. Preprocessing   (merge + normalise text)         │
│  2. Safety Check    (injection / harmful detection)  │
│  3. Request Type    (bug / feature / issue / invalid)│
│  4. Product Area    (keyword-based mapping)          │
│  5. Escalation      (risk-based decision)            │
│  6. Retrieval       (TF-IDF over corpus chunks)      │
│  7. Response Gen    (template-based composition)     │
│  8. Justification   (reasoning string)               │
└──────────────┬───────────────────────────────────────┘
               │
               ▼
┌──────────────────────────────────────────────────────┐
│              corpus.py (Knowledge Base)              │
│  20+ structured sections across 3 domains + general │
└──────────────────────────────────────────────────────┘
```

## Requirements

- **Python 3.9+** (uses `list[str]` type hints)
- **No external dependencies** — standard library only (`csv`, `re`, `math`, `collections`, `sys`, `os`, `datetime`)

## Setup

No installation needed. Just clone/copy the files:

```
support-triage-agent/
├── main.py        # CLI entry point
├── corpus.py      # Support knowledge base
├── utils.py       # All pipeline components
├── input.csv      # Sample input tickets
├── output.csv     # Generated output (after running)
├── log.txt        # Reasoning log (after running)
└── README.md      # This file
```

## Usage

```bash
python main.py input.csv output.csv
```

This will:
1. Read tickets from `input.csv`
2. Process each ticket through the full triage pipeline
3. Write results to `output.csv`
4. Write a detailed reasoning log to `log.txt` (same directory as output)

### Input CSV Format

The input CSV must have at least these columns:

| Column    | Description                              |
|-----------|------------------------------------------|
| `subject` | Short subject line of the support ticket |
| `issue`   | Full description of the issue            |

Additional columns (e.g. `email`, `name`, `domain`) are accepted but ignored.

### Output CSV Format

| Column         | Description                                        |
|----------------|----------------------------------------------------|
| `ticket_id`    | Sequential ticket number                           |
| `status`       | `replied` or `escalated`                           |
| `product_area` | Classified area (e.g. `billing`, `fraud_security`) |
| `request_type` | `product_issue`, `bug`, `feature_request`, `invalid` |
| `response`     | Generated response text                            |
| `justification`| Reasoning for the decision                         |

## Design Decisions

### Determinism
- No randomness anywhere in the pipeline
- Same input always produces identical output
- No external API calls or network access

### Safety First
- Safety check runs **before** any other processing
- Prompt injection detection covers common jailbreak patterns
- Harmful request detection catches destructive commands
- Flagged tickets receive a safe refusal and are classified as `invalid`

### Retrieval-Augmented Responses
- Responses are **grounded** in the knowledge base — no hallucination
- TF-IDF–weighted keyword matching selects the most relevant corpus sections
- Only the top 2–3 retrieved sections are used per response
- If no relevant docs are found, the ticket is escalated

### Escalation Logic
Tickets are escalated (sent to a human agent) when:
- Fraud, identity theft, or security breach keywords are detected
- Billing disputes or refund requests are identified
- Account access is compromised
- Platform outages are reported
- No relevant documentation matches the query

## Example

```bash
$ python main.py input.csv output.csv
[*] Loaded 25 ticket(s) from input.csv
[*] Wrote 25 result(s) to output.csv
[*] Reasoning log written to log.txt
[*] Done. 14 replied, 11 escalated.
```

## License

MIT — built for hackathon evaluation.
