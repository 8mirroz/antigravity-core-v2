---
name: ui-component-import
description: Scout and import UI components from approved component donors (Cult UI, Watermelon UI, Skiper UI, Ali Imam UI) into the internal Agent OS registry with security gates and license verification.
---

# UI Component Import & Scout Skill (`ui-component-scout` & `ui-importer`)

This skill governs the secure discovery, license audit, code sanitization, and registration of external UI components.

## Agents & Roles

### 1. `ui-component-scout`
- **Role:** Finds candidate UI components in allowed registries (Cult UI, Watermelon UI, Skiper UI, Ali Imam UI).
- **Output:** Candidate evaluation report with license, dependencies, accessibility score, and token compatibility.

### 2. `ui-importer`
- **Role:** Sole agent permitted to import code into internal UI registry (`ui/components/`).
- **Mandatory Requirements:**
  - Operate in an isolated worktree branch.
  - Verify license against `policies/component-license-policy.yaml`.
  - Strip telemetry, external tracking scripts, and remote API calls.
  - Map external hardcoded colors to Agent OS design tokens.
  - Run linting, typechecking, and syntax validation.
  - Register component in `ui/registry.yaml` and update `ui/ui-registry.lock`.

## Component Promotion Lifecycle
```text
DISCOVERED → REVIEWED → SANDBOXED → ADAPTED → VERIFIED → APPROVED
```
Only `APPROVED` components are accessible by Codex UI Builders.
