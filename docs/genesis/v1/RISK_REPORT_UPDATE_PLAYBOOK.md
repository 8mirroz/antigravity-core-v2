# Risk Report Update Playbook (RISK_REPORT v1)

## Purpose
Обеспечить воспроизводимое обновление `00_RISK_REPORT.md` с доказуемостью и прозрачной историей изменений.

## Update Model
- Baseline snapshot фиксируется один раз и **не переписывается**.
- Все последующие изменения вносятся только в `Delta Log` и (при необходимости) в `Risk Register` с обновлением `last_updated`.

## Cadence
- Рекомендовано: weekly.
- Дополнительно: при значимых изменениях архитектуры, routing, MCP контрактов или безопасности.

## Update Steps
1. Собрать факты
- Обновить evidence-команды и проверить результаты.
- Добавить новые evidence IDs, если появились новые источники.

2. Обновить Risk Register
- Добавить/изменить риск, статус, mitigation, acceptance_check.
- Обновить `last_updated` на дату изменения.

3. Обновить Evidence & Reasoning
- Для каждого затронутого риска обновить `Observed Facts`, `Inference`, `Confidence`.

4. Обновить Status Summary
- Пересчитать counts по статусам.

5. Добавить запись в Delta Log
- Указать дату, список рисков, тип изменения (`new/update/close/reopen`), причину, evidence_refs.

## Evidence Rules
- Каждый риск обязан иметь минимум 2 evidence IDs.
- Evidence должны быть воспроизводимыми командами или прямыми путями к файлам.
- Если evidence недоступны, фиксируйте это в `Open Questions / Data Gaps`.

## Checklist (Ready to Publish)
- [ ] Все обязательные секции присутствуют.
- [ ] Risk Register заполнен, все поля валидны.
- [ ] Evidence Index содержит уникальные `E-XXX`.
- [ ] Для каждого риска минимум 2 evidence refs.
- [ ] `Delta Log` содержит запись об изменениях.
- [ ] RU-формат текста соблюден (команды/идентификаторы EN).

## Validation
- Локальная проверка:
  - `python3 scripts/validation/check_risk_report.py genesis/v1/00_RISK_REPORT.md`
