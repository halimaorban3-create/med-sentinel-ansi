from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, Any
from engine import analyze_event

app = FastAPI(title="MED-SENTINEL ANSI API", version="0.1.0")
EVENTS = []

class EventIn(BaseModel):
    event: Dict[str, Any]

@app.get("/api/v1/health")
def health():
    return {"status": "prototype", "message": "Synthetic-data demo only"}

@app.post("/api/v1/events")
def create_event(payload: EventIn):
    result = analyze_event(payload.event)
    record = {"event": payload.event, "analysis": result}
    EVENTS.append(record)
    return record

@app.get("/api/v1/events")
def list_events():
    return {"items": EVENTS}

@app.get("/api/v1/alerts")
def alerts():
    return {"items": [], "note": "Placeholder endpoint for prototype"}
