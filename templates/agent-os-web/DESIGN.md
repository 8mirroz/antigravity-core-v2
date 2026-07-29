# Design DNA: Agent-OS Web Applications

Этот документ содержит спецификации дизайн-системы, используемой при генерации интерфейсов Dyad.

## Принципы дизайна

1. **Ultra-Premium Visuals**: Чистые шрифты, тонкие скругления, глубокие размытия (`backdrop-filter: blur`), элегантный темный режим.
2. **Высокая плотность информации (Density: Compact/Comfortable)**: Минимизация пустого пространства на внутренних дашбордах администрирования.
3. **Responsive**: Использование гибких CSS-сеток, контейнерных запросов и адаптивной разметки для корректного отображения на мобильных (390px) и десктопах (1440px+).

## Дизайн-токены (Базовые)

### Цвета (Dark Mode First)
- **Background**: HSL 224 71% 4% (`#020817`)
- **Card**: HSL 224 71% 7% (`#030d25`)
- **Primary**: HSL 263.4 70% 50.4% (`#7c3aed`)
- **Secondary**: HSL 215 27.9% 16.9% (`#1e293b`)
- **Foreground**: HSL 210 20% 98% (`#f8fafc`)
- **Muted-Foreground**: HSL 215.4 16.3% 56.9% (`#64748b`)
- **Border**: HSL 216 34% 17% (`#1e293b`)

### Типографика
- **Font-Family**: Inter, system-ui, sans-serif
- **Scale**:
  - H1: `2.25rem` / `line-height: 2.5rem` / Semibold
  - H2: `1.5rem` / `line-height: 2rem` / Semibold
  - Body: `0.875rem` / `line-height: 1.25rem` / Regular
  - Caption: `0.75rem` / `line-height: 1rem` / Light

### Скругления (Radius)
- **Small**: `0.25rem` (4px) — инпуты, бейджи
- **Medium**: `0.5rem` (8px) — кнопки, выпадающие списки
- **Large**: `0.75rem` (12px) — карточки, модальные окна
