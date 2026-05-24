# lostchild-web

React + Vite + TypeScript + Tailwind + Mapbox dashboard.

## Run locally

```bash
npm install
cp .env.example .env   # add a Mapbox token (free tier OK)
npm run dev
```

Backend must be running at `http://localhost:8000` — the Vite dev server proxies `/v1`.

## Pages

- `/` Dashboard — live map + active cases list
- `/cases/new` New case intake form
- `/cases/:id` Case detail — map, agent trace, tip submission, approval queue
- `/tips` Public-style tip submission portal (MVP: lists cases)

## Notes

- `X-Responder-Id` is set from `VITE_RESPONDER_ID` for dev. Real auth comes post-MVP.
- The map renders a placeholder if `VITE_MAPBOX_TOKEN` is missing — the rest of the app still works.
