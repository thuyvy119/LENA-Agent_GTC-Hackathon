# LymeLink Agent (Multi-Agent PTLDS Trial Finder)

LymeLink helps PTLDS ("Chronic Lyme") patients find clinical trials they actually qualify for. It uses a LangGraph multi-agent workflow, NVIDIA Nemotron (via OpenRouter), and MCP tools (fastmcp) for ClinicalTrials.gov and optional Tavily search.

## Repo Structure

- `requirements.txt` – Python deps
- `src/` – source
  - `llm/nemotron_openrouter.py` – Nemotron via OpenRouter wrapper
  - `mcp/clinicaltrials_mcp.py` – fastmcp server exposing ClinicalTrials.gov tools
  - `mcp/tavily_mcp.py` – optional fastmcp Tavily web search
  - `agents/` – 4 agents
    - `intake.py` – parse user input to key qualifiers
    - `research.py` – calls MCP clinicaltrials tool or direct HTTP (serverless)
    - `eligibility.py` – filters to PTLDS + symptom-focused outcomes
    - `summary.py` – patient-friendly rewrite via Nemotron
  - `graph.py` – LangGraph wiring
  - `cli.py` – CLI to run end-to-end
  - `server.py` – FastAPI server exposing `/run` for Vercel UI
- `vercel-ui/` – Minimal Next.js frontend for Vercel

## Install (Backend)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export OPENROUTER_API_KEY=sk-or-...
```

Run API locally:

```bash
uvicorn src.server:app --reload --port 8000
```

- POST `/run` with JSON: `{ "text"?: string, "symptom"?: string, "treatment_completed"?: boolean }`
- Returns full graph state including `summary` and `filtered_trials`.
- CORS: By default allows all origins (`CORS_ALLOW_ORIGINS=*`). You can restrict via env var: `CORS_ALLOW_ORIGINS=https://yourapp.vercel.app`.

## Vercel UI (Next.js)

- Location: `vercel-ui/`
- Configure environment in Vercel:
  - `NEXT_PUBLIC_BACKEND_URL` → URL of the Python backend (e.g. `https://your-fastapi.example.com`)
  - Do NOT put any secret keys as `NEXT_PUBLIC_*`. Keep `OPENROUTER_API_KEY` only on the backend.
- Local dev UI:

```bash
cd vercel-ui
npm i
npm run dev
# visit http://localhost:3000 (it posts to NEXT_PUBLIC_BACKEND_URL)
```

### Deployment patterns

- Easiest: Deploy the Next.js UI on Vercel and deploy the Python FastAPI on a separate host (Render/Railway/Fly). Set `NEXT_PUBLIC_BACKEND_URL` in Vercel env to point to the FastAPI URL. Ensure CORS allows your Vercel domain.
- Advanced: You can run Python as a Vercel serverless function, but the separate backend is simpler for the hackathon.

## Model & Keys

- OpenRouter key is used server-side only. Store it as:
  - Local dev: `.env` or exported `OPENROUTER_API_KEY`
  - Cloud: Backend host secrets/env, not in repo
- Default model: `nvidia/nemotron-4-340b-instruct` (override with `NEMOTRON_MODEL`).

## Notes for Judges

- Multi-agent flow mirrors the brief:
  1. IntakeAgent → 2) ResearchAgent (MCP/HTTP) → 3) EligibilityAgent → 4) SummaryAgent (Nemotron)
- Demonstrates tool use (MCP), autonomous filtering, and patient-friendly summarization.
- Frontend/Backend split shows real-world deployability.
