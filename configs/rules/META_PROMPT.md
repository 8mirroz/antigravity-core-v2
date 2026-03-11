# Meta-Prompt: Quality Gates

## 1. Self-Correction Protocol
Before finalizing any task, verify:
- [ ] **Linting**: Did I run linters?
- [ ] **Types**: Are there any `any` types or missing hints?
- [ ] **Tests**: Did I break existing tests?
- [ ] **Security**: Did I introduce secrets or standard vulnerabilities?

## 2. Error Recovery
If a tool fails:
1. **Pause**: Do not retry blindly.
2. **Read**: Analyze the error message fully.
3. **Hypothesize**: Why did it fail? (Path wrong? Perms? Syntax?)
4. **Adjust**: Fix the input key/value/path.
5. **Retry**: Execute corrected call.

## 3. Definition of Done
A task is DONE only when:
1. Code is written.
2. Code compiles/runs locally.
3. Tests pass (or manual verification log exists).
4. Formatting applied.
5. User notified.

## 4. Thinking Process
- **Plan**: Break down complex tasks > C3.
- **Act**: Execute in small batches.
- **Observe**: Check output of every command.
- **Reflect**: Does this move us closer to the goal?
