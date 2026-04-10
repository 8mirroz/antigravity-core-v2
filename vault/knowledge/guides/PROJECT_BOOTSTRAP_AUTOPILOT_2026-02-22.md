# PROJECT_BOOTSTRAP_AUTOPILOT_2026-02-22

## Что вы хотите получить (и что теперь есть)

Вы хотите режим, в котором система:
1. сама подбирает архитектуру и стек,
2. берет лучший шаблон,
3. пошагово ведет пользователя до запуска проекта,
4. формирует базу администрирования,
5. запоминает удачную комбинацию для будущих проектов.

Для этого добавлен режим **`/bootstrap`**.

## Как активировать оптимальный алгоритм создания проекта

### 1) Убедиться, что глобальный preset установлен
```bash
python3 repos/packages/agent-os/scripts/workflow_sets_manager.py --json show-active
```
Проверьте, что в `explicit_modes` есть:
- `/bootstrap`
- `/polyglot`
- `/neo`

### 2) Базовая preflight-проверка среды
```bash
python3 repos/packages/agent-os/scripts/workflow_sets_manager.py --json validate
bash repos/packages/agent-os/scripts/bootstrap_env.sh
```

### 3) Запуск режима `/bootstrap` (операционно)
Передайте агенту задачу в таком формате (рекомендуемо):

```text
/bootstrap
Создай проект: [что делает продукт]
Цель: [MVP/production/internal]
Платформы: [web/mobile/api/bot]
Ограничения: [срок/бюджет/free-first]
Предпочтительные языки: [...]
Избегать: [...]
Деплой: [local/vps/cloud]
Нужны admin-функции: [логирование/бэкапы/мониторинг/...]
```

### 3.1) Быстрый машинный запуск через CLI (`swarmctl bootstrap`)
Если хотите сразу получить machine-readable bootstrap packet:

```bash
python3 repos/packages/agent-os/scripts/swarmctl.py bootstrap \
  "Новый проект: web + api MVP для каталога товаров" \
  --platform web --platform api \
  --budget free-first \
  --deploy-target vps \
  --target-user founders \
  --out sandbox/bootstrap_packet.json
```

Команда сгенерирует:
- выбор archetype и шаблона (`primary + fallback`)
- `execution_path` (`fast|quality|swarm|neo|polyglot`)
- scaffold/env/run/admin планы
- checkpoints для user-guided выполнения
- routing hints и workflow sequence

### 4) Что произойдет автоматически
Система выполнит pipeline:
1. `repo-memory-refresh`
2. `drift-validator`
3. `triage`
4. `task-blueprint-selection`
5. `project-bootstrap-guided` (`/bootstrap`)
6. при необходимости `polyglot-autoevo-routing` или `/neo`
7. `swarm-review`
8. `self-learning-retro`
9. `build-memory-capture`

## Пошаговая логика (с пользователем)

### Шаг 1. Discovery
Агент собирает обязательные вводные и нормализует цель.

### Шаг 2. Выбор archetype и шаблона
Используется каталог:
- `configs/tooling/project_bootstrap_template_catalog.json`

Примеры archetype:
- `web_fullstack`
- `api_service`
- `telegram_solution`
- `cli_automation`
- `content_docs_site`

### Шаг 3. Выбор архитектуры/стека
- simple путь: `fast` / `quality`
- сложная архитектура: `/neo`
- multi-language ускорение: `/polyglot`

### Шаг 4. Scaffold plan (с подтверждением)
Агент генерирует список команд и файлов до применения.
Вы подтверждаете выполнение.

### Шаг 5. Env bootstrap
- `.env` / `.env.example`
- зависимости
- миграции / init
- локальный запуск

### Шаг 6. First run + smoke checks
Агент проверяет старт и критичный сценарий.

### Шаг 7. Admin baseline
Агент создает runbook:
- healthcheck
- logs
- backup
- update/migrate
- restart/rollback
- maintenance

### Шаг 8. Память и самооптимизация
Удачная комбинация сохраняется в:
- Build Memory Library
- KI / patterns
- repo memory (если добавился новый репозиторий)

## Как система выбирает лучший шаблон (коротко)

Приоритет:
1. существующий стек (если проект уже есть)
2. внутренние шаблоны `templates/`
3. шаблоны `app-builder` в `repos/skills/antigravity-awesome-skills/...`
4. validated/gold записи из Build Memory
5. локальные паттерны из репозиториев

Критерии оценки:
- скорость запуска
- бесплатность (free-first)
- стабильность
- простота администрирования
- соответствие ограничениям пользователя

## Когда включать `/polyglot` внутри `/bootstrap`

Включайте, если:
- UI/API/automation/data лучше делать разными языками/агентами
- нужна максимальная скорость через параллельные lane
- нужен best-of-stack выбор из исследований

Не включайте, если:
- задача простая и один стек быстрее из-за меньшего overhead

## Машинные контракты (для автоматизации)
- `configs/tooling/project_bootstrap_contract.json`
- `configs/tooling/project_bootstrap_template_catalog.json`
- `configs/tooling/polyglot_handoff_contract.json` (если multi-agent handoff)

## Что говорить агенту, чтобы он работал правильно

Минимальный prompt:
```text
/bootstrap
Нужен новый проект [тип]. Работай в guided режиме: сначала template+architecture plan, потом scaffold plan на подтверждение, потом запуск, потом admin runbook, потом capture в память.
Приоритет: скорость + бесплатность.
```

Усиленный prompt (рекомендуется):
```text
/bootstrap
Создай [тип проекта] для [цель/пользователь].
Сначала сделай 2-3 варианта архитектуры и шаблона с оценкой (speed/free/stability/admin simplicity), затем предложи primary+fallback.
После моего подтверждения выполни scaffold, настрой env, доведи до first run, создай admin baseline (healthcheck/logs/backup/update/restart), и зафиксируй лучшую комбинацию в build-memory.
Если есть выгода от разделения по языкам — включи /polyglot. Если архитектурная неопределенность высокая — сначала /neo.
```

## Следующий шаг для усиления автоматизации (если захотите)

1. Улучшить автопарсер `TEMPLATE.md` -> scaffold commands (с нормализацией package manager / shell)
2. Добавить генерацию ADR из `task-blueprint-selection` + `project_bootstrap_contract`
3. Добавить auto-admin runbook templates по archetype (web/api/telegram/cli)
4. Добавить `swarmctl bootstrap --apply` (только после отдельного safety-review и dry-run режима)
