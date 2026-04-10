# WORKFLOW_STANDARD

Минимальный стандарт исполнения работ в Antigravity.

## Иерархия workflow
1. Governance (обязательные правила): `configs/rules/*`
2. Маршрутизация задач: `configs/rules/TASK_ROUTING.md`
3. Исполнение: план → реализация → проверка → promotion
4. Документация: `docs/ki/` (поведение) + `docs/adr/` (архитектура)

## Модель переключения
Класс задачи → модель:
1. Архитектура/системный дизайн → сильная reasoning модель
2. Рутинный код/шаблоны → легкая модель
3. Рефакторинг/сложные правки → качественная модель

Правило: C4/C5 всегда reasoning; C1/C2 всегда light; C3 refactor → quality.

## Стандарты именования
1. Проекты: `lowercase-kebab-case`
2. Документы: `TITLE_YYYY-MM-DD.md`
3. Гайды/стандарты: стабильные имена без даты
3. Ветки: `type/short-slug` (feat/fix/chore/docs)
4. Конфиги: `.env.example` обязателен, секреты только в `.env`

## Унифицированная структура шаблонов
Минимальный каркас для любого шаблона:
```
<template>/
├── README.md
├── .env.example
├── src/
├── tests/        (если есть логика)
├── scripts/      (optional)
└── docs/         (optional)
```
