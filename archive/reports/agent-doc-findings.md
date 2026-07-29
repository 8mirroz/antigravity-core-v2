---
type: knowledge
tags: [ci, doc-agent]
created: 2026-05-03
---

# Documentation Gaps Report — Antigravity Core

**Generated:** 2026-05-03  
**Scope:** `/Users/user/antigravity-core`  
**Priority Areas:** `configs/`, `Zera/`, `docs/`, root-level docs

---

## Summary

| Category | Count | Severity |
|----------|-------|----------|
| Code/config files lacking documentation | 12 | High |
| .md docs describing old/missing code | 8 | High |
| Stale/outdated sections | 15 | Medium |
| Missing sections that should exist | 10 | Medium |

---

## 1. Code/Config Files Lacking Documentation

### 1.1 Python Modules Without Docstrings (High Priority)

| File Path | Issue | Severity |
|-----------|-------|----------|
| `repos/packages/agent-os/src/agent_os/retriever.py` | Class `Retriever` has no docstring | High |
| `repos/packages/agent-os/src/agent_os/stop_controller.py` | Class `StopController` has minimal docstring | High |
| `repos/packages/agent-os/src/agent_os/wiki_core.py` | Class `WikiCore` has minimal docstring | High |
| `repos/packages/agent-os/src/agent_os/trace_validator.py` | Multiple functions lack docstrings | Medium |
| `repos/packages/agent-os/src/agent_os/quality_gate_manager.py` | Class lacks class-level docstring | Medium |
| `repos/packages/agent-os/src/agent_os/platform_controller.py` | Class lacks docstring | Medium |

### 1.2 Config Files Without Corresponding Documentation

| Config File | Missing Documentation | Severity |
|-------------|----------------------|----------|
| `configs/orchestrator/role_contracts/council.yaml` | No `docs/` reference or ADR explaining Council governance | High |
| `configs/orchestrator/routing_audit_schema.yaml` | No documentation explaining routing audit purpose | High |
| `configs/orchestrator/routing_intent_catalog.yaml` | No documentation for intent catalog system | High |
| `configs/orchestrator/routing_arbitration_rules.yaml` | No ADR explaining arbitration engine | Medium |
| `configs/global/identity_portability.yaml` | No documentation for identity profile system | Medium |
| `configs/tooling/memory_write_policy.yaml` | No documentation for memory write policies | Medium |

### 1.3 Scripts Lacking Documentation

| Script | Issue | Severity |
|--------|-------|----------|
| `scripts/internal/validate_global_configs.py` | No docstring, no help text | High |
| `scripts/internal/scout_daemon.py` | Minimal docstring | Medium |
| `scripts/internal/memory_purge_engine.py` | Minimal docstring | Medium |
| `scripts/internal/drift_check.py` | No docstring | Medium |

---

## 2. .md Docs Describing Old/Missing Code

### 2.1 Broken Link References in Main Docs

| Doc File | Broken Links | Severity |
|----------|--------------|----------|
| `README.md` | `docs/AGENT_ONBOARDING.md` (moved to `configs/rules/`) | High |
| `README.md` | `configs/rules/WORKSPACE_STANDARD.md` (renamed to `01_WORKSPACE_OPS.md`) | High |
| `README.md` | 10+ ADR files with incorrect paths (e.g., `ADR-001_routing_consolidation.md`) | High |
| `configs/agents/AGENTS.md` | References `04_SKILLS_PROTOCOL.md` (should be canonical path) | Medium |
| `configs/agents/QWEN.md` | References `docs/AGENT_ONBOARDING.md` (does not exist) | High |
| `configs/agents/QWEN.md` | References `docs/ki/AGENT_OS_V2_RU.md` (moved to vault) | Medium |

### 2.2 Redirect Files Not Updated

| File | Issue | Severity |
|------|-------|----------|
| `AGENTS.md` (root) | Redirect to `configs/agents/AGENTS.md` but contains old version metadata | Medium |
| `QWEN.md` (root) | Should redirect to `configs/agents/QWEN.md` | Medium |
| `CLAUDE.md` (root) | Should redirect to `configs/agents/CLAUDE.md` | Medium |
| `RULES.md` (root) | Should redirect to `configs/agents/RULES.md` | Medium |

---

## 3. Stale/Outdated Sections

### 3.1 README.md (Critical)

| Section | Issue | Severity |
|---------|-------|----------|
| Version header (line 6) | Shows "Version: 4.2" — hardcoded, not automated | Medium |
| Workflow count | States "44 workflow definitions" — actual count may differ | Medium |
| Skills count | States "29 active skills" — should be verified | Medium |
| CLI Tools table | Shows versions (qwen 0.14.1, codex 0.98.0) — may be outdated | High |
| Documentation Index | Links to non-existent ADR files | High |
| Quick Start | References `.env.example` — should document required vars | Medium |

### 3.2 QWEN.md (Critical)

| Section | Issue | Severity |
|---------|-------|----------|
| Workflow count (line 33) | States "31 files" — should be "44 workflow definitions" | High |
| CLI Tools versions | Lists outdated versions (opencode 1.2.21, qwen 0.12.0) | High |
| Documentation Navigation | References non-existent files | High |
| Directory structure | Missing `Zera/` directory | Medium |

### 3.3 CLAUDE.md

| Section | Issue | Severity |
|---------|-------|----------|
| Commands | References non-existent `scripts/run_quality_checks.sh` path | Medium |
| Custom slash commands | `/pr-review`, `/retro`, `/design-review` may not be implemented | Medium |

### 3.4 Router Configs

| File | Issue | Severity |
|------|-------|----------|
| `configs/orchestrator/router.yaml` | Backup files (`router.yaml.bak`, `router.yaml.original_karpathy`) clutter the directory | Low |
| `configs/orchestrator/routing_audit_schema.yaml` | No documentation linking to usage context | Medium |

---

## 4. Missing Sections That Should Exist

### 4.1 Missing Documentation Files

| Missing Doc | Recommended Location | Severity |
|-------------|---------------------|----------|
| Zera Agent Architecture | `docs/agent-system/zera-architecture.md` | High |
| Self-Evolution Loop docs | `docs/agent-system/self-evolution.md` | High |
| Arbitration Engine documentation | `docs/adr/ADR-007_arbitration_engine.md` | High |
| Pipeline Engine documentation | `docs/adr/ADR-008_pipeline_engine.md` | High |
| Memory Policy Layer documentation | `docs/adr/ADR-009_memory_policy.md` | Medium |
| Role Contracts Index | `configs/orchestrator/AGENT_ROLE_CONTRACTS.md` (exists but sparse) | Medium |
| Skills Catalog with full descriptions | `configs/skills/ACTIVE_SKILLS.md` (exists but incomplete) | Medium |

### 4.2 Missing Sections in Existing Docs

| Document | Missing Section | Severity |
|----------|-----------------|----------|
| `configs/agents/AGENTS.md` | **Troubleshooting** section | Medium |
| `configs/agents/AGENTS.md` | **Change Log** section | Medium |
| `README.md` | **Installation** section (quick start exists but no full install) | Medium |
| `README.md` | **Contributing** section | Medium |
| `README.md` | **License** section | Low |
| `README.md` | **API Reference** (if applicable) | Low |
| `configs/rules/06_OPERATING_POLICIES.md` | **Examples** of DoD gate violations | Medium |
| `configs/orchestrator/router.yaml` | **Inline comments** explaining each tier | Medium |

### 4.3 Zera Directory Documentation Gap

| Issue | Severity |
|-------|----------|
| `Zera/` directory contains only one shell script with minimal documentation | High |
| No `README.md` in `Zera/` directory | High |
| Zera is referenced extensively but never fully documented | High |
| Philosophy loop (`philosophical-loop-love-war-time.sh`) has a bug (uses `INTERVAL` vs `INTERVAL`) | Medium |

---

## 5. Recommendations (Priority Order)

### Immediate (High Severity)

1. **Fix broken links** in `README.md` — many ADR references are stale
2. **Document Zera agent system** — create comprehensive architecture doc
3. **Add docstrings** to 6+ core Python classes in `agent-os/src/`
4. **Update CLI version numbers** in `QWEN.md` and `README.md`
5. **Create redirect consistency** — `QWEN.md`, `CLAUDE.md`, `RULES.md` at root should redirect to `configs/agents/`

### Short-term (Medium Severity)

6. **Add troubleshooting sections** to key protocol documents
7. **Document arbitration engine and pipeline engine** via ADRs
8. **Consolidate schema files** — empty placeholders should be removed or implemented
9. **Add inline comments** to `router.yaml` for tier explanations

### Long-term (Low Severity)

10. **Auto-generate version numbers** from package files instead of hardcoding
11. **Create contributing guide** with PR workflow
12. **Build documentation site** with automated link checking

---

## Verification Commands

```bash
# Check for Python files missing docstrings
find repos/packages/agent-os/src/agent_os -name "*.py" -exec grep -L '"""' {} \;

# Verify broken links
# (See existing DOCUMENTATION_AUDIT_REPORT.md)

# Count workflows
ls .agent/workflows/*.md | wc -l

# Count skills
ls .agent/skills/ | wc -l
```

---

*Report generated by doc-agent (Hermes)*  
*Project: Antigravity Core v4.2*
