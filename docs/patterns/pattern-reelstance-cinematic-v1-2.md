---
type: pattern
created: 2026-05-09
tier: quality
tags: [ui, typography, cinematic, nextjs, tailwind]
source_task: "Refinement of ReelStance Cinematic Design"
ralph_loop_iteration: 1
ralph_loop_score: 0.95
---

# Контекст
Задача заключалась в создании премиальной "кинематографической" дизайн-системы для ReelStance (Art Production Studio). Необходимо было уйти от стандартных шрифтов к более выразительным парам и настроить визуальную иерархию через веса и интервалы.

# Решение
Была реализована система "Midnight Media Holding v1.2", основанная на трех шрифтах:
1. **Display (Unbounded)**: Для заголовков и акцентов.
2. **Sans (Manrope)**: Для основного текста (выбор пал на Manrope из-за отличного рендеринга тонких начертаний 200/300).
3. **Mono (IBM Plex Mono)**: Для технических меток и HUD-элементов.

Также добавлены утилиты для "стеклянных" эффектов (`glass-premium`) и специфических текстовых стилей (`text-cinematic`).

# Паттерн (Код)

### Font Injection (Next.js layout.tsx)
```tsx
const displayFont = Unbounded({
  variable: "--font-display",
  subsets: ["latin", "cyrillic"],
  weight: ["200", "300", "400", "500", "700", "800"],
});

const sansFont = Manrope({
  variable: "--font-sans",
  subsets: ["latin", "cyrillic"],
  weight: ["200", "300", "400", "500", "600", "700", "800"],
});
```

### Global Styles (globals.css)
```css
:root {
  --midnight-bg: #050505;
  --midnight-accent-blue: #3B82F6;
  --midnight-accent-glow: rgba(59, 130, 246, 0.3);
}

.text-cinematic {
  letter-spacing: 0.2em;
  text-transform: uppercase;
  font-weight: 400;
  font-family: var(--font-mono), monospace;
  font-size: 0.7rem;
  color: var(--accent);
  text-shadow: 0 0 20px var(--midnight-accent-glow);
}

.glass-premium {
  background: rgba(10, 11, 30, 0.7);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.1);
}
```

# Антипаттерн
Использование веса `400` для основного текста в "темном" премиальном дизайне часто выглядит слишком тяжелым и "дешевым". Паттерн рекомендует использовать вес `300` (Light) для Manrope на темном фоне для достижения эффекта элегантности.
