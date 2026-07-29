# Lottie Agent Toolkit

Готовый слой инструментов для Codex, Hermes, Antigravity/Trae и проектных агентов.

## Целевая архитектура

Инструменты разделены на три уровня:

1. **Agent skills и policies** — общие правила выбора runtime, проверки и оптимизации.
2. **Shared CLI workspace** — инспекция, валидация, нормализация и упаковка `.json` → `.lottie`.
3. **Project runtime adapter** — только пакет, соответствующий целевой платформе.

Не нужно клонировать и собирать все репозитории LottieFiles в каждом проекте.

## Что устанавливается в общий toolkit

- `@lottiefiles/dotlottie-io` — чтение, создание и изменение `.lottie`.
- `@lottiefiles/relottie` и CLI — AST-процессор для анализа и управляемых трансформаций.
- Скрипты `doctor`, `inspect`, `validate`, `validate-tree`, `normalize`, `pack`.
- Skill `skills/lottie-pipeline/SKILL.md`.
- Capability registry и policy-файлы для оркестратора.
- GitHub Actions quality gate.

## Что устанавливается только в проект

| Цель | Пакет |
|---|---|
| Vanilla JS / canvas | `@lottiefiles/dotlottie-web` |
| React / Next.js | `@lottiefiles/dotlottie-react` |
| Vue 3 | `@lottiefiles/dotlottie-vue` |
| Svelte | `@lottiefiles/dotlottie-svelte` |
| SolidJS | `@lottiefiles/dotlottie-solid` |
| Web Component | `@lottiefiles/dotlottie-wc` |
| React Native | `@lottiefiles/dotlottie-react-native` |
| iOS | `LottieFiles/dotlottie-ios` через Swift Package Manager |
| Android | `com.lottiefiles:dotlottie-android` |
| Собственный native/FFI runtime | `dotlottie-rs`, только отдельным одобренным контуром |

## Важное ограничение Unity

В официальном наборе dotLottie нет готового Unity SDK. Поэтому политика по умолчанию:

1. WebGL/HTML overlay — `dotlottie-web`.
2. Native Unity UI — предварительно отрендеренный sprite sheet/video либо отдельно проверенный Unity-плагин.
3. Собственная интеграция через C API `dotlottie-rs` — только отдельная архитектурная задача с матрицей macOS/iOS/Android/Windows, тестами памяти и lifecycle.

Не подключайте `dotlottie-rs` напрямую в основной Unity-проект как обычную зависимость.

## Установка общего toolkit

```bash
cd lottie-agent-toolkit
chmod +x scripts/install_lottie_toolkit.sh
./scripts/install_lottie_toolkit.sh
```

Установщик:

- не использует `sudo`;
- не выполняет `curl | bash`;
- не ставит npm-пакеты глобально;
- на первом запуске создаёт lockfile;
- на следующих запусках использует frozen lockfile;
- при несовместимости Corepack использует временный закреплённый `pnpm` через
  `npm exec`, не меняя глобальную установку;
- запускает doctor.

## Команды

```bash
pnpm run doctor
pnpm run lottie:inspect -- path/to/animation.json
pnpm run lottie:inspect -- path/to/package.lottie
pnpm run lottie:validate -- path/to/animation.json
pnpm run lottie:validate-tree -- assets/lottie
pnpm run lottie:normalize -- input.json output.min.json
pnpm run lottie:pack -- input.json output.lottie animation-id
```

## Интеграция в Agent OS

Скопируйте:

```text
skills/lottie-pipeline/        → <agent-core>/skills/lottie-pipeline/
configs/lottie-tools.yaml      → <agent-core>/configs/tooling/
configs/lottie-policy.yaml     → <agent-core>/configs/policies/
AGENTS.lottie.md               → включить из корневого AGENTS.md
```

Пример включения:

```md
## Lottie / dotLottie
Следовать `AGENTS.lottie.md`.
Для задач motion design дополнительно загружать `skills/lottie-pipeline/SKILL.md`.
```

## Рекомендуемый workflow агента

```text
CLASSIFY
  → DETECT_TARGET
  → SELECT_RUNTIME
  → INSPECT_INPUT
  → VALIDATE
  → NORMALIZE_OR_PACKAGE
  → IMPLEMENT
  → RENDER_SMOKE_TEST
  → PERFORMANCE_BUDGET
  → REPORT
```

## Оптимизация

Приоритеты:

1. Предпочитать `.lottie` для production-доставки.
2. Не запускать агрессивные AST-трансформации без визуального diff.
3. Для нескольких web-анимаций применять worker/off-main-thread.
4. Предзагружать WASM до первого критического animation mount.
5. Не хардкодить URL WASM с версией, отличной от lockfile.
6. При большом количестве анимаций сравнивать Software/WebGL2/WebGPU на целевом устройстве.
7. Уважать `prefers-reduced-motion`.
8. Останавливать или freeze-анимации вне viewport.
9. В CI проверять JSON-структуру, budgets и целостность `.lottie`.
10. Любое уменьшение размера подтверждать render-diff и отсутствием потери assets/fonts/audio/state machines.

## Официальные skills для агентов

Дополнительно рекомендуется подключить после review и pinning:

- `LottieFiles/motion-design-skill` — motion direction, timing, easing и choreography;
- `LottieFiles/dotlottie-web/SKILL.md` — дополнительная web/React implementation reference.

Подробная политика находится в `OFFICIAL_SKILLS.md`.

## Что не использовать

- `@lottiefiles/lottie-player` — deprecated/archived; заменить на `@lottiefiles/dotlottie-wc`.
- `latest` CDN в production.
- Глобальные `npm -g` установки.
- Автоматическое изменение исходного файла без нового output и diff.
- Случайные relottie plugins без проверки происхождения и лицензии.
