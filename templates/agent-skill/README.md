# Agent Skill Template

Стартер для создания нового агентного скилла.

## Файлы

- `skill.yaml` — метаданные, activation triggers, capabilities
- `instructions.md` — пошаговый протокол выполнения

## Как создать скилл

```bash
# 1. Скопировать шаблон
cp -r templates/agent-skill/ configs/skills/<skill-name>/

# 2. Заполнить skill.yaml
# 3. Написать instructions.md
# 4. Зарегистрировать в configs/skills/ACTIVE_SKILLS.md
# 5. Добавить в .agent/skills/.active_set_manifest.json
```

## Checklist

- [ ] `skill.yaml` заполнен (name, keywords, capabilities)
- [ ] `instructions.md` содержит пошаговый протокол
- [ ] Добавлен в `ACTIVE_SKILLS.md`
- [ ] Добавлен в `.active_set_manifest.json`
