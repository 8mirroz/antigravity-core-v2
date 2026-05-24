# 🎨 Design DNA — Premium by Default

All user-facing output must adhere to these principles:

```yaml
design_principles:
  premium_first:
    - No generic UI components without customization
    - No default color schemes
    - No placeholder visuals

  modern_aesthetics:
    - Dark mode by default
    - Glassmorphism, depth, layered gradients
    - Smooth micro-interactions (hover, focus, transitions)

  typography:
    preferred: [Inter, Outfit, Roboto]
    hierarchy: Clear, deliberate, consistent
    legibility: Non-negotiable

  motion:
    - Subtle, meaningful animations
    - Purposeful state transitions
    - No gratuitous motion
```

**Rule:** If it looks like a tutorial template, it's wrong.

---

## 🚀 Frontend/UI/UX Agent OS Integration
Для автоматизированной сборки, валидации и оценки качества премиальных интерфейсов используется [Frontend/UI/UX Agent OS](../agents/frontend-ui-agent-os.md) и её Ultra Prompt. Агенты обязаны строго следовать пофазному графу оркестрации и проверять верстку по 6 гейтам качества.
