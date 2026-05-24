# MVP Plan — Lean City Search Command Center

> Goal: ship a working end-to-end demo for **one city** within weeks, not months. Real agent orchestration with mocked data sources. Human approval gating works for real.

## In scope

### Agents (4)
- Case Intake Agent — real, LLM-backed.
- Risk Assessment Agent — real, rule-based + LLM justification.
- Tip Triage Agent — real, LLM-backed.
- Human Escalation Agent — real, builds evidence packet (no real notification delivery — log + UI queue only).

### Frontend (dashboard)
- Case creation form
- Live map (Mapbox) with last-known location + search radius
- Agent trace panel (which agents ran, what they output, confidence scores)
- Tips inbox + classification view
- Human approval queue
- Audit log viewer (basic)

### Backend
- FastAPI app with REST + WebSocket
- LangGraph workflow wiring the 4 agents
- Azure AI Foundry LLM client (Claude or GPT-4)
- Postgres + PostGIS for cases, tips, audit, search zones
- Append-only audit log on every agent step

### Data
- Sample/seeded case fixtures
- Mock CCTV metadata (no real footage)
- Mock transit routes for one city

## Explicitly out of scope (for MVP)

- Identity Verification Agent — stub returns `verified=true` with a banner that says "STUB".
- CCTV Analysis Agent — stub returns fake sightings on a timer for demo.
- Geospatial Movement Agent — simple isochrone (radius from last-seen × time elapsed × avg walking speed). No real transit graph.
- Social Signal Agent — stub.
- Vehicle Detection Agent — stub.
- Ethics & Audit Agent — basic append-only log only. No real-time bias detection.
- Real notification delivery (SMS, email, agency systems).
- Computer vision models.
- Vector search.
- Temporal — LangGraph alone for now.
- Production auth — dev login with hardcoded responder accounts.

## Milestones

| # | Milestone | Definition of done |
|---|-----------|--------------------|
| M1 | Repo bootstrapped | This commit. README, docs, scaffolding, docker-compose all run locally. |
| M2 | Backend skeleton | FastAPI starts, Postgres connected, `POST /cases` creates a `CaseFile` row, LangGraph wired with 4 stub agents. |
| M3 | Azure LLM wired | Case Intake + Risk + Tip Triage agents call Azure AI Foundry; outputs persisted; audit log writes a row per agent step. |
| M4 | Frontend skeleton | Vite app loads, Mapbox renders, case-creation form posts to `/cases`, dashboard shows case + agent trace. |
| M5 | End-to-end demo flow | Create a case → agents run → risk score appears → user submits a tip → tip triage classifies → human approval queue shows packet → operator clicks approve → audit log shows the trail. |
| M6 | One realistic walkthrough | The 9-year-old-on-King-Street scenario from the spec runs cleanly with seeded city data. |

## Non-functional bar for MVP

- All agent outputs include `confidence` and `reasons[]`.
- No agent action is "final" — every escalation requires explicit human click.
- A red banner appears whenever a stub agent is in the path: *"STUB: this agent is mocked."*
- The audit log is read-only from the UI and append-only from the backend.

## When MVP is "done"

The 9-year-old King Street scenario from the spec runs end-to-end on demo data, an authorized operator can review the evidence packet, approve escalation, and every step is traceable in the audit log.
