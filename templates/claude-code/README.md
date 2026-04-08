# Claude Code Templates (Antigravity)

Локально написанные шаблоны команд и settings для Antigravity.
`awesome-claude-code` используется как reference/index для выбора паттернов, но эти файлы
не являются verbatim redistribution модифицированного upstream list content.

## Source Policy

- Do not copy leak/decompiled/source-map based repos into active tooling.
- Do not redistribute modified `awesome-claude-code` list content.
- Before copying a referenced external resource, verify that resource's own license.

## Install

```bash
bash scripts/install_claude_templates.sh --target .
```

## Force overwrite

```bash
bash scripts/install_claude_templates.sh --target . --force
```

## Contents

- `commands/context-prime.md`
- `commands/pr-review.md`
- `commands/fix-github-issue.md`
- `commands/update-docs.md`
- `commands/design-review.md`
- `settings.template.json`
