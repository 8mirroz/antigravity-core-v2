---
name: claude-code-patterns
description: >
  Адаптированные паттерны из collection-claude-code-source-code.
  Используй при настройке агентных сессий, написании CLAUDE.md,
  конфигурации hooks и multi-agent координации.
source: https://github.com/chauncygu/collection-claude-code-source-code
adapted_for: antigravity-core-v5 (router v4.1, Agent OS v2)
---

# Claude Code Patterns — Antigravity Adaptation

## 1. CLAUDE.md Structure (Project Memory)

Каждый проект в `repos/` и `sandbox/` ДОЛЖЕН иметь `CLAUDE.md`:

```markdown
# [Project Name]

## Purpose
[Одна строка — зачем этот проект]

## Stack
[Технологии]

## Key Commands
- `npm run dev` — dev server
- `npm run build` — production build
- `npm test` — tests

## Architecture Notes
[Критические решения, которые агент должен знать]

## Do NOT
- [Список запрещённых действий специфичных для проекта]
```

Агент читает CLAUDE.md ПЕРВЫМ перед любым действием в проекте.

---

## 2. Hooks Pattern (Pre/Post Tool Automation)

`.claude/settings.json` для проекта:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [{"type": "command", "command": "echo \"[HOOK] $(date) bash\" >> /tmp/agent-audit.log"}]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [{"type": "command", "command": "bash scripts/run_quality_checks.sh --quick 2>/dev/null || true"}]
      }
    ],
    "Stop": [
      {
        "hooks": [{"type": "command", "command": "bash scripts/sync_vault.sh 2>/dev/null || true"}]
      }
    ]
  }
}
```

Antigravity mapping:
- `PostToolUse[Write|Edit]` → `scripts/run_quality_checks.sh`
- `Stop` → `scripts/sync_vault.sh`
- `PreToolUse[Bash]` → audit (соответствует `configs/tooling/tool_execution_policy.yaml`)

---

## 3. Multi-Agent Coordination (Swarm Path C4-C5)

Структура промпта оркестратора:

```
You are the orchestrator. PLAN and DELEGATE only. Do NOT implement.

Tasks:
1. [Task A] → Agent 1 (owns files: X, Y)
2. [Task B] → Agent 2 (owns files: P, Q)
3. [Task C] → Agent 3 (owns files: M, N)

Each agent prompt must include:
- Exact file list it owns
- Acceptance criteria
- "Do NOT touch files outside your scope"
```

Antigravity mapping:
- Оркестратор = `$AGENT_MODEL_COUNCIL`
- Субагенты = `$AGENT_MODEL_BUILDER_A/B/C`
- Путь = Swarm Path из `router.yaml`

Чеклист независимости перед параллельным запуском:
- [ ] Задачи не пишут в один файл
- [ ] Нет shared state
- [ ] Каждая задача имеет чёткий output
- [ ] Порядок выполнения не важен

---

## 4. Context Management

Lazy loading (экономия токенов):
```
Вместо: "Read all files in repos/packages/design-system/"
Используй: "Read README.md, then ask me which files you need"
```

Checkpoint pattern для C4-C5 (длинные задачи):
```
После каждого major шага:
1. Что сделано
2. Какие файлы изменены
3. Что следующее
4. "Continue?" — ждать подтверждения
```

---

## 5. Slash Commands

Создай `.claude/commands/` для повторяющихся операций:

```
.claude/commands/
├── review.md    — code review против ENGINEERING_STANDARDS.md
├── retro.md     — capture retro в docs/ki/
└── debug.md     — systematic debugging flow
```

Пример `review.md`:
```markdown
Review current changes:
1. Check against configs/rules/ENGINEERING_STANDARDS.md
2. Verify completion gates: configs/orchestrator/completion_gates.yaml
3. Output: issues with severity Critical/High/Medium/Low
```

---

## 6. Headless Agent (CI/Automation)

```bash
# Одиночный агент
claude --dangerously-skip-permissions \
  --model "$AGENT_MODEL_BUILDER_A" \
  -p "$(cat .agent/templates/compressed/T3_implement.md)" \
  --output-format stream-json

# Параллельный swarm
for task in task1 task2 task3; do
  claude --dangerously-skip-permissions \
    -p "$(cat .agent/tasks/$task.md)" \
    --output-format json > logs/agent-$task.json &
done
wait
```

---

## 7. Permission Model

`.claude/settings.json` permissions:

```json
{
  "permissions": {
    "allow": [
      "Bash(git:*)", "Bash(npm:*)", "Bash(python:*)",
      "Read(**)",
      "Write(sandbox/**)", "Write(repos/**)",
      "Write(docs/**)", "Write(.agent/**)"
    ],
    "deny": [
      "Bash(rm -rf *)",
      "Write(configs/rules/**)",
      "Bash(curl * | bash)"
    ]
  }
}
```

Соответствует `AGENT_ONLY.md §5` и `configs/tooling/tool_execution_policy.yaml`.

---

## When to Use

| Ситуация | Паттерн |
|---|---|
| Новый проект в repos/ | §1 CLAUDE.md |
| Настройка автоматизации | §2 Hooks |
| C4-C5 задача | §3 Multi-Agent |
| Длинная задача (>30 мин) | §4 Checkpoint |
| Повторяющиеся операции | §5 Slash Commands |
| CI/background jobs | §6 Headless |
| Новый агент в системе | §7 Permissions |
