# shared schemas

Single source of truth for cross-app types. MVP keeps two hand-maintained files
(Python + TypeScript) because the cost of a code-gen toolchain isn't worth it
for four shapes. Replace with a real generator (Pydantic → TS, or both from JSON
Schema) when the shape count grows.

Rules:
- Add a shape here first, then in `apps/api/src/agents/base.py` or `apps/web/src/lib/api.ts`.
- Keep field names in snake_case across both — the frontend doesn't transform.
