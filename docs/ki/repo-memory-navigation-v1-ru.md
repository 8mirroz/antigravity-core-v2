# REPO_MEMORY_NAVIGATION_V1_RU

Дата: 2026-02-22  
Статус: V1

## Цель

Сделать для всех агентов сверхбыструю навигацию по `repos/`:
- без длинных путей в каждом промпте,
- с устойчивыми сокращениями,
- с приоритетом на быстрые и бесплатные решения.

## Что реализовано

Создан отдельный слой памяти:
- `.agent/memory/repos-catalog/`

Скрипт управления:
- `repos/packages/agent-os/scripts/repo_memory_catalog.py`

Он умеет:
- сканировать `repos/*/*`
- создавать детерминированные сокращения (алиасы)
- строить индексы
- синхронизировать каталог в `.agent/memory/memory.jsonl`

## Система сокращений (Alias System)

### Уровни ссылок

1. `Full Path` (максимально точно)
- пример: `repos/packages/agent-os`

2. `Path Alias` (читабельный, стабильный)
- формат: `r/<domain>/<slug>`
- пример: `r/pkg/agent-os`

3. `Compact Alias` (быстрый)
- формат: `<domain_code>:<short>`
- пример: `pkg:aos`, `wf:aws`, `mcp:srv`

4. `Initials Alias` (fallback / очень быстрый ввод)
- пример: `sk:aas` для `antigravity-awesome-skills`

### Почему так быстрее
- Агентам проще держать короткие алиасы в контексте.
- Сокращения устойчивы между сессиями.
- Можно быстро искать по `alias`, `tag`, `domain`, `speed_free_score`.

## Как определяется приоритет “быстро + бесплатно”

В каталоге считается `speed_free_score` (эвристический, 0-100), который учитывает:
- переиспользуемость (`packages`, `skills`, `workflows`, `mcp`)
- наличие `README`
- наличие `scripts`
- наличие `.git` (обычно open-source / воспроизводимость)
- компактность поверхности (меньше шум, быстрее освоение)

Это не “истина”, а инженерный приоритет для быстрого старта.

## Рекомендуемый поток для агентов

1. Planner / Orchestrator:
- query по задаче и domain (`T`, `domain`, tags)
- сначала project-specific repos (если есть)
- затем global top shortcuts

2. Worker:
- работает по `compact_alias` / `path_alias`
- при необходимости разворачивает в полный путь

3. После добавления новых репозиториев:
- `repo_memory_catalog.py refresh --sync-memory`

## Команды

Инициализация/обновление:
```bash
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py refresh --sync-memory
```

Поиск:
```bash
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py query --text agent --limit 10
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py query --domain packages --limit 10
```

Разрешение алиаса:
```bash
python3 repos/packages/agent-os/scripts/repo_memory_catalog.py resolve --alias pkg:aos
```

## Ограничения V1

- Скоринг эвристический (не использует trace-метрики автоматически)
- Нет семантического поиска (keyword/tag only)
- Пока нет автоматического слежения за изменениями FS (refresh запускается вручную)

## Следующие шаги V2

1. Интеграция с build memory library (связь repo <-> best builds)
2. Автообновление score по реальному использованию агентов (trace)
3. Query adapter для `MemoryStore` / `swarmctl`

