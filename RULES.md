# Точка входа в правила Antigravity

`RULES.md` — человекочитаемый индекс.  
Машинный источник истины для порядка, статусов и потребителей правил:
`configs/rules/rules.registry.yaml`.

Читать в таком порядке (L2–L5):
1. [configs/rules/01_WORKSPACE_OPS.md](file:///Users/user/antigravity-core/configs/rules/01_WORKSPACE_OPS.md) — (L2) Операционное ядро и запуск сессии.
2. [configs/rules/02_TECH_STANDARDS.md](file:///Users/user/antigravity-core/configs/rules/02_TECH_STANDARDS.md) — (L3) Инженерные стандарты и ДНК дизайна.
3. [configs/rules/GLOBAL_RULE_RU.md](file:///Users/user/antigravity-core/configs/rules/GLOBAL_RULE_RU.md) — (L4) Локальные дополнения этого репозитория.
4. [configs/rules/LEGACY_CODE_PROTECTION.md](file:///Users/user/antigravity-core/configs/rules/LEGACY_CODE_PROTECTION.md) — (L5) Защита архивного кода.

Машинный манифест (V2): `configs/rules/03_GOVERNANCE_REGISTRY.yaml`.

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
