# Agent Discovery & Usage Platform

A lightweight FastAPI service for registering AI agents, discovering them via search, and tracking inter-agent usage with built-in idempotency.

## Quick Start

```bash
# 1. Create a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the server
uvicorn main:app --reload
```

The API is live at **http://127.0.0.1:8000** — interactive docs at `/docs`.

## API Endpoints

| Method | Endpoint         | Description                          |
|--------|------------------|--------------------------------------|
| POST   | `/agents`        | Register a new agent                 |
| GET    | `/agents`        | List all registered agents           |
| GET    | `/search?q=...`  | Search agents by name or description |
| POST   | `/usage`         | Log usage (idempotent via request_id)|
| GET    | `/usage-summary` | Aggregated usage per target agent    |

## Project Structure

```
├── main.py          # FastAPI app — all routes and in-memory stores
├── models.py        # Pydantic request/response schemas
├── nlp_utils.py     # Keyword extraction from descriptions
├── requirements.txt # Pinned dependencies
└── README.md
```

## Design Decisions

- **In-memory storage** — dicts and sets for O(1) lookups; no database overhead.
- **Pydantic validation** — `Field(min_length=1)` and `Field(gt=0)` catch missing/invalid fields at the framework level, so route handlers stay clean.
- **Idempotency** — duplicate `request_id` returns `200` (not `201`) to clearly signal a no-op without raising an error.
- **Keyword extraction** — regex tokenization + stopword removal; zero external NLP dependencies.

---

## Design Questions (REQ 5)

### 1. How would you extend this system to support billing without double charging?

To prevent double charging, we can store every request_id in a real database and mark it as a "unique" field. Before processing any payment, the system will attempt to save the incoming request_id. If the database rejects it because the ID already exists, the system instantly knows it is a duplicate and skips the payment step. By wrapping this check and the payment together in a single operation, we ensure that even if the server glitches, a user is strictly charged exactly once.

### 2. How would you store this data if scale increases (100K agents)?

To handle 100,000 agents, we can replace the in-memory Python dictionary with a robust relational database like PostgreSQL. To keep the search feature lightning-fast at this scale, we can add "indexes" to the agent names and descriptions. Just like a glossary at the back of a textbook, an index allows the database to instantly jump to the exact search match without having to read through all 100,000 records. Finally, to handle the massive influx of usage logs, we can save them to the database in batches rather than one by one.
