# 🛸 Отчет по Workflows системы Antigravity OS

Этот отчет содержит описание всех доступных ворклоу (workflows), их назначение, условия использования и ожидаемые результаты. Система ворклоу структурирована для обеспечения полного цикла разработки: от идеи до эксплуатации.

## 📁 1. Жизненный цикл проекта (Project Genesis)
Эти ворклоу используются на этапе инициализации и планирования новых функций или целых систем.

| Workflow | Описание | Когда использовать | Основной результат |
| :--- | :--- | :--- | :--- |
| **[/genesis](file:///Users/user/antigravity-core/.agent/workflows/genesis.md)** | Фундаментальный процесс создания проекта. Переводит идеи в PRD и архитектуру. | Старт нового проекта или крупный рефакторинг. | `genesis/vN/` (PRD, Arch, ADR) |
| **[/blueprint](file:///Users/user/antigravity-core/.agent/workflows/blueprint.md)** | Декомпозиция архитектуры в список задач (WBS). | После `/genesis` для планирования реализации. | `genesis/vN/05_TASKS.md` |
| **[/design-system](file:///Users/user/antigravity-core/.agent/workflows/design-system.md)** | Детальное проектирование UI-компонентов, схем БД и API. | Перед началом написания кода конкретной системы. | Тех-дизайн в `genesis/vN/04_SYSTEM_DESIGN/` |
| **[/project-bootstrap-guided](file:///Users/user/antigravity-core/.agent/workflows/project-bootstrap-guided.md)** | Пошаговое развертывание проекта на базе шаблонов. | Быстрый старт типичных проектов (Admin baseline и др.). | Готовая структура проекта и базовый код. |

## 🚀 2. Исполнение и Роутинг (Execution & Routing)
Механизмы выбора исполнителя (модели) и контроля качества выполнения задач.

| Workflow | Описание | Когда использовать | Ключевая особенность |
| :--- | :--- | :--- | :--- |
| **[/multi-agent-routing](file:///Users/user/antigravity-core/.agent/workflows/multi-agent-routing.md)** | Адаптивный выбор AI-моделей на основе сложности задачи (C1-C5). | Основной вход в любую задачу по модификации кода. | Экономия ресурсов (Free-first подход). |
| **[/ralph-loop](file:///Users/user/antigravity-core/.agent/workflows/ralph-loop.md)** | Цикл бесконечного улучшения через N итераций с выбором лучшего решения. | Сложные задачи (C3-C5), требующие высокого качества. | Итеративный скоринг и ротация моделей. |
| **[/polyglot-autoevo-routing](file:///Users/user/antigravity-core/.agent/workflows/polyglot-autoevo-routing.md)** | Оптимизация для многоязычных проектов и кросс-агентских передач. | Проекты на нескольких языках (напр. Python + JS). | Самообучающаяся память по языковым стекам. |
| **[/swarm-plan](file:///Users/user/antigravity-core/.agent/workflows/swarm-plan.md)** / **[/swarm-review](file:///Users/user/antigravity-core/.agent/workflows/swarm-review.md)** | Планирование и ревью силами "роя" специализированных агентов. | Критически важные изменения и сложные интеграции. | Разделение ролей Архитектор/Инженер/Ревьюер. |
| **[/change](file:///Users/user/antigravity-core/.agent/workflows/change.md)** | Протокол для внесения мелких правок (tweaks). | Изменение существующих задач без создания новых фич. | Запрещает бесконтрольное расширение области работ. |

## 🧠 3. Исследование и Стратегия (Research & Strategy)
Инструменты для анализа рисков, изучения технологий и глубокого проектирования.

| Workflow | Описание | Когда использовать | Результат |
| :--- | :--- | :--- | :--- |
| **[/explore](file:///Users/user/antigravity-core/.agent/workflows/explore.md)** | Глубокое исследование проблем через "Search Outward + Diverge Inward". | Технические исследования, выбор решений, брейншторм. | Отчет с Action Recommendations. |
| **[/scout](file:///Users/user/antigravity-core/.agent/workflows/scout.md)** | Техническая разведка состояния репозитория (Git forensics + Hotspots). | Вход в legacy-проект или перед масштабными правками. | `genesis/vN/00_RISK_REPORT.md` |
| **[/challenge](file:///Users/user/antigravity-core/.agent/workflows/challenge.md)** | Системный вызов (челлендж) архитектурным решениям. | Проверка архитектуры на прочность перед реализацией. | `genesis/vN/07_CHALLENGE_REPORT.md` |
| **[/task-blueprint-selection](file:///Users/user/antigravity-core/.agent/workflows/task-blueprint-selection.md)** | Подбор оптимального стэка и правил под конкретный тип задачи. | Старт специфических задач (напр. MiniApps, Scraping). | Оптимизированный контекст для агентов. |

## 🛠 4. Здоровье системы и Автоматизация (System Health & Ops)
Вспомогательные процессы для поддержки целостности и обучения системы.

| Workflow | Описание | Сфера применения |
| :--- | :--- | :--- |
| **[/error-healing](file:///Users/user/antigravity-core/.agent/workflows/error-healing.md)** | Протокол автоматического исправления ошибок CI/CD или Runtime. | Восстановление работоспособности после сбоев. |
| **[/self-learning-retro](file:///Users/user/antigravity-core/.agent/workflows/self-learning-retro.md)** | Сбор опыта после завершения задачи (Retrospective). | Накопление базы знаний в `docs/ki/`. |
| **[/build-memory-capture](file:///Users/user/antigravity-core/.agent/workflows/build-memory-capture.md)** | Сохранение успешных конфигураций сборки и настроек. | Ускорение последующих сборок и деплоев. |
| **[/drift-validator](file:///Users/user/antigravity-core/.agent/workflows/drift-validator.md)** | Проверка целостности правил, скиллов и MCP-профилей. | Предотвращение деградации конфигурации системы. |
| **[/repo-memory-refresh](file:///Users/user/antigravity-core/.agent/workflows/repo-memory-refresh.md)** | Обновление каталога памяти репозитория и алиасов. | Ускорение навигации агентов по проекту. |
| **[/craft](file:///Users/user/antigravity-core/.agent/workflows/craft.md)** | Создание новых высококачественных ворклоу, скиллов и промптов. | Расширение возможностей самой системы Antigravity. |

---

> [!TIP]
> **Как пользоваться?**
> Вызовите ворклоу через слеш-команду (например, `/genesis`) в начале сообщения, чтобы активировать соответствующий режим работы агента.
