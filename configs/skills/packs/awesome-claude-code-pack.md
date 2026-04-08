# Awesome Claude Code Pack (Optional External Pack)

Источник (vendor repo): `repos/skills/awesome-claude-code`  
Upstream: `https://github.com/hesreallyhim/awesome-claude-code`  
Vendor mode: tracked snapshot inside this superproject, not an independent git clone
License: `Creative Commons CC BY-NC-ND 4.0` for the list; referenced resources have their own licenses

Назначение: использовать curated базу Claude Code ресурсов для улучшения локальных
`CLAUDE.md`/slash-commands/hooks/config решений без расширения default active set.

## License / Provenance Guardrails

- Do not redistribute modified upstream list content from this pack.
- Use upstream entries as an index/reference source, then write local Antigravity-specific templates independently.
- Before copying any referenced resource, verify that resource's own license and attribution requirements.
- Exclude leak/decompiled/source-map based repos from active installation or runtime use.

## Reference Paths (copy/use as needed)

- `repos/skills/awesome-claude-code/THE_RESOURCES_TABLE.csv`
- `repos/skills/awesome-claude-code/resources/slash-commands/`
- `repos/skills/awesome-claude-code/resources/claude.md-files/`
- `repos/skills/awesome-claude-code/resources/workflows-knowledge-guides/`
- `repos/skills/awesome-claude-code/resources/official-documentation/`

## Рекомендуемый поток использования

1. Найдите нужный паттерн/пример в `THE_RESOURCES_TABLE.csv` по category/sub-category.
2. Проверьте лицензию первичного ресурса, если планируется копирование контента.
3. Напишите локальный Antigravity-шаблон под текущий проект вместо blind copy.
4. Внесите изменения в локальные конфиги/команды (`.claude/*`, `configs/tooling/*`, `configs/rules/*`).
5. Проверьте совместимость с текущими правилами и маршрутизацией.

Примечание: это reference-pack, а не напрямую публикуемый skill-pack.
