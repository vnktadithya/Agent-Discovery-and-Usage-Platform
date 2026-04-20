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

The current `request_id` set already prevents double-counting in memory. To make this durable for billing: persist every `request_id` in a database table with a **unique constraint**. Wrap the charge operation inside a **database transaction** — attempt an insert of the `request_id` first; if it conflicts (duplicate), skip the charge. This guarantees exactly-once billing even across server restarts. For distributed systems, use a centralized idempotency store (e.g., Redis with `SET NX` and a TTL) so that concurrent instances share the same deduplication state.

### 2. How would you store this data if scale increases (100K agents)?

Replace the in-memory dict with **PostgreSQL** (or a similar RDBMS). Index the `name` column for O(1) lookups and add a **GIN index on a tsvector column** derived from the description to support fast full-text search instead of the current linear scan. For usage data at high write throughput, batch inserts or use a time-series store. The API layer (FastAPI + async drivers like `asyncpg`) remains largely unchanged — only the storage backend swaps out.
