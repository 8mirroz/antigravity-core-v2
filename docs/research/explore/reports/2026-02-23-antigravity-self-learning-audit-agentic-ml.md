# Аудит: Саморазвитие и Самообучение Antigravity Core (Agentic + ML Training)

**Дата отчёта:** 2026-02-23  
**Актуальность внешних практик / источников:** проверено на дату `2026-02-23`  
**Фокус:** `Agentic loop + ML training/evals`  
**KPI приоритета:** `качество и надежность`  
**Ограничения рекомендаций:** `Best-in-Class Any Vendor` (с указанием OSS альтернатив)

---

## 1. Executive Summary

### Короткий вывод

В `antigravity-core` уже есть сильная основа для саморазвития системы:

- layered memory (runtime/build/repo),
- workflow-петли захвата опыта (`retro`, `build-memory-capture`, `repo-memory-refresh`),
- заготовка bounded self-improvement loop (`Ralph's Loop`),
- hooks памяти в `swarmctl`,
- базовая observability/trace-инфраструктура,
- заготовленный ML vendor-pack (Hugging Face skills).

Однако сейчас контур **не замкнут end-to-end**. Главный разрыв:

1. **Telemetry / trace schema drift** (несколько несовместимых форматов событий).
2. **Ralph Loop в основном декларативен** (policy есть, operational execution loop не подтвержден).
3. **Build Memory Library пуста** (индексы есть, entries = 0), т.е. long-term learning слой не питается автоматически.
4. **Нет auto-ingest trace -> build-memory -> promotion**, поэтому “самообучение” в основном human/manual.
5. **ML loop (evals/training/tracking)** интегрирован как capability-pack, но не связан с agent telemetry/memory contracts.

### Что у вас уже хорошо (high confidence)

- `repo_memory_catalog` реально operational: индексирует `repos/*/*`, строит алиасы, ранжирует, синхронизирует в runtime memory.
- `memory_query_adapter` реализует детерминированный layered fallback + freshness-check + compaction (TTL/dedupe).
- `build_memory_library` имеет хороший V1-контракт: schema, scoring, lifecycle статусы, индексы, query/sync.
- Архитектура v4.1 документирует правильное разделение слоёв (routing / memory / workflows / validation).
- Тесты покрывают критичные части memory adapter и memU hybrid backend.

### Главный приоритет (P0)

**Операционализировать quality/eval loop через единый trace-event v2**, потому что без этого:

- нельзя надежно считать KPI,
- нельзя автоматизировать Ralph Loop scoring,
- нельзя автоматически пополнять build-memory,
- нельзя привязать ML eval/training runs к реальным task outcomes.

---

## 2. Как сейчас работает саморазвитие/самообучение системы

Ниже фактическая карта feedback loops по текущему репо.

### 2.1 In-run improvement loop (Ralph Loop)

**Что задумано (policy/doc):**

- `Ralph's Loop` описан как bounded best-of-N цикл с:
  - multi-model rotation,
  - critic scoring,
  - stop conditions (`min score`, `min delta`, `max iterations`),
  - выбором лучшей итерации,
  - последующим retro capture.
- Основной документ: `.agent/workflows/ralph-loop.md`
- Конфиг весов/порогов: `.agent/config/model_router.yaml`

**Алгоритм по документу:**

- scoring weights: `correctness 0.35`, `speed 0.20`, `code_quality 0.20`, `token_efficiency 0.15`, `tool_success_rate 0.10`
- bounded loop: `default 3`, `max 7`, `min_acceptable_score 0.70`, `min_score_delta 0.05`

**Что реально operational сейчас:**

- traces содержат `ralph_loop` поле в legacy envelope (частично),
- но фактических multi-iteration traces не видно,
- `logs/agent_traces.jsonl` содержит только `3` записи, из них только `2` с `ralph_loop`, и обе с `iteration=1`.

**Итог статуса:** `Partially operational` (policy + signals есть, execution loop не подтвержден).

### 2.2 Post-run learning loop (ретро / KI / паттерны)

**Что работает:**

- `.agent/workflows/self-learning-retro.md` задаёт процесс пост-задачного capture:
  - symptom/root cause/fix/verification,
  - запись в `docs/ki/`,
  - выделение reusable pattern в `docs/patterns/`,
  - trace event `retro_written`.
- В репо есть реальные артефакты:
  - `docs/patterns/session_retro_f14540.md`
  - множество KI/guide документов в `docs/ki/`, `docs/guides/`

**Плюс:**

- human-readable knowledge слой реально живой и полезный (объясняет “почему”, не только “что”).

**Минус:**

- это в основном ручной / полу-ручной контур;
- нет строгого machine-readable мостика от `retro` к `build-memory candidate`.

**Итог статуса:** `Operational (human-loop)` / `Partially operational (automation)`.

### 2.3 Memory operational loop (runtime + build + repo)

Система реализует layered memory:

1. `Runtime Memory`
- `.agent/memory/memory.jsonl`
- backend: `MemoryStore` (`jsonl`, optional `memu_cloud` hybrid)

2. `Build Memory Library`
- `.agent/memory/build-library/`
- долгоживущая библиотека лучших комбинаций / алгоритмов / playbooks

3. `Repo Memory Catalog`
- `.agent/memory/repos-catalog/`
- навигационный и discovery слой для агентов

**Query path (deterministic fallback):**

`project build memory -> global build memory -> repo catalog -> docs fallback`

Это реализовано в `repos/packages/agent-os/scripts/memory_query_adapter.py`.

**Что реально видно в текущих данных:**

- `.agent/memory/memory.jsonl`: `63` rows
- из них `56` rows — `repo_memory_catalog`
- `build_memory_library` rows сейчас отсутствуют
- `build-library` индексы свежие, но `entries_count = 0`
- `repos-catalog` индексы свежие, `repos_count = 10`

**Итог статуса:**

- repo memory: `Operational`
- runtime memory: `Operational`
- build memory library framework: `Operational (empty content)`
- learning reuse from best builds: `Aspirational/Partially` (из-за пустой библиотеки)

### 2.4 ML enablement loop (HF skills / evals / training / tracking)

**Что уже сделано:**

- vendor-pack `huggingface-skills` интегрирован как optional activation:
  - evaluation
  - jobs
  - model trainer (TRL SFT/DPO/GRPO)
  - trackio
- документировано в `docs/guides/HUGGINGFACE_SKILLS_INTEGRATION_2026-02-23.md`

**Что пока не замкнуто:**

- нет общего `run_id / experiment_id` контракта между `agent-os` traces и ML training/eval runs;
- нет маршрута вида:
  `agent failure modes -> eval dataset -> graders -> retrain -> compare -> promote -> build-memory`

**Итог статуса:** `Partially operational` (capabilities есть, unified loop отсутствует).

---

## 3. Алгоритмы и механики (по коду)

Ниже инвентаризация алгоритмов с фактической реализацией.

### 3.1 `repo_memory_catalog.py` (navigation self-improvement / reuse acceleration)

**Файл:** `repos/packages/agent-os/scripts/repo_memory_catalog.py`

#### Реализованные алгоритмы

1. **Repo discovery**
- сканирование `repos/<domain>/<repo>`

2. **Heuristic scoring для speed/free/reuse/navigation**
- `score_repo(...)`
- сигналы: README, scripts, skills, git, размер поверхности, наличие `src`, tech markers
- итоговые scores:
  - `speed_free_score`
  - `navigation_priority`
  - `reuse_priority`

3. **Deterministic alias generation**
- token split + compression + initials
- алиасы вида `r/pkg/agent-os`, `pkg:aos`
- collision resolution c suffix `-2`, `-3`, ...

4. **Ranking & indexing**
- `rank_records(...)`
- индексы:
  - `repos_index.json`
  - `aliases_index.json`
  - `navigation_shortcuts.json`
  - `validation_report.json`

5. **Runtime memory sync**
- `sync_memory(...)` пишет derived rows в `.agent/memory/memory.jsonl`

#### Сильные стороны

- детерминированность;
- объяснимые эвристики;
- быстрый индексный lookup;
- готовность для “memory-first navigation”.

#### Ограничения

- substring search вместо semantic retrieval;
- scoring эвристический и статический (не обучается от реального usage/reuse);
- нет feedback loop по “aliases actually used by agents”.

**Статус:** `Operational`

### 3.2 `build_memory_library.py` (long-term reusable solution memory)

**Файл:** `repos/packages/agent-os/scripts/build_memory_library.py`

#### Реализованные алгоритмы

1. **Schema-driven validation**
- required fields + field constraints (`scope/kind/status`)
- проверка нормализованных структур

2. **Weighted scoring**
- `compute_weighted_total(...)`
- веса берутся из `configs/tooling/build_memory_entry_schema.json`
- нормализация score-компонентов `0..1`

3. **Ranking**
- `rank_entries(...)` по tuple:
  - `weighted_total`
  - `confidence`
  - `sample_size`

4. **Index rebuild**
- global / project / snapshot / validation indexes
- top by problem type

5. **Query API**
- фильтры: text, tags, problem type, scope, project_slug, status, min_score

6. **Sync to runtime memory**
- экспорт top-N записей как derived rows в `.agent/memory/memory.jsonl`
- dedupe по `entry_id`

#### Сильные стороны

- хороший lifecycle (`candidate -> validated -> gold -> deprecated`);
- сильный контракт записи (evidence/provenance/links/anti-patterns);
- базовая explainability заложена в схему;
- правильно разделены `global` и `project` scope.

#### Ограничения (ключевые)

- библиотека сейчас пустая (`entries_count=0`);
- нет auto-ingest из traces;
- нет policy-validator для promotions;
- нет rolling score update;
- text search keyword-based (`_search_text`) без embeddings/reranking.

**Статус:** `Operational framework, non-operational as learning store (empty)`

### 3.3 `memory_query_adapter.py` (layered retrieval + memory hygiene)

**Файл:** `repos/packages/agent-os/scripts/memory_query_adapter.py`

#### Реализованные алгоритмы

1. **Freshness validation индексов**
- `_freshness_check(...)`
- проверяет наличие, JSON-validity, `generated_at`, возраст индексов

2. **Layered deterministic fallback retrieval**
- `query_memory_layers(...)`
- порядок:
  - project build library
  - global build library
  - repo catalog
  - docs fallback (`docs/ki`, `docs/patterns`)

3. **Docs fallback substring search**
- `_docs_fallback_query(...)` с snippet extraction

4. **Runtime memory compaction**
- `compact_runtime_memory(...)`
- TTL (по managed derived sources by default)
- dedupe by key (keep most recent/last)
- optional row cap
- safe dry-run / apply modes

#### Сильные стороны

- хорошая операционная hygiene для JSONL памяти;
- deterministic fallback очень полезен для дебага и прогнозируемости;
- freshness сигнал уже готов под quality gate.

#### Найденный функциональный нюанс (важный gap)

- При `query_memory_layers(...)`, если переданы одновременно `text` и `complexity`, `complexity` добавляется в `search_text`.
- Для `repo_catalog.query(...)` это превращается в точный substring-поиск (например `"huggingface C3"`), что может дать **ложный no-match**, хотя `"huggingface"` по отдельности находится.
- Это снижает retrieval recall и может выглядеть как “память пустая”, хотя индекс содержит релевантные repo записи.

**Статус:** `Operational`, с точечным retrieval recall bug/limitation

### 3.4 `MemoryStore` (`memory_store.py`) — runtime memory backend + memU cloud hybrid

**Файл:** `repos/packages/agent-os/src/agent_os/memory_store.py`

#### Реализованные алгоритмы/механики

1. **JSONL local backend**
- `write/read/search`
- substring search по `key` + serialized `payload`

2. **Hybrid memU Cloud backend (optional)**
- local writes сохраняются как source-of-truth
- cloud `memorize` как дополнительная memory submission
- search объединяет `jsonl_local + memu_cloud`
- confidence повышается при successful cloud retrieval

3. **Fail-open policy**
- `MEMU_FAIL_OPEN=true` сохраняет локальное поведение при ошибках cloud init/search

#### Сильные стороны

- backward-compatible migration path;
- graceful degradation;
- тесты покрывают fail-open/fail-closed/merge behavior.

#### Ограничения

- локальный search substring-only;
- no ranking/provenance score normalization across local/cloud hits;
- no dedupe/merge semantics between identical local and cloud concepts.

**Статус:** `Operational (local)`, `Operational optional hybrid (feature-flagged)`

### 3.5 `swarmctl.py` — hooks для telemetry и memory recommendations

**Файл:** `repos/packages/agent-os/scripts/swarmctl.py`

#### Что делает по self-improvement/self-learning

- опционально добавляет `memory_recommendations` через `memory_query_adapter` (`AGENT_OS_MEMORY_RECOMMENDATIONS=1`)
- пишет trace events через `emit_event(...)` для:
  - `bootstrap_plan_generated`
  - `route_decision`
- формирует packets с `memory_capture` hints (build/ki/pattern/repo-memory-refresh)

#### Сильные стороны

- правильная точка интеграции памяти в routing/bootstrap/run;
- уже есть operational hooks, не нужно изобретать новое место встраивания.

#### Ограничения

- telemetry events из `swarmctl` не выровнены с другими trace producers;
- `cmd_run` использует `AgentRuntime` MVP, который сам почти не реализует execution/verification loop;
- нет unified event taxonomy для `tool_call`, `verification_result`, `ralph_iteration_scored`.

**Статус:** `Partially operational`

### 3.6 `observability.py` и `trace_collector.py` — конфликт схем

**Файлы:**

- `repos/packages/agent-os/src/agent_os/observability.py`
- `configs/tooling/trace_collector.py`
- схемы:
  - `configs/tooling/trace_schema.json`
  - `configs/tooling/agent_os_trace_schema.json`

#### Что есть сейчас

1. `observability.emit_event(...)`
- пишет JSONL события вида:
  - `{ ts, event_type, payload }`

2. `trace_collector.py`
- пишет legacy envelope:
  - `{ schema_version, entry: { ... } }`
- внутри `entry` может быть `ralph_loop`
- файл содержит example usage и выглядит как demo/test collector

3. `logs/agent_traces.jsonl` (текущий факт)
- `3` строки
- все `3` в legacy envelope формате
- у `1` записи `retro_written` записан как `entry.event`, а не как top-level event schema

#### Почему это критично

Без единого event contract невозможно надежно:

- агрегировать KPI,
- считать Ralph uplift,
- auto-ingest build-memory,
- проводить regression/eval readiness checks,
- связывать agent/ML loops.

**Статус:** `Partially operational`, архитектурный `P0` gap

---

## 4. Операционность vs декларативность (evidence-based matrix)

| Компонент | Статус | Evidence | Комментарий |
|---|---|---|---|
| `repo_memory_catalog` | Operational | свежие индексы, query returns ranked repos, runtime memory rows | Рабочий и полезный |
| `runtime memory (JSONL)` | Operational | `.agent/memory/memory.jsonl`, `MemoryStore`, tests | Нужен лучший retrieval/ranking |
| `memory_query_adapter` | Operational | fresh-check/query/compact + tests | Есть recall-нюанс с `complexity + text` |
| `build_memory_library` code/indexing | Operational | indexes/schema/query/sync code + docs | Фреймворк готов |
| `build_memory_library` как learning-store | Partially/Aspirational | `entries_count = 0` | Нет ingest/promotion flow |
| `self-learning-retro` workflow | Operational (manual) | workflow doc + `docs/patterns/*` + trace signal | Human-driven контур |
| `Ralph Loop policy` | Declarative / partially signaled | workflow + config + trace fields | Реальный multi-iteration loop не подтвержден |
| `swarmctl` memory hooks | Partially operational | memory_recommendations hook, route/bootstrap events | Нет unified telemetry |
| `observability / tracing` | Partially operational | несколько форматов trace | Schema drift ломает automation |
| `ML training/evals capability (HF skills)` | Partially operational | vendor pack integrated, optional activation | Нет интеграции в общий feedback loop |

---

## 5. Что у вас уже хорошо (сильные стороны системы)

### 5.1 Правильная архитектурная декомпозиция

Документация v4.1 (`docs/guides/SYSTEM_INTERACTION_ARCHITECTURE_V4_1.md`) корректно отделяет:

- governance,
- routing/orchestration,
- workflows/skills,
- context loading,
- memory,
- validation/diagnostics.

Это снижает риск “магической” системы, где обучение/эволюция размазаны по случайным местам.

### 5.2 Layered memory как правильная база

Ваше разделение:

- runtime memory,
- build memory,
- human-readable KI/patterns,

очень близко к практическим memory-tier подходам (в духе OS-inspired memory management и MemGPT-like thinking), но в инженерно-прагматичном file-based варианте.

### 5.3 Governance + schemas + validators уже присутствуют

Даже на V1 уровне у вас уже есть:

- schema contracts,
- validation reports,
- doctor/checkers,
- workflow guardrails.

Это сильно лучше, чем typical agent prototypes, где “самообучение” существует только в markdown-обещаниях без контрактов.

### 5.4 ML expansion path не блокирован

HF vendor-pack с TRL/evaluation/jobs/trackio уже интегрирован как optional pack. Это хороший компромисс:

- базовый active set остаётся компактным,
- ML capability можно включать по задаче,
- нет vendor-специфичного захардкоживания в ядре `agent-os`.

---

## 6. Что сейчас ломает контур обучения / саморазвития

Ниже главные системные блокеры, отсортированные по влиянию на KPI `качество/надежность`.

### 6.1 P0: Telemetry/schema drift (multiple trace producers, incompatible envelopes)

**Симптомы:**

- `observability.py` пишет `{ts, event_type, payload}`
- `trace_collector.py` пишет `{schema_version, entry:{...}}`
- `logs/agent_traces.jsonl` содержит legacy envelope и смешанный стиль (`entry.event="retro_written"`)
- две разные trace schema: `trace_schema.json` и `agent_os_trace_schema.json`

**Последствия:**

- KPI метрики нельзя надёжно материализовать;
- автоматический scoring/promotion невозможен;
- Ralph Loop не может стать data-driven;
- ML experiments нельзя связать с task-level outcomes.

### 6.2 P0/P1: Ralph Loop не operational как реальный self-improvement engine

**Симптомы:**

- есть policy/weights/docs/config
- нет подтвержденных multi-iteration runs (в текущих traces `iteration=1`)
- нет event taxonomy для:
  - iteration started
  - candidate scored
  - stop reason
  - best selected

**Последствия:**

- “самоулучшение внутри запуска” не измеряется и не управляется;
- scoring weights нельзя калибровать на реальных данных.

### 6.3 P1: Build Memory Library не питается автоматически

**Симптомы:**

- `build-memory-capture` workflow ручной/операторский
- `build-library` индексы есть, но `entries_count=0`
- нет trace -> candidate mapping

**Последствия:**

- long-term learning слой формально есть, но не влияет на выполнение задач;
- знания остаются в docs/patterns и не попадают в ranked reusable store.

### 6.4 P1: Memory retrieval relevance ограничен substring-search и cross-layer score semantics отсутствуют

**Симптомы:**

- local JSONL search substring-only
- build library query keyword/metadata only
- docs fallback substring only
- нет unified relevance/provenance/confidence across sources
- найденный recall issue: `text + complexity` ухудшает repo-catalog matching

**Последствия:**

- рост памяти не гарантирует рост полезности retrieval;
- агент может “не увидеть” существующее знание.

### 6.5 P1/P2: ML loop интегрирован только как capability, но не как quality flywheel

**Симптомы:**

- HF skills есть, но нет общего контракта:
  - eval datasets,
  - experiment ids,
  - trace links,
  - promotion gates

**Последствия:**

- обучение/дообучение останется отдельной веткой, а не частью self-improvement системы.

---

## 7. Актуальные мировые практики (2026-02-23) и сопоставление с вашей системой

Ниже практики, которые сейчас считаются наиболее эффективными для надёжных agentic/LLM systems.

### 7.1 Agent architecture: простые композиции > преждевременная сложность

**Практика (Anthropic):**

- начинать с простых composable patterns;
- повышать сложность только при измеримом выигрыше;
- различать `workflow` и `agent`;
- использовать evaluator-optimizer, orchestrator-workers, routing, parallelization там, где они реально fit.

**Что у вас:**

- Сильное совпадение по идеологии:
  - routing tiers,
  - workflow sets,
  - bounded Ralph loop (как evaluator-optimizer),
  - orchestrator/worker patterns в документах и конфиге.

**Gap:**

- У вас паттерны хорошо описаны, но часть не operationalized в telemetry/execution.

### 7.2 Evaluation-first / evaluation flywheel (OpenAI + индустриальный тренд)

**Практика:**

- строить improvement loop как `Analyze -> Measure -> Improve` (evaluation flywheel),
- превращать qualitative failure review в taxonomy,
- строить graders + datasets,
- прогонять изменения против baseline,
- интегрировать evals в CI/CD,
- использовать production traces как источник новых failure modes.

**Что у вас:**

- Есть зачатки:
  - traces,
  - retro,
  - metrics dashboard template,
  - build-memory scoring/evidence schema.

**Gap:**

- нет единого trace event model;
- нет materialized eval datasets / graders pipeline;
- нет CI gating по quality metrics;
- нет link trace -> dataset item -> candidate build memory.

### 7.3 Memory architecture: tiered memory + provenance + lifecycle

**Практика (MemGPT-inspired + production LLMOps):**

- разделение short-term / long-term memory,
- явное управление tier transitions,
- provenance и freshness,
- retrieval observability,
- compaction/retention policies.

**Что у вас:**

- Отличное попадание в концепт:
  - runtime/build/repo/human-readable layers,
  - freshness checks,
  - compaction TTL/dedupe,
  - derived-source management.

**Gap:**

- нет semantic/hybrid retrieval,
- нет learned ranking / usage feedback,
- нет cross-layer score/provenance contract на выдаче.

### 7.4 Self-improvement loops: critique/refine/retry with explicit scoring

**Практика (ReAct / Self-Refine / Reflexion family):**

- interleaving reasoning + acting (ReAct),
- iterative feedback/refinement (Self-Refine),
- generate-critique-refine with process supervision / uncertainty-triggered deliberation (Reflexion-like ideas).

**Что у вас:**

- Ralph Loop концептуально очень близок к evaluator-optimizer/self-refine pattern:
  - bounded iterations
  - scoring
  - stop conditions
  - best-of-N selection

**Gap:**

- процесс пока не формализован как event stream;
- нет uncertainty-driven trigger policy;
- нет reliable feedback ingestion from verification/tool outcomes.

### 7.5 ML training/alignment loop: SFT + preference optimization + RL + tracking

**Практика (HF ecosystem / OpenAI docs / industry):**

- использовать staged optimization:
  - prompt/RAG first,
  - SFT for stable task formatting,
  - DPO/RL/RFT for preferences/reliability/behavior,
  - continuous evals before and after promotion,
  - experiment tracking + dataset versioning
- parameter-efficient tuning (PEFT/LoRA) для cost-efficient iteration.

**Что у вас:**

- HF skills pack уже даёт вход в:
  - TRL (SFT/DPO/GRPO и др.),
  - eval workflows,
  - jobs,
  - trackio.

**Gap:**

- отсутствует системный bridge к `agent-os` telemetry/memory/policy;
- нет formal experiment linkage contract;
- нет model/prompt/baseline promotion gates на уровне платформы.

### 7.6 Observability / reproducibility / governance

**Практика:**

- единый trace model (часто OTel-compatible),
- correlation IDs across tool/model/eval/train runs,
- dashboards + alerts,
- data retention / privacy / self-host options,
- reproducible eval & experiment logs.

**Что у вас:**

- observability hooks уже есть,
- metrics template есть,
- governance mindset сильный.

**Gap:**

- schema drift ломает observability как систему;
- нет end-to-end correlation contract.

---

## 8. Gap-анализ: текущая система vs best practices (матрица)

| Направление | Current state | Target practice | Gap | Priority | Owner |
|---|---|---|---|---|---|
| Trace model | Несколько форматов, drift | Единый event envelope v2 | Нельзя надёжно считать KPI и auto-ingest | P0 | `agent-os/platform` |
| Ralph Loop | Policy + partial traces | Реальный bounded evaluator-optimizer с stop reasons и uplift | Self-improvement не operational | P0/P1 | `agent-os` |
| Build memory | Хороший фреймворк, 0 entries | Auto-ingest + promotion policy + reuse | Нет long-term machine-usable learning | P1 | `agent-os/data` |
| Memory retrieval | Keyword/meta deterministic fallback | Hybrid retrieval + provenance/confidence + reranking | Recall/precision ограничены | P1 | `agent-os/data` |
| Evals flywheel | Docs/traces/retro fragments | Analyze-Measure-Improve pipeline + graders + CI gates | Нет системной eval discipline | P0/P1 | `platform/qa` |
| ML loop linkage | HF skills pack optional | Unified experiment/run linkage + promotion gates | ML isolated from agent learning | P1/P2 | `ml/platform` |
| Metrics dashboard | Template exists | Materialized metrics from unified traces | KPI template без устойчивого feed | P0 | `platform` |
| Governance for promotions | Recommendations only | Policy-enforced promotions (`candidate/validated/gold`) | Human inconsistency risk | P1 | `platform/data` |

---

## 9. Roadmap P0 / P1 / P2 (decision-complete)

## 9.1 P0 (1–2 недели): Замкнуть quality/reliability loop

### P0.1 Единый `Trace Event v2` контракт (обязательный)

**Что сделать**

- Объединить `configs/tooling/trace_schema.json` и `configs/tooling/agent_os_trace_schema.json` в единый `Trace Event v2`.
- Ввести единый envelope:

```json
{
  "ts": "ISO-8601 UTC",
  "run_id": "uuid",
  "event_type": "string",
  "level": "info|warn|error|debug",
  "component": "triage|router|agent|tool|verifier|ralph|retro|memory|eval|ml",
  "task_type": "T1..T7",
  "complexity": "C1..C5",
  "data": {}
}
```

**Обязательные новые event types**

- `triage_decision`
- `route_decision`
- `tool_call`
- `verification_result`
- `ralph_iteration_started`
- `ralph_iteration_scored`
- `ralph_stop_decision`
- `ralph_best_selected`
- `retro_written`
- `build_memory_candidate_created`
- `build_memory_promoted`
- `eval_run_completed`
- `ml_train_run_completed`

**Изменить файлы-кандидаты**

- `repos/packages/agent-os/src/agent_os/observability.py`
- `configs/tooling/trace_collector.py`
- `configs/tooling/trace_schema.json`
- `configs/tooling/agent_os_trace_schema.json`
- `repos/packages/agent-os/scripts/swarmctl.py`

### P0.2 Materialized metrics pipeline (минимальный)

**Что сделать**

- Добавить агрегатор `trace -> metrics snapshot` (скрипт/CLI) по `Trace Event v2`.
- Материализовать минимум KPI:
  - pass rate
  - tool success rate
  - capture coverage
  - escalation rate
  - (если есть Ralph events) best-of-N uplift

**Почему P0**

- Без измерения нельзя валидировать любые “улучшения”.

### P0.3 Стабилизировать trace producers

**Что сделать**

- Убрать demo-роль `trace_collector.py` из “псевдо-runtime” использования (или явно пометить как sample).
- Перевести `swarmctl` и `AgentRuntime` на единый emitter API.
- Добавить validator: trace lines must validate against v2 schema.

---

## 9.2 P1 (2–6 недель): Операционализировать self-learning loop

### P1.1 Ralph Loop operationalization

**Что сделать**

- Реализовать реальный bounded iteration executor (хотя бы для `C3+` quality lane):
  - candidate generation
  - scoring step
  - stop decision
  - best selection
- Собирать score из:
  - verification status/tests
  - tool success stats
  - lint/build/test runtime
  - critic score (LLM/human)
- Писать `ralph_*` events в unified trace.

**Acceptance**

- минимум один реальный `C3/C4` run с `>=2` итерациями,
- есть `stop_reason`,
- есть `best-of-N uplift`.

### P1.2 Build Memory auto-ingest (trace -> candidate)

**Что сделать**

- Добавить `build_memory_auto_ingest.py` (или subcommand в `build_memory_library.py`):
  - читает unified traces + retro refs + route metadata
  - строит `candidate` entry по шаблону
  - заполняет evidence/scores/provenance/links
- Затем:
  - `rebuild-index`
  - optional `sync-memory-store`

**Минимальная эвристика кандидата**

- trigger: успешный `C3+` run с verification pass
- есть `retro_written`
- есть достаточный telemetry payload

### P1.3 Promotion policy validator (`candidate -> validated -> gold`)

**Что сделать**

- Формализовать promotion rules:
  - min sample size
  - max flake rate
  - min confidence
  - recency window
  - cross-project evidence (для `gold`)
- Добавить validator CLI и отчёт.

### P1.4 Memory query relevance improvements (без big-bang RAG)

**Что сделать (минимум)**

- Исправить query recall issue: не подмешивать `complexity` в `repo_catalog` substring search (или делать structured filters отдельно).
- Добавить unified output fields:
  - `source_layer`
  - `rank_score`
  - `confidence`
  - `freshness_age_hours`
  - `provenance`
- Ввести source-aware ranking normalization.

---

## 9.3 P2 (6+ недель): ML loop integration + adaptive optimization

### P2.1 Unified ML experiment linkage contract

**Что сделать**

- Ввести контракт связи:
  - `experiment_id`
  - `eval_run_id`
  - `train_run_id`
  - `dataset_version`
  - `model_version`
  - `parent_agent_run_id`
  - `trace_refs`

**Зачем**

- чтобы связывать:
  - task failures / human feedback
  - eval datasets / graders
  - prompt changes / model fine-tunes
  - production promotions

### P2.2 Eval dataset and grader lifecycle

**Что сделать**

- Выделить репозиторий/папку для:
  - eval datasets (versioned)
  - grader specs
  - benchmark manifests
- Автоматизировать создание dataset кандидатов из traces/retros.

### P2.3 Adaptive scoring (data-driven weights)

**Что сделать**

- Калибровать Ralph/build-memory weights по historical outcomes:
  - correlation with successful verification
  - human review acceptance
  - rollback/flake rates
- Сохранять версии scoring profiles как `routing-profile`/`algorithm` entries в build-memory.

### P2.4 Advanced retrieval (hybrid semantic + metadata + reranking)

**Что сделать**

- Добавить vector store слой для:
  - `docs/ki`
  - `docs/patterns`
  - `build-memory`
- Сохранить deterministic metadata filters и fallback path.
- Добавить reranking и provenance-first output.

---

## 10. Что скачать / подключить (best-in-class + OSS альтернативы)

Ниже рекомендации не как “заменить всё”, а как закрыть конкретные gaps.

### 10.1 Observability / traces

### Вариант A (быстрый vendor, сильный DX): `LangSmith`

**Зачем**

- tracing + observability + eval workflows + feedback + dashboards/alerts в одном продукте
- хорошие возможности для agent traces и LLM-specific debugging

**Когда брать**

- если важна скорость внедрения и visibility по агентам в ближайшие недели

**Trade-offs**

- vendor dependency
- нужно решить требования к резидентности данных

### Вариант B (open/self-host + OTel-native LLM stack): `Langfuse`

**Зачем**

- open-source/self-hostable LLM engineering platform
- tracing/evals/prompt mgmt/metrics
- OTel-friendly, меньше lock-in

**Когда брать**

- если хотите долгосрочно держать данные/infra под контролем

**Trade-offs**

- больше ops overhead

### Базовый слой (рекомендуется независимо от A/B): `OpenTelemetry + Collector`

**Зачем**

- унифицированная телеметрия, корреляция traces/metrics/logs
- vendor-neutral transport/processing

**Рекомендация**

- сделать `Trace Event v2` совместимым по духу с OTel concepts (trace/span correlation, attributes), даже если сначала пишете JSONL локально.

### 10.2 Agent evals / regression / red-team

### Рекомендуемый OSS baseline: `Inspect AI` (UK AISI)

**Зачем**

- agentic evals, tool use, sandboxing, eval logs/viewer
- подходит для сложных task-based evaluation scenarios

### Дополнительно для fast CI-style checks: `promptfoo`

**Зачем**

- быстрые prompt/model/RAG evals
- assertions/metrics, CI/CD-friendly
- полезен для regression smoke по prompt/routing changes

### 10.3 Memory / RAG store

### Рекомендуемый старт: `Qdrant` (OSS + Cloud option)

**Зачем**

- production-grade vector DB
- payload filtering + hybrid search ecosystem
- подходит для `docs/ki` + `patterns` + build-memory semantic layer

**Практичный rollout**

- сначала read-only semantic sidecar для docs/build-memory
- без миграции runtime JSONL source-of-truth на первом этапе

### Альтернатива с минимальным ops: `pgvector` (если уже есть Postgres)

**Зачем**

- меньше новых систем
- проще governance/backup/ACL в existing DB estate

### 10.4 Experiment tracking (ML training/evals)

### OSS/neutral baseline: `MLflow`

**Зачем**

- experiments/runs/models/artifacts
- поиск и сравнение runs/models
- хороший нейтральный слой для связки с TRL/HF jobs

### Vendor all-in-one ML+LLM option: `Weights & Biases` (W&B Models + Weave)

**Зачем**

- training/fine-tuning tracking + registry + sweeps
- Weave для tracing/evaluation/cost observability на app side

**Когда брать**

- если у команды уже есть привычка к W&B и нужен быстрый ML+LLM observability stack

### 10.5 Dataset/versioning

**Рекомендуемо**

- `HF Datasets` / Hub (для shared eval datasets)
- `DVC` или `lakeFS` (если нужен строгий internal data lineage)

### 10.6 Policy / quality gates

**Рекомендуемо**

- JSON Schema validation в CI для traces/memory entries
- explicit promotion validators
- regression suite + eval thresholds как merge gates

---

## 11. Что улучшить / дописать / пересобрать (конкретный checklist)

## 11.1 Дописать

1. `Trace Event v2` schema + validator
2. Unified trace emitter wrapper (вместо разношерстных producers)
3. `build_memory` auto-ingest (trace -> candidate)
4. Promotion policy validator
5. Metrics materializer (trace -> KPI snapshots)
6. Ralph Loop executor + event logging
7. ML experiment linkage contract + adapter hooks

## 11.2 Улучшить

1. `memory_query_adapter` recall (не смешивать free-text и structured complexity filters для substring sources)
2. Unified retrieval result contract (`rank_score`, `confidence`, `provenance`, `freshness`)
3. `MemoryStore` search ranking/dedupe across local/cloud
4. `swarmctl` telemetry coverage (`tool_call`, `verification_result`, `memory decisions`)
5. `build_memory` score governance (evidence-backed promotions)

## 11.3 Пересобрать / регенерировать после изменений

1. `trace schemas` + validators
2. `.agent/memory/build-library/indexes/*` (`rebuild-index`)
3. `.agent/memory/repos-catalog/indexes/*` (`refresh`)
4. `.agent/memory/memory.jsonl` (optional compaction/sync)
5. `.agent/skills/.active_set_manifest.json` (`publish-skills`, если меняется active set)
6. `doctor/checkers/regression suite`
7. materialized metrics outputs/dashboard snapshots
8. optional HF vendor-pack pin docs (если обновляете upstream commit)

---

## 12. Публичные API / интерфейсы / типы: что нужно зафиксировать в roadmap внедрения

Ниже обязательные контракты, без которых self-learning loop останется хрупким.

### 12.1 `Trace Event v2`

**Назначение:** единый event stream для runtime, evals, retro, memory, ML.

**Обязательные поля**

- `ts`, `run_id`, `event_type`, `component`, `level`
- `task_type`, `complexity` (если task-scoped)
- `data`

**Жёсткое правило**

- один файл trace = одна схема envelope
- никакого смешивания `entry.event` и `event_type`

### 12.2 `Ralph Loop events`

Отдельные события вместо “вшитого поля в legacy trace entry”:

- `ralph_iteration_started`
- `ralph_iteration_scored`
- `ralph_stop_decision`
- `ralph_best_selected`

**Важно**

- должен быть `iteration_id`, `candidate_id`, `score_breakdown`, `stop_reason`

### 12.3 `Build Memory auto-ingest contract`

**Input**

- trace events v2
- route metadata
- verification result
- retro/pattern refs

**Output**

- normalized `candidate` entry JSON (совместимый с `build_memory_entry_schema.json`)

### 12.4 `Build Memory promotion policy contract`

**Должен включать**

- thresholds по `sample_size`, `confidence`, `flake_rate`, `success_rate`
- recency window
- human-approval requirements (опционально для `gold`)

### 12.5 `Memory query response contract`

**Должен включать**

- `source_layer`
- `source_record_id`
- `rank_score`
- `confidence`
- `freshness`
- `provenance`
- `retrieval_path` (какой fallback сработал)

### 12.6 `Metrics aggregation contract`

**Должен включать**

- mapping `event_type -> KPI inputs`
- window semantics (daily/weekly/release)
- denominator rules (например eligible `C3+` for capture coverage)

### 12.7 `ML experiment linkage contract`

**Должен включать**

- `experiment_id`
- `dataset_version`
- `model_version`
- `eval_run_id`
- `train_run_id`
- `parent_agent_run_id`
- `trace_refs`
- `candidate_build_memory_ref` (optional)

---

## 13. Тест-кейсы и сценарии (обязательные для внедрения roadmap)

### 13.1 Telemetry unification

- Один `run_id`, несколько событий разных типов в едином формате
- Schema validation pass
- Legacy migration parser корректно конвертирует старые записи

### 13.2 Ralph Loop operational test

- Реальная C3/C4 задача
- `>=2` итерации
- `score_breakdown` по каждой
- `stop_reason`
- `best_selected`
- вычислимый `best-of-N uplift`

### 13.3 Build memory auto-ingest

- После успешного run + verification + retro появляется `candidate`
- `rebuild-index` обновляет snapshot
- `sync-memory-store` добавляет derived row без дублей

### 13.4 Memory retrieval relevance

- project -> global -> repo -> docs fallback порядок детерминирован
- source provenance и freshness присутствуют
- regression test на кейс `text + complexity` (чтобы не ломать repo recall)

### 13.5 Runtime memory hygiene

- TTL не удаляет manual rows при `all_sources=false`
- derived rows уплотняются
- dry-run не мутирует файл
- apply мутирует ожидаемо

### 13.6 ML loop linkage

- HF eval/trainer run получает `experiment_id` + `parent_agent_run_id`
- completion events пишутся в unified trace
- результаты доступны для build-memory candidate recommendation

### 13.7 Metrics dashboard readiness

- KPI считаются из unified traces без ручного парсинга
- нет пропусков по ключевым event types

---

## 14. Риски и порядок внедрения

### Основные риски

1. **Переусложнение до стабилизации traces**
- Риск: начать внедрять vector DB / ML retraining раньше P0 telemetry fix.
- Митигировать: сначала trace v2 + KPI materialization.

2. **Ложное ощущение “self-learning”, если всё остаётся manual**
- Риск: много новых docs, мало автоматизации.
- Митигировать: P1 auto-ingest и promotion validator как обязательные deliverables.

3. **Смешение app observability и ML experiment tracking без correlation contract**
- Риск: два параллельных мира метрик.
- Митигировать: единый `run_id/experiment_id` mapping.

4. **Retrieval drift при росте памяти**
- Риск: больше памяти == хуже recall/precision.
- Митигировать: retrieval tests + provenance-aware ranking + offline evals.

### Рекомендуемый порядок внедрения (волнами)

1. **Wave 1 (P0):** Trace v2 + emitters + validator + KPI materializer
2. **Wave 2 (P1):** Ralph Loop events + operational test
3. **Wave 3 (P1):** Build-memory auto-ingest + promotion policy
4. **Wave 4 (P1):** Retrieval contract + recall fix + relevance regression tests
5. **Wave 5 (P2):** ML experiment linkage + external tracking/evals integration
6. **Wave 6 (P2):** Semantic/hybrid memory retrieval rollout

---

## 15. Приложение: Карта ключевых файлов и контрактов

### Core runtime / memory / telemetry

- `repos/packages/agent-os/src/agent_os/memory_store.py`
- `repos/packages/agent-os/src/agent_os/observability.py`
- `repos/packages/agent-os/src/agent_os/agent_runtime.py`
- `repos/packages/agent-os/src/agent_os/contracts.py`
- `repos/packages/agent-os/scripts/swarmctl.py`

### Memory tooling

- `repos/packages/agent-os/scripts/memory_query_adapter.py`
- `repos/packages/agent-os/scripts/build_memory_library.py`
- `repos/packages/agent-os/scripts/repo_memory_catalog.py`
- `configs/tooling/build_memory_entry_schema.json`
- `configs/tooling/build_memory_index_schema.json`
- `configs/tooling/repo_aliases_policy.json`

### Workflows / self-learning docs

- `.agent/workflows/ralph-loop.md`
- `.agent/workflows/self-learning-retro.md`
- `.agent/workflows/build-memory-capture.md`
- `.agent/workflows/repo-memory-refresh.md`
- `docs/ki/BUILD_MEMORY_LIBRARY_ARCHITECTURE_V1_RU.md`
- `docs/ki/METRICS_DASHBOARD_V1_RU.md`

### Traces / schemas

- `configs/tooling/trace_schema.json`
- `configs/tooling/agent_os_trace_schema.json`
- `configs/tooling/trace_collector.py`
- `logs/agent_traces.jsonl`

### ML capability integration

- `docs/guides/HUGGINGFACE_SKILLS_INTEGRATION_2026-02-23.md`
- `configs/skills/packs/huggingface-skills-pack.md`
- `repos/skills/huggingface-skills/agents/AGENTS.md`

---

## 16. Внешние источники (первичные и актуальные)

### Agentic systems / patterns

- Anthropic — Building effective agents  
  https://www.anthropic.com/engineering/building-effective-agents

- ReAct (ICLR 2023, OpenReview)  
  https://openreview.net/forum?id=WE_vluYUL-X

- Self-Refine (NeurIPS 2023, OpenReview)  
  https://openreview.net/forum?id=S37hOerQLB

- Reflexion (OpenReview page, ICLR 2026 submission page)  
  https://openreview.net/forum?id=FDG2G7JDWO

- MemGPT (OpenReview)  
  https://openreview.net/forum?id=0Kk142lP62

### OpenAI evals / improvement / fine-tuning

- OpenAI API Reference — Evals  
  https://developers.openai.com/api/reference/resources/evals

- OpenAI — Fine-tuning best practices  
  https://developers.openai.com/api/docs/guides/fine-tuning-best-practices

- OpenAI Cookbook — Building resilient prompts using an evaluation flywheel  
  https://developers.openai.com/cookbook/examples/evaluation/building_resilient_prompts_using_an_evaluation_flywheel

- OpenAI Cookbook — Eval Driven System Design (prototype -> production)  
  https://developers.openai.com/cookbook/examples/partners/eval_driven_system_design/receipt_inspection

- OpenAI Cookbook — Self-Evolving Agents / Autonomous Agent Retraining  
  https://developers.openai.com/cookbook/examples/partners/self_evolving_agents/autonomous_agent_retraining

### HF ecosystem / training / evals

- Hugging Face TRL docs  
  https://huggingface.co/docs/trl

- Hugging Face PEFT docs  
  https://huggingface.co/docs/peft

- Hugging Face Evaluate docs  
  https://huggingface.co/docs/evaluate

### Programmatic optimization / AI software engineering

- DSPy  
  https://dspy.ai/

### Observability / tracing / experiment tracking / eval tooling

- OpenTelemetry docs  
  https://opentelemetry.io/docs/

- LangSmith docs / observability  
  https://docs.langchain.com/langsmith/home  
  https://docs.langchain.com/langsmith/observability

- Langfuse docs  
  https://langfuse.com/docs

- MLflow Tracking  
  https://mlflow.org/docs/latest/ml/tracking

- Weights & Biases docs  
  https://docs.wandb.ai/

- Inspect AI docs  
  https://inspect.aisi.org.uk/

- promptfoo docs  
  https://www.promptfoo.dev/docs/getting-started/  
  https://www.promptfoo.dev/docs/intro/

- Qdrant docs / repo  
  https://qdrant.tech/documentation/overview/  
  https://github.com/qdrant/qdrant

---

## 17. Примечание по источникам OpenAI Evals Design Guide

Ссылка из исходного плана `https://platform.openai.com/docs/guides/evals-design` на момент проверки (`2026-02-23`) открывается как `Page not found`.  
Для актуального baseline использованы:

- `OpenAI API Reference / Evals`,
- OpenAI Cookbook материалы по `evaluation flywheel`, `eval-driven system design`, `self-evolving agents`,
- и актуальные guides/навигация в `developers.openai.com`.

