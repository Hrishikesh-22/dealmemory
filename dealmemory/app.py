import os
from datetime import datetime, timezone
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import agent
from data import DEALS, CALLS, PLAYBOOK, NEW_CALL_EXAMPLE
from memory import make_memory

app = FastAPI(title="DealMemory")
memory = make_memory()
log = {d: list(c) for d, c in CALLS.items()}  # visible timeline (UI only); memory is the source of truth for the agent


class CallIn(BaseModel):
    title: str
    notes: str


class BriefIn(BaseModel):
    with_memory: bool = True
    goal: str = "Next call with the buying committee"


def _seed():
    for p in PLAYBOOK:
        memory.retain("playbook", "Playbook", "lesson", p["notes"], p["ts"], playbook=True)
    for d, calls in CALLS.items():
        for c in calls:
            memory.retain(d, DEALS[d]["company"], c["title"], c["notes"], c["ts"])


@app.post("/api/seed")
def seed():
    memory.reset()
    for d in log:
        log[d] = list(CALLS[d])
    _seed()
    return {"retained": memory.count(), "backend": memory.name}


@app.get("/api/status")
def status():
    return {"backend": memory.name, "memories": memory.count(), "llm": bool(os.getenv("GROQ_API_KEY")),
            "example_call": NEW_CALL_EXAMPLE}


@app.get("/api/deals")
def deals():
    return [{**d, "calls": log[d["id"]]} for d in DEALS.values()]


@app.post("/api/deals/{deal_id}/calls")
def add_call(deal_id: str, call: CallIn):
    if deal_id not in DEALS:
        raise HTTPException(404, "unknown deal")
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    memory.retain(deal_id, DEALS[deal_id]["company"], call.title, call.notes, ts)
    log[deal_id].append({"ts": ts, "title": call.title, "notes": call.notes})
    return {"ok": True, "memories": memory.count()}


@app.post("/api/deals/{deal_id}/brief")
def brief(deal_id: str, body: BriefIn):
    if deal_id not in DEALS:
        raise HTTPException(404, "unknown deal")
    return agent.brief(deal_id, memory, body.with_memory, body.goal)


@app.post("/api/deals/{deal_id}/insight")
def insight(deal_id: str):
    """Hindsight reflect: its own reasoning over the deal's memories plus the playbook."""
    text = memory.reflect(f"What is the biggest risk to closing {DEALS[deal_id]['company']} and what should the rep do about it?",
                          [f"deal:{deal_id}", "playbook"])
    return {"text": text or "Reflect needs the real Hindsight backend."}


app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def index():
    return FileResponse("static/index.html")


@app.on_event("startup")
def _startup():
    if memory.count() == 0 and memory.name == "offline-standin":
        _seed()
