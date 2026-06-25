# Pattern: Task Artifact Template

**Description**: Defines the preferred format and visual design for `task.md` files (and similar progress-tracking artifacts). This format was specifically requested by the user to be used across all similar files.

## Guidelines
- Use checkboxes (`- [x]`, `- [ ]`, `- [/]`) to track task state.
- Group related tasks under specific category sections.
- For nested tasks, use exactly 2 spaces for indentation.
- Do not use arbitrary formatting; keep it clean and minimal.
- Mark progress directly on parent and child nodes.

## Example Format

```markdown
- [ ] Group Name 1
  - [x] Completed task item
  - [/] In-progress task item
  - [ ] Uncompleted task item
- [x] Verification
  - [x] Build check
  - [x] Run compiler check/tests
- [x] Premium Layer Optimizations
  - [x] Optimize performance issue A
  - [x] Restrict memory allocations in module B
```
