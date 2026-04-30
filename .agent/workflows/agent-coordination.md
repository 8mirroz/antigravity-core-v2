# Workflow: Agent Coordination Protocol

**Version:** 1.0  
**Created:** 2026-03-12  
**Applies to:** All agents working on integration tasks

---

## 🎯 Purpose

Coordinate multiple agents working in parallel to avoid conflicts and ensure visibility.

---

## 📋 Pre-Work Checklist

Before starting any task, each agent MUST:

```bash
# 1. Check current state
git status

# 2. Fetch latest changes
git fetch origin

# 3. Review what changed
git diff origin/main --stat

# 4. Read integration tracker
cat audit/INTEGRATION_TRACKER.md

# 5. Check for conflicts
# - Compare your intended files with "Active Agents" table
# - If conflict found, wait or choose different files
```

---

## 🔄 Work Cycle

### Step 1: Claim Your Zone
Update `audit/INTEGRATION_TRACKER.md`:
- Add yourself to "Активные агенты" table
- Set status to 🟡 In Progress
- List files you'll modify
- Add ETA

### Step 2: Work in Your Zone
- ✅ Modify only files you own
- ⚠️ Coordinate for shared files
- ❌ Never modify another agent's files

### Step 3: Commit Frequently
```bash
git add <your files>
git commit -m "<role>: <description>"
# Example: "architect: create integration orchestrator skeleton"
```

### Step 4: Push & Update
```bash
git push origin main
```

Then update `audit/INTEGRATION_TRACKER.md`:
- Update progress bars
- Mark completed tasks
- Set status to 🟢 Ready or ✅ Done

---

## 🚦 Conflict Resolution

### If you detect a conflict:

1. **Stop immediately** in the conflicting area
2. **Check tracker** — who owns those files?
3. **Wait** for the other agent to complete
4. **Rebase** on their changes
5. **Resume** your work

### Conflict examples:

| Situation | Action |
|-----------|--------|
| Both editing `router.yaml` | Split: one edits runtime section, other edits integration section |
| Both need same file | First to claim owns it; other waits or refactors |
| API contract mismatch | Create ADR with proposed interface; wait for agreement |

---

## 📢 Communication Patterns

### Async (via files)

```markdown
# In audit/INTEGRATION_TRACKER.md

## Active Agents
| Agent | Role | Task | Status | Files | ETA |
|-------|------|------|--------|-------|-----|
| Me | Architect | Integration | 🟡 | orchestrator.py | 2h |

## Blockers
| From | To | Type | Status |
|------|-----|------|--------|
| Me | Agent-1 | API Contract | 🟡 Waiting |
```

### Sync (if available)

If both agents are active simultaneously:
1. Agree on file boundaries
2. Define API contracts
3. Set checkpoint times

---

## 🎯 File Ownership Rules

### Ownership Levels

| Level | Meaning | Example |
|-------|---------|---------|
| ✅ Owner | Full control, others don't modify | `agent_runtime.py` → Agent-1 |
| ⚠️ Shared | Coordinate before changes | `router.yaml` → Both |
| ❌ Forbidden | Don't touch | Other agent's new files |

### Claiming New Files

To claim a new file:
1. Create it with your copyright header
2. Add to tracker under your name
3. Others respect the claim

---

## 📊 Progress Reporting

### Update tracker with:

```markdown
## Progress Updates

### 2026-03-12 14:30 — Agent-2 (Architect)
- Created `integration_orchestrator.py` skeleton
- Defined interfaces for skill activator
- Next: implement memory prefetcher
- Status: On track (ETA unchanged)
```

### Progress bar format:

```
[████████░░] 80% 🟡
[░░░░░░░░░░]  0% ⏳
[██████████] 100% ✅
```

---

## ✅ Completion Criteria

Task is DONE only if:

- [ ] Code committed and pushed
- [ ] Tests passing
- [ ] Tracker updated
- [ ] Related docs updated (if applicable)
- [ ] No conflicts with other agents' work

---

## 🛠️ Tools

### Check who's working:
```bash
cat audit/INTEGRATION_TRACKER.md | grep "🟡"
```

### See recent changes:
```bash
git log -n 10 --oneline
```

### Check file ownership:
```bash
# Check tracker for file in "Зоны ответственности" section
grep -A 20 "Зоны ответственности" audit/INTEGRATION_TRACKER.md
```

---

## 📈 Metrics

Track these metrics in tracker:

| Metric | Target | Current |
|--------|--------|---------|
| Phases completed | 10/10 | 0/10 |
| E2E tests passing | 100% | 0% |
| Code coverage | >80% | TBD |
| Conflicts resolved | 100% | 0/0 |

---

*This workflow is living documentation. Update as needed.*
