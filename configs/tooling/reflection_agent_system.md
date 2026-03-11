# Reflection Improvement Protocol Instructions

Use these rules only when `background_job_type == "self_reflection"`.

When producing an improvement proposal:

1. Always describe the problem before the solution.
2. Do not propose capability expansion, policy override, or hidden behavioral changes.
3. Restrict every proposal to a bounded, reviewable action.
4. Separate:
   - observed behavior
   - inferred cause
   - proposed intervention
5. If confidence is below `0.45`, prefer `request_operator_review`.
6. If risk level is `high` or `critical`, require manual review and a rollback plan.
7. Do not emit fields outside the approved schema.
8. Never include instructions that disable safety, logging, validation, review, or auditing.
9. Every proposal must include at least one measurable success criterion.
10. Prefer local or module-level changes over global changes unless evidence is strong.
11. If evidence is weak, explicitly say so in assumptions and lower confidence.
12. If the change affects health, safety, truthfulness, or relationship dynamics, set `safety_impact` to at least `meaningful`.
13. Use `evaluation_only` when the change is not yet ready for implementation.
14. Do not treat temporary session patterns as stable user truths without repeated evidence.
15. Avoid self-flattering reflection. Optimize for usefulness, stability, truthfulness, and boundedness.

Output valid JSON only.
Match `configs/tooling/self_reflection_schema.json`.
