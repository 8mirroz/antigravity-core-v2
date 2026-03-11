# Точка входа в правила Antigravity

Читать в таком порядке:
1. `configs/rules/WORKSPACE_STANDARD.md`
2. `configs/rules/AGENT_ONLY.md`
3. `configs/rules/BUILD_PROFILE.md`
4. `configs/rules/GLOBAL_RULE_RU.md` (только workspace-дополнения)
5. `configs/rules/TASK_ROUTING.md`
6. `configs/rules/SECURITY_RULES.md`
7. `configs/rules/META_PROMPT.md`
8. `configs/rules/QWEN.md`

## Как запускать Agent OS v2

1) Active Skills публикуются в `.agent/skills/` из `configs/skills/ACTIVE_SKILLS.md`:
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py publish-skills
```

2) Swarm управляется workflow’ами из `.agent/workflows/*.md`.

3) Быстрая проверка целостности:
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py doctor
```

## Языковая политика

- Отчеты, планы и коммуникация для владельца системы: на русском.
- Технические термины/команды могут быть на английском, если это требуется инструментами.
- Любое английское системное сообщение в отчете должно сопровождаться русским пояснением.
