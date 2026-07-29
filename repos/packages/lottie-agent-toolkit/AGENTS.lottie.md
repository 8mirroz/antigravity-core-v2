# Lottie / dotLottie Agent Rules

## Scope

Эти правила обязательны для задач, связанных с Lottie JSON, `.lottie`, motion UI, player integration, оптимизацией и конвертацией.

## Source of truth

1. Проектный manifest и требования платформы.
2. Этот файл.
3. `skills/lottie-pipeline/SKILL.md`.
4. Официальная документация и репозитории LottieFiles.
5. Сторонние плагины только после отдельной проверки.

## Mandatory workflow

1. Определить target: web, React, Vue, Svelte, Solid, Web Component, React Native, iOS, Android, Unity или custom native.
2. Не устанавливать все runtimes одновременно.
3. Выполнить `lottie:inspect`.
4. Выполнить `lottie:validate`.
5. Сохранить исходник неизменным.
6. Записывать преобразования только в новый файл, если пользователь явно не разрешил in-place.
7. После изменения выполнить повторную валидацию и render smoke test.
8. Зафиксировать размер до/после, ошибки, предупреждения и выбранный runtime.

## Runtime routing

- Vanilla/canvas/performance-critical web → `@lottiefiles/dotlottie-web`.
- React/Next.js → `@lottiefiles/dotlottie-react`.
- Vue 3 → `@lottiefiles/dotlottie-vue`.
- Svelte → `@lottiefiles/dotlottie-svelte`.
- SolidJS → `@lottiefiles/dotlottie-solid`.
- Framework-agnostic HTML → `@lottiefiles/dotlottie-wc`.
- React Native → `@lottiefiles/dotlottie-react-native`.
- iOS → `dotlottie-ios`.
- Android → `dotlottie-android`.
- Unity → asset-pipeline mode by default; native FFI denied until separately approved.
- Custom engine → `dotlottie-rs` only in isolated sandbox and pinned release.

## Security

- State-machine URL opening must require user interaction and an allowlist.
- Не разрешать animation data открывать произвольные URL.
- Не загружать непроверенные remote assets в release build.
- Не читать секреты и `.env`.
- Не выполнять `sudo`, `curl | bash`, глобальную установку npm-пакетов.
- Сторонние relottie plugins классифицировать как `UNKNOWN` до review.
- Не включать password/encryption keys для `.lottie` в репозиторий.

## Performance

- Для нескольких сложных web-анимаций использовать worker.
- Для одной простой анимации не создавать отдельный worker без измерений.
- Respect `prefers-reduced-motion`.
- Freeze/pause offscreen.
- Ограничивать DPR там, где это не ухудшает визуальное качество.
- Не выбирать WebGPU только по наличию API: сначала benchmark и fallback.
- Не использовать бесконечные декоративные loops без product requirement.

## Quality gates

Release блокируется при:

- невалидном JSON;
- отсутствии обязательных Lottie-полей;
- повреждённом `.lottie` manifest;
- отсутствующей initial animation при заявленном autoplay;
- потерянных assets/fonts/audio;
- state machine, открывающей URL без allowlist;
- нарушении budgets;
- визуальном diff выше проектного порога;
- падении player smoke test.

## Report format

```text
Target:
Runtime:
Input:
Output:
Size before/after:
Validation:
Warnings:
Render smoke:
Performance:
Files changed:
Rollback:
```
