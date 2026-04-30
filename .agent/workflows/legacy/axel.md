---
description: "Axel hybrid workflow: сначала /neo-style планирование, затем автоматический запуск инструмента ag-auto"
---

# /axel

## Цель
Гибридный режим выполнения:
1) Сначала архитектурное/плановое решение (consilium style).
2) Затем автоматический запуск `ag-auto` без ручной оркестрации отдельных команд.

## Вход
- TaskSpec (`task-spec.json`) или inline JSON.
- Опционально сигналы исполнения (`build_failed`, `tests_failed_twice`, и т.д.).

## Шаги
1. Выполнить planning-phase по `multi-agent-routing-v3-free-first.md`.
2. Зафиксировать/уточнить `TaskSpec` (валидный контракт `TaskSpecV1`).
3. Запустить авто-инструмент:
```bash
./ag-auto --task-spec task-spec.json
```
4. Если есть сигналы ошибок, перезапустить с сигналами/счётчиками:
```bash
./ag-auto --task-spec task-spec.json --signals "build_failed,tests_failed_twice" --attempts-worker 2 --attempts-specialist 0
```
5. Проверить JSON output: `route`, `design` (для T6), `escalation`, memory snapshots `eggent:*`.

## Ожидаемый результат
- Получен детерминированный route.
- Для UI/T6 применён design contour guard.
- Рассчитан next-hop эскалации.
- Снимки состояния записаны в память.

## Быстрые команды
- Валидация профиля:
```bash
python3 repos/packages/agent-os/scripts/swarmctl.py eggent-validate
```
- Запуск с альтернативным паком:
```bash
./ag-auto --task-spec task-spec.json --pack-root /abs/path/to/antigravity_eggent_pack
```
