# Hugging Face Skills Pack (Optional External Pack)

Источник (vendor repo): `repos/skills/huggingface-skills`  
Upstream: `https://github.com/huggingface/skills`  
Pinned commit: `c1cd47139f401b8615d8ed8e7be7555f1312c179`  
License: `Apache-2.0`

Назначение: выборочно подключать Hugging Face / ML skills без расширения default active set.

## Skills (copy/paste paths into `configs/skills/ACTIVE_SKILLS.md`)

- `repos/skills/huggingface-skills/skills/hugging-face-cli`
- `repos/skills/huggingface-skills/skills/hugging-face-datasets`
- `repos/skills/huggingface-skills/skills/hugging-face-evaluation`
- `repos/skills/huggingface-skills/skills/hugging-face-jobs`
- `repos/skills/huggingface-skills/skills/hugging-face-model-trainer`
- `repos/skills/huggingface-skills/skills/hugging-face-paper-publisher`
- `repos/skills/huggingface-skills/skills/hugging-face-tool-builder`
- `repos/skills/huggingface-skills/skills/hugging-face-trackio`

## Временная активация (рекомендуемый поток)

1. Добавьте только нужные пути из списка выше в `configs/skills/ACTIVE_SKILLS.md`.
2. Опубликуйте active set:
   `python3 repos/packages/agent-os/scripts/swarmctl.py publish-skills`
3. Проверьте целостность:
   `python3 repos/packages/agent-os/scripts/swarmctl.py doctor`
4. После завершения задачи удалите временно добавленные HF paths из `configs/skills/ACTIVE_SKILLS.md`.
5. Повторно выполните `publish-skills`, чтобы вернуть минимальный active set.

Примечание: по умолчанию HF skills **не** добавляются в `configs/skills/ACTIVE_SKILLS.md`.
