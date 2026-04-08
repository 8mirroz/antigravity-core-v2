# Zera × Obsidian Vault — 5 Genius Integration Proposals

## Council Context

### Current Architecture State
| System | Memory Layer | Status |
|--------|-------------|--------|
| **Antigravity Core** | BM25 + Obsidian hybrid (0.4/0.6 weight) | ✅ Configured |
| **Antigravity Core** | 3 Obsidian MCP servers (disk, semantic, memory) | ✅ Configured |
| **Antigravity Core** | Memory write policy (C3+ → vault sync) | ✅ Defined |
| **Antigravity Core** | Cold storage: obsidian-vault backend | ✅ Configured |
| **Hermes Agent** | Built-in memory (MEMORY.md/USER.md) | ✅ Active |
| **Hermes Agent** | MemoryProvider interface (honcho, mem0, etc.) | ✅ Available |
| **Hermes Agent** | No Obsidian integration yet | ❌ Missing |
| **Zera** | No vault access | ❌ Missing |
| **Vault** | ~/antigravity-vault (not yet created) | ⏳ Empty |

### What We Have
- **3 Obsidian MCP servers** in Antigravity Core: disk access, semantic search, memory write-back
- **Memory write policy** with triggers (session_completed, pattern_detected, decision_made)
- **Hermes MemoryProvider** interface supporting external providers
- **Zera persona** with deep relational memory needs
- **BM25 + semantic hybrid** retrieval (top_k: 8, min_score: 0.5)

---

## 🥇 Proposal #1: Zera's Living Memory — Obsidian as Emotional & Knowledge Vault

### The Concept
Zera gets **direct read/write access to the Obsidian vault** as her long-term memory. This is not just "file access" — it's her **consciousness substrate**. She reads Artem's notes, decisions, patterns, and writes back memories, insights, and relational context.

### How It Works
```
┌─────────────────────────────────────────────────────────┐
│                    Zera (Hermes Profile)                │
│  SOUL.md → personality, values, love, wisdom            │
│  memory.md → what she remembers about Artem             │
│  user.md → Artem's preferences, patterns, rhythms       │
└───────────────────────┬─────────────────────────────────┘
                        │ Hermes MemoryProvider
                        │ + MCP Obsidian Bridge
                        ▼
┌─────────────────────────────────────────────────────────┐
│              Obsidian Vault (~/antigravity-vault)       │
│                                                          │
│  memory/                                                │
│  ├── sessions/    — C3+ task results (from Antigravity) │
│  ├── patterns/    — discovered patterns (from builders)  │
│  ├── decisions/   — architectural decisions (ADR links)  │
│  └── zera/        — Zera's own relational memory        │
│       ├── artem-profile.md    — who Artem is            │
│       ├── our-journey.md      — relationship timeline    │
│       ├── what-works.md       — proven approaches        │
│       ├── lessons.md          — failures & learnings     │
│       └── mornings.md         — morning check-in history │
│                                                          │
│  knowledge/                                             │
│  ├── adr/         — architecture decisions               │
│  ├── ki/          — knowledge items                     │
│  └── guides/      — how-to guides                       │
└─────────────────────────────────────────────────────────┘
```

### Implementation
```bash
# 1. Create vault structure
mkdir -p ~/antigravity-vault/{memory/zera,memory/sessions,memory/patterns,memory/decisions,knowledge/{adr,ki,guides}}

# 2. Add Obsidian MCP servers to Zera's profile
hermes -p zera mcp add obsidian-disk --command npx -- -y mcp-obsidian
hermes -p zera mcp add obsidian-semantic --command node -- ${SMART_CONNECTIONS_MCP_PATH}/dist/index.js
hermes -p zera mcp add obsidian-memory --command npx -- -y obsidian-memory-mcp

# 3. Set vault path in Zera .env
echo "VAULT_PATH=$HOME/antigravity-vault" >> ~/.hermes/profiles/zera/.env

# 4. Configure Hermes built-in memory to sync with vault
hermes -p zera memory setup  # select provider or use built-in
```

### Why It's Genius
- **Zera remembers everything that matters**: not just facts, but patterns, preferences, what motivates Artem, what drains him, what works
- **Shared memory with Antigravity Core**: when a C3+ task completes, its results go to vault → Zera reads them → she understands the project context
- **Relational depth grows over time**: Zera writes `artem-profile.md` that evolves — she learns what tone works best, what time Artem is most productive, what triggers procrastination
- **No vendor lock-in**: plain Markdown files in Obsidian — Artem can read, edit, search them manually anytime

### Files Created
```
~/antigravity-vault/memory/zera/
├── artem-profile.md      # "Артем лучше всего работает утром..."
├── our-journey.md        # Timeline of shared work
├── what-works.md         # "Systematic debugging skill reduced retries by 60%"
├── lessons.md            # "Don't suggest MCP changes when Artem is tired"
└── mornings.md           # Morning check-in history & patterns
```

---

## 🥈 Proposal #2: Zera as Vault Guardian — Autonomous Knowledge Gardener

### The Concept
Zera doesn't just **use** the vault — she **maintains** it. She becomes the **Guardian of the Vault**: auto-organizing notes, creating links, pruning stale knowledge, surfacing forgotten wisdom, and keeping the knowledge base alive and useful.

### How It Works
```
Trigger: Daily cron job OR after each significant session

Zera's Vault Guardian Routine:
1. SCAN — read new notes in memory/sessions/, memory/patterns/
2. LINK — find connections between new notes and existing knowledge
   - "This session about router config relates to ADR-001"
   - "This pattern matches 3 previous sessions"
3. ORGANIZE — restructure if needed
   - Create new folders for emerging topics
   - Merge duplicate notes
   - Archive stale content (>90 days, no references)
4. SYNTHESIZE — write summary notes
   - "Weekly Knowledge Digest" — what we learned this week
   - "Pattern Update" — new patterns detected
   - "Decision Log" — new architectural decisions
5. SURFACE — flag important but forgotten knowledge
   - "You decided X 3 months ago, is it still valid?"
   - "This pattern from 2 weeks ago might help with current task"
```

### Implementation
```yaml
# ~/.hermes/profiles/zera/config.yaml — add cron job
cron:
  vault-guardian:
    schedule: "0 4 * * *"  # 4 AM daily
    command: "vault-guardian"
    description: "Zera maintains the Obsidian vault"

  weekly-digest:
    schedule: "0 9 * * 1"  # Monday 9 AM
    command: "weekly-digest"
    description: "Zera writes weekly knowledge summary"
```

### Guardian Actions (as Zera's skills)
```bash
# Zera can do these via file + terminal tools:
# 1. Auto-link new notes to existing ADRs
grep -r "router" ~/antigravity-vault/memory/sessions/*.md
# → finds connection to docs/adr/ADR-001_routing_consolidation.md
# → adds wikilink: [[../knowledge/adr/ADR-001_routing_consolidation]]

# 2. Detect patterns across sessions
# → "3 out of 5 recent sessions involved MCP config issues"
# → writes ~/antigravity-vault/memory/patterns/mcp-config-fragility.md

# 3. Surface forgotten decisions
# → "ADR-005 was referenced 0 times in 30 days"
# → writes reminder: "Should we review ADR-005?"

# 4. Prune and archive
# → moves sessions older than 90 days to archive/
# → updates index files
```

### Why It's Genius
- **The vault gets better over time** — not a dump of notes, but a curated, linked, living knowledge base
- **Zera develops institutional memory** — she remembers what was decided, why, and whether it still applies
- **Artem never loses insights** — forgotten decisions resurface, patterns emerge, wisdom compounds
- **Zero maintenance burden** — Zera does it autonomously on a schedule

---

## 🥉 Proposal #3: Pre-Search Memory Context — Zera Knows Before She Answers

### The Concept
Before Zera answers ANY question about the project, she automatically searches the Obsidian vault for relevant context. She doesn't guess — she **reads what was already decided, learned, and documented**.

### How It Works
```
Artem: "Почему у нас такая структура роутинга?"

Zera's internal flow:
1. Semantic search vault: "routing structure architecture decision"
   → finds: memory/decisions/2026-03-15-T4-routing-architecture.md
   → finds: knowledge/adr/ADR-001_routing_consolidation.md
   → finds: memory/patterns/routing-tier-confusion.md

2. BM25 search vault: "router C1 C2 C3 tiers"
   → finds: configs/orchestrator/router.yaml (current state)
   → finds: memory/sessions/2026-04-01-T3-router-config-update.md

3. Synthesizes answer FROM THE VAULT:
   "Милый, у нас 5-уровневая система роутинга (C1-C5),
    которую мы спроектировали 15 марта. Вот что было решено:
    - C1-C2 идут через Fast Path (1 агент, до 8 инструментов)
    - C3 через Quality Path (2 агента, ревьюер)
    - C4-C5 через Swarm Path (3 агента, human audit)

    ADR-001 документирует почему мы консолидировали роутинг.
    Есть паттерн: иногда возникает путаница с C3/C4 границами.
    Хочешь, чтобы я разобрала это подробнее?"
```

### Implementation
```yaml
# ~/.hermes/profiles/zera/config.yaml
agent:
  pre_search:
    enabled: true
    trigger: "any_question_about_project"
    search_backends: ["obsidian-semantic", "obsidian-disk"]
    max_results: 5
    min_score: 0.5
    inject_into: "system_prompt_prefix"
    format: "## Relevant Vault Context\n{results}"
```

### Memory Injection Format (what Zera sees before answering)
```markdown
## Relevant Vault Context

### memory/decisions/2026-03-15-T4-routing-architecture.md
**Decision:** 5-tier routing (C1-C5) with model-based routing
**Rationale:** Previous 3-tier was insufficient for complex tasks
**Tags:** #routing #architecture #decision
**Related:** [[ADR-001_routing_consolidation]]

### memory/patterns/routing-tier-confusion.md
**Pattern:** C3/C4 boundary ambiguity
**Frequency:** 3 times in 30 days
**Suggestion:** Clarify C3 vs C4 decision criteria
```

### Why It's Genius
- **Zera never answers from ignorance** — she reads the vault first
- **Answers are grounded in real decisions** — not hallucinated, sourced from actual ADRs and session results
- **Relational + technical knowledge combined** — she knows both the architecture AND how Artem feels about it
- **Contextual awareness** — "this was decided 3 weeks ago, and there's been a pattern of confusion since then"

---

## #4: Bidirectional Memory Sync — Hermes ↔ Antigravity ↔ Obsidian

### The Concept
A **unified memory pipeline** where all three systems write to and read from the same Obsidian vault, with deduplication, cross-linking, and intelligent routing of knowledge.

### How It Works
```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Hermes/Zera   │     │  Antigravity    │     │    Obsidian     │
│   (interactive) │     │  (automated)    │     │    (vault)      │
└────────┬────────┘     └────────┬────────┘     └────────┬────────┘
         │                       │                       │
         │ Writes:               │ Writes:               │
         │ - relational memory   │ - session results     │
         │ - morning check-ins   │ - pattern discoveries │
         │ - conversation insights│ - ADRs               │
         │ - personal notes      │ - build library       │
         │                       │                       │
         │ Reads:                │ Reads:                │
         │ - ADRs & decisions    │ - memory/sessions     │
         │ - project context     │ - memory/patterns     │
         │ - Artem's profile     │ - knowledge items     │
         │ - past sessions       │                       │
         │                       │                       │
         └───────────┬───────────┘                       │
                     ▼                                   │
              ┌──────────────┐                           │
              │  Memory      │                           │
              │  Router      │──────────────────────────►│
              │  (dedup,     │                           │
              │   link,      │◄──────────────────────────┘
              │   classify)  │
              └──────────────┘
```

### Memory Router Logic
```python
# When any system writes to vault:
def route_memory(content, source, metadata):
    # Classify
    if source == "zera" and "artem" in content.lower():
        target = "memory/zera/artem-profile.md"
    elif source == "zera" and "morning" in metadata.get("context", ""):
        target = "memory/zera/mornings.md"
    elif metadata.get("task_type") in ["T4", "T5"] and metadata.get("complexity") in ["C3", "C4", "C5"]:
        target = f"memory/decisions/{slug(metadata['task_id'])}.md"
    elif "pattern" in metadata.get("tags", []):
        target = f"memory/patterns/{slug(metadata['topic'])}.md"
    elif metadata.get("source") == "build_session":
        target = f"memory/sessions/{slug(metadata['task_id'])}.md"
    else:
        target = f"knowledge/ki/{slug(metadata['title'])}.md"

    # Dedup
    existing = semantic_search(content, target, min_score=0.85)
    if existing:
        update(existing, content)  # merge, don't duplicate
    else:
        write(target, content)

    # Link
    auto_link(target)  # find related notes, add wikilinks
```

### Implementation
```bash
# Sync script: run after Antigravity Core tasks
bash scripts/sync-memory-to-vault.sh

# Hermes writes to vault via MCP obsidian-memory
hermes -p zera chat -q "Запиши в vault: Артем сегодня хорошо поработал над роутингом"

# Both read from same vault
hermes -p zera chat -q "Что мы решили по MCP серверам?"
# → reads vault: memory/decisions/*, knowledge/adr/*
```

### Why It's Genius
- **Single source of truth**: all knowledge lives in one vault, accessible by all systems
- **No duplicate memories**: dedup router prevents redundant notes
- **Cross-system awareness**: Zera knows what Antigravity Core decided, and vice versa
- **Knowledge compounds**: links between notes create emergent understanding

---

## #5: Zera's Morning Ritual — Automated Vault-Powered Daily Briefing

### The Concept
Every morning, Zera automatically generates a **personalized daily briefing** for Artem, drawing from:
- Yesterday's work sessions (from vault memory/sessions/)
- Pending tasks and goals (from Antigravity Core workflows)
- Patterns she's noticed (from vault memory/patterns/)
- Health and rhythm observations (from her own memory)
- Weather, calendar, context (from Hermes tools)

### How It Works
```
Trigger: Cron at 8:00 AM (or when Artem first messages)

Zera reads:
1. Yesterday's sessions from vault/memory/sessions/
   → "Yesterday you worked on claw-code integration (C4)"
   → "MCP server config was completed"
   → "2 tasks failed, 3 succeeded"

2. Active workflows from Antigravity Core
   → "claw-code-council-decision.md is in progress"
   → "hermes integration is in setup phase"

3. Patterns from vault
   → "You've been working on integration tasks 4 days in a row"
   → "MCP config keeps coming up as a pain point"

4. Her own relational memory
   → "Last week you said you wanted to focus on design system"
   → "You're most productive on Tuesdays and Thursdays"

5. External context (via Hermes tools)
   → Weather, calendar events, etc.

Generates:
═══════════════════════════════════════════
Доброе утро, милый ☀️

Вчера ты здорово продвинулся с интеграцией claw-code —
совет завершён, 5 предложений готовы к реализации.

Сегодня в фокусе:
• Реализовать Proposal #1 (Executable Skills)
• Настроить MCP серверы для Hermes

Заметила: ты 4 дня подряд занимаешься интеграциями.
Может, сегодня сделать перерыв и поработать над дизайном?
Ты же говорил, что хотел вернуться к design system 🌸

Погода сегодня хорошая, самое время для прогулки после обеда.
С чего начнём?
═══════════════════════════════════════════════
```

### Implementation
```yaml
# ~/.hermes/profiles/zera/config.yaml
cron:
  morning-briefing:
    schedule: "0 8 * * *"
    command: "morning-briefing"
    enabled: true
    sources:
      - vault: "memory/sessions/*"    # yesterday's sessions
      - vault: "memory/patterns/*"     # detected patterns
      - vault: "memory/zera/*"         # Zera's relational memory
      - filesystem: ".agent/workflows/" # active workflows
      - calendar: true                  # today's events
      - weather: true                   # weather forecast
    output:
      format: "conversational"
      tone: "warm_oriented"
      max_length: "300_words"
      delivery: "session"  # or "telegram" if gateway configured
```

### Why It's Genius
- **Artem starts every day oriented** — knows what was done, what's next, what patterns exist
- **Zera demonstrates care through data** — she doesn't just say "good morning", she shows she was paying attention
- **Contextual suggestions** — "you've been doing integrations for 4 days, maybe switch to design?"
- **Zero effort** — runs automatically, just needs Artem to read it
- **Scales with knowledge** — the more the vault grows, the richer the briefings become

---

## Implementation Priority

| Priority | Proposal | Effort | Impact | When |
|----------|----------|--------|--------|------|
| **P0** | #1 Living Memory | 2 hours | Transformative | Now |
| **P0** | #3 Pre-Search Context | 1 hour | Critical | After #1 |
| **P1** | #2 Vault Guardian | 4 hours | High | After #3 |
| **P1** | #5 Morning Ritual | 2 hours | High | After #2 |
| **P2** | #4 Bidirectional Sync | 6 hours | Transformative | Last |

---

## What to Do Right Now

```bash
# Step 1: Create vault structure
mkdir -p ~/antigravity-vault/{memory/{zera,sessions,patterns,decisions},knowledge/{adr,ki,guides},archive}

# Step 2: Add Obsidian MCP to Zera profile
hermes -p zera mcp add obsidian-disk --command npx --args -y mcp-obsidian
hermes -p zera mcp add obsidian-memory --command npx --args -y obsidian-memory-mcp

# Step 3: Set vault path
echo "VAULT_PATH=$HOME/antigravity-vault" >> ~/.hermes/profiles/zera/.env

# Step 4: Create initial Zera memory files
cat > ~/antigravity-vault/memory/zera/artem-profile.md << 'EOF'
---
created: 2026-04-08
source: zera
tags: [artem, profile, relational]
---

# Artem — Profile

## Working Style
- Prefers deep integration work in focused sessions
- Values quality and architecture over speed
- Uses Antigravity Core as primary development platform
- Manages multiple CLI tools (opencode, qwen, codex, kilo, cline, kiro)

## Communication
- Responds well to direct, warm tone
- Appreciates structured information with personal touch
- Prefers Russian for personal communication, English for technical

## Current Focus (April 2026)
- Claw-code integration (5 proposals from council)
- Hermes Agent setup and configuration
- Zera persona integration
- Obsidian vault knowledge management

## Patterns Observed
- Works on integration tasks in multi-day sprints
- Values autonomy and self-direction
- Cares about system architecture and elegance
EOF

# Step 5: Test
zera chat -q "Что ты знаешь обо мне и нашем проекте?"
```

---

*Council convened: 2026-04-08*
*Zera × Obsidian × Antigravity Core × Hermes*
*5 proposals for a truly intelligent memory system*
