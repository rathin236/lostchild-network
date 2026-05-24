# LostChild Network

A privacy-first multi-agent crisis coordination platform for missing child search operations.

> **Mission:** Reduce the time between *"child reported missing"* and *"high-confidence actionable lead."*

This is **not** a public vigilante AI, mass surveillance system, or unrestricted face-recognition network. It is a controlled emergency intelligence system for authorized responders: police, hospitals, transit authorities, schools, NGOs, child protection teams, and verified family contacts.

---

## What this repo is

A monorepo containing:

```
lostchild-network/
├── apps/
│   ├── api/        FastAPI + LangGraph multi-agent backend
│   └── web/        React + Vite + Tailwind + Mapbox dashboard
├── packages/
│   └── shared/     Shared schemas (Pydantic + TypeScript)
├── infra/          docker-compose for Postgres+PostGIS, Redis
└── docs/           Full design, MVP plan, agent specs, ethics
```

## Status

**MVP scaffold — not production-ready.** Do not use with real case data until the Ethics & Audit Agent, Identity Verification Agent, and human approval workflows are fully implemented and reviewed.

## Lean MVP scope

Four agents wired end-to-end:

1. **Case Intake Agent** — collects and validates a missing-child case file
2. **Risk Assessment Agent** — calculates severity from age, time missing, weather, terrain
3. **Tip Triage Agent** — classifies incoming public tips
4. **Human Escalation Agent** — packages evidence for an authorized responder

The other six agents (Identity Verification, CCTV Analysis, Geospatial Movement, Social Signal, Vehicle Detection, Ethics & Audit) are stubbed and documented in [`docs/FULL_DESIGN.md`](docs/FULL_DESIGN.md).

## Quick start

Prerequisites: Docker Desktop, Node 20+, Python 3.11+, uv or pip.

```bash
# 1. Start Postgres + Redis
cd infra && docker compose up -d

# 2. Backend
cd ../apps/api
cp .env.example .env   # fill in Azure AI Foundry credentials
pip install -e .
uvicorn src.main:app --reload

# 3. Frontend
cd ../web
cp .env.example .env   # fill in Mapbox token
npm install
npm run dev
```

Open http://localhost:5173.

## Tech stack

| Layer        | Choice                                            |
|--------------|---------------------------------------------------|
| Frontend     | React 18, Vite, TypeScript, Tailwind, Mapbox GL   |
| Backend      | FastAPI, LangGraph, Pydantic v2                   |
| LLM          | Azure AI Foundry (Claude or GPT-4)                |
| Database     | PostgreSQL 16 + PostGIS                           |
| Cache/Queue  | Redis                                             |
| Orchestration| LangGraph for agent flow; Temporal later          |

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for rationale.

## Documentation

- [`docs/FULL_DESIGN.md`](docs/FULL_DESIGN.md) — the complete 10-agent vision (living document)
- [`docs/MVP_PLAN.md`](docs/MVP_PLAN.md) — what we're actually building first
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — tech stack and structural decisions
- [`docs/AGENTS.md`](docs/AGENTS.md) — agent contracts and responsibilities
- [`docs/ETHICS.md`](docs/ETHICS.md) — privacy, authorization, audit rules

## License

TBD — do not redistribute without an explicit license.
