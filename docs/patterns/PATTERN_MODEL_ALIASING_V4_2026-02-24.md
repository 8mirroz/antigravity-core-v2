---
type: pattern
created: 2026-02-24
tier: quality
tags: [architecture, routing, abstraction, mcp]
source_task: "Architecture Optimization: Decoupling workflow logic from specific LLM models"
ralph_loop_iteration: 1
ralph_loop_score: 0.95
---

# Контекст
При проектировании мультиагентных систем (уровня С3-С5) часто возникает проблема жесткой привязки описания workflow (markdown файлы) к конкретным именам моделей (например, `deepseek-v3`). При изменении API, провайдера или лимитов приходится переписывать десятки файлов. Также возникает контекстный шум при загрузке огромных файлов правил целиком.

# Решение
1. **Model Aliasing**: Использование семантических алиасов вместо имен моделей:
   - `$AGENT_MODEL_COUNCIL_PRIMARY`
   - `$AGENT_MODEL_ORCHESTRATOR_PRIMARY`
   - `$AGENT_MODEL_BUILDER_A`
2. **Centralized Mapping**: Все связки алиасов с реальными моделями выносятся в единый YAML (`configs/orchestrator/models.yaml`).
3. **Context-on-Demand**: Использование MCP-сервера (`get_antigravity_context`) для подгрузки только необходимых фрагментов правил (маршрутизация, стандарты, безопасность) в зависимости от задачи.

# Паттерн (Код)

**В файле workflow (.md):**
```markdown
### 3.1 Architect Council Judge
**Role:** принимает консилиум, выбирает оптимальное решение.
- Primary: `$AGENT_MODEL_COUNCIL_PRIMARY`
- Fallback: `$AGENT_MODEL_COUNCIL_FALLBACK`
```

**В файле маппинга (models.yaml):**
```yaml
models:
  AGENT_MODEL_COUNCIL_PRIMARY: "deepseek/deepseek-r1:free"
  AGENT_MODEL_COUNCIL_FALLBACK: "google/gemini-2.0-pro-exp-02-05:free"
```

**В вызове агента (MCP usage):**
```javascript
// Инъекция контекста через инструмент
tool: get_antigravity_context({ query: "routing" })
```

# Антипаттерн
- **Hardcoding**: `Primary: deepseek-v3` — приводит к поломке системы при ротации моделей.
- **Context Oversaturating**: Передача всех 10+ файлов `configs/rules/*.md` в системный промпт — снижает "память" и точность следования инструкциям (Instruction Following score) у моделей среднего уровня (C3-C4).
