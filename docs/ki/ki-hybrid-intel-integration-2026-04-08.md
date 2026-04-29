# KI_HYBRID_INTEL_INTEGRATION_2026-04-08

## Context
- task_id: v4-migration-phase-1-2
- task_type: Migration / Architecture Upgrade
- complexity: C3
- model_tier: worker/specialist
- workflow: swarm (v4 hybrid)

## Problem
- symptom: Экспериментальные функции (DNA Injection, Semantic Routing, Ollama Prober) находились в папке `sandbox/` и требовали ручного запуска отдельных скриптов.
- impact: Невозможность полноценного использования локальных моделей в ежедневных рабочих процессах через стандартный `swarmctl`.
- trigger: Необходимость оптимизации затрат на облачные API и повышения приватности за счет использования Mac mini M1.

## Root Cause
- technical_cause: Отсутствие интеграции между новыми слоями "интеллекта" и основным CLI инструментом управления роем.
- process_cause: Переход от архитектуры v3.x к v4.0 потребовал консолидации разрозненных скриптов в единый пакет `agent-os`.

## Fix / Decision
- summary: 
    1. Перенес логику из `sandbox/tooling/` в производственный пакет `repos/packages/agent-os/src/agent_os/intelligence/`.
    2. Реализовал флаг `--genius` в `swarmctl run`, который объединяет:
       - Мониторинг здоровья локальных/облачных моделей (`ModelProber`).
       - Семантический поиск агента (`SemanticRouter`).
       - Инъекцию исторического опыта в промпт (`DNAInjector`).
       - Захват опыта с проверкой качества (`ExperienceBuffer`).
    3. Добавил поддержку `primary_model` в `UnifiedRouter` для корректной отработки алиасов.
- rejected_alternatives: Оставление логики в sandbox или использование жестко закодированных путей вместо `repo_root`.

## Verification
- commands: `python3 repos/packages/agent-os/scripts/swarmctl.py run "Создай простой README" --genius --complexity C1`
- expected_result: Выбор локальной модели `ollama/gemma2:2b`.
- actual_result: `primary_model: ollama/gemma2:2b`, логи подтверждают активацию Genius Mode и запись опыта в `wiki/_logs`.

## Policy / Routing Implications
- rules_affected: `configs/orchestrator/router.yaml` (новый приоритет C1/C2 для локальных моделей).
- skills_affected: Все навыки теперь поддерживают автоматическое накопление опыта через `ExperienceBuffer`.
- mcp_profile_affected: N/A
- model_routing_affected: Приоритет Mac mini M1 для Trivial/Simple задач.

## Follow-ups
- backlog_items: 
    1. Реализовать векторные эмбеддинги для `SemanticRouter` (Phase 3).
    2. Добавить юнит-тесты для `agent_os.intelligence`.
- priority: P1
