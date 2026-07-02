# MagicPin AI Challenge

This repository is intentionally organized with the actual challenge project
inside `magicpin-ai-challenge/`.

The goal of the project is to implement a deterministic merchant messaging
engine for the Magicpin hiring challenge. The service ingests merchant,
customer, category, and trigger context, chooses one strong reason to message,
and returns a structured action without using any LLM in the serving path.

## Repository Layout

```text
.
├── README.md
└── magicpin-ai-challenge/
    ├── app/
    ├── dataset/
    ├── examples/
    ├── tests/
    ├── challenge-brief.md
    ├── challenge-testing-brief.md
    ├── engagement-design.md
    ├── engagement-research.md
    ├── judge_simulator.py
    ├── main.py
    ├── render.yaml
    └── requirements.txt
```

## Tech Stack

- Python 3.13
- FastAPI for the HTTP API
- Uvicorn as the ASGI server
- Pytest for tests
- Plain JSON files for the dataset and seed inputs
- Render for deployment

There is no database, no message queue, no external model call in the live bot,
and no hidden background state beyond the in-memory process store used during a
running session.

## What The Project Does

The bot exposes five API endpoints:

- `GET /v1/healthz`
- `GET /v1/metadata`
- `POST /v1/context`
- `POST /v1/tick`
- `POST /v1/reply`

The request flow is:

1. Validate the incoming payload.
2. Store category, merchant, customer, or trigger context.
3. When a tick arrives, score multiple message opportunities.
4. Choose one winning reason.
5. Render one action with one CTA.
6. Suppress repeated sends using suppression keys.
7. Handle merchant replies with deterministic reply rules.

## Project Contents

### `magicpin-ai-challenge/app/`

This is the serving layer and decision engine.

- [`api.py`](/D:/MagicPin-2/magicpin-ai-challenge/app/api.py): FastAPI entrypoints, request parsing, response handling, and endpoint wiring.
- [`models.py`](/D:/MagicPin-2/magicpin-ai-challenge/app/models.py): small dataclasses for context envelopes, replies, opportunities, and outgoing actions.
- [`store.py`](/D:/MagicPin-2/magicpin-ai-challenge/app/store.py): in-memory state for pushed contexts, suppression hits, and last actions.
- [`rules.py`](/D:/MagicPin-2/magicpin-ai-challenge/app/rules.py): request-shape validation for `/v1/context`, `/v1/tick`, and `/v1/reply`.
- [`scoring.py`](/D:/MagicPin-2/magicpin-ai-challenge/app/scoring.py): core recommendation engine; computes scores for offer, retention, performance, research, review, planning, compliance, and festival opportunities.
- [`trigger_rules.py`](/D:/MagicPin-2/magicpin-ai-challenge/app/trigger_rules.py): maps raw trigger kinds into broader decision families.
- [`category_rules.py`](/D:/MagicPin-2/magicpin-ai-challenge/app/category_rules.py): category-specific openers, CTA defaults, and vocabulary direction for dentists, restaurants, salons, gyms, and pharmacies.
- [`templates.py`](/D:/MagicPin-2/magicpin-ai-challenge/app/templates.py): renders a scored opportunity into the final body, rationale, and CTA.
- [`composer.py`](/D:/MagicPin-2/magicpin-ai-challenge/app/composer.py): turns stored triggers into final actions and handles reply follow-up behavior.
- [`history.py`](/D:/MagicPin-2/magicpin-ai-challenge/app/history.py): detects auto-replies, hostile replies, and commitment signals.
- [`suppression.py`](/D:/MagicPin-2/magicpin-ai-challenge/app/suppression.py): suppression-key tracking.

### `magicpin-ai-challenge/dataset/`

This folder contains the seed inputs and dataset expansion logic used for local
verification and judging.

- category JSON files for each vertical
- `merchants_seed.json`
- `customers_seed.json`
- `triggers_seed.json`
- [`generate_dataset.py`](/D:/MagicPin-2/magicpin-ai-challenge/dataset/generate_dataset.py): deterministic dataset expansion to the required counts

Running the generator produces:

- 50 merchants
- 200 customers
- 100 triggers
- 30 canonical test pairs

### `magicpin-ai-challenge/examples/`

Reference writing and scenario material:

- API call examples
- case studies

### `magicpin-ai-challenge/tests/`

Automated checks for:

- endpoint behavior
- message selection
- suppression
- dataset expansion counts

### Top-level challenge notes inside `magicpin-ai-challenge/`

- [`challenge-brief.md`](/D:/MagicPin-2/magicpin-ai-challenge/challenge-brief.md): concise statement of the assignment
- [`challenge-testing-brief.md`](/D:/MagicPin-2/magicpin-ai-challenge/challenge-testing-brief.md): how verification is structured
- [`engagement-design.md`](/D:/MagicPin-2/magicpin-ai-challenge/engagement-design.md): messaging and decision design choices
- [`engagement-research.md`](/D:/MagicPin-2/magicpin-ai-challenge/engagement-research.md): the signal prioritization logic behind the bot
- [`judge_simulator.py`](/D:/MagicPin-2/magicpin-ai-challenge/judge_simulator.py): local judge harness with heuristic mode and optional external LLM scoring
- [`main.py`](/D:/MagicPin-2/magicpin-ai-challenge/main.py): local startup entrypoint
- [`render.yaml`](/D:/MagicPin-2/magicpin-ai-challenge/render.yaml): Render deployment configuration

## Setup

All commands below assume you are at:

```powershell
cd D:\MagicPin-2\magicpin-ai-challenge
```

### 1. Create or use the virtual environment

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If Python 3.13 is already installed and the environment already exists, you can
reuse it.

### 2. Run the API locally

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.api:app --host 127.0.0.1 --port 8000
```

Health check:

```powershell
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/v1/healthz
```

### 3. Run the tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

### 4. Generate the expanded dataset

```powershell
.\.venv\Scripts\python.exe dataset\generate_dataset.py --seed-dir dataset --out expanded
```

### 5. Run the local judge simulator

Default scenario run:

```powershell
.\.venv\Scripts\python.exe judge_simulator.py
```

Full evaluation:

```powershell
$env:PYTHONIOENCODING='utf-8'
.\.venv\Scripts\python.exe -c "import judge_simulator; judge_simulator.TEST_SCENARIO='full_evaluation'; judge_simulator.main()"
```

The heuristic mode is the easiest local option because it does not require an
external model API key.

## API Contract

### `POST /v1/context`

Stores one context object.

Expected shape:

```json
{
  "scope": "merchant",
  "context_id": "m_001_drmeera_dentist_delhi",
  "version": 1,
  "payload": {}
}
```

Supported scopes:

- `category`
- `merchant`
- `customer`
- `trigger`

### `POST /v1/tick`

Takes a list of available trigger ids and returns zero or more actions.

### `POST /v1/reply`

Processes merchant replies and can:

- end on auto-replies
- end on hostile replies
- advance the conversation when commitment is detected

## Decision Logic Summary

The engine does not generate copy first and justify it later. It scores
opportunities first and only then renders the message.

High-level opportunity buckets:

- offer
- retention
- performance
- research
- review
- planning
- compliance
- festival

Category rules then shape:

- tone
- opener style
- CTA wording
- vocabulary emphasis

This keeps the serving path deterministic and explainable.

## Deployment

The live Render service is configured to deploy from the
`magicpin-ai-challenge/` subdirectory of this repository.

Important consequence:

- the top-level `README.md` does not change runtime behavior
- the deployment uses the project files inside `magicpin-ai-challenge/`

Expected service settings:

- Runtime: `python`
- Root directory: `magicpin-ai-challenge`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app.api:app --host 0.0.0.0 --port $PORT`
- Health check path: `/v1/healthz`

## Real-User Limitations

These are worth being explicit about.

- The service uses an in-memory store. Context disappears when the process restarts, so it is not durable enough for a real merchant product.
- Suppression is process-local. In a multi-instance deployment, duplicate suppression would need centralized storage.
- The scoring logic is deliberately compact and challenge-oriented. It is not calibrated using live merchant outcomes or A/B results.
- The reply handling is rule-based and shallow. It can detect obvious auto-replies, hostility, and commitment, but it does not support full conversational state or nuanced intent resolution.
- The dataset is synthetic. It is useful for deterministic judging, but it is not a substitute for real merchant and customer distributions.
- The judge simulator’s heuristic mode is a local convenience, not a substitute for real external evaluation.
- The service assumes trusted input structure once context is accepted. A public production API would need stronger authentication, authorization, rate limiting, and auditing.
- The current message templates are strong enough for the challenge shape, but real merchants would likely require localization depth, experimentation, opt-out handling, and better policy controls.
- There is no durable analytics pipeline, no event log, and no observability stack beyond basic API behavior.

## Current Verification Snapshot

Recent local verification covered:

- `pytest` passing
- dataset expansion counts matching challenge expectations
- local judge scenario checks passing
- health endpoint returning `{"status":"ok"}`

That makes the repository solid for the hiring challenge, while still being
honest about what would need to change for sustained real-user traffic.

