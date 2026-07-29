# 🛠️ Antigravity Tech Standards (L3 Law)

**Status:** Canonical (v2.0)  
**Scope:** Engineering quality, technology stack, and security.  
**Hierarchy:** L3 (Supporting standards).

---

## 1. Antigravity Design DNA

All user-facing interfaces must WOW the user and feel premium.

| Attribute | Standard |
|---|---|
| **Theme** | Dark mode by default (vibrant accents). |
| **Aesthetics** | Glassmorphism, layered depth, subtle gradients. |
| **Typography** | Inter, Roboto, or Outfit (Google Fonts). Clear hierarchy. |
| **Motion** | Fluid micro-animations for hover, focus, and state changes. |
| **Styling** | **Vanilla CSS** is preferred for flexibility. Use Tailwind ONLY if explicitly requested. |

---

## 2. Technology Stack

### Frontend (Modern Web)
- **Core:** HTML5 + ESNext.
- **Frameworks:** React 19+ (Next.js or Vite).
- **State:** Zustand or Jotai (Avoid Redux).
- **Enforcement:** No `any` types, Functional components with Hooks.

### Backend & Logic
- **Python:** 3.12+ (Type hints mandatory).
- **Frameworks:** FastAPI (Web), aiogram 3.x (Bots).
- **Validation:** Pydantic v2 or Zod.
- **Tests:** Pytest for logic, Puppeteer/Browser-MCP for UIs.

### Node.js TypeScript & ESM (v22.6.0+)
При использовании нативного запуска TypeScript скриптов с флагом `--experimental-strip-types` или ESM модулей:
1. **Замена `__dirname`**: Используйте `fileURLToPath` из библиотеки `url`:
   ```typescript
   import { fileURLToPath } from 'url';
   const __dirname = path.dirname(fileURLToPath(import.meta.url));
   ```
2. **Проверка запуска CLI**: Не используйте `require.main === module`. Заменяйте его на проверку аргументов процесса:
   ```typescript
   const isRunningAsCli = process.argv[1] && (
     process.argv[1].endsWith('script_name.ts') || 
     process.argv[1].endsWith('script_name.js')
   );
   ```
3. **Изоляция Vitest в Worktree**: При настройке тестов во избежание сканирования всего воркспейса (содержащего другие репозитории) всегда явно указывайте поле `include` в `vite.config.ts` / `vitest.config.ts`:
   ```typescript
   test: {
     include: ['tests/unit/**/*.test.ts'],
   }
   ```
4. **Строгие линты и неиспользуемые импорты**: При `"noUnusedLocals": true` в `tsconfig.json` шаблоны кода должны быть полностью очищены от неиспользуемых импортов (например, `import React from 'react'`), чтобы сборка в CI не ломалась.

---

## 3. Security & Safety

1. **Secrets:** No hardcoded keys. Use environment variables defined in `.env`.
2. **Validation:** All external inputs MUST be sanitized and validated.
3. **Data:** Minimize PII; sanitize logs; encrypt sensitive data at rest.
4. **Auth:** JWT (Short-lived) + httpOnly cookies for sessions.

---

## 4. Naming Conventions

- **Files:** `kebab-case` (e.g. `main-layout.tsx`).
- **React Components / Classes:** `PascalCase` (e.g. `AuthCard`).
- **Variables / Functions:** `camelCase`.
- **Constants:** `UPPER_SNAKE_CASE`.
- **Projects:** `lowercase-kebab-slug`.

---

## 5. ✅ Definition of Done (DoD)

A task/project is **NOT DONE** until these gates pass:

- [ ] **Code:** Runs without errors, imports resolve, lint passes.
- [ ] **Docs:** `README.md` exists with purpose, setup, and run instructions.
- [ ] **Safety:** `.env.example` provided (no real secrets committed).
- [ ] **Validation:** Minimal happy-path test script exists.
- [ ] **Knowledge:** Learned lessons summarized in `docs/ki/`.

---

**Last Updated:** 2026-04-13  
**Governance:** Antigravity Principal Auditor
