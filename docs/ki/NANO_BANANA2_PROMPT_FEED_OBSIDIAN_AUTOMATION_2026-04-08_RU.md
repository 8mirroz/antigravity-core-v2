# Nano Banana 2 Prompt Feed -> Obsidian Automation

Дата: 2026-04-08
Статус: implemented-v1
Источник: https://docs.google.com/spreadsheets/d/1x-uVoOlq2_LnDJiX1qxN8FEMAfQ28qhT5a6PxpgUSXA/edit?usp=sharing
Связано: [[2026-obsidian-integration-plan]], [[P-DESIGN-VAULT-BRIDGE]]

## Короткий вывод

Таблицу надо использовать не как набор raw prompt'ов для прямой подстановки, а как внешний корпус успешных visual-prompt кейсов. Самый сильный вариант для глобальной системы: автоматически импортировать строки в Obsidian как проверяемые case notes, извлекать из них reusable prompt-patterns и отдавать агентам через hybrid retrieval только дистиллированные паттерны с provenance, safety flags и метриками качества.

## Что в таблице

Лист `External` содержит коллекцию кейсов для `Nano Banana 2` со схемой:

| Поле | Смысл для системы |
|---|---|
| `tweetId` | стабильный внешний id кейса |
| `twitterUrl` | provenance / источник |
| `prompt` | raw visual prompt: text или JSON |
| `prompt_type` | формат: `text` или `json` |
| `model` | модель, в выборке `Nano Banana 2` |
| `coverUrl` | главный визуальный результат |
| `imageUrls` | дополнительные визуальные результаты / варианты |

Наблюдаемые успешные группы кейсов:

| Группа | Что извлекать | Куда применять |
|---|---|---|
| Structured JSON prompts | `subject`, `scene`, `camera`, `lighting`, `constraints`, `negative_prompt` | генерация стабильных prompt IR для image/video задач |
| Cinematic portraits | camera/lens, pose, expression, wardrobe, location, color grade | UI hero visuals, avatars, campaign images |
| Product/editorial shots | material, shadows, label placement, premium lighting | e-commerce, landing pages, brand boards |
| Infographics/blueprints | layout, labels, orthographic views, readable text constraints | explainers, product breakdowns, docs visuals |
| Image-to-image identity/reference prompts | preservation rules, composition lock, hand/face constraints | controlled edits, before/after workflows |
| Environmental composition | top-down aerial, golden hour, wet road reflections, panorama, city/countryside | reusable composition presets |

## Рекомендованная архитектура

```
Google Sheet External
  -> read-only importer
  -> prompt_case_ir
  -> Obsidian vault
     -> knowledge/prompt-cases/nano-banana-2/
     -> memory/patterns/
     -> projects/antigravity-core/visual-prompt-lab.md
  -> hybrid retrieval
  -> agent prompt composer
  -> generation result + human/metric score
  -> pattern promotion / quarantine
```

Принцип: raw source остается cold knowledge, в runtime идут только безопасные, дедуплицированные и обобщенные паттерны.

## Obsidian layout

Добавить в vault:

```
knowledge/prompt-cases/nano-banana-2/
  index.md
  cases/
    2026-04-08-row-0004-osimhen-gear-breakdown.md
    2026-04-08-row-0005-technical-blueprint.md
  taxonomies/
    camera.md
    lighting.md
    composition.md
    negative-prompts.md
memory/patterns/
  P-VISUAL-PROMPT-STRUCTURED-JSON.md
  P-VISUAL-PROMPT-PREMIUM-PRODUCT.md
  P-VISUAL-PROMPT-TECHNICAL-BLUEPRINT.md
  P-VISUAL-PROMPT-REFERENCE-LOCK.md
projects/antigravity-core/
  visual-prompt-lab.md
```

## Case note schema

```yaml
---
type: prompt-case
source: google-sheet
source_sheet: Nano Banana 2 Prompts / External
source_row: 4
tweet_id: "2027433653165228056"
source_url: "https://x.com/craftian_keskin/status/2027433653165228056"
model: Nano Banana 2
prompt_type: json
domains: [visual-generation, sports-editorial, product-breakdown]
facets: [vertical-split, premium-lighting, product-layout, smartphone-photo]
safety_status: review_required
reuse_status: raw_case
quality_score: null
dedup_hash: null
created_at: 2026-04-08
---
```

Тело заметки:

1. `Intent`: одна строка, что делает кейс.
2. `Reusable pattern`: обобщенный паттерн без копирования чужого prompt дословно.
3. `Prompt anatomy`: subject, layout, camera, lighting, constraints, negative prompt.
4. `Provenance`: ссылка на строку/пост/изображения.
5. `Safety notes`: что нельзя использовать автоматически.
6. `Links`: `[[P-VISUAL-PROMPT-...]]`, `[[camera]]`, `[[lighting]]`.

## Prompt case IR

Нормализовать каждую строку в промежуточный объект:

```json
{
  "id": "sheet:nano-banana-2:row-0004",
  "source_url": "https://x.com/...",
  "model": "Nano Banana 2",
  "prompt_type": "json",
  "intent": "premium sports gear breakdown poster",
  "domains": ["visual-generation", "sports-editorial"],
  "facets": {
    "composition": ["vertical split", "left product stack", "right action photo"],
    "camera": ["smartphone photo"],
    "lighting": ["soft studio", "stadium natural"],
    "constraints": ["no harsh shadows", "natural realism"]
  },
  "assets": {
    "cover_url": "https://pbs.twimg.com/...",
    "image_urls": ["https://pbs.twimg.com/..."]
  },
  "safety": {
    "status": "review_required",
    "reasons": ["external_source", "identity_or_likeness_possible"]
  },
  "reuse": {
    "raw_allowed": false,
    "pattern_allowed": true
  }
}
```

## Автоматическая логика использования

### 1. Ingest

Триггер: manual или weekly sync.

1. Прочитать `External!A:G`.
2. Пропустить строки без `tweetId`, `prompt`, `model`.
3. Посчитать `dedup_hash = sha256(model + prompt + coverUrl)`.
4. Если заметка с таким hash уже есть в vault, обновить только `last_seen_at`.
5. Если `prompt_type=json`, распарсить JSON; если невалиден, сохранить raw text и поставить `parse_status: failed`.
6. Создать case note в `knowledge/prompt-cases/nano-banana-2/cases/`.

### 2. Classify

Классифицировать по фасетам:

| Facet | Примеры значений |
|---|---|
| `composition` | vertical split, top-down, full-body, close-up, panorama, orthographic blueprint |
| `lighting` | golden hour, studio softbox, neon rim, overcast, candlelight, backlight |
| `camera` | 28mm wide, 35mm, 50mm, 85mm portrait, drone/top-down, iPhone/DSLR |
| `domain` | product, fashion, sports, travel, recipe, technical, character, documentary |
| `control` | identity lock, reference preserve, negative prompt, readable text, no watermark |
| `risk` | likeness, celebrity, sexualized styling, brand logo, unsafe minor ambiguity, copyright-sensitive source |

### 3. Distill

Для каждой группы >= 3 похожих кейсов создать или обновить pattern note:

```
memory/patterns/P-VISUAL-PROMPT-{SLUG}.md
```

Promotion criteria:

| Уровень | Условие |
|---|---|
| `raw_case` | строка импортирована, но не проверена |
| `candidate_pattern` | есть 3+ похожих кейса или повторяемая структура |
| `validated_pattern` | успешно применено в 3+ внутренних задачах |
| `gold_pattern` | есть метрики качества, воспроизводимость и безопасный rewrite template |
| `quarantined` | рискованный кейс: likeness/celebrity/sexualized/non-consensual/брендовый конфликт |

### 4. Retrieve

Перед задачами `T5 research`, `ui-design`, `visual-generation`, `e-commerce`, `landing-page`:

1. Сформировать query из задачи: domain + style + constraints.
2. Искать сначала `memory/patterns/` с `validated_pattern`.
3. Если результатов мало, расширить на `knowledge/prompt-cases/...` только как inspiration, не как raw prompt.
4. Возвращать агенту compact packet:

```yaml
visual_prompt_context:
  recommended_patterns:
    - P-VISUAL-PROMPT-PREMIUM-PRODUCT
    - P-VISUAL-PROMPT-TECHNICAL-BLUEPRINT
  avoid:
    - copy_raw_external_prompt
    - use_identity_lock_without_user_reference
  provenance:
    - sheet:nano-banana-2:row-0005
```

### 5. Compose

Prompt composer должен собирать новый prompt из модулей:

```yaml
intent: "{what user wants}"
subject: "{user-owned subject or generic subject}"
composition: "{retrieved composition preset}"
camera: "{lens/angle/framing}"
lighting: "{retrieved lighting preset}"
materials: "{domain-specific texture/material rules}"
constraints:
  - no watermark
  - no text unless explicitly required
  - preserve user-provided identity only when user supplied the reference
negative_prompt:
  - deformed hands
  - distorted anatomy
  - low resolution
safety:
  - do not recreate private person or celebrity likeness from external source
```

### 6. Learn

После генерации:

1. Сохранить result note в `memory/sessions/` с ссылкой на примененный pattern.
2. Если пользователь оценил результат как хороший, инкрементировать `success_count`.
3. Если был rollback/плохой результат, записать `failure_mode`.
4. При `success_count >= 3` и отсутствии safety incidents поднять `candidate_pattern` до `validated_pattern`.

## Полезные кейсы из таблицы

| Case | Почему полезен | Как использовать |
|---|---|---|
| Sports gear breakdown poster | Сильная композиция: split layout, product stack, action photo, premium shadows | `P-VISUAL-PROMPT-PRODUCT-BREAKDOWN` для sports/e-commerce карточек |
| Technical blueprint prompt | Минимальный, параметризуемый prompt для orthographic schematic | `P-VISUAL-PROMPT-TECHNICAL-BLUEPRINT` для product spec visuals |
| Product cosmetics smoke/floral shot | Хороший материал/свет/цветовой контроль | premium product hero, packaging moodboard |
| Museum evolution glass cases | Переиспользуемый template с `[TOPIC]` и `[N_LAYERS]` | explainer/education carousel |
| Recipe infographic | Layout + readable labels + cozy illustration | food/recipe content, knowledge cards |
| Top-down lotus fashion aerial | Геометрия, палитра, drone composition | high-end campaign composition preset |
| Subway editorial portrait | Сильный JSON с scene/lighting/camera/constraints | cinematic portrait template после safety review |

## Safety policy

Запрещено автоматически:

1. Копировать raw prompt из внешней таблицы в пользовательскую генерацию.
2. Генерировать likeness конкретного человека из чужого поста без явного права/референса пользователя.
3. Продвигать sexualized/celebrity/brand-logo-heavy кейсы в `validated_pattern` без ручного review.
4. Использовать `Identity Lock`, `preserve face`, `do not change my face` для внешних людей; это разрешено только для user-supplied reference.
5. Сохранять внешние изображения локально без необходимости; достаточно URL + provenance.

## Минимальная реализация без риска

1. Read-only importer добавлен: `scripts/import_visual_prompt_cases.py`.
2. Importer пишет только Markdown case notes в vault и не меняет `router.yaml`.
3. Importer создает Dataview-friendly index `knowledge/prompt-cases/nano-banana-2/index.md`.
4. Raw prompt не сохраняется по умолчанию; нужен явный флаг `--include-raw-prompt`.
5. Pattern note добавлен: `templates/obsidian-vault/memory/patterns/P-VISUAL-PROMPT-TECHNICAL-BLUEPRINT.md`.
6. Template vault теперь включает `knowledge/prompt-cases/nano-banana-2/index.md`.
7. Добавлены базовые pattern notes: `P-VISUAL-PROMPT-STRUCTURED-JSON`, `P-VISUAL-PROMPT-PREMIUM-PRODUCT`, `P-VISUAL-PROMPT-TECHNICAL-BLUEPRINT`.
8. Включить retrieval только после 20-30 импортированных и размеченных кейсов.

Команда:

```bash
python3 scripts/import_visual_prompt_cases.py \
  --vault "$VAULT_PATH" \
  --limit 30
```

Offline/test режим через CSV export:

```bash
python3 scripts/import_visual_prompt_cases.py \
  --csv-path /path/to/nano-banana-2.csv \
  --vault "$VAULT_PATH" \
  --limit 30
```

## Acceptance criteria

1. Таблица импортируется как Obsidian knowledge, а не как runtime prompt injection.
2. Каждый кейс имеет provenance, dedup hash, safety status и reusable summary.
3. Retrieval возвращает patterns first, raw cases only as fallback.
4. Паттерн становится `validated_pattern` только после внутренней успешной проверки.
5. Risky prompts остаются `quarantined` или `review_required`.
