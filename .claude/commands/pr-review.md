# /pr-review — Antigravity PR Review

Argument: `$ARGUMENTS` (PR number/url или `current`)

Проведи review в режиме production gate.

## Steps
1. Получи контекст PR через `gh` (если передан аргумент), иначе анализируй текущий diff.
2. Сфокусируйся на дефектах и регрессиях:
   - correctness/behavior
   - security/privacy
   - data loss/destructive flows
   - performance hotspots
   - test coverage gaps
3. Проверяй соответствие:
   - `configs/rules/ENGINEERING_STANDARDS.md`
   - `configs/orchestrator/completion_gates.yaml`
   - `configs/rules/WORKSPACE_STANDARD.md`
4. Если issue критичный и фикс тривиален, предложи патч сразу.

## Output Format (strict)

### Findings (ordered by severity)
- `[Critical|High|Medium|Low]` Problem — Impact — File reference — Concrete fix

### Open Questions
- Only blockers that cannot be inferred from code.

### Validation Gaps
- Missing tests/checks that are required before merge.

If no findings:
`No actionable findings. Residual risk: [brief].`
