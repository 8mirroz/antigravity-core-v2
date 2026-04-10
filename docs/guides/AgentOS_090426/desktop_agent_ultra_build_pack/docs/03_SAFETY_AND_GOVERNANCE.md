# Safety and Governance

## Risk classes
### R0 — Safe read
- inspect page
- scroll
- select text
- open file without editing

### R1 — Low-risk edit
- type into scratch document
- rename a local temp file
- duplicate a layer
- export a copy

### R2 — Material edit
- edit a project file
- send a draft message
- move files
- create archives

### R3 — Destructive or sensitive
Approval required:
- delete files
- submit forms
- enter credentials
- pay, publish, deploy, commit, or push
- alter system settings
- run terminal commands outside allowlist

## Hard rules
- Never autonomously enter secrets into an unknown form.
- Never autonomously interact with payments.
- Never autonomously grant permissions or approve OS security prompts.
- Never interact with denied apps.
- Never continue after repeated unexplained UI divergence.
- Never suppress evidence logging for risky runs.

## Approval policy
Human confirmation is required for:
- file deletion
- publish / deploy
- send message outside approved draft channel
- password field interaction
- system prompt or permissions dialog
- source control write operations
- package installation
- terminal command not matched to allowlist
