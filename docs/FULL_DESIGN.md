# LostChild Network — Full Design

> **Living document.** This captures the complete 10-agent vision. The lean MVP ([`MVP_PLAN.md`](MVP_PLAN.md)) is a subset. As MVP work surfaces design changes, update this file.

## Mission statement

Reduce the time between *"child reported missing"* and *"high-confidence actionable lead"* — without becoming surveillance, vigilante AI, or a system that operates without human approval.

## Non-goals

- Public-facing facial recognition.
- Autonomous action without a human in the loop.
- Continuous mass surveillance of any population.
- A tool usable by unauthorized parties.

## Principles

1. **Human in the loop, always.** AI ranks and surfaces; humans decide and act.
2. **Authorization gates everything.** No agent operates without a verified case + verified caller.
3. **Audit by default.** Every action — agent decisions, data access, escalations — is logged.
4. **Minimize data.** Pull only what the active case requires; expire on case close.
5. **Bias-aware.** Risk scoring and lead ranking must be explainable and reviewable.

---

## The ten agents

Each agent has: **inputs**, **outputs**, **authorization scope**, **failure modes**.

### 1. Case Intake Agent

Collects and validates verified case details: child name, age, recent photo, clothing, last known location, time last seen, risk level, medical conditions, custody concerns, authorized contacts.

- **Input:** intake form from authorized reporter (police, guardian via verified channel).
- **Output:** `CaseFile` (see [shared schemas](../packages/shared/)).
- **Authorization:** verified police case number OR guardian with 2-factor consent.
- **Failure modes:** incomplete data, photo missing → mark `incomplete`, escalate to human.

### 2. Identity Verification Agent

Validates that the report is legitimate. Checks police case number, guardian identity, agency authorization, consent docs, duplicate reports, false report risk.

- **Input:** `CaseFile` + reporter credentials.
- **Output:** `VerificationResult { status, confidence, reasons[] }`.
- **Authorization:** runs as a privileged agent with read access to authorization DB only.
- **Failure modes:** never auto-approve. Ambiguous cases route to human verifier.

### 3. CCTV Analysis Agent

Operates **only on authorized footage** (court order, agency-owned cameras, or owner-consented uploads).

Prioritizes: clothing match, body size estimate, direction of travel, companion detection, nearby vehicles, timestamp alignment. **De-prioritizes unrestricted face recognition.**

- **Input:** authorized footage URLs + `CaseFile` description.
- **Output:** `Sighting[] { timestamp, location, confidence, evidence_url }`.
- **Failure modes:** false positive on similar clothing — always require human confirmation before treating a sighting as a "lead."

### 4. Geospatial Movement Agent

Builds probable movement paths from last-known location using walking speed, transit routes, nearby bus stops, traffic cameras, time window, weather, safe/danger zones.

- **Input:** `CaseFile.last_seen_location`, `CaseFile.last_seen_at`, transit data, weather.
- **Output:** `SearchZones { geojson, probability_weights }`.

### 5. Social Signal Agent

Monitors **verified public signals only**: public emergency posts, official hashtags, local group reports, uploaded tips, image/video sightings. Detects duplicate claims and misinformation. **Never doxxes or encourages public surveillance of named individuals.**

- **Input:** allowlisted feeds (police social, official channels, opted-in NGO feeds).
- **Output:** `SocialSignal[] { source, content, credibility, dedupe_key }`.

### 6. Vehicle Detection Agent

If a vehicle is suspected: plate partial match, color, make/model, route probability, camera sightings, parking-lot cameras, toll/transit crossings (when authorized).

- **Input:** witness description + authorized camera feeds.
- **Output:** `VehicleLead { confidence, sightings[], probable_routes }`.

### 7. Tip Triage Agent

Classifies public tips: urgent, credible, duplicate, low-quality, dangerous misinformation, needs human review.

- **Input:** tip submission (text, image, location).
- **Output:** `TipClassification { category, priority, dedupe_id, requires_human }`.

### 8. Risk Assessment Agent

Calculates risk level from age, time missing, medical need, weather exposure, known threat, suspected abduction, self-harm risk, custody dispute, terrain.

- **Input:** `CaseFile`.
- **Output:** `RiskScore { level: low|moderate|high|critical, factors[], recommendation }`.

### 9. Human Escalation Agent

Never lets AI act alone. Packages evidence and sends it to the right authorized human (police officer, search coordinator, hospital contact, school admin, transit security, family liaison).

- **Input:** ranked leads + risk score + responder roster.
- **Output:** `EvidencePacket` delivered via authenticated channel.

### 10. Ethics & Audit Agent

Cross-cutting. Monitors unauthorized access, biased assumptions, sensitive-data exposure, unsupported claims, overconfident outputs, privacy violations, misuse attempts. **Every action is logged.**

- **Input:** event stream from every other agent.
- **Output:** audit log + real-time alerts to human admin on policy violations.

---

## System flow

```
intake → identity verify → [parallel: geospatial, cctv, social, vehicle]
       → risk assess → supervisor ranks leads → human escalation
       (ethics & audit observes everything throughout)
```

LangGraph models this as a directed graph with conditional edges, retries, and human-approval interrupts.

## Data flow & retention

- Active case data: hot in Postgres, evidence in object storage.
- Case closed → 30-day forensic retention, then redaction (keep audit log, drop identifying media).
- No cross-case learning without explicit research approval and de-identification.

## Future work (post-MVP)

- Temporal for long-running cross-jurisdiction cases.
- Federated CCTV adapters per agency.
- Multi-language tip triage.
- Mobile app for field responders.
- Differential privacy on aggregate stats.

## Open questions

- Legal review of authorization model per jurisdiction.
- CV provider — Azure Custom Vision vs self-hosted YOLO for clothing-match.
- Vector DB — pgvector vs Qdrant for similarity search.
