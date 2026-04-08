# Awesome Claude Code Integration (Antigravity Core v5 Refactor)

Дата: 2026-04-07  
Статус: implemented (vendor-pack + local template adaptation)

## Что интегрировано

В систему добавлен внешний vendor pack `awesome-claude-code` как curated источник
для Claude Code-практик (CLAUDE.md patterns, slash-commands, workflow snippets, hooks).

Подход:
- хранение как tracked snapshot в `repos/skills/awesome-claude-code` внутри текущего superproject;
- provenance фиксируется документально, но каталог не является самостоятельным git clone с remote/pin;
- использование как reference-pack через `configs/skills/packs/awesome-claude-code-pack.md`;
- локально написанные Antigravity command/settings templates, вдохновлённые ecosystem patterns;
- offline-first применение (без обязательного `claude auth login`).

## Vendor Source

- Upstream: `https://github.com/hesreallyhim/awesome-claude-code`
- Local path: `repos/skills/awesome-claude-code`
- Vendor mode: tracked snapshot inside the Antigravity superproject, not an independent clone
- License: `Creative Commons CC BY-NC-ND 4.0` for the list; referenced resources keep their own licenses
- Included snapshot artifacts:
  - `README.md`
  - `LICENSE`
  - `THE_RESOURCES_TABLE.csv`
  - `resources/`

License constraints:
- do not redistribute modified upstream list content;
- use list entries as references/indexes, then write local Antigravity-specific templates independently;
- copy a referenced resource only after checking that resource's own license and attribution requirements.

Excluded from active installation/use:
- leak/decompiled/source-map based repos, including `T-Lab-CUHKSZ/claude-code`, `liz-in-tech/open-claude-code`, `777genius/claude-code-working`, `ruvnet/open-claude-code`, and `Kuberwastaken/claurst`;
- `Davincible/claude-code-open` until license/provenance is clarified.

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

5. `templates/claude-code/*`
   - добавлен локально написанный набор Antigravity slash-commands и `settings.template.json`.

6. `scripts/install_claude_templates.sh`
   - добавлен installer для развёртывания `.claude/commands` и `.claude/settings.json`.

7. `configs/skills/superpowers/claude-code-patterns/SKILL.md`
   - обновлён source и workflow на `awesome-claude-code` + локальные templates.

8. `scripts/run_quality_checks.sh`
   - добавлен быстрый режим `--quick` для hook-сценариев;
   - исправлена логика счётчиков при `set -e`.

9. Global `~/.claude`
   - создан backup перед глобальными изменениями: `~/.claude/backups/safe-claude-code-tooling-20260408004556.tar.gz`;
   - установлен `SuperClaude` через isolated `pipx` environment;
   - установлены SuperClaude `core`, `modes`, `commands`, `agents`;
   - SuperClaude MCP servers intentionally skipped.

10. `configs/tooling/cli_tools.json`
   - добавлен профиль `superclaude` как installed framework/tooling layer поверх Claude Code.

## Как использовать

1. Найдите нужный ресурс в `repos/skills/awesome-claude-code/THE_RESOURCES_TABLE.csv`.
2. Если нужен copy/adapt из конкретного ресурса, сначала проверьте license этого первичного ресурса.
3. Разверните локально написанный Antigravity набор:
   - `bash scripts/install_claude_templates.sh --target .`
4. Для обновления существующих `.claude/*`:
   - `bash scripts/install_claude_templates.sh --target . --force`
5. Прогоните проверки:
   - `bash scripts/run_quality_checks.sh --quick`
   - `bash scripts/cli_tools_check.sh`

## Global SuperClaude Setup

Состояние на 2026-04-08:
- pipx package: `SuperClaude 4.1.6`
- CLI output: `SuperClaude 4.1.5`
- command paths: `/Users/user/.local/bin/SuperClaude`, `/Users/user/.local/bin/superclaude`
- installed global components: `core`, `modes`, `commands`, `agents`
- skipped components: MCP servers
- Claude Code auth remains optional and manual: `claude auth login`

Validation commands:
- `python3 -m pipx list`
- `superclaude --version`
- `superclaude --help`
- `claude --version`
- `claude auth status`

VoltAgent / external subagents:
- no VoltAgent agents/plugins were installed globally in this pass;
- install only task-specific files after reviewing individual agent content and license;
- do not run bulk installers or shell-piped install commands.

## Обновление upstream snapshot

1. В отдельной временной директории получить upstream snapshot `hesreallyhim/awesome-claude-code`.
2. Проверить license/provenance изменений и отсутствие запрещённых active-install материалов.
3. Обновить tracked snapshot в `repos/skills/awesome-claude-code`.
4. Обновить provenance notes в:
   - `configs/skills/packs/awesome-claude-code-pack.md`
   - `docs/guides/AWESOME_CLAUDE_CODE_INTEGRATION_2026-04-07.md`
5. Прогнать проверки:
   - `jq . configs/tooling/cli_tools.json`
   - `bash -n scripts/cli_tools_check.sh`
   - `bash -n scripts/install_claude_templates.sh`

## Ограничения текущего прохода

- Не активировались сторонние hooks/plugins из внешних репозиториев автоматически.
- Автологин в Claude Code intentionally не требуется: интеграция работает через локальные шаблоны и скрипты.
- Используется curated/reference модель интеграции, а не auto-apply массовых чужих конфигов.
- Нельзя распространять модифицированную версию upstream list content из `awesome-claude-code`; local templates должны оставаться самостоятельными Antigravity artifacts.
