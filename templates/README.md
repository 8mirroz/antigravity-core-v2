# Templates — Antigravity Core v5

**Production-ready starter kits** + **Design System v3.0** + **Obsidian Knowledge Bridge**.

Все шаблоны — production-ready, minimal, opinionated. Каждый имеет `README.md`, `.env.example`, и следует правилам **Sandbox First**.

---

## 📦 Catalog

| Template | Stack | Time | Complexity |
|----------|-------|------|------------|
| [`nextjs/`](nextjs/) | Next.js 14 App Router + Tailwind + TypeScript | ~5 min | C3 |
| [`python-fastapi/`](python-fastapi/) | FastAPI + SQLAlchemy + Pydantic v2 | ~3 min | C3 |
| [`telegram-bot/`](telegram-bot/) | aiogram 3.x + pydantic-settings | ~2 min | C3 |
| [`cli-tool/`](cli-tool/) | Node.js + Commander + TypeScript | ~3 min | C2 |
| [`agent-skill/`](agent-skill/) | YAML + Markdown skill protocol | ~5 min | C2 |
| [`astro-static/`](astro-static/) | Astro + MDX + TypeScript | ~5 min | C3 |
| [`design/`](design/) | CSS tokens v3.0 + Tailwind preset + Components + Hooks | — | C1 |
| [`adaptation/`](adaptation/) | Session bootstrap + Pattern library + Readiness | — | — |
| [`obsidian-vault/`](obsidian-vault/) | Vault structure + Obsidian configs + MCP bridge | — | C2 |

---

## 🧬 Best Practice Bundles

Каждый шаблон включает **набор лучших решений** из кодовой базы. Ниже — матрица источников.

### Design System Bundle (`design/`)

Собран из лучших production-решений:

| Компонент | Источник | Паттерн |
|-----------|----------|---------|
| CSS tokens v3.0 | `templates/design/base-theme.css` | Dark-first, 3 темы, 80+ переменных |
| Glass utilities | `repos/memfree/frontend/styles/globals.css` | Glassmorphism + liquid glass |
| Aurora gradients | `repos/packages/design-system/data/styles.csv` | 5-color aurora, mesh backgrounds |
| CVA Components | `repos/memfree/frontend/components/ui/button.tsx` | CVA + forwardRef + asChild |
| Compound Cards | `repos/memfree/frontend/components/ui/card.tsx` | Header/Title/Content/Footer pattern |
| Hooks library | `repos/memfree/frontend/hooks/` | useMediaQuery, useLocalStorage, useTheme |
| Tailwind preset | `templates/design/tailwind.theme.preset.ts` | 13 keyframe animations, token mapping |
| Token generator | `repos/packages/design-system/src/antigravity_design_system/` | Python CLI → CSS/TS/JSON |

### Obsidian Knowledge Bundle (`obsidian-vault/`)

Собран из архитектурных решений и MCP конфигураций:

| Компонент | Источник | Паттерн |
|-----------|----------|---------|
| Vault structure | `docs/plans/2026-obsidian-integration-plan.md` | memory/knowledge/projects layout |
| MCP bridge | `configs/tooling/mcp_profiles.json` | obsidian-disk, obsidian-semantic, obsidian-memory |
| Sync script | `scripts/sync_vault.sh` | rsync + fswatch mode |
| Write policy | `configs/tooling/memory_write_policy.yaml` | Dedup, wikilinks, frontmatter schema |
| Hybrid retrieval | `configs/orchestrator/router.yaml` | BM25 0.4 + Semantic 0.6 |
| Memory taxonomy | `configs/tooling/skill_store.yaml` | HOT/WARM/COLD 3-layer architecture |
| Canvas graphs | `repos/skills/awesome-claude-code/` | Knowledge graph visualization patterns |

### Next.js Bundle (`nextjs/`)

| Компонент | Источник | Паттерн |
|-----------|----------|---------|
| CVA Button | `repos/memfree/frontend/components/ui/button.tsx` | 10 variants, loading state, asChild |
| Compound Card | `repos/memfree/frontend/components/ui/card.tsx` | Header/Title/Description/Footer |
| Form system | `repos/memfree/frontend/components/ui/form.tsx` | Auto ARIA, aria-invalid wiring |
| Dialog/Sheet | `repos/memfree/frontend/components/ui/dialog.tsx` | Radix animate-in/out with zoom+slide |
| Responsive layout | `repos/memfree/frontend/components/layout/site-header.tsx` | 2→5 col grid shift |
| Zustand store | `repos/memfree/frontend/lib/store/local-store.ts` | Persist + selector stores |
| Model registry | `repos/memfree/frontend/lib/llm/model.ts` | `as const` type-safe config |

---

## 🏗️ Architecture: Design System × Obsidian

Связка дизайн-системы с Obsidian vault — это **замкнутый цикл эволюции**:

```
┌─────────────────────────────────────────────────────────────────┐
│                    Design System Engine                          │
│  repos/packages/design-system/                                   │
│  BM25 search → 10 domains × 13 stacks → UI_TOKENS_CACHE         │
└──────────┬──────────────────────────────────┬───────────────────┘
           │                                  │
     generate tokens                   search patterns
           │                                  │
           ▼                                  ▼
┌──────────────────────┐          ┌──────────────────────────┐
│  templates/design/   │          │  Obsidian Vault          │
│  base-theme.css v3.0 │◄────────►│  ~/antigravity-vault/     │
│  utilities.css       │  sync    │  knowledge/design/        │
│  components.ts       │          │  memory/patterns/         │
│  hooks.ts            │          │  memory/decisions/        │
│  token_generator.py  │          │  memory/sessions/         │
└──────────────────────┘          └──────────┬───────────────┘
                                             │
                                      write-back (MCP)
                                             │
                                             ▼
                              ┌──────────────────────────────┐
                              │  Agent Memory (BM25 + Hybrid) │
                              │  .agent/memory/memory.jsonl   │
                              │  .agent/memory/build-library/  │
                              │  .agent/skills/design-*        │
                              └──────────────────────────────┘
```

### Evolution Cycle

1. **Design → Vault**: Agent генерирует дизайн-систему → MASTER.md сохраняется в vault `knowledge/design/`
2. **Vault → Agent**: Agent делает semantic search → находит лучшие паттерны → применяет к новой задаче
3. **Agent → Vault**: После C3+ задачи → write-back выводов в `memory/sessions/` с `[[wikilinks]]`.
4. **Self-Evolution Loop**: При обнаружении ошибок маршрутизации система запускает `Skill Evolution Loop`, автоматически оптимизируя триггеры навыков для повышения точности выбора.
5. **Vault → Design System**: Паттерны из vault → enrich CSV data → улучшают BM25 retrieval.

---

## 🚀 Quick Start

### 1. Design System

```bash
# Скопировать в проект
cp -r templates/design/ my-project/design/

# Установить зависимости
npm install class-variance-authority clsx tailwind-merge @radix-ui/react-slot

# Импортировать в app root
# import "../design/base-theme.css"
# import "../design/utilities.css"

# Сгенерировать кастомные токены
python3 templates/design/scripts/token_generator.py generate \
  --style glassmorphism --output custom-tokens.css
```

### 2. Obsidian Vault

```bash
# Создать vault
bash scripts/setup_vault.sh

# Синхронизировать docs → vault
bash scripts/sync_vault.sh

# Включить watch mode (авто-синхронизация)
bash scripts/sync_vault.sh --watch

# Проверить MCP подключение
python3 scripts/obsidian_health.py
```

### 3. Full Bundle

```bash
# Создать проект с полной связкой
bash scripts/bootstrap_project.sh --name my-saas --bundle full

# Структура:
# my-saas/
# ├── src/                 # Next.js app
# ├── design/              # Design system (tokens, components, hooks)
# ├── vault/               # Local Obsidian vault
# │   ├── knowledge/       # Synced docs, ADRs, guides
# │   ├── memory/          # Agent memory write-back
# │   └── .obsidian/       # Plugin configs (Smart Connections, Templater)
# └── tailwind.config.ts   # With antigravity preset
```

---

## 📐 Template Anatomy

### Design System (`design/`)

```
design/
├── base-theme.css              # 80+ CSS tokens (dark-first, 3 themes)
├── utilities.css               # Advanced utilities (glass, gradients, animations)
├── tailwind.theme.preset.ts    # Tailwind preset (13 animations, token mapping)
├── components.ts               # React components (CVA + forwardRef + asChild)
│   ├── Button (10 variants × 5 sizes)
│   ├── Card (9 variants + compound components)
│   ├── Badge (9 variants + dot/pulse)
│   ├── Input (5 variants)
│   ├── Avatar (6 sizes + rings + status)
│   ├── Skeleton + Separator
├── hooks.ts                    # 12 React hooks
│   ├── useMediaQuery / useIsMobile / useIsTablet / useIsDesktop
│   ├── useIntersectionObserver
│   ├── useLocalStorage (SSR-safe + cross-tab sync)
│   ├── useTheme (dark/light/system)
│   ├── useCopyToClipboard
│   ├── useKeyboardShortcut
│   ├── useDebounce
│   ├── useMousePosition
│   ├── useScrollPosition
│   ├── useResizeObserver
│   └── usePrefersReducedMotion
├── scripts/
│   └── token_generator.py      # Python CLI → CSS/TS/JSON tokens
└── README.md                   # Full documentation
```

### Obsidian Vault (`obsidian-vault/`)

```
obsidian-vault/
├── .obsidian/                  # Plugin configurations
│   ├── app.json                # Core Obsidian settings
│   ├── plugins/
│   │   ├── smart-connections/  # Semantic search (embeddings)
│   │   ├── templater/          # Template engine
│   │   └── dataview/           # Query vault as database
│   ├── templates/              # Templater templates
│   │   ├── design-system.md    # Design system capture template
│   │   ├── session-retro.md    # Session retrospective
│   │   ├── adr.md              # Architecture decision record
│   │   └── pattern.md          # Pattern documentation
│   └── community-plugins.json  # Enabled plugins
├── knowledge/                  # Project knowledge base
│   ├── design/                 # Design systems & decisions
│   │   ├── MASTER.md           # Current design system
│   │   ├── tokens/             # Token variations
│   │   └── decisions/          # Design decisions
│   ├── ki/                     # Synced from docs/ki/
│   ├── adr/                    # Synced from docs/adr/
│   └── guides/                 # Synced from docs/guides/
├── memory/                     # Agent memory (write-back)
│   ├── decisions/              # ADR-style decisions from tasks
│   ├── patterns/               # Validated patterns from build-library
│   ├── sessions/               # Session conclusions (C3+)
│   └── archive/                # Pruned memory.jsonl entries
├── projects/                   # Project-specific context
│   └── antigravity-core/
│       ├── status.md           # Current state
│       ├── roadmap.md          # Planned work
│       └── sessions/           # Per-session notes
└── README.md                   # Vault documentation
```

---

## 🔗 Integration Matrix

| From | To | Mechanism | Frequency |
|------|-----|-----------|-----------|
| `docs/ki/` → vault | `knowledge/ki/` | `sync_vault.sh` (rsync) | Manual / watch |
| `docs/adr/` → vault | `knowledge/adr/` | `sync_vault.sh` (rsync) | Manual / watch |
| `.agent/memory/memory.jsonl` → vault | `memory/archive/` | On prune (router.yaml) | Auto |
| `.agent/memory/build-library/` → vault | `memory/patterns/` | On validated status | Auto |
| Agent C3+ task → vault | `memory/sessions/` | obsidian-memory MCP | Post-task |
| Agent decision → vault | `memory/decisions/` | obsidian-memory MCP | Post T4/T5 |
| Design system generation → vault | `knowledge/design/` | obsidian-disk MCP | On generate |
| vault semantic search → agent | BM25 + embeddings | hybrid retrieval | On query |
| vault template → design system | Token generator | Python CLI | On demand |

---

## 🧠 Best Patterns Index

### React Component Patterns

| Pattern | File | Description |
|---------|------|-------------|
| CVA + forwardRef + asChild | `repos/memfree/frontend/components/ui/button.tsx` | Gold standard component |
| Compound components | `repos/memfree/frontend/components/ui/card.tsx` | Card/Header/Title/Footer |
| Auto ARIA wiring | `repos/memfree/frontend/components/ui/form.tsx` | aria-describedby from state |
| State-driven animations | `repos/memfree/frontend/components/ui/dialog.tsx` | Radix data-state animate-in/out |
| Variant side animations | `repos/memfree/frontend/components/ui/sheet.tsx` | CVA top/bottom/left/right |
| Orientation awareness | `repos/memfree/frontend/components/ui/resizable.tsx` | Horizontal/vertical handle |

### Hook Patterns

| Hook | File | Description |
|------|------|-------------|
| useCallbackRef | `repos/memfree/frontend/hooks/use-callback-ref.ts` | Stable callback without re-render |
| useControllableState | `repos/memfree/frontend/hooks/use-controllable-state.ts` | Controlled + uncontrolled dual |
| useLocalStorage | `templates/design/hooks.ts` | SSR-safe + cross-tab sync |
| useIntersectionObserver | `templates/design/hooks.ts` | Callback ref pattern |
| useTheme | `templates/design/hooks.ts` | Theme management with persistence |
| usePrefersReducedMotion | `templates/design/hooks.ts` | Accessibility for animations |
| useMousePosition | `templates/design/hooks.ts` | Cursor tracking for spotlight effects |
| useResizeObserver | `templates/design/hooks.ts` | Element resize detection |

### Architecture Patterns

| Pattern | File | Description |
|---------|------|-------------|
| BM25 over HNSW | `docs/adr/ADR-002_bm25_over_hnsw.md` | Constraint-aware decision (50MB vs 2-4GB) |
| MCP Security | `docs/adr/ADR-005_mcp_security.md` | CVSS-scored, -73% risk |
| 5-Layer Adaptation | `docs/ki/ADAPTATION_SYSTEM_V1_2026-04-07.md` | Self-improving agent (R1-R5 tiers) |
| Systematic Debugging | `configs/skills/superpowers/systematic-debugging/SKILL.md` | 6-step scientific method |
| HOT/WARM/COLD Memory | `configs/tooling/skill_store.yaml` | 3-layer memory architecture |
| Hybrid Retrieval | `configs/orchestrator/router.yaml` | BM25 0.4 + Semantic 0.6 |

### Design Patterns

| Pattern | File | Description |
|---------|------|-------------|
| Design tokens 3 themes | `templates/design/base-theme.css` | Dark, light, high-contrast |
| Aurora gradients | `templates/design/base-theme.css` | 5-color animated gradient |
| Liquid glass | `templates/design/utilities.css` | Refraction + inner shadow |
| Holographic cards | `templates/design/utilities.css` | Animated shimmer overlay |
| Animated borders | `templates/design/base-theme.css` | Rotating gradient border |
| Skeleton loading | `templates/design/utilities.css` | Animated placeholder |
| Token generator CLI | `templates/design/scripts/token_generator.py` | Python → CSS/TS/JSON |
| UI_TOKENS_CACHE | `repos/packages/design-system/data/UI_TOKENS_CACHE.json` | Preset fast-paths |

---

## ⚙️ Configuration Reference

### Environment Variables

```bash
# .env
VAULT_PATH=~/antigravity-vault
SMART_CONNECTIONS_MCP_PATH=~/smart-connections-mcp
DESIGN_SYSTEM_DATA_PATH=repos/packages/design-system/data
```

### MCP Profiles (Obsidian)

```json
{
  "obsidian-disk": {
    "command": "npx",
    "args": ["-y", "mcp-obsidian"],
    "env": { "VAULT_PATH": "${VAULT_PATH}" }
  },
  "obsidian-semantic": {
    "command": "node",
    "args": ["${SMART_CONNECTIONS_MCP_PATH}/dist/index.js"],
    "env": { "VAULT_PATH": "${VAULT_PATH}" }
  },
  "obsidian-memory": {
    "command": "npx",
    "args": ["-y", "obsidian-memory-mcp"],
    "env": { "VAULT_PATH": "${VAULT_PATH}", "MEMORY_DIR": "memory" }
  }
}
```

### Router (Hybrid Retrieval)

```yaml
retrieval:
  engine: "hybrid"
  bm25_weight: 0.4
  semantic_weight: 0.6
  semantic_backend: "obsidian-semantic"
  top_k: 8
  min_score: 0.5

memory:
  cold_storage:
    enabled: true
    backend: "obsidian-vault"
    vault_path: "${VAULT_PATH}"
    on_prune: "sync_to_vault"

obsidian_retrieval:
  enabled: true
  trigger_task_types: ["T4", "T5"]
  min_complexity: "C3"
  pre_task_semantic_search: true
  post_task_memory_write: true
```

---

## 🔄 Evolution Roadmap

### Phase 1 — Foundation ✅ (Done)
- [x] Design tokens v3.0 (aurora, liquid glass, micro-interactions)
- [x] Component library (CVA + forwardRef)
- [x] Hooks library (12 hooks)
- [x] Token generator CLI
- [x] Obsidian vault structure
- [x] MCP bridge configs
- [x] Sync script

### Phase 2 — Integration (Next)
- [ ] Smart Connections plugin setup
- [ ] Templater templates for design capture
- [ ] Dataview queries for pattern discovery
- [ ] Canvas graphs for knowledge visualization
- [ ] Auto-sync on CI/CD

### Phase 3 — Intelligence (Future)
- [ ] Design system auto-generation from vault patterns
- [ ] Semantic pattern mining (agent discovers new patterns)
- [ ] Multi-vault sync (project → master vault)
- [ ] Design token evolution (vault feedback → new tokens)
- [ ] Predictive retrieval (agent anticipates needed context)

---

## 📋 Rules

1. **Sandbox First:** All new templates start in `sandbox/`, move here after validation
2. **README Required:** Every template MUST have `README.md` and `.env.example`
3. **No Business Logic:** Templates are scaffolds only — no domain-specific code
4. **Update via Validation:** Templates updated only after sandbox validation
5. **Vault Sync:** docs → vault sync is manual or watch-mode, never auto-delete
6. **Write Policy:** Agent writes to vault only per `memory_write_policy.yaml`
7. **Dedup:** All vault writes require semantic dedup check (threshold 0.85)

---

## 🔗 Related

- **Design System Engine:** `repos/packages/design-system/` (BM25 over 10 domains × 13 stacks)
- **Memfree Components:** `repos/memfree/frontend/components/ui/` (48 shadcn components)
- **Obsidian Plan:** `docs/plans/2026-obsidian-integration-plan.md`
- **Skills:** `.agent/skills/design-system-architect/`, `.agent/skills/ui-premium/`
- **UI Libraries Registry:** `docs/ki/UI_LIBRARIES_REGISTRY_RU.md`
- **Adaptation System:** `adaptation/` (Readiness tiers R1-R5, 6 strategies)
