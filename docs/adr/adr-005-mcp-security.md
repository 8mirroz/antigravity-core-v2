# ADR-005: Безопасность MCP-серверов — rate limiting, аудит, валидация

## Статус
Accepted

## Контекст (Context)
Аудит безопасности (Phase 02) выявил 4 уязвимости в MCP-серверах:

| ID | Уязвимость | CVSS |
|----|-----------|------|
| SEC-001 | Path traversal в file-операциях | 9.1 |
| SEC-002 | Отсутствие rate limiting | 7.5 |
| SEC-003 | Нет audit logging | 6.8 |
| SEC-004 | Insufficient input validation | 5.0 |

SEC-001 с CVSS 9.1 — критическая: позволяла агенту читать/писать файлы за пределами разрешённой директории через `../` sequences.

## Решение (Decision)
Комплексное усиление безопасности MCP-серверов:

1. **Path validation** (SEC-001): Каноникализация путей + проверка prefix match с разрешённой директорией. Запрет `..`, symbolic links за пределами sandbox.
2. **Rate limiting** (SEC-002): Token bucket алгоритм, лимиты per-agent per-endpoint.
3. **Audit logging** (SEC-003): Все операции логируются с timestamp, agent_id, operation, path, result.
4. **Input validation** (SEC-004): JSON Schema валидация входных параметров, whitelist разрешённых типов файлов.

Снижение Security Risk Score: 7.3/10 → ~2.0/10 (-73%).

## Последствия (Consequences)
1. **Положительные**:
   - Все 4 уязвимости закрыты
   - Security Risk Score снижен на 73%
   - Audit trail для forensics и debugging
   - Rate limiting предотвращает abuse
2. **Отрицательные** (компромиссы):
   - Минимальный overhead на каждый MCP-вызов (path validation + logging)
   - Audit logs требуют ротации при длительной работе
3. **Риски**:
   - Новые MCP-серверы могут быть добавлены без security review — рекомендуется чеклист в onboarding guide

## Альтернативы (Alternatives Considered)
1. **Sandbox через Docker/containers** — отвергнуто: избыточно для текущего масштаба, добавляет сложность deployment.
2. **OS-level sandboxing (seccomp/AppArmor)** — отвергнуто: не кросс-платформенно (macOS development), сложность настройки.
3. **Патчить только SEC-001** (критическую) — отвергнуто: оставляет attack surface, лучше закрыть все 4 за одну итерацию.
