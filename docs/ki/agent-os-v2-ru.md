# Agent OS v2 (Antigravity Core)

Дата: 2026-02-16  
Цель: быстрее / дешевле / предсказуемее

## Что изменилось

1) **Skills**
- Автозагрузка skills берётся **только** из `.agent/skills/`.
- `.agent/skills/` публикуется из `configs/skills/ACTIVE_SKILLS.md` командой `swarmctl publish-skills`.

2) **Маршрутизация**
- T‑type/C‑level → tier модели: `configs/tooling/model_routing.json`
- T‑type/C‑level → MCP profile: `configs/tooling/mcp_profiles.json`
- Swarm/router: `.agent/config/model_router.yaml` (free‑first)

3) **Fast path vs Slow path**
- **Fast path (C1–C2)**: без web/research по умолчанию, один проход, обязательная локальная проверка.
- **Slow path (C4–C5)**: Swarm (plan → execute → review). C3 обычно идёт через `quality` и обязательную верификацию.

## Как запускать (практика)

Публикация Active Skills:
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py publish-skills
```

Проверка целостности (doctor):
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py doctor
```

Быстрый triage по тексту задачи:
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py triage "поправь опечатку в README"
```

## Эффективный поиск в Antigravity (New)

Директория `repos/` содержит тысячи файлов. Чтобы избежать ошибок поиска:
1. **Scoped Search**: Всегда указывайте целевую папку (`repos/apps`, `repos/mcp`).
2. **Depth Control**: Если нужен быстрый поиск по именам, используйте `max_depth: 2-3`.
3. **Avoid grep on root**: Никогда не запускайте поиск по содержимому (`grep_search`) в корне `repos/` без фильтров.

Пример хорошего промпта: *"Найди все README в repos/apps на глубине 2 уровня"*

