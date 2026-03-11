# Antigravity Core

Монорепозиторий агентной OS-платформы: маршрутизация моделей, MCP-серверы, workflow engine, память агентов и дизайн-система. Все агенты координируются через единый `router.yaml` с 5-тирной системой (C1–C5), 7 YAML-контрактов ролей и сжатые промпт-шаблоны.

## Quick Start

```bash
# 1. Прочитайте правила workspace
cat configs/rules/WORKSPACE_STANDARD.md

# 2. Запустите quality checks
bash scripts/run_quality_checks.sh

# 3. Создайте агента — см. onboarding guide
open docs/AGENT_ONBOARDING.md
```

## Архитектура

```mermaid
graph LR
    subgraph Configs
        R[router.yaml v4.1]
        RC[role_contracts/ ×7]
        CG[completion_gates.yaml]
    end

    subgraph Agent OS
        UR[UnifiedRouter]
        MEM[BM25 Memory]
        TPL[Compressed Templates T1-T7]
    end

    subgraph MCP Servers
        FS[File Server]
        MS[Memory Server]
        SS[Search Server]
    end

    subgraph Workflows
        WF[31 workflow files]
    end

    R --> UR
    RC --> UR
    UR --> MCP Servers
    UR --> Workflows
    MEM --> UR
    TPL --> UR
```

## Структура директорий

```
antigravity-core/
├── configs/                    # Конфигурации и правила
│   ├── orchestrator/           # router.yaml, models.yaml, role_contracts/
│   ├── rules/                  # WORKSPACE_STANDARD, AGENT_ONLY
│   └── tooling/                # MCP profiles, model providers
├── repos/                      # Production-ready проекты
│   ├── packages/agent-os/      # Runtime агентной OS
│   ├── packages/design-system/ # Дизайн-система
│   ├── mcp/servers/            # MCP-серверы
│   └── workflows/              # Workflow система
├── .agent/                     # Агентные конфигурации
│   ├── templates/compressed/   # Сжатые шаблоны T1-T7
│   ├── memory/                 # BM25-indexed память
│   └── workflows/              # 31 workflow файл
├── docs/                       # Документация
│   ├── adr/                    # Architecture Decision Records
│   ├── ki/                     # Knowledge Items
│   └── guides/                 # Руководства
├── scripts/                    # CI и quality scripts
├── sandbox/                    # Прототипирование
├── templates/                  # Стартер-киты
└── audit/                      # Отчёты аудита
```

## Документация

- **[Agent Onboarding Guide](docs/AGENT_ONBOARDING.md)** — как работать с агентной системой
- **[Architecture Decision Records](docs/adr/)** — ADR-001 через ADR-005
- **[Transformation Metrics](docs/adr/TRANSFORMATION_METRICS.md)** — метрики 10-фазной трансформации
- **[Knowledge Items](docs/ki/)** — накопленные знания
- **[Workspace Standard](configs/rules/WORKSPACE_STANDARD.md)** — правила структуры

## Правила

Перед началом работы обязательно прочитайте:
1. `configs/rules/WORKSPACE_STANDARD.md`
2. `configs/rules/AGENT_ONLY.md`
