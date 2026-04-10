# Antigravity Core - Phase 0: Risk Report

## Report Metadata (Baseline 2026-03-11)
- Baseline date: 2026-03-11
- Scope: локальный workspace `/Users/user/antigravity-core`; просмотрены `configs/`, `repos/`, `.agent/workflows/`, `genesis/`.
- Limitations: root `.git` отсутствует, Git Forensics невозможен; выводы о hotspot/ownership частично inference; runtime/CI не запускались.
- Update model: baseline snapshot + delta log (baseline не переписывается, изменения фиксируются в `Delta Log`).
- Language: RU (technical terms/paths/commands EN).

## 1. Executive Summary (Baseline Snapshot)
**Recommendation: Proceed with Caution (Refactor First)**
Кодовая база представляет сложную multi-language систему (Node.js + Python) с ключевой зависимостью от MCP (Model Context Protocol). При текущем состоянии основная зона риска — **Environment Fragmentation** и **Protocol Drift**. Рекомендуется продолжать работу только после стабилизации сборки/оркестрации и формализации контрактов между MCP-компонентами.

## 2. Top 3 Critical Risks (Baseline Snapshot)
1. **R-001 Build & Environment Fragmentation**: `agent-os` и `design-system` используют Python, а `mcp_context` и `mcp-profile-manager` — Node.js. Отсутствие root-level workspace/оркестратора повышает конфигурационный дрейф и сложность setup.
2. **R-002 Protocol Drift (Hidden Coupling)**: MCP-компоненты общаются через JSON-RPC/SSE. Контракты не централизованы, изменения в Python-сервере могут ломать Node-клиенты без compile-time сигналов.
3. **R-003 Domain Overlap**: Домены `repos/packages`, `repos/mcp`, `repos/skills` сосуществуют без жёстких границ, что повышает риск концептуального overlap и скрытой циклической зависимости.

## 3. Hotspot Map (Baseline Snapshot)
*(Git Forensics недоступен из-за отсутствия root `.git`, hotspots определены как архитектурно вероятные зоны риска.)*
- **`repos/packages/agent-os`**: core execution engine с высокой вероятностью tight coupling к MCP runtime.
- **`repos/packages/design-system`**: базовые UI/UX tokens и генерация, изменения влияют на фронтенд-экосистему.

## 4. Coupling Analysis (Baseline Snapshot)
- **MCP Server/Client Coupling**: изменения в `repos/packages/mcp_context` или `mcp-profile-manager` требуют синхронного тестирования с `agent-os`.
- **Python / Node.js Context Swap**: изменения глобальных правил/токенов требуют синхронизации между `pip` и `npm` экосистемами.

## 5. Team Knowledge Risk (Baseline Snapshot)
**Bus Factor: Unknown/High Risk (R-004)**
Root `.git` отсутствует, автоматическое распределение ownership невозможно. Это повышает риск небезопасных изменений в core-абстракциях без оригинального автора.

## 6. Detailed Recommendations (Baseline Snapshot)
- **Refactor Build Orchestration**: внедрить root-level оркестратор (например `justfile`/`make`) для согласованного запуска `npm` + `pip` задач.
- **Implement Schema Validation**: формализовать MCP контракт (JSONSchema/OpenAPI) как общий источник правды для Python и Node.
- **Formalize Repository Model**: восстановить root `.git` или ввести реестр ownership/ADR для критических модулей.

## 7. Mitigation Update (2026-03-11) — Linked to R-005
Заявленные меры по снижению autonomy/security рисков (требуют валидации в telemetry):
- **Source Trust Governance**: `source_tier` policy enforceable в runtime selection. (Evidence: E-009, E-015)
- **Policy Traceability**: runtime emits `policy_violation_detected` при блокировке policy. (Evidence: E-010)
- **Operator Controls**: approval queue + stop-signal controls доступны через CLI. (Evidence: E-011, E-012)
- **Bounded Background Automation**: dead-letter и stop honoring присутствуют в CLI workflow. (Evidence: E-012)
- **Bounded Self-Reflection**: runtime validates reflection payload against schema and rejects invalid reflection via policy event. (Evidence: E-016)

## 8. Risk Register (Contract v1)
| risk_id | title | severity | likelihood | impact | evidence_ref | owner | mitigation | status | acceptance_check | last_updated |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R-001 | Build & Environment Fragmentation | P0 | high | Setup friction, config drift, inconsistent tooling | E-001;E-002;E-003;E-004 | platform | Root workspace/orchestrator + unified setup doc | open | Root orchestration spec bootstraps Node + Python in one command | 2026-03-11 |
| R-002 | Protocol Drift (MCP JSON-RPC coupling) | P1 | medium | Client/server breakage without compile-time signal | E-002;E-005;E-006 | runtime | Shared contract/schema + preflight validation | open | Contract validation exists and blocks incompatible changes | 2026-03-11 |
| R-003 | Domain Overlap (packages/mcp/skills) | P1 | medium | Ownership ambiguity, circular dependency risk | E-007;E-013 | governance | Update WORKSPACE_STANDARD + enforcement validator | open | Validator blocks ambiguous placement across domains | 2026-03-11 |
| R-004 | Team Knowledge Risk (Bus Factor Unknown) | P2 | high | Risky changes to core, onboarding delays | E-008;E-014 | governance | Restore root `.git` or publish ownership registry | open | Root git history restored or ownership registry published | 2026-03-11 |
| R-005 | Autonomy/Safety Control Enforcement (Verification) | P1 | medium | If controls fail, autonomy risk increases | E-009;E-010;E-011;E-012;E-015 | security | Validate telemetry + run benchmark/stop-signal scenarios | in_progress | Telemetry shows policy violations + stop-signal honored in practice | 2026-03-11 |

## 9. Evidence Index
| evidence_id | source | command | observed_result |
| --- | --- | --- | --- |
| E-001 | `repos/packages/agent-os/requirements.txt` | `ls -la /Users/user/antigravity-core/repos/packages/agent-os/requirements.txt` | Python deps file exists (pip workflow). |
| E-002 | `repos/packages/mcp_context/package.json` | `ls -la /Users/user/antigravity-core/repos/packages/mcp_context/package.json` | Node package manifest exists. |
| E-003 | `.nvmrc`, `.python-version` | `ls -la /Users/user/antigravity-core/.nvmrc /Users/user/antigravity-core/.python-version` | Both runtime pins exist (Node + Python). |
| E-004 | root workspace manifests | `ls -la /Users/user/antigravity-core/package.json /Users/user/antigravity-core/pnpm-workspace.yaml /Users/user/antigravity-core/pyproject.toml /Users/user/antigravity-core/uv.toml` | No root workspace manifest found. |
| E-005 | `repos/mcp/servers/package.json` | `ls -la /Users/user/antigravity-core/repos/mcp/servers/package.json` | MCP servers have Node manifest. |
| E-006 | MCP JSON-RPC usage | `rg -n "jsonrpc: \"2.0\"" /Users/user/antigravity-core/repos/mcp/servers/src/everything/transports/streamableHttp.ts` | JSON-RPC 2.0 responses present. |
| E-007 | repo domain layout | `find /Users/user/antigravity-core/repos -maxdepth 2 -type d \\( -name packages -o -name mcp -o -name skills \\)` | Distinct top-level domains exist. |
| E-008 | root git presence | `if [ -d /Users/user/antigravity-core/.git ]; then echo present; else echo missing; fi` | Root `.git` missing. |
| E-009 | source tier enforcement | `rg -n "evaluate_source_tier_policy" /Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/runtime_registry.py` | Runtime evaluates source tier policy. |
| E-010 | policy violation events | `rg -n "policy_violation_detected" /Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/agent_runtime.py` | Runtime emits policy violation event. |
| E-011 | approval queue | `rg -n "approval queue" /Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/approval_engine.py` | Approval queue exists in runtime. |
| E-012 | stop-signal + dead-letter | `rg -n -e \"stop-signal\" -e \"dead-letter\" /Users/user/antigravity-core/repos/packages/agent-os/scripts/swarmctl.py` | CLI exposes stop-signal and dead-letter handling. |
| E-013 | domain enforcement logic | `rg -n "domain in \{\"packages\", \"skills\", \"workflows\", \"mcp\"\}" /Users/user/antigravity-core/repos/packages/agent-os/scripts/repo_memory_catalog.py` | Explicit domain list exists in tooling. |
| E-014 | subrepo git | `ls -la /Users/user/antigravity-core/repos/mcp/servers/.git` | MCP servers subrepo has `.git`. |
| E-015 | source trust policy | `sed -n '1,120p' /Users/user/antigravity-core/configs/tooling/source_trust_policy.yaml` | Tier rules defined in policy file. |
| E-016 | self-reflection runtime validation | `rg -n "validate_self_reflection|Self-reflection rejected by schema validation" /Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/runtime_providers/zeroclaw.py` | Runtime enforces schema validation before writing self-reflection event. |

## 10. Evidence & Reasoning Notes
### R-001 Observed Facts
- E-001, E-002, E-003: Python + Node runtimes coexist.
- E-004: root workspace manifest отсутствует.
**Inference:** без root orchestration повышается drift и стоимость setup.
**Confidence:** 0.78

### R-002 Observed Facts
- E-005, E-006: MCP servers реализуют JSON-RPC 2.0.
- E-002: отдельный Node client package (`mcp_context`).
**Inference:** без централизованного контракта возрастает риск protocol drift.
**Confidence:** 0.66

### R-003 Observed Facts
- E-007, E-013: репозиторий структурирован по доменам, но границы не формализованы в едином стандарте.
**Inference:** доменное пересечение может привести к дублированию и циклам.
**Confidence:** 0.58

### R-004 Observed Facts
- E-008: root `.git` отсутствует.
- E-014: отдельные подрепозитории имеют `.git`.
**Inference:** ownership/история в корне недоступны → bus factor остаётся неизвестным.
**Confidence:** 0.72

### R-005 Observed Facts
- E-009, E-010, E-011, E-012, E-015: механизмы source_tier, policy_violation, approval queue, stop-signal и policy tiers присутствуют в коде/конфиге.
**Inference:** меры mitigation реализованы, но требуют подтверждения на реальных traces.
**Confidence:** 0.61

## 11. Status Summary
| status | count |
| --- | --- |
| open | 4 |
| in_progress | 1 |
| mitigated | 0 |
| accepted | 0 |
| deferred | 0 |

## 12. Delta Log
| date | changed_risks | change_type | reason | evidence_refs |
| --- | --- | --- | --- | --- |
| 2026-03-11 | R-001;R-002;R-003;R-004;R-005 | new | Baseline snapshot + evidence index | E-001;E-002;E-003;E-004;E-005;E-006;E-007;E-008;E-009;E-010;E-011;E-012;E-013;E-014;E-015 |

## 13. Open Questions / Data Gaps
- Confirm owner roles for R-001..R-005 (`platform`, `runtime`, `governance`, `security`).
- Decide SLA cadence for status updates (recommended: weekly).
- Validate R-005 via runtime telemetry (policy_violation_detected, stop-signal honored) instead of code-only evidence.
- Determine whether root `.git` can be restored or ownership registry should be introduced instead.
