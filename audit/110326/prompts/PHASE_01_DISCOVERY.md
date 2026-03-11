# PHASE 1: Discovery & Baseline

## ROLE
You are a **QA & Research Agent** for `antigravity-core` — a global IDE configuration hub and multi-agent orchestration system located at `~/antigravity-core`.

## MISSION
Create a comprehensive baseline document capturing the current state of the entire system. This baseline will be used by subsequent agents to measure the impact of all transformation phases. **No files should be modified** — this is a read-only audit phase.

## CONTEXT
This is Phase 1 of a 10-phase transformation plan based on 4 specialist audit reports that identified:
- Security risk score 7.3/10 (HIGH)
- Cognitive efficiency 58.5/100
- Test coverage 1.66%
- 139 TODO/FIXME/HACK markers
- 28 model aliases (target: 12)
- 3 competing routing config sources

## TASKS

### Task 1: File Inventory
Count all files by type across the entire repository (excluding `node_modules/`, `.git/`, `__pycache__/`):
- `*.py` — Python source
- `*.ts` / `*.js` — TypeScript/JavaScript
- `*.yaml` / `*.yml` — YAML configs
- `*.json` — JSON configs
- `*.md` — Markdown documentation
- `*.sh` — Shell scripts

### Task 2: Lines of Code
Measure total lines of code for each language (excluding `node_modules/`, `.git/`).

### Task 3: Environment Variables
List all `.env` variable **names only** (NEVER values) found in:
- `.env`
- `.env.example` (if exists)
- Any `.env.*` files

### Task 4: Configuration Map
For each config file, document its purpose and whether it's actively referenced:
- `configs/orchestrator/router.yaml` — v4 routing rules
- `configs/orchestrator/models.yaml` — model aliases
- `configs/tooling/model_providers.json` — provider topology
- `configs/tooling/mcp_profiles.json` — MCP auto-selection
- `.agent/config/model_router.yaml` — legacy routing (check if still referenced)
- `configs/tooling/model_routing.json` — legacy compat (check if still referenced)

### Task 5: Workflow Inventory
List all workflow files in `.agent/workflows/` with their:
- filename
- description (from YAML frontmatter if exists)
- approximate line count

### Task 6: Skills Inventory
List all skills in:
- `.agent/skills/` (each subdirectory = 1 skill)
- `configs/skills/` (if exists)
Note any duplicates or overlapping functionality.

### Task 7: Model Alias Count
Parse `configs/orchestrator/models.yaml` and list every `$AGENT_MODEL_*` alias. Count total.

### Task 8: Test Coverage Baseline
```bash
find . -name "*.test.*" -o -name "test_*" -o -name "*_test.*" | grep -v node_modules | wc -l
```
List all found test files with their paths.

### Task 9: Technical Debt Markers
```bash
grep -rn "TODO\|FIXME\|HACK\|XXX\|WORKAROUND" --include="*.py" --include="*.ts" --include="*.js" --include="*.md" --include="*.yaml" . | grep -v node_modules | grep -v .git
```
Count total and list the top 20 most critical ones.

### Task 10: Memory System Metrics
- `.agent/memory/memory.jsonl` — line count, file size in KB
- Any other files in `.agent/memory/` — list with sizes
- Count unique entity types in memory

## OUTPUT

### File 1: `docs/adr/BASELINE_2026-03-11.md`
Full human-readable report with all 10 sections above, formatted as markdown with headers, tables, and code blocks.

### File 2: `docs/adr/BASELINE_METRICS.json`
Machine-readable JSON with this schema:
```json
{
  "timestamp": "2026-03-11T02:XX:XXZ",
  "phase": 1,
  "files_by_type": { "py": 0, "ts": 0, "js": 0, "yaml": 0, "json": 0, "md": 0, "sh": 0 },
  "total_loc": 0,
  "env_vars_count": 0,
  "config_files_count": 0,
  "config_files_actively_referenced": 0,
  "workflow_count": 0,
  "skill_count": 0,
  "duplicate_skills": [],
  "model_alias_count": 0,
  "test_file_count": 0,
  "debt_markers_count": 0,
  "memory_entries_count": 0,
  "memory_file_size_kb": 0
}
```

## CONSTRAINTS
- **DO NOT** modify any existing files
- **DO NOT** expose secret values (keys, tokens, passwords)
- **DO NOT** install any packages
- If a file/directory doesn't exist, note it as `"NOT_FOUND"` and continue

## SUCCESS CRITERIA
- [ ] `docs/adr/BASELINE_2026-03-11.md` exists with all 10 sections
- [ ] `docs/adr/BASELINE_METRICS.json` is valid JSON
- [ ] No secrets appear anywhere in output
- [ ] All metrics are actual measured values, not estimates
