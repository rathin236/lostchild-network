# lostchild-api

FastAPI + LangGraph backend for the LostChild Network.

## Run locally

```bash
# 1. Postgres + Redis
cd ../../infra && docker compose up -d

# 2. Install
cd ../apps/api
python -m venv .venv
.venv\Scripts\activate          # PowerShell
pip install -e ".[dev]"

# 3. Configure
cp .env.example .env
# fill in AZURE_AI_ENDPOINT, AZURE_AI_API_KEY, AZURE_AI_DEPLOYMENT

# 4. Serve
uvicorn src.main:app --reload
```

Swagger UI: http://localhost:8000/docs

## Quick smoke

```bash
curl -X POST http://localhost:8000/v1/cases \
  -H "Content-Type: application/json" \
  -H "X-Responder-Id: officer-001" \
  -d '{"raw_report": "A 9 year old child was last seen near King Street at 4:15 PM wearing a red hoodie and black backpack."}'
```

## Tests

```bash
pytest
```

## Layout

```
src/
├── agents/      One module per agent. Each implements the Agent protocol.
├── api/         FastAPI routes.
├── audit/       Append-only audit log.
├── db/          SQLAlchemy models + async session.
├── graph/       LangGraph workflow wiring agents together.
├── llm/         Azure AI Foundry client (OpenAI-compatible).
├── config.py    Pydantic settings from .env.
└── main.py      FastAPI app factory.
```

## What is NOT wired yet

- DB persistence (M3) — the routes use an in-memory dict for now.
- WebSocket live trace stream (M4).
- Real authn (currently `X-Responder-Id` header in dev).
- Six stub agents from [`docs/AGENTS.md`](../../docs/AGENTS.md).
