# Orchestration Graph — Frontend/UI/UX Agent OS

Этот граф описывает пофазный жизненный цикл создания интерфейсов автономными агентами.

```mermaid
graph TD
    P0[Phase 0: Intake] --> P1[Phase 1: Repository Discovery]
    P1 --> P2[Phase 2: Design System Read]
    P2 --> P3[Phase 3: Figma / Brief Analysis]
    P3 --> P4[Phase 4: UI Architecture Plan]
    P4 --> P5[Phase 5: Component Selection]
    P5 --> P6[Phase 6: Implementation]
    P6 --> P7[Phase 7: Storybook Isolation]
    P7 --> P8[Phase 8: Visual QA]
    P8 --> P9[Phase 9: A11y & Performance]
    P9 --> P10[Phase 10: Report & Safe Merge]
```

## Фазы жизненного цикла

### Phase 0 — Intake
- Первичный разбор запроса пользователя, классификация сложности (C1-C5) и требований к дизайну.

### Phase 1 — Repository Discovery
- Поиск существующих компонентов в проекте (shadcn, custom), проверка версий зависимостей.

### Phase 2 — Design System Read
- Чтение канонического `DESIGN.md` и `brand-tokens.json` для сбора ограничений цветовой палитры и сеток.

### Phase 3 — Figma / Brief Analysis
- Чтение контекста макетов из Figma MCP, сопоставление с токенами и выявление расхождений.

### Phase 4 — UI Architecture Plan
- Создание плана размещения компонентов, структуры данных, планов отзывчивости (responsive) и анимации.

### Phase 5 — Component Selection
- Выбор готовых компонентов, импорт shadcn/ui или генерация вариантов через 21st.dev Magic MCP.

### Phase 6 — Implementation
- Непосредственное написание кода на Next.js, React 19, TypeScript и Tailwind CSS v4 с использованием только дизайн-токенов.

### Phase 7 — Storybook Isolation
- Создание изолированных историй Storybook для тестирования компонента вне основного окружения.

### Phase 8 — Visual QA
- Запуск рендеринга и визуальное QA-тестирование с помощью скриншотов Playwright для разных разрешений экрана.

### Phase 9 — Accessibility + Performance
- Анализ a11y контраста, проверка навигации клавиатурой, замер перформанс-метрик.

### Phase 10 — Report + Safe Merge
- Формирование отчета по ревью, слияние изменений в основную ветку при успешном прохождении всех гейтов.
