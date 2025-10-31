import os
from typing import Optional, Any, Dict

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from src.graph import build_graph

# Load .env if present
load_dotenv()

app = FastAPI(title="LymeLink Agent API")

# Allow CORS from configurable origins (default: all for hackathon/demo)
_allow_origins = os.environ.get("CORS_ALLOW_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=_allow_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

_graph = build_graph()


class RunRequest(BaseModel):
    text: Optional[str] = None
    symptom: Optional[str] = None
    treatment_completed: Optional[bool] = None


@app.get("/")
async def index() -> Dict[str, Any]:
    return {
        "service": "LymeLink Agent API",
        "routes": {
            "GET /": "This message",
            "GET /health": "Service health check",
            "POST /run": "Run agent with JSON body {text?, symptom?, treatment_completed?}",
            "GET /run": "Dev helper: run agent with query params text, symptom, treatment_completed",
        },
    }


@app.get("/health")
async def health() -> Dict[str, Any]:
    return {"status": "ok"}


@app.post("/run")
async def run(req: RunRequest) -> Dict[str, Any]:
    os.environ.setdefault("USE_DIRECT_CT", "1")
    state = {
        "user_text": req.text or "",
        "main_symptom": req.symptom,
        "treatment_completed": req.treatment_completed,
    }
    try:
        result = _graph.invoke(state)
        return result
    except Exception as e:
        return {"error": str(e), "input": state}


@app.get("/run")
async def run_get(
    text: Optional[str] = Query(default=None),
    symptom: Optional[str] = Query(default=None),
    treatment_completed: Optional[bool] = Query(default=None),
) -> Dict[str, Any]:
    os.environ.setdefault("USE_DIRECT_CT", "1")
    state = {
        "user_text": text or "",
        "main_symptom": symptom,
        "treatment_completed": treatment_completed,
    }
    try:
        result = _graph.invoke(state)
        return result
    except Exception as e:
        return {"error": str(e), "input": state}


# Local dev: uvicorn src.server:app --reload --port 8000
