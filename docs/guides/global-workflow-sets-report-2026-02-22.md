# GLOBAL_WORKFLOW_SETS_REPORT_2026-02-22

## Цель

Установить в глобальные настройки Antigravity оптимальный набор workflow-бандлов с приоритетом:
1. скорость
2. бесплатность
3. стабильность
4. безопасность

И зафиксировать:
- какие наборы включены,
- их алгоритмы,
- когда и в какой последовательности применять.

## Что было сделано

### 1) Сформирован каталог workflow-наборов
- `configs/tooling/workflow_sets_catalog.json`

В каталоге описаны:
- наборы workflow (`workflow_sets`)
- пресеты (`presets`)
- связь с популярными внешними репозиториями/паттернами

### 2) Добавлен менеджер установки пресетов
- `repos/packages/agent-os/scripts/workflow_sets_manager.py`

Поддерживает:
- `validate`
- `list`
- `install --preset ...`
- `show-active`

### 3) Установлен глобальный preset
- `.agent/config/workflow_sets.active.json`

Установленный preset:
- `speed_free_max`

## Репозитории-референсы (best-of-patterns)

Это не прямая установка стороннего кода в workspace, а **импорт архитектурных паттернов** в локальные workflow-наборы.

### Основные референсы

1. `google-gemini/gemini-cli`
- terminal-first agent loop
- MCP/tool extensibility
- сильный free-first entry point

2. `google-github-actions/run-gemini-cli`
- event-driven and on-demand repo workflows
- шаблоны triage/review в CI/Actions

3. `cline/cline`
- guarded tool use + human-in-the-loop
- checkpoints / restore
- editor+terminal+browser orchestration

4. `RooCodeInc/Roo-Code`
- mode-based workflow design (Architect/Code/Debug/etc.)
- specialization through modes

5. `continuedev/continue`
- continuous/headless/cloud agents
- workflows as repeatable automation units

6. `OpenHands/OpenHands`
- agent platform layering (SDK/CLI/GUI)
- multi-agent runtime thinking

7. `Aider-AI/aider`
- terminal-first deterministic editing
- git-native iteration loop

8. `GitHub Agentic Workflows (gh-aw)`
- declarative workflow orchestration
- safe outputs / guardrails / project coordination

## Установленный глобальный workflow preset: `speed_free_max`

### Почему выбран

Preset оптимизирован под вашу цель:
- быстрый старт на free моделях
- fallback на quality/swarm там, где это реально нужно
- обязательные memory/validation шаги для снижения drift

### Глобальная логика маршрутизации (preset)
- `C1` -> `speed_free_core`
- `C2` -> `speed_free_core`
- `C3` -> `quality_guarded_delivery`
- `C4` -> `neo_consilium_free_first`
- `C5` -> `neo_consilium_free_first`

Явные режимы:
- `/bootstrap` -> `project_bootstrap_guided`
- `/neo` -> `neo_consilium_free_first`
- `/polyglot` -> `polyglot_autoevo_acceleration`
- `/audit` -> `audit_hardening`
- `/memory` -> `memory_ops`

## Новые workflow-наборы и их алгоритмы

### 1. `memory_ops`
**Когда применять**
- после добавления новых репозиториев/скиллов/workflow
- после успешных C3+ задач
- как периодическое обслуживание

**Последовательность**
1. `repo-memory-refresh`
2. `build-memory-capture`
3. `drift-validator`
4. `self-learning-retro` (post)

**Алгоритм**
- `scan -> index -> sync -> validate -> retro`

### 2. `speed_free_core`
**Когда применять**
- C1-C2
- простые/локальные изменения
- быстрый free-first execution

**Последовательность**
1. `repo-memory-refresh`
2. `triage`
3. `task-blueprint-selection`
4. `drift-validator`
5. `error-healing` (если нужно)
6. `self-learning-retro` / `build-memory-capture` (если есть полезный повторный паттерн)

**Алгоритм**
- `triage -> blueprint -> execute -> verify -> capture`

### 3. `quality_guarded_delivery`
**Когда применять**
- C3 по умолчанию
- средняя сложность, важна стабильность

**Последовательность**
1. `repo-memory-refresh`
2. `triage`
3. `task-blueprint-selection`
4. `swarm-plan`
5. `drift-validator`
6. `swarm-review`
7. `error-healing` (если review/verify fail)
8. `self-learning-retro`
9. `build-memory-capture`

**Алгоритм**
- `plan -> implement -> review -> heal(if fail) -> capture`
- опционально `bounded Ralph loop (3-5)` на рискованных шагах

### 4. `neo_consilium_free_first`
**Когда применять**
- C4-C5
- архитектурная неопределенность
- запрос на “лучший вариант” / research-first

**Последовательность**
1. `repo-memory-refresh`
2. `triage`
3. `task-blueprint-selection`
4. `multi-agent-routing-v3-free-first`
5. `ralph-loop`
6. `drift-validator`
7. `swarm-review`
8. `self-learning-retro`
9. `build-memory-capture`

**Алгоритм**
- `consilium -> roadmap -> bounded best-of-N execution -> review -> capture`

### 5. `polyglot_autoevo_acceleration`
**Когда применять**
- C3-C5 с естественным разделением на языковые/технологические lane
- явный `/polyglot`
- нужно адаптировать best-of решения из исследований и передавать между агентами

**Последовательность**
1. `repo-memory-refresh`
2. `triage`
3. `task-blueprint-selection`
4. `polyglot-autoevo-routing`
5. `multi-agent-routing-v3-free-first`
6. `ralph-loop`
7. `drift-validator`
8. `swarm-review`
9. `self-learning-retro`
10. `build-memory-capture`

**Алгоритм**
- `kernel -> lane scoring -> council -> handoff -> bounded execution -> review -> capture`

### 6. `project_bootstrap_guided`
**Когда применять**
- создание нового проекта с нуля
- нужен template-driven setup с user checkpoints
- нужно дойти до first run + admin baseline

**Последовательность**
1. `repo-memory-refresh`
2. `triage`
3. `task-blueprint-selection`
4. `project-bootstrap-guided`
5. `polyglot-autoevo-routing` (если есть multi-language выгода)
6. `drift-validator`
7. `swarm-review`
8. `self-learning-retro`
9. `build-memory-capture`

**Алгоритм**
- `discover -> template select -> architecture approve -> scaffold -> env -> run -> admin baseline -> capture`

### 7. `audit_hardening`
**Когда применять**
- системный аудит
- подготовка к апгрейду
- проверка drift/consistency/security

**Последовательность**
1. `repo-memory-refresh`
2. `triage`
3. `task-blueprint-selection`
4. `drift-validator`
5. `error-healing` (как шаблон анализа/patch-plan, не auto-apply)
6. `self-learning-retro`
7. `build-memory-capture`

**Алгоритм**
- `discover -> validate -> report -> diff-spec -> capture`

## Порядок применения наборов (рекомендуемая последовательность в системе)

### Глобально (всегда живет в фоне как дисциплина)
1. `memory_ops` (регулярно)

### На каждую задачу
1. `repo-memory-refresh` (preflight)
2. `drift-validator` (preflight)
3. `triage`
4. `task-blueprint-selection`
5. Выбор основного набора по `C-level` / `/mode`

### После задачи (`C3+`)
1. `self-learning-retro`
2. `build-memory-capture`

## Когда какой набор НЕ применять

- `speed_free_core`:
  - не использовать для C4-C5 или security-critical задач
- `neo_consilium_free_first`:
  - не использовать для простых C1-C2 задач (избыточная координация)
- `polyglot_autoevo_acceleration`:
  - не использовать, если один стек уже дает fastest/lowest-risk путь
- `project_bootstrap_guided`:
  - не использовать для мелких правок в существующем проекте
- `audit_hardening`:
  - не использовать как основной execution pipeline для feature delivery

## Практический эффект для Antigravity

### Что ускоряется
- старт задач через alias-навигацию и memory-first выбор blueprint
- выбор стеков и репозиториев без ручного перебора
- повторное использование удачных комбинаций моделей и workflow

### Что становится стабильнее
- меньше drift между конфигами/скиллами/workflow
- больше traceable решений и post-task capture
- понятная точка выбора между `fast`, `quality`, `neo`

## Источники (референсы по паттернам и актуальности)

### GitHub / docs
- `https://github.com/google-gemini/gemini-cli`
- `https://github.com/google-github-actions/run-gemini-cli`
- `https://github.com/cline/cline`
- `https://github.com/RooCodeInc/Roo-Code`
- `https://github.com/continuedev/continue`
- `https://github.com/OpenHands/OpenHands`
- `https://github.com/Aider-AI/aider`
- `https://github.github.com/gh-aw/`

### Official / news context
- `https://github.blog/ai-and-ml/automate-repository-tasks-with-github-agentic-workflows/`
- `https://blog.google/technology/developers/introducing-gemini-cli-github-actions/`

### Community signal (use as anecdotal input only)
- `https://www.reddit.com/r/ChatGPTCoding/comments/1li02wh/best_cli_ai_coding_tool/`
- `https://www.reddit.com/r/RooCode/comments/1ka7u51`
- `https://www.reddit.com/r/RooCode/comments/1knbzqf`

## Команды управления (готово к использованию)

Проверить каталог:
```bash
python3 repos/packages/agent-os/scripts/workflow_sets_manager.py --json validate
```

Установить preset:
```bash
python3 repos/packages/agent-os/scripts/workflow_sets_manager.py --json install --preset speed_free_max
```

Показать активные глобальные настройки workflow sets:
```bash
python3 repos/packages/agent-os/scripts/workflow_sets_manager.py --json show-active
```
