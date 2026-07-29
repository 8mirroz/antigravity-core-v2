# Antigravity Repo Doctor

Диагностический инструмент для автоматизированного контроля гигиены и соответствия репозитория политике управления.

## Использование

Для запуска выполните:
```bash
make repo-doctor
```

Или напрямую через Python:
```bash
cd repos/packages/agent-os && uv run python ../../../scripts/maintenance/repo_doctor.py
```

## Проверки (Checkers)

1. **Root Hygiene**: Проверяет корень репозитория на наличие посторонних файлов. Разрешены только те файлы, которые явно указаны в `configs/governance/repository_policy.yaml`.
2. **Shim Integrity**: Убеждается, что файлы `AGENTS.md`, `RULES.md` и др. в корне являются «шимами» (ссылками) на канонические версии в `configs/agents/`.
3. **Path Normalization**: Проверяет, что все новые файлы и папки в `docs/` используют `kebab-case`. Игнорирует `README.md` и скрытые файлы.
4. **Agent Config Integrity**: Проверяет наличие всех канонических файлов инструкций в `configs/agents/`.
5. **Docs/Scripts Separation**: Блокирует нахождение исполняемых скриптов (`.sh`, `.py`, `.js`) внутри директории `docs/`.

## Политика (Governance)

Все правила и списки разрешенных файлов хранятся в:
`configs/governance/repository_policy.yaml`

Если вам нужно добавить новый файл в корень, изменить lifecycle-класс или обновить external graph, синхронизируйте:

- `configs/governance/repository_policy.yaml`
- `configs/governance/repo_inventory_manifest.yaml`

## Интерпретация результатов

- **PATH_HYGIENE**: Имя файла или папки не соответствует стандарту `kebab-case`. Рекомендуется переименовать, используя строчные буквы и дефисы.
- **ROOT_HYGIENE**: В корне обнаружен файл, не входящий в список разрешенных. Его следует переместить в соответствующую директорию (`scripts/`, `docs/`, `migration/` и т.д.) или добавить в исключения политики.
- **SHIM_INTEGRITY**: Критическая ошибка. Root-файл был перезаписан и больше не ссылается на канонический конфиг.
