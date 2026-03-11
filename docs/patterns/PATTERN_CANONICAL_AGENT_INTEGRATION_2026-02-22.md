# PATTERN: Canonical Agent Integration Workflow

**Date**: 2026-02-22
**Status**: Stable

## Goal
Обеспечить 100% консистентность при добавлении нового контекстного агента в систему Antigravity.

## Workflow Checklist

### 1. Context File Placement
- Путь: `configs/rules/<AGENT_NAME>.md` (НИКОГДА не класть в корень).
- Содержание: Описание специализации, доступные инструменты, промпт-аддендум.

### 2. Provider Sync (`model_providers.json`)
- Добавить модель в `aliases`.
- Продублировать в `gateway_models` и `direct_models` соответствующего тира (обычно `free` или `quality`).

### 3. Routing Sync (`model_routing.json`)
- Добавить секцию в `agent_context`.
- Проверить `notes` в заголовке файла.

### 4. Router Activation (`model_router.yaml`)
- Добавить агент в `agent_context`.
- Убедиться, что `enabled: true`.

### 5. Governance (`RULES.md`)
- Добавить файл в список обязательного чтения для всех новых сессий.

## Verification Command
```bash
grep -r "<AGENT_NAME>.md" configs/ tooling/ .agent/config/
```
Все совпадения должны указывать на каноничный путь.
