# LANGRAPH SOC Workflow

This repository contains a modern LangGraph-style SOC workflow that investigates a SIEM-style alert, enriches it with deterministic context, asks an LLM for a verdict, and routes the result into one of three action paths:

- `benign -> close`
- `needs_review -> escalate`
- `malicious -> contain`

It is designed as a starter project for security engineers who want a clear, auditable SOC pipeline instead of a free-form agent loop.

## Features

- Explicit LangGraph workflow with typed shared state
- Deterministic enrichment steps before model reasoning
- Routed outcomes for `close`, `escalate`, and `contain`
- Local `.env` support for configuration
- Startup checks for missing config and network reachability
- Included PNG architecture diagram and Mermaid source

## Project Structure

```text
.
├── README.md
├── LICENSE
├── requirements.txt
├── config.py
├── main.py
├── prompts.py
├── tools.py
├── workflow.py
├── render_diagram.py
├── architecture_diagram_clean.png
└── .env.example
```

## Quick Start

1. Clone the repository and enter the project folder.
2. Create a local environment file from the example.
3. Install dependencies.
4. Add your OpenAI API key.
5. Run the sample workflow.

```bash
cp .env.example .env
python3 -m pip install -r requirements.txt
python3 main.py
```

Then edit `.env` and set:

```env
OPENAI_API_KEY=your_openai_api_key_here
LANGRAPH_SOC_MODEL=gpt-4o-mini
```

## Requirements

- Python 3.11 or 3.12 recommended
- An OpenAI API key

Python 3.14 may work, but some LangChain dependencies currently emit compatibility warnings there.

## Architecture

This project models a SOC investigation as a small LangGraph pipeline instead of a free-form agent loop. The graph controls the investigation stages explicitly, which makes the workflow easier to understand, test, and extend.

Rendered architecture diagram:

![LangGraph SOC workflow architecture](./architecture_diagram_clean.png)

At a high level, the application:

1. Accepts a raw SIEM-style alert.
2. Runs startup checks for configuration and network reachability.
3. Parses key fields from the alert.
4. Enriches the alert with mock SOC context.
5. Sends the collected evidence to the model for a final verdict.
6. Routes the alert into `close`, `escalate`, or `contain`.

```mermaid
flowchart TD
    A["Raw SIEM Alert"] --> B["main.py<br/>Startup Checks"]
    B --> C{"Config + Network OK?"}
    C -- "No" --> D["Print Friendly Error<br/>and Exit"]
    C -- "Yes" --> E["Build LangGraph Workflow"]

    E --> F["parse_alert<br/>Extract user + IP"]
    F --> G["enrich_alert<br/>IP reputation<br/>User activity<br/>SIEM context"]
    G --> H["analyze_alert<br/>LLM reviews alert + evidence"]
    H --> I{"Verdict"}
    I -- "benign" --> J["close_alert"]
    I -- "needs_review" --> K["escalate_alert"]
    I -- "malicious" --> L["contain_alert"]

    M["config.py"] --> B
    N["tools.py"] --> F
    N --> G
    O["prompts.py"] --> H
```

## Flow

1. Parse the alert for key fields.
2. Enrich the alert with mock SOC context.
3. Ask the model for a final SOC verdict using the collected evidence.
4. Route to `close_alert`, `escalate_alert`, or `contain_alert`.

## How The Workflow Is Structured

`main.py`

Handles startup. It validates the `.env` configuration, checks whether the app can resolve `api.openai.com`, builds the graph, and invokes it with a sample alert.

`workflow.py`

Defines the LangGraph state machine. The workflow uses a typed shared state and passes it through three explicit nodes:

- `parse_alert`: extracts simple structured fields such as the user and IP from the alert text.
- `enrich_alert`: gathers deterministic context from helper functions, including IP reputation, user activity, and SIEM log context.
- `analyze_alert`: sends the alert and all collected evidence to the model for the final SOC assessment.
- `close_alert`: finalizes benign alerts with a close outcome.
- `escalate_alert`: routes uncertain alerts to human review.
- `contain_alert`: marks malicious alerts for containment action.

`tools.py`

Contains the local helper functions used by the graph. Right now these are mock functions, but they are intentionally shaped like future connector points for a real SIEM, identity provider, or threat-intelligence service.

`prompts.py`

Stores the system prompt that tells the model how to behave like a Tier 2 SOC analyst and what JSON shape to return.

`config.py`

Loads environment variables from `.env`, defines model settings, and performs preflight validation for missing config or missing network access.

## Why Use LangGraph Here

This structure is useful for SOC workflows because each stage is explicit:

- Parsing is separate from enrichment.
- Enrichment is separate from reasoning.
- The model only reasons over evidence that has already been collected.

That separation makes the system easier to audit and safer to extend. The workflow now includes conditional routing for `benign`, `needs_review`, and `malicious`, and the same pattern can later support human approval before containment or real Splunk, Elastic, or Sentinel integrations.

## Branching Behavior

```mermaid
flowchart TD
    A["Raw SIEM Alert"] --> B["Startup Checks"]
    B --> C["parse_alert"]
    C --> D["enrich_alert"]
    D --> E["analyze_alert"]
    E --> F{"Verdict"}

    F -- "benign" --> G["close_alert<br/>Document as benign activity"]
    F -- "needs_review" --> H["escalate_alert<br/>Send to human analyst"]
    F -- "malicious" --> I["contain_alert<br/>Trigger response action"]
```

In the implemented version:

- `benign -> close`: the system would close the alert with a short evidence-backed explanation.
- `needs_review -> escalate`: the system would create a case or notify a human analyst for manual triage.
- `malicious -> contain`: the system would prepare or trigger a containment action such as blocking an IP, disabling a user, or isolating a host.

Each branch currently produces a different workflow outcome string. Later, each branch can be expanded into its own mini-subgraph with analyst approvals, SOAR steps, ticketing, and retries.

## Run

```bash
python3 main.py
```

## Configuration

The project reads configuration from a local `.env` file:

```env
OPENAI_API_KEY=
LANGRAPH_SOC_MODEL=gpt-4o-mini
```

If `.env` is missing or the API key is not set, the app fails fast with a readable startup message.

## Security Notes

- This repository uses mock alert data only.
- Do not commit a real `.env` file.
- Replace the mock enrichment helpers in `tools.py` with real SIEM, identity, or threat-intel connectors before using this in production.
- Add human approval before any real containment action.
