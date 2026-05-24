# Architecture

## Repo layout

```
lostchild-network/
├── apps/
│   ├── api/          FastAPI + LangGraph backend
│   │   └── src/
│   │       ├── agents/     One module per agent
│   │       ├── api/        FastAPI routes
│   │       ├── audit/      Append-only audit logger
│   │       ├── db/         SQLAlchemy models, session
│   │       ├── graph/      LangGraph workflow
│   │       └── llm/        Azure AI Foundry client
│   └── web/          React + Vite + Tailwind + Mapbox dashboard
├── packages/
│   └── shared/       Pydantic + TypeScript shared schemas
├── infra/            docker-compose, future Terraform
└── docs/             This folder
```

## Stack decisions and rationale

### Frontend: React + Vite + TypeScript + Tailwind + Mapbox
- **Vite** over CRA — faster HMR, smaller config.
- **Tailwind** — fits a dark command-center aesthetic without designing a system from scratch.
- **Mapbox GL** — best WebGL map for live updates, isochrones, custom layers. Requires a token (free tier OK for dev).
- **WebSocket** for live agent traces and tip arrivals.

### Backend: FastAPI + LangGraph + Pydantic v2
- **FastAPI** — async, automatic OpenAPI, Pydantic-native.
- **LangGraph** — explicit graph of agent steps with conditional edges, retries, and human-in-the-loop interrupts. Right primitive for this problem.
- **Pydantic v2** — schema validation everywhere, including agent outputs (forces LLM responses into typed structures).

### LLM: Azure AI Foundry
- User choice — enterprise/compliance friendly, region-locking, audit trails the org may already have.
- Behind a thin `LLMClient` interface in [`apps/api/src/llm/`](../apps/api/src/llm/) so it can be swapped later.

### Data: Postgres 16 + PostGIS + Redis
- **Postgres** — single source of truth for cases, tips, agent traces, audit log.
- **PostGIS** — geospatial queries for search zones, sighting clusters, route probability.
- **Redis** — pub/sub for live UI updates, light caching, rate-limiting.

### What we are *not* using yet (and why)
- **Temporal** — overkill for MVP. LangGraph handles short-lived workflows. Adopt Temporal when cases span days and survive process restarts.
- **Vector DB** — no similarity search in MVP. Add `pgvector` first when needed; Qdrant only if pgvector hits scale.
- **Object storage (S3/Azure Blob)** — not needed until real CCTV/image uploads. Local filesystem fine for dev.
- **Kubernetes / managed orchestration** — single docker-compose for now.

## Module boundaries

```
Routes (api/) ──> Graph (graph/) ──> Agents (agents/) ──> LLM (llm/)
        │              │                   │
        └──> DB (db/) <─┴───────> Audit (audit/) <──┘
```

- Routes never call agents directly — they enqueue a graph run.
- Agents never write to DB directly — they return typed outputs; the graph persists.
- Every transition writes one row to the audit log.

## Authorization model (MVP)

Hardcoded responder accounts in seed data. Real OIDC + agency federation is post-MVP. **Every endpoint requires a responder JWT, even in dev.**

## Testing

- **Unit:** pure agent logic with mocked LLM.
- **Integration:** Postgres + LangGraph with stub LLM returning canned JSON.
- **Smoke:** the King Street scenario as a single Pytest that runs the graph end-to-end on seed data.
