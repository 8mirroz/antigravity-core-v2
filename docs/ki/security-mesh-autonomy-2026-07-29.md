# AetherForge Security Mesh: автономный запуск в рамках policy

## Назначение

Security Mesh позволяет агентам самим выбирать scanner по фазе задачи, но не
превращает Agent OS в неограниченный pentest-инструмент. Источник правил:
`configs/security/security-mesh.json`; исполнитель: `agent_os.security_mesh`.

## Когда использовать

| Фаза | Когда агент запускает | Инструменты | Условие |
|---|---|---|---|
| `static_pr` | PR, изменение зависимостей, config/MCP-кода, release precheck | Gitleaks, Semgrep, OSV-Scanner, Trivy | Автономно, offline/read-only |
| `staging_api` | После deploy в разрешённый staging | Nuclei | Только approved ticket и зарегистрированный target |
| `ai_red_team` | Изменение Hermes/MCP/tool policy или AI gateway | Garak, PyRIT | Approved ticket, synthetic data, test endpoint |
| `authorized_pentest` | Release exercise или подтверждение серьёзного finding | Strix, Burp MCP | Approved ticket, isolated VM и human supervision |

## Команды для агента

```bash
# Безопасно получить план: scanner IDs, scope и необходимость approval.
cd /Users/user/antigravity-core
uv run --project repos/packages/agent-os python -m agent_os.security_mesh \
  plan --target antigravity-core --phase static_pr

# Запустить доступный offline baseline. Отсутствующий scanner или offline DB
# приведёт к явной ошибке, а не к пропуску проверки.
uv run --project repos/packages/agent-os python -m agent_os.security_mesh \
  run --target antigravity-core --phase static_pr --run-id security-<uuid>
```

Агент обязан сначала вызвать `plan`. Для dynamic phase оператор сначала создаёт
и утверждает approval ticket; одного произвольного идентификатора недостаточно.

## Запрещено

- добавлять target URL, allowlist, scanner executable или исключение из policy
  силами агента;
- передавать секреты, production data или customer data в Garak/PyRIT;
- запускать Strix/Burp без человека, isolated environment и approval;
- интерпретировать отсутствие бинарника, базы или evidence как успешный scan.

## Доказательства

Каждый run должен оставить trace с target, phase, scanner ID, status и run ID.
Полный evidence ledger и CI SARIF — следующий этап Mesh; текущий executor не
делает вид, что уже предоставляет tamper-proof evidence storage.
