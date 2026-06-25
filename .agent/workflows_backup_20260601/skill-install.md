---
description: Интеллектуальная система поиска и установки навыков (skills) для настройки проекта.
---

# Skill Discovery & Installation Workflow (`/skill-install`)

**Goal:** Автоматически подбирать и устанавливать релевантные скиллы и правила в workspace на основе архитектуры проекта и требований.

## Activation
Use `/skill-install` when:
- Starting new project after `/genesis` or `/bootstrap`
- User explicitly requests skill installation
- Detected missing skills during `/blueprint` phase
- Updating project stack (migration scenario)

## Core Principle
`intelligent matching + user control`
- Analyze project requirements and architecture
- Match against skill catalog and curated packs
- Present recommendations with reasoning
- User approves before installation
- Track installed skills for future reference

## Prerequisites
- `genesis/v{N}/01_PRD.md` (for requirements)
- `genesis/v{N}/02_ARCHITECTURE_OVERVIEW.md` (for stack info)
- `configs/tooling/skill_packs.json` (skill packs catalog)
- `repos/skills/antigravity-awesome-skills/data/catalog.json` (skill metadata)
- `repos/skills/antigravity-awesome-skills/data/bundles.json` (skill bundles)

## Outputs
1. `.agent/skills/active/` (installed skills)
2. `.agent/rules/` (installed rules)
3. `.agent/rules/agents.md` (updated with skill references)
4. `genesis/v{N}/07_INSTALLED_SKILLS.md` (installation manifest)

---

## Phase 0: Context Loading

**Goal:** Load all necessary context for skill matching.

**Actions:**
1. Read `genesis/v{N}/01_PRD.md`
   - Extract: features, user stories, technical requirements
2. Read `genesis/v{N}/02_ARCHITECTURE_OVERVIEW.md`
   - Extract: systems, tech stack, frameworks, languages
3. Read `genesis/v{N}/03_ADR/*.md` (if exists)
   - Extract: architectural decisions, chosen technologies
4. Load skill metadata:
   - `skill_packs.json`
   - `catalog.json`
   - `bundles.json`

**Output:**
```json
{
  "project_context": {
    "archetype": "web_fullstack",
    "stack": {
      "frontend": "Next.js",
      "backend": "FastAPI",
      "database": "PostgreSQL",
      "auth": "Clerk"
    },
    "features": ["user-auth", "payments", "admin-panel"],
    "keywords": ["saas", "subscription", "api"]
  }
}
```

---

## Phase 1: Skill Pack Matching

**Goal:** Find best-fit skill pack(s) for the project.

### Step 1.1: Archetype Detection
Match project to archetype in `skill_packs.json`:
- `web_fullstack` → nextjs-fullstack-mvp, nextjs-saas-complete
- `api_service` → python-fastapi-api
- `telegram_solution` → telegram-bot-python, telegram-bot-typescript
- `cli_automation` → cli-automation-tool
- `content_docs_site` → astro-docs-site

### Step 1.2: Stack Alignment Scoring
For each candidate pack, calculate score:
```
score = (archetype_match * 0.40) +
        (stack_alignment * 0.30) +
        (feature_coverage * 0.20) +
        (admin_baseline_fit * 0.10)
```

**Stack Alignment:**
- Exact match (Next.js == Next.js): 1.0
- Compatible (React patterns for Next.js): 0.8
- Related (TypeScript for JavaScript): 0.6
- Unrelated: 0.0

### Step 1.3: Conflict Detection
Check `conflicts` field in packs:
- If `telegram-bot-python` and `telegram-bot-typescript` both match → require user choice
- If multiple auth providers → warn user

### Step 1.4: Present Recommendations
Show top 2-3 packs with:
- Pack name and description
- Score breakdown
- Skills included (core/recommended/optional)
- Rules included
- Admin baseline coverage

**Example Output:**
```
📦 Recommended Skill Packs:

1. nextjs-fullstack-mvp (Score: 92/100)
   ✓ Archetype match: web_fullstack
   ✓ Stack: Next.js + TypeScript + Prisma + PostgreSQL
   
   Core Skills (8):
   - nextjs-app-router-patterns
   - typescript-pro
   - prisma-expert
   - postgresql
   - ...
   
   Recommended Skills (6):
   - clerk-auth (matches your auth requirement)
   - stripe-integration (matches your payments requirement)
   - ...
   
   Rules (3):
   - typescript_standards.md
   - nextjs_conventions.md
   - api_security_baseline.md

2. nextjs-saas-complete (Score: 88/100)
   ✓ Better for: subscription billing, multi-tenancy
   ...

Select pack: [1/2/custom/skip]
```

---

## Phase 2: Custom Skill Discovery (if no pack or "custom" selected)

**Goal:** Find individual skills using trigger matching.

### Step 2.1: Keyword Extraction
From PRD and Architecture docs, extract:
- Technologies: "fastapi", "nextjs", "postgresql"
- Patterns: "authentication", "payments", "api"
- Domains: "saas", "telegram", "cli"

### Step 2.2: Trigger Matching
For each skill in `catalog.json`, check if any `triggers` match keywords:
```javascript
skill.triggers.some(trigger => 
  keywords.includes(trigger.toLowerCase())
)
```

### Step 2.3: Bundle Expansion
If matched skill is in a bundle (from `bundles.json`), suggest entire bundle:
- Example: "nextjs-app-router-patterns" → suggest "core-dev" bundle

### Step 2.4: Ranking
Rank skills by:
1. Number of trigger matches
2. Category relevance (development > general)
3. Ecosystem maturity (from catalog metadata)

### Step 2.5: Present Recommendations
```
🔍 Discovered Skills (Top 15):

Core Development (8):
- nextjs-app-router-patterns (triggers: nextjs, app router)
- typescript-pro (triggers: typescript)
- prisma-expert (triggers: prisma, orm)
...

Security (3):
- api-security-best-practices (triggers: api, security)
- clerk-auth (triggers: auth, clerk)
...

Optional (4):
- stripe-integration (triggers: payments, stripe)
...

Select skills: [all-core/custom-select/skip]
```

---

## Phase 3: User Selection & Approval

**Goal:** Get user confirmation before installation.

### Checkpoint Questions:
1. **Pack Selection** (if Phase 1):
   - "Install pack '{pack_name}'? [yes/no/customize]"
   - If "customize": allow adding/removing skills

2. **Skill Selection** (if Phase 2):
   - "Install all core skills? [yes/no]"
   - "Select recommended skills: [list with checkboxes]"
   - "Add optional skills? [list]"

3. **Rules Selection**:
   - "Install workspace rules? [yes/no/review]"
   - Show rule file paths and descriptions

---

## Phase 4: Installation

**Goal:** Copy skills and rules to workspace.

### Step 4.1: Install Skills
For each approved skill:
```bash
# Copy skill file
cp repos/skills/antigravity-awesome-skills/skills/{skill-id}/SKILL.md \
   .agent/skills/active/{skill-id}.md

# If skill has dependencies, install them too
```

### Step 4.2: Install Rules
For each approved rule:
```bash
# Copy rule file
cp configs/rules/{rule-file} \
   .agent/rules/{rule-file}
```

### Step 4.3: Create Installation Manifest
Create `genesis/v{N}/07_INSTALLED_SKILLS.md`:
```markdown
# Installed Skills Manifest

**Date**: {YYYY-MM-DD}
**Pack**: {pack_name} (if applicable)
**Installation Mode**: {pack/custom/manual}

## Core Skills (8)
- [nextjs-app-router-patterns](../../.agent/skills/active/nextjs-app-router-patterns.md)
  - Triggers: nextjs, app router
  - Category: development
- ...

## Recommended Skills (6)
- [clerk-auth](../../.agent/skills/active/clerk-auth.md)
  - Reason: Matches auth requirement in PRD
- ...

## Rules (3)
- [typescript_standards.md](../../.agent/rules/typescript_standards.md)
- ...

## Admin Baseline Coverage
- ✅ env management
- ✅ DB migrations (Prisma)
- ✅ healthcheck endpoint
- ✅ structured logs
- ✅ deploy checklist
- ⚠️ error monitoring (manual setup required)

## Next Steps
1. Review installed skills in `.agent/skills/active/`
2. Configure rules in `.agent/rules/`
3. Run `/blueprint` to generate tasks
```

---

## Phase 5: Workspace Configuration Update

**Goal:** Update `.agent/rules/agents.md` with skill references.

### Step 5.1: Update Skills Section
Add/update section in `.agent/rules/agents.md`:
```markdown
## 🎯 Active Skills

> **Note**: Maintained by `/skill-install`.

### Core Development (8)
- [nextjs-app-router-patterns](.agent/skills/active/nextjs-app-router-patterns.md)
- [typescript-pro](.agent/skills/active/typescript-pro.md)
- ...

### Security (3)
- [api-security-best-practices](.agent/skills/active/api-security-best-practices.md)
- ...

### Optional (4)
- [stripe-integration](.agent/skills/active/stripe-integration.md)
- ...

**Total Skills**: 15
**Last Updated**: {YYYY-MM-DD}
```

### Step 5.2: Update Rules Section
```markdown
## 📋 Active Rules

- [typescript_standards.md](.agent/rules/typescript_standards.md)
- [nextjs_conventions.md](.agent/rules/nextjs_conventions.md)
- [api_security_baseline.md](.agent/rules/api_security_baseline.md)
```

---

## Phase 6: Validation & Handoff

**Goal:** Verify installation and guide next steps.

### Step 6.1: Validation Checks
- ✅ All skill files exist in `.agent/skills/active/`
- ✅ All rule files exist in `.agent/rules/`
- ✅ `07_INSTALLED_SKILLS.md` created
- ✅ `.agent/rules/agents.md` updated

### Step 6.2: Present Summary
```
✅ Skill Installation Complete!

📦 Installed Pack: nextjs-fullstack-mvp
📚 Skills Installed: 15 (8 core, 6 recommended, 1 optional)
📋 Rules Installed: 3
📄 Manifest: genesis/v{N}/07_INSTALLED_SKILLS.md

🎯 Admin Baseline Coverage:
  ✅ 6/7 requirements covered
  ⚠️ 1 requires manual setup (error monitoring)

🚀 Next Steps:
  1. Review skills: .agent/skills/active/
  2. Configure rules: .agent/rules/
  3. Run `/blueprint` to generate task list
  4. Start development with skill-aware context
```

---

## Integration with Other Workflows

### With `/genesis`:
Add **Step 7.5** after architecture creation:
```markdown
## Step 7.5: Skill Discovery & Installation

1. Run `/skill-install` workflow
2. Present matched skill packs
3. User confirms installation
4. Install skills and rules
5. Update workspace configuration
```

### With `/bootstrap`:
Add **Phase 2.5** after template selection:
```markdown
## Phase 2.5: Skill Pack Installation

1. Match selected template to skill pack
2. Auto-install core skills
3. Prompt for recommended skills
4. Configure workspace
```

### With `/blueprint`:
Add **Step 0.5** before task generation:
```markdown
## Step 0.5: Skill Availability Check

1. Scan `05_TASKS.md` for required skills
2. Check `.agent/skills/active/`
3. If missing skills detected:
   - Suggest installation via `/skill-install`
   - Pause until skills installed
```

---

## Advanced Features

### Progressive Enhancement
After initial installation, suggest additional skills based on:
- New features added to PRD
- Detected patterns in codebase
- Common skill combinations

### Skill Updates
Detect when skills in `repos/skills/` are updated:
```bash
# Check for updates
diff .agent/skills/active/{skill-id}.md \
     repos/skills/antigravity-awesome-skills/skills/{skill-id}/SKILL.md

# Prompt user to update
```

### Skill Removal
Allow removing unused skills:
```bash
/skill-install --remove {skill-id}
```

---

## Error Handling

### Missing Prerequisites
If `genesis/v{N}/` doesn't exist:
```
❌ Error: No genesis version found.
   Run `/genesis` first to create project architecture.
```

### Skill Not Found
If requested skill doesn't exist in catalog:
```
⚠️ Warning: Skill '{skill-id}' not found in catalog.
   Available alternatives:
   - {similar-skill-1}
   - {similar-skill-2}
```

### Conflict Detected
If conflicting skills selected:
```
⚠️ Conflict: Cannot install both 'telegram-bot-python' and 'telegram-bot-typescript'.
   Please choose one:
   [1] telegram-bot-python (aiogram)
   [2] telegram-bot-typescript (grammY)
```

---

## Example Usage

### Scenario 1: New Next.js SaaS Project
```
User: "Install skills for my Next.js SaaS project"

Agent:
1. Loads genesis/v1/01_PRD.md (detects: auth, payments, admin)
2. Matches to archetype: web_fullstack
3. Recommends: nextjs-saas-complete pack (score: 95/100)
4. User approves
5. Installs 15 skills + 3 rules
6. Updates workspace config
7. Creates installation manifest
```

### Scenario 2: Custom Skill Selection
```
User: "I need FastAPI skills but not the full pack"

Agent:
1. Runs custom discovery (Phase 2)
2. Finds: fastapi-pro, python-pro, async-python-patterns, ...
3. Presents ranked list
4. User selects: fastapi-pro, python-pro, postgresql, api-security
5. Installs selected skills
6. Suggests complementary skills (pydantic-models-py)
```

### Scenario 3: Adding Skills Mid-Project
```
User: "Add Stripe integration skills"

Agent:
1. Checks existing skills in .agent/skills/active/
2. Searches catalog for "stripe"
3. Finds: stripe-integration, payment-integration
4. Checks dependencies (already has api-security ✓)
5. Installs stripe-integration
6. Updates 07_INSTALLED_SKILLS.md
7. Suggests updating PRD with payment features
```

---

## Completion Criteria

- ✅ Context loaded from genesis docs
- ✅ Skill pack or custom skills matched
- ✅ User approved installation
- ✅ Skills copied to `.agent/skills/active/`
- ✅ Rules copied to `.agent/rules/`
- ✅ Installation manifest created
- ✅ Workspace config updated
- ✅ Validation checks passed

---

## Notes

- Skill installation is **non-destructive** (never overwrites existing skills without confirmation)
- Skills can be **updated** or **removed** later
- Installation manifest serves as **audit trail**
- Skill packs are **curated** but users can always customize
- System learns from installation patterns to improve recommendations
