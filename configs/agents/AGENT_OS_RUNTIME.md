# Agent-OS Runtime Specification v1.0

> **Scope**: Техническая спецификация всех подсистем Agent-OS runtime в `antigravity-core`.
> **Связь**: Дополняет [GEMINI.md](file:///Users/user/.gemini/GEMINI.md) (философия, принципы, безопасность) конкретными механизмами исполнения.
> **Source of Truth**: Конфигурации в `configs/orchestrator/`, код в `repos/packages/agent-os/src/agent_os/`.
> **Version**: 1.0.0 · **Date**: 2026-07-28 · **Status**: Active

---

## 1. System Overview

Agent-OS — детерминированный runtime для автономной оркестрации агентов. Система разделена на 6 плоскостей:

```
┌──────────────────────────────────────────────────────────────────┐
│  ROUTING PLANE                                                    │
│  RoutingVectorClassifier → WorkflowRouter → ModelRouter           │
│  C1–C5 тиры · complexity floor · regional routing · fallback      │
├──────────────────────────────────────────────────────────────────┤
│  EXECUTION PLANE                                                  │
│  ChildRuntime (parent-child DAG) · RuntimeRegistry (providers)    │
│  Capability routing invariant · Multi-dimensional status          │
├──────────────────────────────────────────────────────────────────┤
│  CONTRACT PLANE                                                   │
│  Typed Handoff Schemas (plan/v1 → changeset/v1 → integration/v1  │
│  → audit/v1) · validate_handoff_contract() · Blocking gate        │
├──────────────────────────────────────────────────────────────────┤
│  WORKSPACE PLANE                                                  │
│  WorktreeLeaseManager · fence tokens · heartbeat · 2-phase commit │
│  · GC · swarmctl workspace CLI                                    │
├──────────────────────────────────────────────────────────────────┤
│  MEMORY PLANE                                                     │
│  5-layer architecture · BM25 + LightRAG · MemoryStore backends    │
│  · Obsidian narrative layer · Memory lifecycle & promotion         │
├──────────────────────────────────────────────────────────────────┤
│  ASSURANCE PLANE                                                  │
│  Quality Gates (C1–C5 DoD) · Drift Validator · Ralph Loop         │
│  · Observability (JSONL traces) · Release Verdict                 │
└──────────────────────────────────────────────────────────────────┘
```

---

## 2. Task Routing (Routing Plane)

### 2.1 Classification Pipeline

Входящий запрос проходит трёхступенчатую классификацию:

1. **`RoutingVectorClassifier`** — анализирует текст и присваивает тир сложности C1–C5 по порогам уверенности и длины из `router.yaml`.
2. **`WorkflowRouter`** — сопоставляет интент с графом выполнения из `workflow_graphs.yaml`. Применяет **complexity floor** (например, `deep-research` не ниже C3) и **региональные ограничения** (блокировка запрещённых провайдеров по геозоне).
3. **`ModelRouter`** — выбирает конкретную модель из цепочки primary → fallback с учётом доступности и здоровья провайдера.

### 2.2 Tier Matrix (C1–C5)

Каноническая конфигурация: [`configs/orchestrator/router.yaml`](file:///Users/user/antigravity-core/configs/orchestrator/router.yaml)

| Tier | Название | Scope | Max Tools | Primary Model | Workflow | Спецрежимы |
|:----:|:---------|:------|:---------:|:-------------|:---------|:-----------|
| **C1** | Trivial | 1 файл, текст/комментарии | 1 | `gemini-2.0-flash` | `path-fast.yaml` | — |
| **C2** | Simple | 1-3 файла, логика, тесты | 8 | `gemini-2.0-flash` | `path-fast.yaml` | `self_learning_loop` |
| **C3** | Medium | 3-10 файлов, контракты, интеграция | 12 | `gemini-2.0-flash` | `path-quality.yaml` | `ralph_loop` (3 iter) |
| **C4** | Complex | Кросс-домен, архитектура, API | 30 | `qwen-2.5-coder-32b` | `path-swarm.yaml` | `cross_agent`, `human_audit`, `ralph_loop` (2 iter) |
| **C5** | Critical | Безопасность, платежи, инфра | 40 | `deepseek-r1` | `path-swarm.yaml` | `council_required`, `human_audit` |

### 2.3 Complexity Floor

Если workflow имеет `complexity_floor` (например, C3), а классифицированная сложность ниже — runtime автоматически повышает тир до пола. Занижение сложности невозможно.

### 2.4 Regional Routing

Профили регионов (`region_profiles.yaml`) определяют список `restricted_providers`. Если primary model попадает в ограничения, роутер выполняет fallback на первую не-ограниченную модель из цепочки.

### 2.5 Fallback Strategy

Каждый тир имеет fallback chain из 2-3 моделей. Переключение на fallback происходит автоматически при:
- health status провайдера `DEGRADED` или `UNHEALTHY`;
- региональных ограничениях;
- таймауте соединения.

---

## 3. Provider Registry (Execution Plane)

### 3.1 Provider State Machine

[`RuntimeRegistry`](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/runtime_registry.py) управляет провайдерами через конечный автомат:

```
UNKNOWN → INITIALIZING → HEALTHY ⇄ DEGRADED ⇄ UNHEALTHY → DRAINING → DECOMMISSIONED
```

**Правила перехода:**
- 2 последовательных сбоя → `DEGRADED` (задачи принимаются с предупреждением)
- 5 последовательных сбоев → `UNHEALTHY` (задачи блокируются, трафик на fallback)
- 1 успешный ответ → немедленный возврат в `HEALTHY`

### 3.2 Capability Routing Invariant

Перед назначением задачи проверяется инвариант:

```
stage.required_capabilities ⊆ provider.capabilities
```

Acknowledgement-only провайдеры (например, `agent_os_python`) жёстко лишены возможностей: `execution`, `filesystem_write`, `worktree`, `tests`, `structured_handoff`. Попытка назначить им worker-стадию блокируется:

```yaml
workflow_verdict: BLOCKED
reason_code: NO_ELIGIBLE_PROVIDER
exit_code: 3
```

### 3.3 Provider Configuration

Конфигурация: [`configs/tooling/runtime_providers.json`](file:///Users/user/antigravity-core/configs/tooling/runtime_providers.json) и `runtime_profiles.json`.

---

## 4. Child Runtime DAG (Execution Plane)

### 4.1 Parent-Child Architecture

[`ChildRuntime`](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/child_runtime.py) разбивает C4/C5 задачу на DAG из 4 стадий:

```
plan (explore) → sprint (worker) → integrate (worker) → audit (review)
```

**Ограничения:**
- `child_id` формат: `{parent_run_id}:{stage_id}`
- Максимальная глубина делегирования: `1` (нет рекурсии)
- Каждая стадия получает изолированный профиль полномочий

### 4.2 Stage Profiles

| Стадия | Режим | Инструменты | MCP-профиль | Workspace |
|:------:|:-----:|:-----------|:-----------:|:---------:|
| `plan` | `explore` | `memory_read`, `retriever`, `wiki_query`, `workspace_read` | `core` | `read_only` |
| `sprint` | `worker` | + `workspace_write`, `tool_execution` | `core` + `workspace` | `isolated_worktree` |
| `integrate` | `worker` | + `workspace_write`, `tool_execution` | `core` + `workspace` | `isolated_worktree` |
| `audit` | `review` | + `verification` | `core` | `read_only` |

### 4.3 Multi-Dimensional Status Model

Вместо одного `status` используются 5 независимых плоскостей:

```yaml
scheduler_status:    completed | blocked | failed | cancelled
execution_status:    succeeded | acknowledged | failed | skipped
contract_status:     valid | missing | invalid
verification_status: passed | failed | not_run | skipped_allowed
integration_status:  applied | pending | conflict | not_applicable
```

Из них агрегируется итоговый `WorkflowVerdict` и `ReasonCode`.

### 4.4 Workflow Verdict & Reason Codes

**WorkflowVerdict:** `SUCCEEDED` | `BLOCKED` | `FAILED` | `CANCELLED`

**ReasonCode → Exit Code mapping:**

| ReasonCode | Exit Code | Значение |
|:-----------|:---------:|:---------|
| `SUCCESS` | `0` | Успех |
| `STAGE_NOT_RESOLVED` | `2` | Ошибка конфигурации |
| `REQUIRED_HANDOFF_MISSING` | `3` | Обязательный контракт отсутствует |
| `HANDOFF_SCHEMA_INVALID` | `3` | Невалидная схема контракта |
| `NO_ELIGIBLE_PROVIDER` | `3` | Нет подходящего провайдера |
| `VERIFICATION_FAILED` | `4` | Провал верификации |
| `VERIFICATION_REQUIRED_NOT_RUN` | `4` | Верификация не выполнена |
| `PROVIDER_EXECUTION_FAILED` | `5` | Ошибка исполнения провайдера |
| `WORKSPACE_CONFLICT` | `6` | Конфликт рабочего пространства |
| `WORKSPACE_LEASE_EXPIRED` | `6` | Истекла аренда worktree |
| `POLICY_VIOLATION` | `7` | Нарушение политики |

### 4.5 Resume Observability

При возобновлении задачи генерируются события:
- `child_task_resume_requested` — запрос на возобновление
- `child_task_resumed` — успешное возобновление из `ChildTaskStore`
- `child_task_resume_rejected` — отказ (несовместимое состояние)

Отслеживаются `resume_count` и `previous_attempt_id`.

---

## 5. Handoff Contract Protocol (Contract Plane)

### 5.1 Typed Schemas

[`contracts.py`](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/contracts.py) определяет 4 версионированные схемы:

| Схема | Стадия | Обязательные поля |
|:------|:------:|:------------------|
| `agent-os/handoff/plan/v1` | `plan` | `objective`, `assumptions`, `tasks`, `dependencies`, `risk_register`, `acceptance_criteria`, `recommended_test_plan` |
| `agent-os/handoff/changeset/v1` | `sprint` | `base_sha`, `result_sha`, `changed_files`, `commands_executed`, `tests`, `artifacts`, `policy_attestation` |
| `agent-os/handoff/integration/v1` | `integrate` | `input_changesets`, `conflicts`, `resolution`, `applied_commits`, `integration_tests`, `rollback_reference` |
| `agent-os/handoff/audit/v1` | `audit` | `requirements_checked`, `evidence`, `violations`, `security_findings`, `regression_status`, `release_recommendation` |

### 5.2 Validation Flow

```
Дочерний агент → output.meta["handoff_contract"]
    │
    ▼
validate_handoff_contract(payload, stage_id=...)
    │
    ├─ Схема присутствует и совпадает → contract_status: VALID → продолжить
    ├─ Схема отсутствует             → contract_status: MISSING → BLOCKED (exit 3)
    └─ Поля неполные / версия ≠     → contract_status: INVALID → BLOCKED (exit 3)
```

### 5.3 Blocking Gate

Если для стадии с `handoff.required = true` контракт отсутствует или невалиден:
- `workflow_verdict = BLOCKED`
- `reason_code = REQUIRED_HANDOFF_MISSING`
- `exit_code = 3`

Ложноположительный успех невозможен.

---

## 6. Workspace Isolation (Workspace Plane)

### 6.1 WorktreeLeaseManager

[`lease_manager.py`](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/swarm/lease_manager.py) управляет жизненным циклом изолированных Git Worktrees.

**Хранение:** `.agent/runtime/worktree-leases.json`
**Worktrees:** `.agent/runtime/worktrees/{child_id}`

### 6.2 Lease Lifecycle

```
[*] ──acquire_lease()──→ active
active ──heartbeat()/extend()──→ active
active ──prepare_apply()──→ review_pending
review_pending ──commit_apply()──→ committed
review_pending ──discard()──→ discarded
active ──discard()──→ discarded
active ──TTL expired──→ expired
expired ──gc()──→ cleaned
discarded ──gc()──→ cleaned
```

### 6.3 Security Mechanisms

- **Fence Token** (UUIDv4) — каждая операция проверяет владельца аренды
- **TTL + Heartbeat** — дефолт 3600с, предотвращение зависших worktrees
- **2-фазный коммит** — `prepare_apply` (проверка `git status --porcelain`) → `commit_apply` (фиксация `git add -A && git commit`)
- **GC** — `gc --dry-run` для инспекции, `gc` для удаления через `git worktree remove --force`

### 6.4 CLI Commands

```bash
swarmctl workspace list                    # Список активных аренд
swarmctl workspace inspect <lease_id>      # Детали аренды
swarmctl workspace extend <lease_id>       # Продление TTL
swarmctl workspace apply <lease_id>        # Подготовка к применению
swarmctl workspace apply <lease_id> --commit  # Фиксация изменений
swarmctl workspace discard <lease_id>      # Отмена и удаление
swarmctl workspace gc [--dry-run]          # Сборка мусора
```

---

## 7. Layered Memory Architecture (Memory Plane)

### 7.1 Memory Layers

| Слой | Путь | TTL | Вес (BM25) | Назначение |
|:-----|:-----|:---:|:----------:|:-----------|
| `session` | `.agent/memory/session/` | 24 ч | `1.00` | Рабочий контекст, 50 слотов (WorkingMemory) |
| `project` | `.agent/memory/projects/` | 180 дн | `0.85–0.95` | ADR-lite, проверенные решения, `docs/ki/` |
| `workspace` | `.agent/memory/build-library/global/` | 365 дн | `0.70` | Паттерны, стандарты, процессы |
| `user_prefs` | `.agent/memory/build-library/global/user_prefs.json` | 730 дн | `0.60–0.85` | Персональные настройки |
| `semantic` | LightRAG MCP | ∞ | `0.80` | Граф знаний (entities + relations) |

### 7.2 Retrieval Pipeline

[`LayeredMemoryRetriever`](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/memory/layered_retriever.py):

1. Запрос токенизируется → BM25 ранжирование по каждому слою
2. Формула: `final_score = bm25_score × layer_weight`
3. Для слоя `semantic` → запрос транслируется в LightRAG MCP CLI
4. Топ-K результатов агрегируются

### 7.3 Storage Backends

[`MemoryStore`](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/memory_store.py):

- **`JsonlMemoryBackend`** *(дефолт)* — `.agent/memory/memory.jsonl`, SHA256-дедупликация, линейное затухание доверия (decay за 720 часов)
- **`MemUCloudHybridBackend`** — облачная синхронизация через MemU API с `fail_open` fallback на локальный JSONL

### 7.4 Memory Lifecycle

Конфигурация: [`memory_lifecycle.yaml`](file:///Users/user/antigravity-core/configs/orchestrator/memory_lifecycle.yaml)

```
session → project   (при валидации + повторном использовании)
project → workspace (при 3+ успешных применениях)
any → archive       (при истечении TTL или вытеснении)
```

### 7.5 Obsidian Integration

Obsidian — **нарративный слой**, не Source of Truth для машинного состояния.

| Компонент | Путь | Роль |
|:----------|:-----|:-----|
| Workflow | `.agents/workflows/obsidian-project.md` | Привязка vault'а к проекту |
| Init/Sync | `scripts/obsidian_project.py` | `init` / `sync` метаданных |
| Auto-sync | `scripts/obsidian_auto_sync.py` | Фоновая синхронизация |
| MCP Bridge | `scripts/setup_obsidian_mcp.sh` | Obsidian MCP сервер |

Принцип: **1 проект → 1 папка Obsidian → 1 жизненный цикл**

### 7.6 LightRAG Semantic Graph

Интеграция через MCP сервер (`repos/mcp/lightrag`). Запросы транслируются в CLI: `node dist/cli.js query`. Минимальная уверенность для включения результата: `0.35`.

---

## 8. Quality Gates by Tier (Assurance Plane)

### 8.1 Progressive Definition of Done

Конфигурация: [`completion_gates.yaml`](file:///Users/user/antigravity-core/configs/orchestrator/completion_gates.yaml)

| Tier | Обязательные гейты |
|:----:|:-------------------|
| **C1** | Базовое завершение задачи |
| **C2** | + `tests_pass` |
| **C3** | + `retrospective` (`docs/ki/retro_{id}.md`) + `review_evidence` |
| **C4** | + `pattern_extraction` (`docs/patterns/`) + `human_audit` + worktree isolation |
| **C5** | + `adr_update` + `council_review` |

### 8.2 Quality Gate Manager

[`QualityGateManager`](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/quality_gate_manager.py) загружает каталоги `gate_catalog.yaml` и `gate_runtime_rules.yaml`. Поддерживает `sync` и `async` режимы с `fail_fast` стратегией.

### 8.3 Drift Validator

[`DriftValidatorNode`](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/swarm/drift_validator_node.py) проверяет структурный дрифт:
- `PLACEMENT_ROOT_FORBIDDEN` — запрет записи не-метаданных в корень
- `ROGUE_TOP_LEVEL_DIR` — запрет создания сторонних корневых папок
- `SOURCE_ROOT_MISPLACEMENT` — нарушение изоляции `src/`

### 8.4 Release Verdict

[`validate_release_readiness.py`](file:///Users/user/antigravity-core/scripts/validation/validate_release_readiness.py) → машинно-читаемый JSON в [`outputs/release_verdict.json`](file:///Users/user/antigravity-core/outputs/release_verdict.json).

Unified commands:
```bash
make verify-core      # 526+ тестов ядра
make verify-release   # Полный вердикт готовности
```

---

## 9. Observability Pipeline

### 9.1 Event Emission

[`observability.py`](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/observability.py) — единственная точка входа. `emit_event(event_type, payload)` нормализует данные и дописывает в JSONL (`logs/agent_traces.jsonl` или `$AGENT_OS_TRACE_FILE`).

### 9.2 Event Types

| Событие | Источник | Назначение |
|:--------|:---------|:-----------|
| `task_run_summary` | swarmctl | Итог: токены, стоимость, время |
| `child_task_started` | ChildRuntime | Начало стадии DAG |
| `child_task_completed` | ChildRuntime | Успешное завершение стадии |
| `child_task_failed` | ChildRuntime | Сбой стадии |
| `child_task_blocked` | ChildRuntime | Блокировка стадии (handoff/capability) |
| `child_task_resume_requested` | ChildRuntime | Запрос возобновления |
| `child_task_resumed` | ChildRuntime | Успешное возобновление |
| `handoff_contract_validation` | ChildRuntime | Результат проверки контракта |
| `Started` / `Finished` / `Blocked` / `Failed` | LaneEvents | События лейнов Swarm |
| `CollisionDetected` | branch_lock | Конфликт веток |

### 9.3 Normalized Fields

Каждое событие содержит: `ts`, `run_id`, `event_type`, `level`, `component`, `task_type`, `complexity`, `model_tier`, `model`, `runtime_provider`, `parent_run_id`, `child_id`, `stage_id`, `workspace_policy`.

### 9.4 Aggregation

[`TraceMetricsMaterializer`](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/trace_metrics_materializer.py) агрегирует сырые трейсы в метрики для дашбордов и ретроспектив.

---

## 10. Ralph Loop (Iterative Refinement)

[`ralph_loop.py`](file:///Users/user/antigravity-core/repos/packages/agent-os/src/agent_os/ralph_loop.py) — механизм итеративного уточнения результата для C3+ задач.

**Принцип:** `сделал → проверил → обнаружил проблему → улучшил → повторил`

**Управление:**
- **Hard limit** — абсолютный максимум итераций (останов всегда)
- **Threshold** — минимальный порог качества для досрочного останова
- **Plateau detection** — останов при отсутствии улучшений с учётом `min_iterations`
- **Priority**: hard_limit > threshold > plateau

Конфигурация в `router.yaml`: C3 = 3 итерации, C4 = 2 итерации.

---

## 11. swarmctl CLI Reference

[`scripts/swarmctl.py`](file:///Users/user/antigravity-core/repos/packages/agent-os/scripts/swarmctl.py) — главная точка входа.

### Core Commands

```bash
swarmctl run <intent> [--complexity C1-C5]   # Запуск задачи
swarmctl doctor                               # Проверка здоровья системы
swarmctl publish-skills                       # Публикация скиллов
swarmctl verify-skills                        # Валидация скиллов
```

### Workspace Commands

```bash
swarmctl workspace list                       # Активные аренды worktree
swarmctl workspace inspect <lease_id>         # Детали аренды
swarmctl workspace extend <lease_id>          # Продление TTL
swarmctl workspace apply <lease_id> [--commit]  # Применение изменений
swarmctl workspace discard <lease_id>         # Отмена
swarmctl workspace gc [--dry-run]             # Сборка мусора
```

### Pipeline Flow

```
swarmctl run → resolve_route_context() → AgentRuntime
    → Retriever (context) → MemoryStore (update)
    → _validate_handoff_contract_output() [for registered workflows]
    → emit_event("task_run_summary")
```

---

## Cross-References

| Документ | Роль | Путь |
|:---------|:-----|:-----|
| GEMINI.md | Философия, принципы, SOT, безопасность | `~/.gemini/GEMINI.md` |
| AGENTS.md | Операционный контракт проекта | `configs/agents/AGENTS.md` |
| router.yaml | SOT для тиров C1–C5 | `configs/orchestrator/router.yaml` |
| completion_gates.yaml | SOT для Quality Gates | `configs/orchestrator/completion_gates.yaml` |
| memory_lifecycle.yaml | SOT для memory promotion | `configs/orchestrator/memory_lifecycle.yaml` |
| memory_catalog.yaml | SOT для типов записей памяти | `configs/orchestrator/memory_catalog.yaml` |

---

*Specification version: 1.0.0 | Last updated: 2026-07-28 | Status: Active*
