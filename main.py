from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

from models import Agent, AgentCreate, UsageLog
from nlp_utils import extract_keywords

app = FastAPI(title="Agent Discovery & Usage Platform")

# ── In-Memory Stores ──────────────────────────────────────────────
agents: dict[str, Agent] = {}
processed_request_ids: set[str] = set()
usage_summary: dict[str, int] = {}


# ── REQ 1: Agent Registry ────────────────────────────────────────

@app.post("/agents", status_code=201)
def add_agent(payload: AgentCreate):
    if payload.name in agents:
        raise HTTPException(status_code=409, detail=f"Agent '{payload.name}' already exists")

    tags = extract_keywords(payload.description)
    agent = Agent(**payload.model_dump(), tags=tags)
    agents[agent.name] = agent
    return agent


@app.get("/agents")
def list_agents():
    return list(agents.values())


@app.get("/search")
def search_agents(q: str = Query(..., min_length=1)):
    query = q.lower()
    return [
        agent for agent in agents.values()
        if query in agent.name.lower() or query in agent.description.lower()
    ]


# ── REQ 2 & 3: Usage Logging ─────────────────────────────────────

@app.post("/usage", status_code=201)
def log_usage(payload: UsageLog):
    if payload.target not in agents:
        raise HTTPException(status_code=404, detail=f"Target agent '{payload.target}' not found")

    if payload.request_id in processed_request_ids:
        return JSONResponse(
            status_code=200,
            content={"message": "Duplicate request_id — usage already recorded"},
        )

    processed_request_ids.add(payload.request_id)
    usage_summary[payload.target] = usage_summary.get(payload.target, 0) + payload.units
    return {"message": "Usage logged", "target": payload.target, "units": payload.units}


@app.get("/usage-summary")
def get_usage_summary():
    return usage_summary
