# Awesome Claude Code Integration (Antigravity Core v5 Refactor)

Дата: 2026-04-07  
Статус: implemented (vendor-pack, optional usage)

## Что интегрировано

В систему добавлен внешний vendor pack `awesome-claude-code` как curated источник
для Claude Code-практик (CLAUDE.md patterns, slash-commands, workflow snippets, hooks).

Подход:
- хранение как vendor snapshot в `repos/skills/awesome-claude-code`;
- pin на конкретный commit upstream;
- использование как reference-pack через `configs/skills/packs/awesome-claude-code-pack.md`;
- точечное улучшение текущих CLI/tooling конфигов без изменения core routing logic.

## Vendor Source

- Upstream: `https://github.com/hesreallyhim/awesome-claude-code`
- Local path: `repos/skills/awesome-claude-code`
- Pinned commit: `b2d42462d8c787d8bccb6776f93497b7f59c8a6d`
- Commit info: `b2d4246` (2026-04-07) `chore: update repo ticker data and SVGs [skip ci]`
- Included snapshot artifacts:
  - `README.md`
  - `LICENSE`
  - `THE_RESOURCES_TABLE.csv`
  - `resources/`

## Что обновлено в конфигурации

1. `configs/tooling/cli_tools.json`
   - добавлен профиль `claude` (`claude -p`, `claude auth status`, `claude doctor` и т.д.);
   - добавлена версия `claude` в `actual_versions`;
   - добавлен `setup_claude` в `setup_scripts`.

2. `scripts/cli_tools_check.sh`
   - добавлена проверка наличия `Claude Code` CLI;
   - добавлена проверка аутентификации через `claude auth status`.

3. `configs/rules/TASK_ROUTING.md`
   - добавлен reference-блок по использованию optional external resources из
     `awesome-claude-code` для config/meta задач.

4. `configs/skills/packs/awesome-claude-code-pack.md`
   - добавлен pack-файл по аналогии с существующим HF optional pack.

## Как использовать

1. Найдите нужный ресурс в `repos/skills/awesome-claude-code/THE_RESOURCES_TABLE.csv`.
2. Возьмите релевантный шаблон из `repos/skills/awesome-claude-code/resources/`.
3. Адаптируйте под проектные правила перед применением.
4. Прогоните проверки (`scripts/cli_tools_check.sh`, JSON/YAML validation).

## Обновление upstream (manual pin bump)

1. `git -C repos/skills/awesome-claude-code fetch --all --tags` *(если repo хранится как git clone)*
2. Выбрать новый commit/tag и обновить snapshot.
3. Обновить pin в:
   - `configs/skills/packs/awesome-claude-code-pack.md`
   - `docs/guides/AWESOME_CLAUDE_CODE_INTEGRATION_2026-04-07.md`
4. Прогнать проверки:
   - `jq . configs/tooling/cli_tools.json`
   - `bash -n scripts/cli_tools_check.sh`

## Ограничения текущего прохода

- Не активировались сторонние hooks/plugins автоматически (чтобы избежать неожиданных side effects).
- Используется curated/reference модель интеграции, а не auto-apply массовых чужих конфигов.
