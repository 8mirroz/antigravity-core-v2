# Awesome Claude Code Pack (Optional External Pack)

Источник (vendor repo): `repos/skills/awesome-claude-code`  
Upstream: `https://github.com/hesreallyhim/awesome-claude-code`  
Pinned commit: `b2d42462d8c787d8bccb6776f93497b7f59c8a6d`  
License: `MIT` (repo), mixed licenses for referenced resources

Назначение: использовать curated базу Claude Code ресурсов для улучшения локальных
`CLAUDE.md`/slash-commands/hooks/config решений без расширения default active set.

## Reference Paths (copy/use as needed)

- `repos/skills/awesome-claude-code/THE_RESOURCES_TABLE.csv`
- `repos/skills/awesome-claude-code/resources/slash-commands/`
- `repos/skills/awesome-claude-code/resources/claude.md-files/`
- `repos/skills/awesome-claude-code/resources/workflows-knowledge-guides/`
- `repos/skills/awesome-claude-code/resources/official-documentation/`

## Рекомендуемый поток использования

1. Найдите нужный паттерн/пример в `THE_RESOURCES_TABLE.csv` по category/sub-category.
2. Возьмите шаблон из `resources/*` и адаптируйте под текущий проект (не копируйте вслепую).
3. Внесите изменения в локальные конфиги/команды (`.claude/*`, `configs/tooling/*`, `configs/rules/*`).
4. Проверьте совместимость с текущими правилами и маршрутизацией.

Примечание: это reference-pack, а не напрямую публикуемый skill-pack.
