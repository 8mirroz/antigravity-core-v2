# PHASE 7: Template Library & Skills Cleanup

## ROLE
You are a **Template Architect Agent** for `antigravity-core` — a global IDE configuration hub and multi-agent orchestration system located at `~/antigravity-core`.

## MISSION
Create a reusable template library for projects, tasks, and documentation patterns. Clean up duplicate and overlapping skills. Establish a template manifest for agent auto-discovery.

## CONTEXT
- Phase 6 (Workflows) complete: compressed templates deployed, role contracts in place
- Skills audit identified: 2 duplicate skills, 1 skill with circular dependency, several skills over-engineered
- Current skills are scattered across `.agent/skills/` and `configs/skills/`
- No centralized template system exists for bootstrapping projects or documenting decisions

## TASKS

### Task 1: Create Template Library Structure
**Create directory tree:**
```
templates/
├── project/                    # Project bootstrap templates
│   ├── nextjs-saas/
│   │   └── README.md           # Setup instructions, stack, structure
│   ├── telegram-bot/
│   │   └── README.md           # grammY setup, webhook config
│   └── scraping-pipeline/
│       └── README.md           # httpx + selectolax patterns
├── task/                       # Task execution templates
│   ├── feature-implementation.md
│   ├── bug-fix.md
│   ├── refactoring.md
│   └── security-audit.md
├── docs/                       # Documentation templates
│   ├── adr/
│   │   └── ADR_TEMPLATE.md     # Architecture Decision Record template
│   ├── ki/
│   │   └── KI_CAPTURE_TEMPLATE.md
│   └── retro/
│       └── RETRO_TEMPLATE.md
├── contracts/                  # Handoff contract templates
│   ├── architect_to_engineer.md
│   ├── engineer_to_reviewer.md
│   └── escalation.md
└── manifest.json               # Template discovery manifest
```

### Task 2: Populate Project Templates

**`templates/project/nextjs-saas/README.md`:**
```markdown
# Next.js SaaS Bootstrap
## Stack
- Next.js (App Router) + TypeScript + Tailwind CSS
- Supabase (auth, database, storage)
- Vercel (deployment)

## Quick Start
1. `npx -y create-next-app@latest ./ --typescript --tailwind --app --src-dir`
2. Install Supabase: `npm install @supabase/supabase-js`
3. Copy `.env.example` → `.env.local`

## Required .env
- NEXT_PUBLIC_SUPABASE_URL
- NEXT_PUBLIC_SUPABASE_ANON_KEY
- SUPABASE_SERVICE_ROLE_KEY

## Default Structure
src/app/          → pages and layouts
src/components/   → reusable UI components
src/lib/          → utils, supabase client, types
src/hooks/        → custom React hooks
```

**`templates/project/telegram-bot/README.md`:**
```markdown
# Telegram Bot Bootstrap (grammY)
## Stack
- grammY 1.x + TypeScript
- Supabase or SQLite for persistence
- Webhook mode (Vercel/Cloudflare Workers)

## Quick Start
1. `npm init -y && npm install grammy`
2. Get bot token from @BotFather
3. Copy `.env.example` → `.env`

## Required .env
- BOT_TOKEN
- WEBHOOK_URL (for production)
```

**`templates/project/scraping-pipeline/README.md`:**
```markdown
# Scraping Pipeline Bootstrap
## Stack
- Python 3.11+
- httpx + selectolax (default, lightweight)
- Playwright (fallback for JS-heavy pages)

## Quick Start
1. `python -m venv .venv && source .venv/bin/activate`
2. `pip install httpx selectolax`
3. Optional: `pip install playwright && playwright install chromium`

## Pattern
- src/scrapers/     → one file per source
- src/parsers/      → HTML parsing logic
- src/exporters/    → CSV/JSON/DB export
- data/             → raw data (gitignored)
```

### Task 3: Populate Task Templates

**`templates/task/feature-implementation.md`:**
```markdown
# Feature Implementation Template

## Pre-flight
- [ ] Requirements clear (link to PRD/issue)
- [ ] Architecture reviewed (link to ADR if C3+)
- [ ] Related KI checked: `docs/ki/`

## Implementation
- [ ] Tests written FIRST (at least happy path)
- [ ] Feature implemented
- [ ] All tests pass
- [ ] No new lint warnings
- [ ] Public interface documented

## Post-flight
- [ ] Self-review diff
- [ ] KI capture (if C3+): `docs/ki/`
- [ ] Retro (if C3+): `docs/ki/retro_{task_id}.md`
```

**`templates/task/bug-fix.md`:**
```markdown
# Bug Fix Template

## Diagnosis
- [ ] Reproduction steps documented
- [ ] Root cause identified (not symptom)
- [ ] Scope of impact assessed

## Fix
- [ ] Regression test written FIRST (must fail before fix)
- [ ] Minimal fix applied (smallest diff possible)
- [ ] Regression test passes
- [ ] All existing tests still pass

## Post-fix
- [ ] Document root cause in fix commit message
- [ ] KI capture if pattern: `docs/ki/error_patterns/`
```

### Task 4: Populate Documentation Templates

**`templates/docs/adr/ADR_TEMPLATE.md`:**
```markdown
# ADR-XXX: {Title}

## Status
Proposed | Accepted | Deprecated | Superseded by ADR-YYY

## Context
What is the issue that we're seeing that is motivating this decision?

## Decision
What is the change that we're proposing and/or doing?

## Consequences
What becomes easier or more difficult to do because of this change?

## Alternatives Considered
| Option | Pros | Cons | Why Not |
|--------|------|------|---------|
| A | | | |
| B | | | |
```

**`templates/docs/ki/KI_CAPTURE_TEMPLATE.md`:**
```markdown
# KI: {Topic}

## Summary
One-paragraph summary of the knowledge captured.

## Context
- Task: {task_id}
- Complexity: {C1-C5}
- Date: {YYYY-MM-DD}

## Key Insight
What was learned?

## Evidence
How was this validated?

## Application
When should this knowledge be applied in the future?

## References
- Related KIs: []
- Related ADRs: []
- Source files: []
```

### Task 5: Create Template Manifest
**Create:** `templates/manifest.json`
```json
{
  "version": "1.0",
  "templates": [
    {
      "name": "Next.js SaaS",
      "category": "project",
      "path": "templates/project/nextjs-saas/README.md",
      "use_when": "New B2B/B2C web platform",
      "stack": ["nextjs", "typescript", "tailwind", "supabase"]
    },
    {
      "name": "Telegram Bot",
      "category": "project",
      "path": "templates/project/telegram-bot/README.md",
      "use_when": "New Telegram bot with grammY",
      "stack": ["grammy", "typescript"]
    },
    {
      "name": "Scraping Pipeline",
      "category": "project",
      "path": "templates/project/scraping-pipeline/README.md",
      "use_when": "New data collection pipeline",
      "stack": ["python", "httpx", "selectolax"]
    },
    {
      "name": "Feature Implementation",
      "category": "task",
      "path": "templates/task/feature-implementation.md",
      "use_when": "Implementing new feature (T3)"
    },
    {
      "name": "Bug Fix",
      "category": "task",
      "path": "templates/task/bug-fix.md",
      "use_when": "Fixing a bug (T2)"
    },
    {
      "name": "Refactoring",
      "category": "task",
      "path": "templates/task/refactoring.md",
      "use_when": "Code refactoring without behavior change"
    },
    {
      "name": "Security Audit",
      "category": "task",
      "path": "templates/task/security-audit.md",
      "use_when": "Security review of component"
    },
    {
      "name": "ADR Template",
      "category": "docs",
      "path": "templates/docs/adr/ADR_TEMPLATE.md",
      "use_when": "Documenting architecture decision (C3+)"
    },
    {
      "name": "KI Capture",
      "category": "docs",
      "path": "templates/docs/ki/KI_CAPTURE_TEMPLATE.md",
      "use_when": "Capturing knowledge insight (C3+)"
    },
    {
      "name": "Retrospective",
      "category": "docs",
      "path": "templates/docs/retro/RETRO_TEMPLATE.md",
      "use_when": "Post-task retrospective (C3+)"
    }
  ]
}
```

### Task 6: Skills Cleanup
1. **Audit all skills** in `.agent/skills/` and `configs/skills/`:
   - List each skill with: name, line count, purpose, dependencies
   - Identify duplicates (same functionality, different names)
   - Identify overlap (partial functionality overlap)

2. **Remove duplicates** (if found):
   - Create backup: `cp skill_file skill_file.backup`
   - Remove the less-maintained duplicate
   - Update any references to the removed skill

3. **Check for circular dependencies** between skills:
   - Skill A references Skill B which references Skill A → break the cycle
   - Document which reference was removed and why

4. **Verify brainstorming compression** (done in Phase 6):
   - Confirm `.agent/skills/brainstorming/SKILL.md` is compressed
   - Verify backup exists at `.agent/skills/brainstorming/SKILL.md.verbose_backup`

## OUTPUT
Create `audit/110326/PHASE_07_TEMPLATE_REPORT.md` with:
- Template library structure (tree view)
- Skills audit results (before/after counts)
- Duplicate skills removed
- Manifest validation result

## TEST VALIDATION
```bash
# Test 1: Manifest valid JSON with all templates existing
python3 -c "
import json
from pathlib import Path
manifest = json.load(open('templates/manifest.json'))
assert 'templates' in manifest
for t in manifest['templates']:
    p = Path(t['path'])
    assert p.exists(), f'Missing template: {t[\"path\"]}'
    assert t.get('name'), f'Missing name for {t[\"path\"]}'
    assert t.get('category'), f'Missing category for {t[\"path\"]}'
print(f'✅ All {len(manifest[\"templates\"])} templates valid')
"

# Test 2: No duplicate skill directories
python3 -c "
from pathlib import Path
skills_a = set(p.name for p in Path('.agent/skills').iterdir() if p.is_dir()) if Path('.agent/skills').exists() else set()
skills_b = set(p.name for p in Path('configs/skills').iterdir() if p.is_dir()) if Path('configs/skills').exists() else set()
dupes = skills_a & skills_b
if dupes:
    print(f'❌ Duplicate skills: {dupes}')
else:
    print('✅ No duplicate skills')
"

# Test 3: ADR template has required sections
grep -c "Status\|Context\|Decision\|Consequences\|Alternatives" templates/docs/adr/ADR_TEMPLATE.md
# Expected: 5
```

## CONSTRAINTS
- Do NOT modify workflow files (Phase 6 is done)
- Do NOT modify routing or memory (Phases 3, 5 are done)
- Template content should be actionable, not placeholder text
- Always backup before deleting skills

## ROLLBACK PLAN
```bash
# Remove template library (no system dependency)
rm -rf templates/

# Restore removed skills from backups
# (specific commands depend on which skills were removed)
```

## SUCCESS CRITERIA
- [ ] `templates/` directory created with all subdirectories
- [ ] `templates/manifest.json` valid JSON, all referenced files exist
- [ ] At least 3 project templates, 2 task templates, 3 doc templates
- [ ] Skills audit completed with findings documented
- [ ] No duplicate skills remain
- [ ] `audit/110326/PHASE_07_TEMPLATE_REPORT.md` complete
