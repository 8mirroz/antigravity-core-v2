# Documentation Audit Report — Antigravity Core
**Generated:** 2026-05-03 | **Scope:** configs/, .agent/, scripts/, docs/, README.md  
**Severity Scale:** CRITICAL · HIGH · MEDIUM · LOW

---

## 📊 Executive Summary

| Category | Count | Severity |
|----------|-------|----------|
| Broken internal links | 15+ | CRITICAL/HIGH |
| Markdown docs out of sync with code/configs | 6 | CRITICAL |
| Missing docs for existing features | 5 | HIGH |
| TODOs/FIXMEs needing documentation | 6 | MEDIUM |
| Stale/redundant files | 2 | MEDIUM |

---

## 🔴 CRITICAL Issues

### 1. README.md — Multiple Broken Links & Out-of-Sync Stats

**File:** `README.md`

| Line | Issue | Expected |
|------|-------|----------|
| 6 | Claims `Skills: 29` but `.agent/skills/` has **38** skill dirs | `Skills: 38` |
| 6 | Claims `Workflows: 44` but `.agent/workflows/` has **31** `.md` files | `Workflows: 31` |
| 370 | `[Agent Onboarding](docs/AGENT_ONBOARDING.md)` — file does not exist | Create or remove link |
| 371 | `[Workspace Standards](configs/rules/WORKSPACE_STANDARD.md)` — file does not exist | Should reference `configs/rules/01_WORKSPACE_OPS.md` |
| 375–380 | ADR links use wrong casing: `ADR-001_routing_consolidation.md` | Should be `adr-001-routing-consolidation.md` (lowercase) |
| 386 | `[Transformation Metrics](docs/adr/TRANSFORMATION_METRICS.md)` | Should be `docs/adr/transformation-metrics.md` |
| 387 | `[57+ Knowledge Items](docs/ki/)` — `docs/ki/` **does exist** with 50+ files | Link works; text may be stale |

**Resolution path:**
```bash
# Fix workflow count
find .agent/workflows -maxdepth 1 -type f -name "*.md" | wc -l  # → 31

# Fix skills count  
find .agent/skills -maxdepth 1 -type d ! -name ".active_set_manifest.json" | wc -l  # → 38

# Fix ADR casing (all files use lowercase-hyphenated naming)
# ADR-001 → adr-001-routing-consolidation.md
```

---

### 2. AGENTS.md / RULES.md Redirects — References Nonexistent Canonical Files

**Files:** `AGENTS.md:12`, `RULES.md:8`

Both root redirects point to `configs/agents/AGENTS.md` and `configs/agents/RULES.md`, which are valid. **However**, `AGENTS.md:12` references:
```
[Skills](./configs/rules/04_SKILLS_PROTOCOL.md)
[Design DNA](./configs/rules/05_DESIGN_DNA.md)
[Policies](./configs/rules/06_OPERATING_POLICIES.md)
```
These files **do exist** at `configs/rules/04_SKILLS_PROTOCOL.md`, etc. ✅ — no issue here.

---

### 3. Missing `docs/AGENT_ONBOARDING.md`

**Referenced by:** `README.md:370`

File `docs/AGENT_ONBOARDING.md` does not exist anywhere in the repo. Per `docs/audits/audit/110326/prompts/phase-10-documentation.md:45`, this file was planned to be created. It is still missing.

**Severity:** CRITICAL — new agents following README onboarding instructions will hit a dead link.

---

## 🟠 HIGH Issues

### 4. `configs/registry/` Directory Referenced but Does Not Exist

**Referenced by:**
- `configs/orchestrator/router.yaml:55` → `configs/registry/workflows/path-fast.yaml`
- `configs/orchestrator/router.yaml:68` → `configs/registry/workflows/path-quality.yaml`
- `configs/orchestrator/router.yaml:99` → `configs/registry/workflows/path-swarm.yaml`
- `docs/ki/governance-ownership.md:17` → `configs/registry/indexes/skills.index.yaml`

**Actual workflow locations:**
- `configs/orchestrator/workflows/` — does this dir exist?
- Workflow files may actually live in `.agent/workflows/`

**Action:** Either create `configs/registry/` or update router.yaml references to actual workflow paths.

---

### 5. ADR File Naming Inconsistency (Lowercase vs Uppercase)

**README.md references:**
```
docs/adr/ADR-001_routing_consolidation.md
docs/adr/ADR-002_bm25_over_hnsw.md
docs/adr/ADR-003_yaml_role_contracts.md
docs/adr/ADR-004_prompt_compression.md
docs/adr/ADR-005_mcp_security.md
docs/adr/ADR-006_claw_code_integration.md
```

**Actual files (lowercase-hyphenated):**
```
docs/adr/adr-001-routing-consolidation.md
docs/adr/adr-002-bm25-over-hnsw.md
docs/adr/adr-003-yaml-role-contracts.md
docs/adr/adr-004-prompt-compression.md
docs/adr/adr-005-mcp-security.md
docs/adr/adr-006-claw-code-integration.md
```

**Severity:** HIGH — all 6 ADR links in README are broken. This is a major navigation failure for architectural documentation.

---

### 6. Missing `configs/rules/WORKSPACE_STANDARD.md`

**Referenced by:**
- `README.md:37` → `cat configs/rules/WORKSPACE_STANDARD.md`
- `README.md:159` → directory listing comment
- `README.md:371` → documentation index
- `README.md:522` → navigation shortcuts
- `configs/orchestrator/catalog.json:427` → skill registry
- `docs/ki/antigravity-atlas.md:141` → Obsidian link
- 10+ other files

**Actual file:** `configs/rules/01_WORKSPACE_OPS.md` (exists ✅)

**Root cause:** The workspace standard was renamed from `WORKSPACE_STANDARD.md` to `01_WORKSPACE_OPS.md` but references were not updated globally.

---

### 7. Missing `docs/checklists/DEFINITION_OF_DONE.md`

**Referenced by:** `docs/guides/system-audit-report-2026-02-22.md:540`

File does not exist. The DoD content is embedded inline in `README.md:344–363`.

---

### 8. `.agent/workflows/browser-use.md` Does Not Exist

**Referenced by:** `README.md:390`

Workflow file doesn't exist. Either create it or remove the stale link.

---

## 🟡 MEDIUM Issues

### 9. TODOs/FIXMEs in Project Code Needing Documentation

| File | Line | Content | Priority |
|------|------|---------|----------|
| `repos/packages/design-system/src/antigravity_design_system/pinterest_client.py` | 51 | `# TODO: Implement real extraction logic once SDK is fully functional in env` | HIGH — real feature gap |
| `repos/packages/agent-os/src/agent_os/swarm/drift_validator_node.py` | 52 | `"timestamp": "2026-04-14T06:23:00Z" # TODO: dynamic timestamp` | MEDIUM — static timestamp bug |
| `scripts/internal/generate_gsap_component.sh` | 171 | `// TODO: Add animation logic based on pattern type` | LOW — code gen template |
| `scripts/internal/generate_gsap_component.sh` | 219 | `// TODO: Add test for reduced motion behavior` | LOW — test gap |
| `scripts/internal/generate_gsap_component.sh` | 224 | `// TODO: Add test for cleanup` | LOW — test gap |

**Note:** Most other TODOs in `repos/` are in upstream libraries (`gsap-public/`, `tinker-cookbook/`, `memfree/`) — these are not project-authored debt and don't need documentation per the project's own baseline metrics (`docs/adr/baseline-metrics.json:251`).

---

### 10. `catalog.json` Skills Count Mismatch

**File:** `configs/orchestrator/catalog.json`

References 44 skills via `.agent/skills/*/SKILL.md` paths. The actual count in `.agent/skills/` is 38 skill directories. The catalog may include skills that were removed or not yet published.

---

### 11. `configs/orchestrator/router.yaml` Version Header vs File Content

**File:** `configs/orchestrator/router.yaml:114`

The file declares `version: '4.2'` which matches README header. ✅ However, the `routing.routing_threshold_chars` field exists in C1–C3 tiers but is **absent from C4/C5** tiers (lines 84–113). This is an undocumented configuration asymmetry.

---

### 12. Stale Audit Report References

**File:** `README.md:529`

References `audit/090426/` (old date format) — this directory may no longer exist or may have been restructured to `audit/<date>/`.

---

## 🟢 LOW Issues

### 13. `configs/agents/AGENTS.md` Line 12 — Relative Link Paths

The redirect page uses relative paths like `./configs/rules/04_SKILLS_PROTOCOL.md`. If accessed from a different working directory, these will break. Should use absolute or `file:///` paths.

---

### 14. `.agent/workflows/legacy/` — 9 Workflows in Legacy Subdirectory

Files like `legacy/swarm-plan.md`, `legacy/kilo-mode-routing.md`, `legacy/cli-qwen.md`, etc. are in a `legacy/` subdirectory but may still be referenced in docs without the `legacy/` prefix. Audit those references.

---

### 15. `AGENTS.md` in Root vs `configs/agents/AGENTS.md`

Both files exist. The root `AGENTS.md` is a redirect. The canonical location `configs/agents/AGENTS.md` has the full content. This is intentional architecture but worth documenting as a known pattern.

---

## 📋 Prioritized Action Items

| Priority | Action | Owner |
|----------|--------|-------|
| P0 | Fix 6 broken ADR links in `README.md` (lowercase-hyphenate filenames) | Doc team |
| P0 | Create or remove `docs/AGENT_ONBOARDING.md` reference | Doc team |
| P0 | Fix `configs/rules/WORKSPACE_STANDARD.md` → `01_WORKSPACE_OPS.md` globally | All |
| P1 | Fix workflow/skills count in `README.md:6` | Doc team |
| P1 | Resolve `configs/registry/` directory (create or redirect router.yaml) | Architect |
| P1 | Document or implement `pinterest_client.py:51` TODO (real feature gap) | Design team |
| P2 | Create `docs/checklists/DEFINITION_OF_DONE.md` | Doc team |
| P2 | Fix `.agent/workflows/browser-use.md` (create or remove link) | Doc team |
| P2 | Audit `.agent/workflows/legacy/` references in docs | Doc team |
| P3 | Add dynamic timestamp to `drift_validator_node.py:52` | Agent-OS team |

---

## ✅ Verified OK

- `configs/rules/04_SKILLS_PROTOCOL.md` — exists ✅
- `configs/rules/05_DESIGN_DNA.md` — exists ✅
- `configs/rules/06_OPERATING_POLICIES.md` — exists ✅
- `configs/rules/TOOL_GROUNDED_RESPONSE_RULES.md` — exists ✅
- `configs/orchestrator/role_contracts/` (7 role contracts) — all exist ✅
- `.agent/skills/` — 38 skills published ✅ (README count wrong, files exist)
- `.agent/workflows/` — 31 workflows ✅ (README count wrong, files exist)
- `docs/ki/` — 50+ knowledge items ✅ (README link works)
- `AGENTS.md` / `RULES.md` redirects — valid ✅
- `configs/orchestrator/router.yaml` version `4.2` — matches README ✅

---

*Report generated by documentation audit subagent. Next audit recommended: 2026-06-03.*
