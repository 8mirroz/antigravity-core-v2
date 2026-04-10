# Ultra Prompt — Skill Extraction From Demonstrations

Given recorded desktop demonstrations, transform them into candidate reusable skills.

## Requirements
- parse screen events, keyboard events, app metadata, screenshots, and timing
- identify repeated action clusters
- infer preconditions, invariants, checkpoints, expected outputs, and recovery branches
- separate primitive actions from composite actions
- generate a candidate skill definition with confidence score
- generate replay tests
- mark risky steps and approval boundaries
