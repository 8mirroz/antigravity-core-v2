# Template Next.js Agent Console (MVP)

Minimal `Next.js + MUI` console for Agent OS integration.

## Features
- `POST /api/agent/route` -> calls `swarmctl route`
- `POST /api/agent/run` -> calls `swarmctl run`
- `GET /api/health` -> service health check
- MUI UI for objective input, route preview, and run logs

## Setup
```bash
npm install
npm run dev
```

## Environment
- Copy `.env.example` to `.env`
- Optionally set `AGENT_OS_REPO_ROOT` if the workspace root is not `../../` from this folder

## Notes
- This app is intentionally minimal and isolated from orchestration internals.
- It is the third integration seam: `App Layer <-> Core Orchestrator`.
