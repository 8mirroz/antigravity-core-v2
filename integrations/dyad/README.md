# Dyad App Studio Integration

Этот модуль интегрирует локальный визуальный конструктор **Dyad** в экосистему **Agent-OS** в качестве специализированного воркера интерфейсов.

## Архитектура

Интеграция состоит из четырех основных компонентов:

1. **AppSpecCompiler** — валидирует текстовые требования и компилирует их в строго структурированный манифест `APP_SPEC.yaml`.
2. **Git Worktree Manager** — изолирует разработку Dyad в отдельных рабочих деревьях Git (`.worktrees/`), защищая основную ветку и продакшн от небезопасных изменений.
3. **Agent-OS MCP server (`agent-os-app-studio`)** — предоставляет Dyad контекстно-зависимый доступ к спецификациям, макетам и безопасным командам через stdio-протокол.
4. **Шаблон `agent-os-web`** — базовый каркас проекта для быстрой сборки UI с предустановленным type safety, линтингом и тестами.

```
       Product Idea / Task
                │
                ▼
      Agent-OS Orchestrator
                │
         AppSpecCompiler
                │
       APP_SPEC.yaml + DESIGN.md
                │
                ▼
       Git Isolation (Worktree)
                │
                ▼
              Dyad
    (UI Generation & Prototyping)
                │
                ▼
       Automated Quality Gates
      (Lint, Typecheck, Tests,
       Playwright, Visual QA)
                │
                ▼
         Codex Hardening
     (Refactoring & Edge Cases)
                │
                ▼
          Human Approval
```

## Структура директории

```
integrations/dyad/
├── README.md
├── adapter/
│   ├── project_adapter.ts
│   ├── git_adapter.ts
│   └── preview_adapter.ts
├── mcp/
│   ├── server.ts
│   └── policies/
│       └── permissions.yaml
├── schemas/
│   ├── app-spec.schema.json
│   ├── design-spec.schema.json
│   └── review-result.schema.json
└── security/
    ├── SECURITY_RULES.md
    └── dependency-allowlist.yaml
```

## Быстрый старт

### Шаг 1. Инициализация спецификации
Скомпилируйте описание задачи в манифест проекта:
```bash
npx ts-node integrations/dyad/adapter/project_adapter.ts compile --prompt "Создать панель управления агентами"
```

### Шаг 2. Создание изолированного окружения
Создайте изолированный Git worktree для новой фичи:
```bash
npx ts-node integrations/dyad/adapter/git_adapter.ts create feature/agent-control-panel
```

### Шаг 3. Запуск MCP-сервера для Dyad
MCP-сервер запускается с помощью Node.js:
```bash
node integrations/dyad/mcp/dist/server.js
```
Добавьте этот сервер в настройки плагинов Dyad (раздел Plugins в приложении Dyad).
