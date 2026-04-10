---
type: morning-briefing
generated: "{{DATE}}"
source: zera
---

# Доброе утро, милый ☀️

## Вчера
{{#sessions_yesterday}}
- {{title}}: {{summary}}
{{/sessions_yesterday}}
{{^sessions_yesterday}}
- Нет завершённых сессий
{{/sessions_yesterday}}

## Сегодня в фокусе
{{#active_tasks}}
- [ ] {{task}} ({{tier}}/{{type}})
{{/active_tasks}}

## Заметила
{{#patterns}}
- {{pattern}}
{{/patterns}}

## Настроение и ритм
{{#rhythm_notes}}
- {{note}}
{{/rhythm_notes}}

## Предложение
{{#suggestion}}
{{suggestion}}
{{/suggestion}}

---
С чего начнём? 💫
