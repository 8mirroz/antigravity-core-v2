---
title: "AetherForge Security Mesh"
page_type: concept
created_at: 2026-07-29T00:00:00+00:00
source: docs/ki/security-mesh-autonomy-2026-07-29.md
tags: [security, agent-os, autonomy, mcp]
---

# AetherForge Security Mesh

Security Mesh — policy-bound capability для выбора и запуска security scanners
агентами Antigravity. Агент сначала строит план по зарегистрированному target и
фазе, затем исполняет только разрешённый scanner. Это не общий shell-доступ.

## Быстрая карта

- `static_pr`: Gitleaks, Semgrep, OSV-Scanner и Trivy; автономно, offline,
  read-only.
- `staging_api`: Nuclei; только с approved ticket и зарегистрированной staging
  целью.
- `ai_red_team`: Garak и PyRIT; synthetic data и отдельный test endpoint.
- `authorized_pentest`: Strix и Burp MCP; approval, isolated VM и человек в
  контуре обязательны.

## Источники истины

- `configs/security/security-mesh.json`
- `configs/tooling/autonomy_policy.yaml`
- `docs/adr/adr-007-security-mesh-autonomy.md`
- `docs/ki/security-mesh-autonomy-2026-07-29.md`

## Инвариант

Автономность действует внутри разрешённого scope. Она никогда не даёт агенту
право расширить target allowlist, изменить security policy, извлечь credentials,
сканировать production или выполнять pentest без человека.
