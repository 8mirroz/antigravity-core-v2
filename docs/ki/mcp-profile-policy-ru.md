# MCP_PROFILE_POLICY_RU (COMPAT / ACTIVE FOR MCP PROFILES)

Политика профилирования MCP. Документ актуален для **MCP-профилей**, но не является источником истины для маршрутизации моделей/оркестрации v4.

## Статус
- `active` для профилей MCP (`configs/tooling/mcp_profiles.json`)
- `compat` относительно v4 routing: выбор task/complexity определяется оркестратором (`configs/orchestrator/router.yaml`)

## Цели
1. Ускорить работу за счет минимальных наборов MCP под задачу.
2. Ограничить filesystem allowlist безопасными зонами.
3. Исключить лишние MCP из активного набора.

## Источник истины (для профилей MCP)
- `configs/tooling/mcp_profiles.json`

## Важно: границы ответственности
- `configs/orchestrator/router.yaml` + `configs/orchestrator/models.yaml` — routing и model aliasing (v4 primary)
- `configs/tooling/mcp_profiles.json` — только MCP profiles и auto-profile selection

## Профили (примерный минимум, проверяйте JSON)
- `core`
- `research`
- `code-review`
- `ui-design`
- `swarm`
- `data-scraping`

## Авто-выбор
- Профиль определяется по `(task_type, complexity)` в `mcp_profiles.json`.
- Если правило не найдено — используется `default_profile`.

## Allowlist FS (ожидаемый)
- `/Users/user/antigravity-core`
- `/Users/user/projects`
- `/Users/user/lab`
