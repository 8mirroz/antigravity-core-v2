---
description: Планирование Swarm: файл-за-файлом, атомарные шаги
---

# Swarm Plan Workflow (Agent OS v2)

**Role**: Architect (reasoning tier)  
**Goal**: превратить запрос в план атомарных шагов (1 шаг = 1 файл).

## 1. Analysis Phase (Deep Think)
- **Input**: User Request + Current Codebase Context.
- **Action**:
  - Identify the core domain of the change.
  - Determine dependencies.
  - Detect high-risk areas (security, data loss).
- **Output**: короткое описание решения + необходимость ADR (если меняется архитектура).

## 2. Decomposition Phase (The Split)
Разбей на шаги. **КРИТИЧЕСКОЕ ПРАВИЛО**: 1 шаг = 1 файл (или 1 небольшой файл + 1 тест в том же файле, если принято в проекте).

### Criteria for Atomic Task:
1.  **Single File Focus**: "Edit `path/to/file.ext`" — хорошо. "Implement Auth" — плохо.
2.  **Explicit Context**: Provide strict input/output interfaces.
3.  **Verification Step**: Include a specific command to verify this step alone.

## 3. Output Format (implementation_plan.md)

Сгенерируй план в строгом формате:

```markdown
## Step 1: [Task Name]
- **Target**: `path/to/file.ext`
- **Tier**: `light|quality|reasoning`
- **Instructions**:
  - Implement function X with inputs Y and Z.
  - Use library A version B.
- **Verification**: `python test_x.py`
- **Rollback**: что откатить / что проверить при откате
```

## 4. Execution Monitor
- После плана — выполнить шаги по очереди.
- После каждого шага — выполнить `Verification`.
- Перед завершением — пройти `.agent/workflows/swarm-review.md` (если C3+).

По окончанию работы создавать детальный анализ и отчет работы каждого агента с оценкой их эффективности.
