# Engineering Standards

## 1. Core Principles
- **Functional Core, Imperative Shell**: Keep business logic pure.
- **SOLID**: Dependency Inversion is mandatory for all services.
- **Type Safety**: No `any` (TS) or untyped args (Python).
- **Colocation**: Keep related things close (styles, tests, component).

## 2. Naming Conventions
| Context | Case | Example |
|---|---|---|
| **Files** | kebab-case | `user-profile.tsx`, `auth-service.ts` |
| **Classes** | PascalCase | `UserProfile`, `AuthService` |
| **Variables** | camelCase | `userProfile`, `authService` |
| **Python** | snake_case | `user_profile.py`, `get_user_data` |
| **React Components** | PascalCase | `SubmitButton.tsx` |
| **Constants** | UPPER_CASE | `MAX_RETRY_COUNT` |

## 3. Technology Stack Specifics

### Frontend (React 19+)
- Use **Functional Components** with Hooks.
- Prefer **Zustand** or **Jotai** for state (avoid Redux unless legacy).
- Use **Tailwind CSS** for styling (utility-first).
- **Strict Mode** enabled.

### Backend (Python)
- **FastAPI** for web services.
- **aiogram 3.x** for Telegram bots (Router pattern).
- **Pydantic v2** for data validation.
- **Pytest** for testing.

### Telegram Mini Apps
- **SDK 7.0+** required.
- Initialize `WebApp.ready()` immediately.
- Use `themeParams` for CSS variables.

## 4. Documentation
- **JSDoc/Docstrings** for all public interfaces.
- **README.md** in every root module.
- **ADR** required for architectural changes.
