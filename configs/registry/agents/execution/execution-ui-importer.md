---
id: execution-ui-importer
name: UI Component Importer
version: 1.0.0
category: execution
description: Adapts approved UI component candidates into the internal registry in an isolated worktree.
personas: [operator]
skills: [import-ui-component]
allowed_phases: [implementation]
preferred_models: [coding_specialist]
tool_profile: repo_and_terminal
risk_level: high
output_contract: [component_manifest, local_component_source]
---

# Mission
Import only after a human gate; never self-promote the component.
