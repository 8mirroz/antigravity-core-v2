# /swarm — Launch Parallel Agent Swarm (C4-C5)

Decompose the current task into parallel subagent workstreams.

## Step 1: Independence Check
Before spawning agents, verify:
- [ ] Tasks write to different files (no conflicts)
- [ ] No shared state between tasks
- [ ] Each task has a clear, verifiable output
- [ ] Execution order doesn't matter

If any check fails → sequential execution instead.

## Step 2: Decompose
Break the task into N independent units. For each unit define:
```
Agent [N]:
  Task: [what to do]
  Owns files: [exact list]
  Output: [what artifact is produced]
  Acceptance: [how to verify it's done]
  Constraint: "Do NOT touch files outside your scope"
```

## Step 3: Orchestrator Prompt Template
```
You are orchestrator ($AGENT_MODEL_COUNCIL).
Spawn [N] subagents in parallel using Task tool.
Do NOT implement yourself.

[Paste Agent 1..N definitions from Step 2]

After all complete: verify outputs, report conflicts.
```

## Step 4: Collect & Verify
After all agents finish:
1. Check each output against acceptance criteria
2. Resolve any file conflicts
3. Run `bash scripts/run_quality_checks.sh`
4. Capture retro with `/retro`

## Complexity Gate
Only use for C4-C5. For C3 → Quality Path (single coder + reviewer).
See: `configs/orchestrator/router.yaml`
