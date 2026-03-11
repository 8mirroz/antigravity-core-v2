# Hugging Face Skills Integration (Antigravity Core)

Дата: 2026-02-23  
Статус: implemented (vendor-pack, optional activation)

## Что интегрировано и зачем

В систему добавлен внешний vendor skill-pack `huggingface/skills`, чтобы использовать
готовые Hugging Face / ML skills (Hub, Datasets, Jobs, Evaluation, TRL training, Trackio)
без расширения базового active set по умолчанию.

Подход:
- хранение как vendor repo в `repos/skills/huggingface-skills`;
- pin на конкретный commit upstream;
- выборочная активация через `configs/skills/ACTIVE_SKILLS.md`;
- совместимость с текущим `publish-skills` без формата-адаптера.

## Vendor Source

- Upstream: `https://github.com/huggingface/skills`
- Local path: `repos/skills/huggingface-skills`
- Pinned commit: `c1cd47139f401b8615d8ed8e7be7555f1312c179`
- Commit info: `c1cd471` (2026-02-20) `Feat/cursor plugin (#47)`
- License: `Apache-2.0`

## Доступные HF skills (8)

1. `hugging-face-cli` — операции с Hugging Face Hub через `hf` CLI
2. `hugging-face-datasets` — создание/управление datasets на Hub
3. `hugging-face-evaluation` — eval tables / model card evaluation workflows
4. `hugging-face-jobs` — запуск compute jobs на HF infrastructure
5. `hugging-face-model-trainer` — TRL fine-tuning (SFT/DPO/GRPO и т.д.) на HF Jobs
6. `hugging-face-paper-publisher` — публикация/связывание research papers на Hub
7. `hugging-face-tool-builder` — reusable scripts для Hugging Face API workflows
8. `hugging-face-trackio` — tracking/visualization экспериментов через Trackio

## Где лежит optional pack список

- `configs/skills/packs/huggingface-skills-pack.md`

Файл содержит готовые пути для copy/paste в `configs/skills/ACTIVE_SKILLS.md`.

## Prerequisites / Env Setup

Минимальные требования для корректной работы HF skills:

- Установить `hf` CLI (пакет `huggingface_hub`):
  - `python3 -m pip install --upgrade huggingface_hub`
- Установить токен в окружение:
  - добавить `HF_TOKEN=` в `.env` (есть в `.env.example`)
  - или экспортировать в shell: `export HF_TOKEN=...`
- Альтернатива токену: интерактивный логин:
  - `hf auth login`

Примечание: без `HF_TOKEN` часть запросов будет rate-limited, а write-операции на Hub будут недоступны.

## Как временно активировать 1+ HF skills

1. Откройте `configs/skills/packs/huggingface-skills-pack.md`.
2. Скопируйте только нужные path entries в `configs/skills/ACTIVE_SKILLS.md`.
3. Опубликуйте active set:
   `python3 repos/packages/agent-os/scripts/swarmctl.py publish-skills`
4. Проверьте health:
   `python3 repos/packages/agent-os/scripts/swarmctl.py doctor`
5. После завершения задачи удалите временные HF paths из `configs/skills/ACTIVE_SKILLS.md`.
6. Повторите `publish-skills`, чтобы вернуть компактный active set.

Важно: HF skills intentionally не входят в default active set.

## Проверка system health

- Doctor:
  `python3 repos/packages/agent-os/scripts/swarmctl.py doctor`
- Skills drift validator:
  `python3 repos/packages/agent-os/scripts/skill_drift_validator.py --json`

Ожидаемое поведение:
- HF refs в `configs/rules/TASK_ROUTING.md` считаются known external skills.
- Они не должны попадать в `routing_refs_unknown`, даже если не опубликованы в `.agent/skills`.
- Непубликованные external skills допустимы как `warn` (optional activation model).

## Routing / Trigger Mapping

HF / ML trigger hints добавлены в `configs/rules/TASK_ROUTING.md` как cross-cutting mapping
с пометкой "optional external pack; requires activation".

## Обновление upstream (manual pin bump)

1. Перейти в vendor repo:
   `git -C repos/skills/huggingface-skills fetch --all --tags`
2. Выбрать новый commit/tag для pin.
3. Переключить vendor repo на новый commit:
   `git -C repos/skills/huggingface-skills checkout <new-commit>`
4. Обновить pin в:
   - `configs/skills/packs/huggingface-skills-pack.md`
   - `docs/guides/HUGGINGFACE_SKILLS_INTEGRATION_2026-02-23.md`
5. Прогнать проверки:
   - `python3 repos/packages/agent-os/scripts/swarmctl.py doctor`
   - `python3 repos/packages/agent-os/scripts/skill_drift_validator.py --json`
   - `python3 repos/packages/agent-os/scripts/repo_memory_catalog.py refresh --sync-memory`

## Repo Catalog / Aliases

- Path alias (deterministic): `r/sk/huggingface-skills`
- Compact alias: `sk:hsk`

Проверка резолва:
- `python3 repos/packages/agent-os/scripts/repo_memory_catalog.py resolve --alias sk:hsk`
- `python3 repos/packages/agent-os/scripts/repo_memory_catalog.py resolve --alias r/sk/huggingface-skills`

## Ограничения текущего прохода

- Без live smoke тестов с Hugging Face аккаунтом / HF Jobs
- Без форка/редактирования upstream skill content
