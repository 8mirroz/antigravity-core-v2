# 📝 Реестр Архитектурных Решений (Architectural Decision Records Index) 🏛️🎯

Этот реестр является каноническим индексом всех архитектурных решений (ADR), принятых в ходе эволюции платформы **Antigravity Core**. Любые фундаментальные изменения обязаны фиксироваться новой записью ADR в директории `docs/adr/`.

---

## 📊 Список Активных Решений (ADRs)

| Индекс | Заголовок решения | Статус | Дата принятия | Описание решения |
| :--- | :--- | :--- | :--- | :--- |
| **[[ADR-001]](file:///Users/user/antigravity-core/docs/adr/adr-001-routing-consolidation.md)** | Консолидация маршрутизации моделей | 🟢 Accepted | 2026-02-16 | Объединение 3 разрозненных конфигураций роутинга в единый центральный `router.yaml`. |
| **[[ADR-002]](file:///Users/user/antigravity-core/docs/adr/adr-002-bm25-over-hnsw.md)** | BM25 вместо HNSW для памяти | 🟢 Accepted | 2026-02-17 | Выбор локального алгоритма BM25 вместо тяжелых векторных баз данных для RAM-оптимизации. |
| **[[ADR-003]](file:///Users/user/antigravity-core/docs/adr/adr-003-yaml-role-contracts.md)** | Статические YAML-контракты ролей | 🟢 Accepted | 2026-02-18 | Формализация прав доступа и зон ответственности 7 ролей агентов в декларативных YAML-файлах. |
| **[[ADR-004]](file:///Users/user/antigravity-core/docs/adr/adr-004-prompt-compression.md)** | Сжатие системных промптов | 🟢 Accepted | 2026-02-19 | Оптимизация размера контекста и шаблонизация промптов для экономии токенов и ускорения инференса. |
| **[[ADR-005]](file:///Users/user/antigravity-core/docs/adr/adr-005-mcp-security.md)** | Безопасность и изоляция серверов MCP | 🟢 Accepted | 2026-02-20 | Введение строгого контроля прав доступа, ограничений файловой системы и валидации путей для MCP. |
| **[[ADR-006]](file:///Users/user/antigravity-core/docs/adr/adr-006-claw-code-integration.md)** | Интеграция с Claw Code | 🟢 Accepted | 2026-02-21 | Подключение локальных пре-коммит хуков и регламентов для бесшовного слияния кода и автопроверок. |
| **[[ADR-007]](file:///Users/user/antigravity-core/docs/adr/adr-007-subagent-runtime-parity.md)** | Parent/Child Subagent Runtime Parity | 🟡 Proposed | 2026-07-26 | Фиксирует разрыв между текущими handoff/policy слоями и полноценным runtime делегации; вводит target contract для child tasks, capability filtering, worktree isolation и resumable sessions. |
| **[[ADR-008]](file:///Users/user/antigravity-core/docs/adr/adr-008-two-layer-client-design-dna.md)** | Двухслойная Client Design DNA | 🟢 Accepted | 2026-07-29 | Введение двухслойного контура (baseline + decisions) для клиентских проектов и CLI `agds-dna`. |
| **[[ADR-009]](file:///Users/user/antigravity-core/docs/adr/adr-009-read-only-research-gateway.md)** | Read-Only Research Gateway | 🟢 Accepted | 2026-07-29 | Scrapling доступен только через внутренний policy-enforced MCP gateway; DeerFlow остаётся выключенным staging provider. |
| **[[ADR-010]](file:///Users/user/antigravity-core/docs/adr/adr-010-security-mesh-autonomy.md)** | Ограниченная автономность Security Mesh | 🟢 Accepted | 2026-07-29 | Автономные offline baseline scans через зарегистрированные targets; dynamic/pentest проверки остаются за approval и human supervision. |
| **[[ADR-Agent-OS]](file:///Users/user/antigravity-core/docs/adr/adr-agent-os-v2-2026-02-16.md)** | Переход на Agent OS v2 Runtime | 🟢 Accepted | 2026-02-16 | Фундаментальное решение по переходу на слоеную структуру запуска, инвентаризацию навыков и воркфлоу. |

---

## 📝 Шаблон и Правила Создания ADR
При создании нового решения скопируйте базовый файл шаблона **[adr-template.md](file:///Users/user/antigravity-core/docs/adr/adr-template.md)**.

**Каждое новое решение обязано:**
1. Получить уникальный возрастающий порядковый номер (`adr-008-...`).
2. Иметь имя файла в нижнем регистре с дефисами (lowercase-hyphenated).
3. Быть занесено в текущий реестр `adr-index.md` с описанием компромиссов (trade-offs) и рисков.
