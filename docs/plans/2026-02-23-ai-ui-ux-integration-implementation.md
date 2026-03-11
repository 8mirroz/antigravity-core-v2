# Implementation Plan - Интеграция AI UI/UX Агентов (Stitch & MagicUI Synergy)

Цель: Максимально развить возможности Antigravity OS по генерации премиального UI/UX, объединив наши воркфлоу (например, `/genesis`, `ui-premium`) с нативными MCP-серверами (Stitch и MagicUI) для автоматизированной "design-to-code" верстки.

## User Review Required
> [!IMPORTANT]
> Требуется подтверждение выбора опции из отчета (docs/reports/2026-02-23-ai-ui-ux-agents-report.md). Этот план составлен для **Опции А (Native Synergy)**, так как она наиболее полно утилизирует существующие MCP сервера (Stitch, MagicUI) и соответствует правилу L0. Если вы предпочитаете интеграцию с Bolt.new/Lovable (Опция B) или создание собственного Swarm (Опция C), пожалуйста, сообщите, и я перепишу план.

> [!WARNING]
> Интеграция потребует изменения `ui-premium` скилла и, возможно, воркфлоу `/genesis`. Согласны ли вы на модификацию этих базовых компонентов?

## Proposed Changes

### Обновление документации и скиллов (UI Premium & Design System)

#### [MODIFY] `configs/rules/ENGINEERING_STANDARDS.md` (или создание нового паттерна)
- [ ] Добавить `Stitch MCP` как основной инструмент (T3/C3) для первичной генерации React-компонентов из текстовых описаний.
- [ ] Добавить регламент применения `MagicUI MCP` для внедрения микро-анимаций (meaningful motion) после базовой верстки.

#### [MODIFY] `.agent/skills/ui-premium/SKILL.md`
- [ ] Интегрировать команды и промпты для работы со `Stitch MCP` (`generate_screen_from_text`, `edit_screens`).
- [ ] Описать пайплайн: 1) Stitch (разметка) -> 2) Antigravity Design System (токены) -> 3) MagicUI (анимации).

### Создание нового Workflow: `/generate-ui` (или расширение `/genesis`)

#### [NEW] `repos/workflows/Antigravity-Workflow-System/.agent/workflows/generate-ui.md`
- [ ] Шаг 1: `concept-modeler` формирует data flows и сущности UI.
- [ ] Шаг 2: Агент вызывает `mcp_stitch_create_project`.
- [ ] Шаг 3: Агент вызывает `mcp_stitch_generate_screen_from_text` для каждого экрана (Home, Dashboard и т.д.).
- [ ] Шаг 4: Агент выгружает сгенерированный код (`mcp_stitch_get_screen`) и интегрирует его в Next.js проект (`~/projects/<id>`).
- [ ] Шаг 5: Вызов MagicUI MCP для обогащения компонентов (например, blur-fade, bento-grid).

## Verification Plan

### Automated Tests
- Проверка доступности MCP сервисов: выполнение `mcp_list_tools` для подтверждения подгрузки Stitch и MagicUI.
- Написание базового E2E теста (Playwright), если сгенерированные компоненты будут интегрированы в песочницу `~/sandbox/ui-test`.

### Manual Verification
- Развернуть тестовый проект (Next.js).
- Запустить команду генерации тестового экрана (например, "Login page with glassmorphism").
- Убедиться, что `Stitch` успешно генерирует экран, агент извлекает код, а страница рендерится в браузере с применением наших токенов CSS и анимациями MagicUI.
