# Workflow: Context Calibration

**Trigger:** Начало каждой сессии (Readiness tier R3 или ниже)
**Complexity:** C1 | **Path:** Fast Path | **Time budget:** ≤60 сек

---

## Цель

Загрузить минимально необходимый контекст для задачи.
Принцип: загружать только то, что может изменить решение.

---

## Алгоритм

### 1. Классифицировать задачу (10 сек)

Определить по ключевым словам:
- **Тип:** T1-T7 (из router.yaml)
- **Сложность:** C1-C5
- **Домен:** frontend / backend / telegram / infra / agent / design

### 2. Выбрать контекстный пакет (10 сек)

| Домен | Обязательные файлы | Опциональные |
|-------|-------------------|--------------|
| frontend | `templates/nextjs/`, `templates/design/base-theme.css` | `docs/ki/UI_LIBRARIES_REGISTRY_RU.md` |
| backend | `templates/python-fastapi/` | `docs/ki/MODEL_ROUTING_POLICY_RU.md` |
| telegram | `templates/telegram-bot/` | `docs/guides/TELEGRAM_STACK_GUIDE.md` |
| agent | `templates/agent-skill/`, `configs/orchestrator/router.yaml` | `docs/ki/SKILLS_AND_RULES_AUDIT_2026-03-11.md` |
| design | `templates/design/` | `docs/ki/DESIGN_SYSTEM_OVERVIEW_RU.md` |
| infra | `ops/zeroclaw/` | `docs/guides/SECURITY_POLICY.md` |
| planning | `configs/skills/superpowers/write-a-prd/`, `configs/skills/superpowers/prd-to-plan/` | `configs/skills/superpowers/grill-me/`, `configs/skills/superpowers/ubiquitous-language/` |
| triage | `configs/skills/superpowers/triage-issue/` | `configs/skills/superpowers/systematic-debugging/` |

### 3. Проверить memory hit (10 сек)

```
BM25 query: <task_keywords>
If score >= 0.6 → загрузить top-3 memory entries
If score < 0.6 → пропустить, работать без memory context
```

### 4. Проверить pattern match (10 сек)

```
Сравнить с templates/adaptation/pattern-library.yaml
If hit_rate >= 0.5 AND complexity matches → применить паттерн
```

### 4a. Определить skill chain (5 сек)

```
Проверить skill_chain_signals из session-bootstrap.yaml:
  feature_planning  → keywords: prd, plan feature, product requirements
  api_design        → keywords: design api, design interface, design it twice
  bug_triage        → keywords: triage, file issue, root cause
  safety_setup      → keywords: guardrails, git hooks, protect git
  domain_alignment  → keywords: glossary, ddd, ubiquitous language

If match → добавить в calibration_result.skill_chain
If ambiguity_score > 0.5 AND task_type in [T3,T4,T5] → добавить domain_alignment
```

### 5. Установить context budget

```yaml
# Из session-bootstrap.yaml context_calibration.context_budget
C1: max 3 files
C2: max 8 files
C3: max 15 files
```

Если текущий контекст превышает бюджет → удалить файлы с наименьшим relevance_score.

---

## Выход

```yaml
calibration_result:
  task_type: "T3"
  complexity: "C2"
  domain: "frontend"
  pattern_matched: "P-SCAFFOLD-001"
  skill_chain: null                  # feature_planning | api_design | bug_triage | safety_setup | domain_alignment | null
  context_files_loaded: 5
  context_budget: 8
  memory_hits: 2
  readiness_score: 82
  readiness_tier: "R4"
  recommended_strategy: "pattern_apply"
  estimated_tokens: 3500
```
