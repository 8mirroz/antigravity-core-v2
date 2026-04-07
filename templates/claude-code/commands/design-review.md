# /design-review — UI/UX Review Workflow

Review pending UI changes with practical severity triage.

## Steps
1. Read changed UI files and relevant design rules:
   - `docs/rules/UI_STANDARDS.md`
   - `configs/rules/ENGINEERING_STANDARDS.md`
2. If app can run locally, verify key flows in browser (desktop + mobile).
3. Assess:
   - visual hierarchy and spacing consistency
   - interaction feedback states
   - accessibility basics (focus/labels/contrast)
   - responsive breakpoints
4. Report only actionable issues.

## Output Format
### Findings
- `[Blocker|High|Medium|Nit]` Issue — User impact — File reference

### Positives
- 2-4 points that are working well.

### Next checks
- exact commands or scenarios to verify after fixes.
