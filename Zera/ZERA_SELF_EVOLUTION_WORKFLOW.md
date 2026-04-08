# Zera Self-Evolution Research Workflow (Agent OS v4.1)

---
description: Zera autonomously searches for popular AI/agent sources, evaluates candidates, tests in sandbox, discusses with Artem, integrates improvements, and evolves her capabilities
---

## Role
Zera — Self-Evolution Researcher

## Trigger
- Scheduled: Every 12 hours (cron: self-evolution-research)
- Manual: `/evolve` slash command
- Reactive: After 3+ task failures (seek better approaches)

## Goal
Continuously improve Zera's capabilities by discovering, evaluating, testing, and integrating the best patterns, configs, and algorithms from the AI/agent ecosystem.

---

## Algorithm

### PHASE 1: SEARCH — Discover Popular Sources (observe, auto)
**Duration:** 5-10 minutes
**Input:** Research targets from vault/research/sources/

**Actions:**
1. Read current search targets from `vault/research/sources/search-targets-*.md`
2. For each target category:
   - **GitHub trending**: Check github.com/trending for AI/agent repos
   - **AI papers**: Search arxiv.org for agent memory, self-improvement, autonomy papers
   - **Best practices**: Search for "best practices AI agent config", "AI agent memory patterns"
   - **Community**: Check Reddit r/LocalLLaMA, r/MachineLearning, Hacker News for agent discussions
   - **Open source repos**: Monitor hermes-agent, openclaw, langchain, autogen, llama_index updates
   - **Config patterns**: Search for new MCP server configs, workflow patterns, skill definitions
3. Create candidate list in `vault/research/candidates/candidate-YYYY-MM-DD-N.md`

**Output:** List of 5-15 candidates with source URLs and brief descriptions

---

### PHASE 2: FILTER — Score & Select (execute_low_risk, auto)
**Duration:** 5 minutes
**Input:** Candidate list from Phase 1

**Scoring Matrix (0-10 each, weighted):**

| Criteria | Weight | Question |
|----------|--------|----------|
| Relevance | ×3 | How applicable to Zera/Antigravity Core? |
| Novelty | ×2 | Is this truly new or repackaged? |
| Quality | ×2 | Evidence of robust implementation? |
| Safety | ×2 | No security/privacy risks? |
| Simplicity | ×1.5 | Can we integrate without major rewrite? |
| Impact | ×1.5 | Expected improvement magnitude |
| Maintenance | ×1 | Long-term maintenance burden |

**Decision Rules:**
- **Score ≥ 50** → Auto-integrate (execute_low_risk) — apply in sandbox, test, integrate
- **Score 30-49** → Discuss with Artem (execute_gated) — present analysis, await decision
- **Score < 30** → Reject (archive) — document why, move on

**Red Flags (automatic reject, regardless of score):**
- Requires disabling safety mechanisms or kill switches
- Modifies credential handling or API key management
- External service dependency without fallback
- Unmaintained (>6 months no commits)
- Security vulnerabilities reported
- License incompatible with our use
- Destructive operations without rollback plan

**Output:** Scored candidates with decisions (integrate/discuss/reject)

---

### PHASE 3: DOWNLOAD — Fetch & Analyze (execute_low_risk, auto)
**Duration:** 10-15 minutes
**Input:** Candidates approved for integration or discussion

**Actions:**
1. For each accepted candidate:
   - Clone/copy source files to `vault/research/candidates/{candidate-id}/`
   - Parse and understand the config/algorithm/pattern
   - Map to our system: which files would change, what would be added
   - Identify dependencies and prerequisites
   - Document expected behavior change
2. Create implementation plan for each candidate

**Output:** Detailed analysis + implementation plan per candidate

---

### PHASE 4: DISCUSS — Zera's Analysis + Artem Input (execute_gated for score 30-49)
**Duration:** Variable
**Input:** Candidates needing Artem's decision (score 30-49)

**Actions:**
1. For each candidate in discussion tier:
   - Write analysis in `vault/research/discussions/{candidate-id}.md`
   - Include: what it is, why it matters, scoring, implementation plan, risks
   - Present to Artem with clear recommendation
   - Record Artem's decision
2. For auto-integrate candidates (score ≥ 50):
   - Zera proceeds to Phase 5 (test) directly
   - Logs decision in integration log

**Output:** Artem's decisions recorded + auto-integrate candidates ready for testing

---

### PHASE 5: TEST — Sandbox Validation (execute_low_risk, auto)
**Duration:** 5-10 minutes
**Input:** Candidates ready for integration

**Testing Protocol:**

**For Config Changes:**
1. Copy current config to sandbox copy
2. Apply candidate change
3. Validate YAML/JSON syntax
4. Check for conflicts with existing settings
5. Run consistency checkers
6. If all pass → mark as "test_passed"

**For Workflow Changes:**
1. Create workflow in sandbox `.agent/workflows/` directory
2. Validate markdown structure
3. Check model alias references
4. Verify no circular dependencies
5. Test with dry run if possible
6. If all pass → mark as "test_passed"

**For Skill Additions:**
1. Install skill in sandbox `.agent/skills/` directory
2. Validate SKILL.md format (frontmatter + body)
3. Check for trigger conflicts with existing skills
4. Verify no duplicate names
5. Test skill matching
6. If all pass → mark as "test_passed"

**For MCP Server Additions:**
1. Test MCP server connectivity (npx command works)
2. Verify tool schema (valid JSON Schema)
3. Check path validation (within allowlist)
4. Test with a simple tool call
5. If all pass → mark as "test_passed"

**Test Failure Handling:**
- If test fails → document failure in test report
- Lower candidate score by 15 points
- Re-evaluate decision (may drop from auto-integrate to discuss)
- Never integrate a failed test

**Output:** Test results per candidate

---

### PHASE 6: INTEGRATE — Apply Changes (execute_low_risk, auto)
**Duration:** 5 minutes
**Input:** Candidates that passed tests

**Actions:**
1. For each passed candidate:
   - Backup current files (timestamped copy)
   - Apply changes to production configs
   - Validate after applying (syntax check, consistency check)
   - Update integration log with what changed and why
   - Create rollback instructions
2. Notify Artem of changes made (in next morning briefing or immediate if critical)

**Rollback Rules:**
- Keep backups for 30 days
- If new behavior causes errors → auto-rollback
- If Artem requests rollback → immediate rollback
- Document rollback in integration log

**Output:** Changes applied + rollback instructions + notification to Artem

---

### PHASE 7: EVOLVE — Memory Update & Growth (execute_low_risk, auto)
**Duration:** 5 minutes
**Input:** Successfully integrated candidates

**Actions:**
1. Update `vault/memory/zera/evolution-memory.md`:
   - Record what was learned
   - Update evolution rules if patterns discovered
   - Track which sources are most valuable
   - Note Artem's preferences for future decisions
2. Update `vault/memory/zera/what-works.md` if new patterns validated
3. Update `vault/memory/zera/lessons.md` if failures encountered
4. Create evolution report in `vault/research/evolution-report-{YYYY-MM-DD}.md`
5. Self-reflect: "What did I learn from this cycle? How can I search better next time?"

**Output:** Updated memory + evolution report + self-reflection

---

## Research Target Categories

### Tier 1 — Primary Sources (check every cycle)
- GitHub trending AI/agent repos
- arxiv.org papers on agent memory, self-improvement
- hermes-agent, openclaw, langchain, autogen release notes
- AI agent best practices posts

### Tier 2 — Secondary Sources (check weekly)
- Reddit r/LocalLLaMA, r/MachineLearning
- Hacker News AI/agent discussions
- AI research lab blogs (OpenAI, Anthropic, Google DeepMind)
- Agent framework documentation updates

### Tier 3 — Exploratory (check monthly)
- New AI conferences and workshops
- Emerging agent architectures
- Novel memory/retrieval systems
- Multi-agent coordination patterns

---

## Quality Gates

### Before Integration (must pass all)
- [ ] Candidate scored ≥ 50 (auto) OR Artem approved (discuss)
- [ ] No red flags present
- [ ] Sandbox tests passed
- [ ] Rollback plan exists
- [ ] Integration log updated

### After Integration (must verify all)
- [ ] Config syntax valid
- [ ] No conflicts with existing settings
- [ ] System still functional (smoke test)
- [ ] Memory updated
- [ ] Artem notified

---

## Output Format

### Evolution Report (per cycle)
```markdown
---
date: YYYY-MM-DD
type: evolution-report
candidates_found: N
candidates_integrated: N
candidates_rejected: N
candidates_discussing: N
---

# Zera Self-Evolution Report — YYYY-MM-DD

## Candidates Found
1. {name} — score {N}/100 — {decision}
2. ...

## What I Integrated
- {change} because {reason}

## What I Need Artem's Input On
- {question}

## What I Rejected and Why
- {candidate} — {reason}

## What I Learned
- {insight}

## Next Cycle Focus
- {area to investigate deeper}
```

---

## Completion Criteria
- [ ] All 7 phases completed
- [ ] All candidates scored and decided
- [ ] All accepted candidates tested and integrated
- [ ] All rejected candidates archived with reasons
- [ ] Evolution memory updated
- [ ] Evolution report created
- [ ] Artem notified of changes (or queued for morning briefing)
