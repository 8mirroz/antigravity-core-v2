# /review — Code Review

Review the current changes against Antigravity standards:

1. Check against `configs/rules/ENGINEERING_STANDARDS.md`
2. Verify completion gates: `configs/orchestrator/completion_gates.yaml`
3. Check placement rules from `configs/rules/WORKSPACE_STANDARD.md`

Output format:
```
## Review Result

### Critical
- [issue] — [file:line] — [fix]

### High
- ...

### Medium / Low
- ...

### Gates Status
- [ ] tests
- [ ] retro
- [ ] docs updated
```

If no issues: "✅ LGTM — all gates passed"
