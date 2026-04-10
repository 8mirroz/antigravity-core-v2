---
created: 2026-04-10
source: Artem (original design document)
tags: [architecture, zera-vnext, knowledge-base, design]
related: configs/orchestrator/phase1_integration.yaml, configs/orchestrator/phase2_integration.yaml
---

# ZERA vNext — Knowledge Base & Implementation Guide
Version: 1.0
Date: 2026-04-09

---

# 0. CORE PRINCIPLE

Zera = central intelligence (persona + governance + strategy)  
Hermes = execution runtime (tools + code + actions)

НЕ копировать:
- leaked Claude Code
- приватные конфиги
- сомнительные форки

ДА копировать:
- архитектурные паттерны
- agent workflows
- role/skill структуры
- orchestration идеи

---

# 1. TARGET ARCHITECTURE

## Layers

1. ZERA CORE
- persona
- decision engine
- goals
- governance

2. ORCHESTRATOR
- routing
- phase control
- task decomposition

3. SKILL SYSTEM
- dynamic loading
- scoped execution
- reusable modules

4. MEMORY SYSTEM
- episodic
- procedural
- architectural
- persona

5. EXECUTION LAYER (HERMES)
- file edits
- code execution
- testing
- validation

6. CRITIC / VALIDATOR
- diff review
- risk scoring
- quality gates

---

# 2. GOAL-DRIVEN ENGINE (JITRO-LIKE)

Zera не работает от prompt  
Zera работает от:

- Goals
- Constraints
- Metrics
- State

## Example Goal

```

goal: improve_config_quality
metrics:

* reduce duplication
* increase clarity
* improve execution success rate
  constraints:
* no breaking changes
* preserve compatibility

````

---

# 3. AGENT STRUCTURE

## REQUIRED AGENTS

### Zera (Supervisor)
- принимает решения
- управляет задачами
- контролирует качество

### Hermes (Executor)
- выполняет задачи
- изменяет файлы
- запускает команды

### Critic
- проверяет результат
- атакует слабые места

### Validator
- тестирует результат
- подтверждает корректность

### Librarian
- управляет памятью
- хранит знания
- обновляет навыки

---

# 4. SKILL SYSTEM

## Skill Format

```yaml
name: config_refactor
trigger: config detected
input: yaml/json
output: improved config

steps:
  - analyze structure
  - detect issues
  - propose improvements
  - validate consistency

constraints:
  - keep compatibility
  - avoid overcomplexity
````

## Principles

* skills загружаются по необходимости
* не держать всё в system prompt
* минимальный контекст = максимальная точность

---

# 5. MEMORY SYSTEM

## Types

### Episodic

* история задач
* результаты
* ошибки

### Procedural

* лучшие workflow
* успешные паттерны

### Architectural

* структура системы
* правила

### Persona

* стиль Zera
* поведение

---

# 6. EXECUTION LOOP

```
1. classify task
2. assign goal
3. load skills
4. plan steps
5. execute
6. critic review
7. validate
8. commit or rollback
9. store memory
```

---

# 7. QUALITY SYSTEM

## Gates

* syntax check
* logic check
* dependency check
* regression check

## Risk Levels

LOW → auto apply
MEDIUM → critic review
HIGH → require confirmation

---

# 8. REPO STRUCTURE

```
zera/
  core/
    persona.md
    rules.md
    goals.yaml

  orchestrator/
    router.yaml
    phases.yaml

  skills/
    config/
    code/
    analysis/

  memory/
    episodic/
    procedural/
    architectural/

  agents/
    critic.md
    validator.md
    librarian.md

  runtime/
    hermes_adapter/

  audits/
    2026-04-09/
```

---

# 9. USING LARGE AGENT REPOS (50+ AGENTS)

НЕ использовать как ядро

Использовать как:

* library ролей
* library skills
* идеи сценариев

## Process

1. выбрать агента
2. извлечь:

   * роль
   * skill
   * workflow
3. адаптировать под Zera
4. добавить в skills/

---

# 10. CLAUDE CODE PATTERNS (SAFE)

Использовать:

* agent loop
* git workflow
* critic review
* task execution flow

НЕ использовать:

* внутренние файлы
* приватные конфиги

---

# 11. ORCHESTRATION STRATEGY

## Phase-based system

* discovery
* planning
* execution
* critique
* validation
* finalize

## Router

```
if task == complex:
  use deep mode
if task == risky:
  enable critic
if task == repetitive:
  use automation
```

---

# 12. SELF-IMPROVEMENT LOOP

После каждой задачи:

1. анализ результата
2. оценка качества
3. обновление навыков
4. запись в memory

---

# 13. ROADMAP

## Phase 1 (NOW)

* базовая структура
* Zera + Hermes
* critic agent

## Phase 2

* skill system
* memory system
* routing

## Phase 3

* goal engine
* self-improvement

## Phase 4

* multi-agent expansion

---

# 14. FINAL PRINCIPLE

Сила системы =

(Zera intelligence)
× (execution quality)
× (memory)
× (governance)

НЕ = количество агентов

---

END
