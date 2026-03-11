---
description: Быстрый triage: Task Type + Complexity + Tier + MCP profile
---

# Triage Workflow (Agent OS v2)

**Цель:** быстро классифицировать задачу и выбрать режим исполнения без ресерча.

## Вход
- Текст запроса пользователя (1–5 предложений).

## Правила
- По умолчанию **без web/research**.
- Не читать “всё подряд”; только если нужен 1 факт — делать targeted `rg`.
- Результат должен быть коротким и машиночитаемым.

## Алгоритм (Adaptive Swarm)
1) Определи `task_type` (T1–T7) по `configs/rules/TASK_ROUTING.md`.
2) Определи `complexity` (C1–C5) по критериям в том же документе.
3) Назначь `path` (Fast/Quality/Swarm) и список `recommended_models` (Gemini, Opus, Codex, Cline FREE, Qwen, Haiku) согласно матрице Adaptive Swarm.
4) Проверь `docs/ki/` на наличие релевантного опыта прошлых задач.
5) Вычисли `mcp_profile` по `configs/tooling/mcp_profiles.json`.
6) Сформируй список `active_skills_required` (только из `.agent/skills/`).

## Выход (строго этот формат)
```json
{
  "task_type": "T2",
  "complexity": "C1",
  "path": "fast|quality|swarm",
  "ralph_loop": {
    "enabled": true,
    "suggested_iterations": 3,
    "models_rotation": ["$AGENT_MODEL_RALPH_1", "$AGENT_MODEL_RALPH_2", "$AGENT_MODEL_RALPH_3"]
  },
  "recommended_models": ["$AGENT_MODEL_RECOMMENDED_1", "$AGENT_MODEL_RECOMMENDED_2"],
  "mcp_profile": "core",
  "active_ki_context": ["docs/ki/..."],
  "active_skills_required": ["verification-before-completion"],
  "notes": "1-2 коротких предложения, почему выбран этот путь"
}
```

