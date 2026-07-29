# 📊 Снимок Состояния Репозитория (Repo Inventory Snapshot)

**Source:** canonical inventory manifest and active-skill registry

**Manifest version:** `2026-07-13`
**Canon:** `runtime-first`

## 📈 Статистика

| Метрика | Значение |
| :--- | :--- |
| **Количество Skills** | 78 |
| **Количество Workflows** | 32 |
| **Количество Ролей** | 7 |
| **Количество ADR** | 15 |

## 🧠 Список Навыков (Skills)
- `21st-agents-sdk`
- `21st-magic-mcp`
- `api-and-interface-design`
- `brainstorming`
- `browser-testing-with-devtools`
- `ci-cd-and-automation`
- `claude-code-patterns`
- `code-review-and-quality`
- `code-simplification`
- `context-engineering`
- `debugging-and-error-recovery`
- `deprecation-and-migration`
- `design-an-interface`
- `design-system-architect`
- `dispatching-parallel-agents`
- `documentation-and-adrs`
- `doubt-driven-development`
- `e-commerce`
- `executing-plans`
- `finishing-a-development-branch`
- `frontend-ui-engineering`
- `git-guardrails`
- `git-workflow-and-versioning`
- `grill-me`
- `gsap-animation`
- `gsap-core`
- `gsap-frameworks`
- `gsap-performance`
- `gsap-plugins`
- `gsap-react`
- `gsap-scrolltrigger`
- `gsap-timeline`
- `gsap-utils`
- `idea-refine`
- `import-ui-component`
- `incremental-implementation`
- `interview-me`
- `lm-studio-subagent-delegation`
- `lottie-pipeline`
- `memfree-engine`
- `observability-and-instrumentation`
- `orchestrate-ui-supply-chain`
- `performance-optimization`
- `planning-and-task-breakdown`
- `prd-to-plan`
- `react-doctor-analyzer`
- `receiving-code-review`
- `requesting-code-review`
- `research-ui-references`
- `review-ui-component`
- `scout-ui-components`
- `security-and-hardening`
- `shipping-and-launch`
- `source-driven-development`
- `spec-driven-development`
- `subagent-driven-development`
- `systematic-debugging`
- `telegram-bot`
- `telegram-miniapp`
- `telegram-payments`
- `test-driven-development`
- `threejs-production`
- `triage-issue`
- `ubiquitous-language`
- `ui-premium`
- `ui-ux-pro-max`
- `using-agent-skills`
- `using-git-worktrees`
- `verification-before-completion`
- `visual-intelligence`
- `write-a-prd`
- `writing-plans`
- `zera-core`
- `zera-muse`
- `zera-researcher`
- `zera-rhythm-coach`
- `zera-strategist`
- `zera-style-curator`

## ⚙️ Список Воркфлоу (Workflows)
- `agent-coordination`
- `ai-bot-kb`
- `antiq-v3-audit`
- `auto-evo-promotion`
- `blueprint`
- `build-memory-capture`
- `challenge`
- `change`
- `craft`
- `design-system`
- `drift-validator`
- `error-healing`
- `explore`
- `genesis`
- `infa`
- `model-ab-testing`
- `multi-agent-routing`
- `obsidian-project`
- `polyglot-autoevo-routing`
- `project-bootstrap-guided`
- `ralph-loop`
- `remediate`
- `repo-memory-refresh`
- `review-global`
- `review-phase`
- `run-benchmark`
- `save-pattern`
- `scout`
- `self-learning-retro`
- `skill-install`
- `task-blueprint-selection`
- `triage`

## 👤 Роли Агентов (Role Contracts)
- `architect`
- `council`
- `design_lead`
- `engineer`
- `orchestrator`
- `reviewer`
- `routine_worker`

## 📝 Architectural Decision Records (ADRs)
- [adr-001-routing-consolidation.md](file:///Users/user/antigravity-core/docs/adr/adr-001-routing-consolidation.md)
- [adr-002-bm25-over-hnsw.md](file:///Users/user/antigravity-core/docs/adr/adr-002-bm25-over-hnsw.md)
- [adr-003-yaml-role-contracts.md](file:///Users/user/antigravity-core/docs/adr/adr-003-yaml-role-contracts.md)
- [adr-004-prompt-compression.md](file:///Users/user/antigravity-core/docs/adr/adr-004-prompt-compression.md)
- [adr-005-mcp-security.md](file:///Users/user/antigravity-core/docs/adr/adr-005-mcp-security.md)
- [adr-006-claw-code-integration.md](file:///Users/user/antigravity-core/docs/adr/adr-006-claw-code-integration.md)
- [adr-007-subagent-runtime-parity.md](file:///Users/user/antigravity-core/docs/adr/adr-007-subagent-runtime-parity.md)
- [adr-008-two-layer-client-design-dna.md](file:///Users/user/antigravity-core/docs/adr/adr-008-two-layer-client-design-dna.md)
- [adr-009-gass-phase-0.md](file:///Users/user/antigravity-core/docs/adr/adr-009-gass-phase-0.md)
- [adr-009-read-only-research-gateway.md](file:///Users/user/antigravity-core/docs/adr/adr-009-read-only-research-gateway.md)
- [adr-010-security-mesh-autonomy.md](file:///Users/user/antigravity-core/docs/adr/adr-010-security-mesh-autonomy.md)
- [adr-011-opendataloader-pdf-ingest.md](file:///Users/user/antigravity-core/docs/adr/adr-011-opendataloader-pdf-ingest.md)
- [adr-agent-os-v2-2026-02-16.md](file:///Users/user/antigravity-core/docs/adr/adr-agent-os-v2-2026-02-16.md)
- [adr-index.md](file:///Users/user/antigravity-core/docs/adr/adr-index.md)
- [adr-template.md](file:///Users/user/antigravity-core/docs/adr/adr-template.md)

## 🧭 Top-Level Lifecycle Classes

| Path | Class | Validate In Core | Policy |
| :--- | :--- | :---: | :--- |
| `FEED` | `sandbox` | `False` | `non-canonical` |
| `Zera` | `external` | `False` | `managed-external` |
| `archive` | `archive` | `False` | `manual-curation` |
| `artifacts` | `archive` | `False` | `evidence-only` |
| `audit` | `archive` | `False` | `legacy-frozen` |
| `configs` | `core` | `True` | `runtime-canon` |
| `data` | `sandbox` | `False` | `non-canonical` |
| `design` | `core` | `True` | `validated-projection` |
| `docs` | `core` | `True` | `validated-projection` |
| `evals` | `core` | `True` | `runtime-canon` |
| `explore` | `archive` | `False` | `research-frozen` |
| `genesis` | `core` | `True` | `validated-projection` |
| `hermes-suite` | `external` | `False` | `managed-external` |
| `integrations` | `core` | `True` | `runtime-canon` |
| `migration` | `archive` | `False` | `migration-evidence` |
| `policies` | `core` | `True` | `runtime-canon` |
| `project-packs` | `external` | `False` | `reference-library` |
| `reports` | `archive` | `False` | `historical-output` |
| `repos` | `core` | `True` | `runtime-canon` |
| `runtime` | `core` | `True` | `runtime-canon` |
| `sandbox` | `sandbox` | `False` | `non-canonical` |
| `schemas` | `core` | `True` | `runtime-canon` |
| `scratch` | `sandbox` | `False` | `non-canonical` |
| `scripts` | `core` | `True` | `runtime-canon` |
| `src` | `core` | `True` | `runtime-canon` |
| `templates` | `sandbox` | `False` | `reference-only` |
| `tests` | `core` | `True` | `runtime-canon` |
| `ui` | `core` | `True` | `runtime-canon` |
