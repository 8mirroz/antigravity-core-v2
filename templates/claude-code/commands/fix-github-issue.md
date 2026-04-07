# /fix-github-issue — Implement Issue Fix

Argument: `$ARGUMENTS` (issue number/url)

## Steps
1. Fetch issue details via `gh issue view`.
2. Reproduce the bug or failure mode locally.
3. Identify minimal safe fix (no unrelated refactor).
4. Implement fix + tests.
5. Run validation commands for touched area.
6. Summarize:
   - root cause
   - changed files
   - verification results
   - risks/edge-cases

## Constraints
- Keep backward compatibility unless issue explicitly requires behavior change.
- Do not close issue automatically.
- Do not claim success without test evidence.
