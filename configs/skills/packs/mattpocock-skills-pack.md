# mattpocock/skills Pack

Источник: `https://github.com/mattpocock/skills`  
Лицензия: MIT  
Интегрировано: 7 скиллов из 14 доступных (релевантные для нашего стека)

## Интегрированные скиллы

| Скилл | Task Type | Complexity | Назначение |
|-------|-----------|-----------|-----------|
| `write-a-prd` | T4, T5 | C3–C5 | PRD через интервью + GitHub issue |
| `prd-to-plan` | T4 | C3–C5 | PRD → фазовый план (tracer bullet) |
| `grill-me` | T4, T5 | C3–C5 | Стресс-тест плана через интервью |
| `design-an-interface` | T3, T4 | C3–C5 | Параллельные варианты API/модуля |
| `triage-issue` | T2 | C2–C4 | Диагностика бага + GitHub issue + TDD план |
| `git-guardrails` | T1 | C1–C2 | Хуки блокировки опасных git команд |
| `ubiquitous-language` | T5 | C3–C5 | DDD глоссарий из разговора |

## Пропущенные скиллы (не релевантны)

- `migrate-to-shoehorn` — специфично для total-typescript
- `scaffold-exercises` — для образовательных курсов
- `setup-pre-commit` — покрыто `git-guardrails` + существующими конфигами
- `edit-article` — вне scope
- `obsidian-vault` — покрыто нашим obsidian-memory скиллом
- `write-a-skill` — покрыто нашим `writing-skills` скиллом
- `improve-codebase-architecture` — покрыто `subagent-driven-development`

## Рекомендуемые цепочки

```
ubiquitous-language → write-a-prd → grill-me → prd-to-plan → executing-plans
design-an-interface → grill-me → write-a-prd
triage-issue → test-driven-development → verification-before-completion
git-guardrails → finishing-a-development-branch
```
