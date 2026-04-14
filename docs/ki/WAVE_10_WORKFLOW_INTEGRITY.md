# Wave 10 — Workflow Integrity

**Date:** 2026-04-12
**Status:** Implemented
**Scope:** 30 workflow files in `.agent/workflows/`

## Summary

Wave 10 создала автоматический чекер целостности 30 workflow файлов.

## Checks

| Check | Description |
|-------|-------------|
| Markdown heading | At least one `#` or `##` heading |
| Content length | Minimum 10 words |
| Step references | Contains step/phase/stage/instruction keywords |
| Broken references | Validates relative links `[text](./path)` |
| TODO/FIXME markers | Reports all TODO, FIXME, HACK, XXX |
| Frontmatter | Validates YAML frontmatter if present |

## Results

| Metric | Value |
|--------|-------|
| Workflows checked | 30 |
| Valid | 30/30 ✅ |
| Errors | 0 |
| Warnings | 0 |
| Total words | 9,724 |

## Commands

```bash
# Check workflows only
python3 scripts/workflow_and_memory_checker.py --only workflows

# Full check (workflows + memory + observability)
python3 scripts/workflow_and_memory_checker.py
```
