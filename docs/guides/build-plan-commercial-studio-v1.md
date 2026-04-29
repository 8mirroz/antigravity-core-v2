# Build Plan — Commercial Studio v1 (Antigravity)

Date: 2026-02-14  
Workspace root: `antigravity-core/`

## 0) Current state (what’s already done)

Structure matches `configs/rules/WORKSPACE_STANDARD.md`:
- Top-level: `configs/`, `docs/`, `repos/`, `sandbox/`, `templates/`
- Rules present: `configs/rules/WORKSPACE_STANDARD.md`, `configs/rules/AGENT_ONLY.md`, `configs/rules/BUILD_PROFILE.md`
- Active skills list present: `configs/skills/ACTIVE_SKILLS.md`
- Terminal policy present: `AGENT_TERMINAL_RULES.md`

Repositories already cloned:
- Workflows backbone: `repos/workflows/Antigravity-Workflow-System`
- Skills packs: `repos/skills/antigravity-awesome-skills`, `repos/skills/antigravity-skills`
- MCP catalogs/monorepo: `repos/mcp/awesome-mcp-servers`, `repos/mcp/servers`

Sandbox starters already exist:
- `sandbox/canonical-node-tool`
- `sandbox/canonical-scraper`

## 1) Gaps / risks to address

1. Skills naming mismatch:
   - `configs/skills/ACTIVE_SKILLS.md` includes slugs that live in `repos/workflows/Antigravity-Workflow-System/.agent/skills/`
   - Some slugs in the list do not exist in either skills pack or workflow skills (need mapping/renaming)
2. No documented “bootstrap” procedure:
   - No single entry guide that explains what to install/run, and in what order
3. Templates are empty:
   - `templates/nextjs`, `templates/telegram`, `templates/scraping`, `templates/design` exist but contain no starter content
4. MCP is present as source, but not “wired” operationally:
   - There’s no curated “minimal MCP set” + run instructions + per-machine config
5. `RULES.md` currently contains a heredoc command (not the rules themselves):
   - Decide whether it should be a real entry-point doc (recommended)

## 2) Target outcome (definition of “build”)

A build is considered ready when:
- A new machine can bootstrap the workspace in ≤ 30 minutes (excluding big downloads)
- There is a curated skills set that can be activated predictably
- There are minimal, clean templates for Next.js / Telegram / Scraping
- MCP servers are configured minimally and documented
- Docs exist for: bootstrap, skill activation, and promotion (sandbox → repos)

## 3) Build plan (phased)

### Phase A — Inventory + bootstrap docs (1–2h)
- Add `docs/guides/BOOTSTRAP.md`:
  - prerequisites (Node version, npm/pnpm, git)
  - cloning/updating the required repos
  - where commercial projects live (`~/projects`) vs experiments (`~/lab`) vs system (`~/antigravity-core`)
- Add `docs/references/REPOS_PINNED.md`:
  - record repo URLs + pinned commit SHAs used for reproducibility

### Phase B — Skills system (2–4h)
- Decide “source of truth” for skills:
  - Workflow skills: `repos/workflows/Antigravity-Workflow-System/.agent/skills/*`
  - Skills packs: `repos/skills/*/skills/*`
- Update `configs/skills/ACTIVE_SKILLS.md` to only include slugs that exist.
- Add a small validator script (optional but recommended):
  - inputs: `configs/skills/ACTIVE_SKILLS.md`
  - checks: each slug exists in one of the configured skill roots
  - output: report missing skills + suggested near-matches

### Phase C — MCP minimal set (2–6h)
- Define “minimal MCP set” for this studio build:
  - filesystem + git + fetch + memory (or equivalents you actually run)
- Add `docs/guides/MCP_SETUP.md` with:
  - how to install/run selected MCP servers
  - what directories they are allowed to access (core + projects only)
- Optional: add `configs/tooling/mcp/` examples (not `configs/rules/`).

### Phase D — Templates (4–12h)
- Create minimal starter templates:
  - `templates/nextjs/` (Next.js + Tailwind + basic app shell)
  - `templates/telegram/` (grammY bot + webhook skeleton)
  - `templates/scraping/` (httpx/selectolax or Node alternative — pick one)
  - `templates/design/` (UI kit / tokens / Tailwind preset)
- Ensure templates are clean (no `node_modules/`, no secrets).

### Phase E — Sanity + promotion flow (1–2h)
- Ensure every template meets DoD (`configs/checklists/DEFINITION_OF_DONE.md`)
- Add `docs/guides/PROMOTION_FLOW.md`:
  - how a sandbox prototype becomes a repo project

## 4) Next decision needed (to proceed)

Pick the intended “skills runtime”:
1) Use only workflow skills + a small subset from skills packs, or
2) Use skills packs as primary and treat workflow skills as “meta/workflow only”.

