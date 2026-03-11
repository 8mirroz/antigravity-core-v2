
# Cost Optimization Routing Matrix — 2026

Task Type | Primary Model | Fallback | Notes
------------------------------------------------
UI Layout Generation | Mid-tier coder | Small LLM | Avoid premium models
Complex Reasoning | High-tier model | Mid-tier | Use only if needed
Ref Analysis | Vision model optimized | Small vision | Batch process
Motion Logic | Mid-tier coder | Small LLM | Deterministic templates
3D Optimization | Specialized reasoning model | High-tier | Use sparingly
Validation | Small LLM | - | Cheap deterministic checks

Rules:
- Default to smallest capable model
- Escalate only if validation fails
- Cache repeated inference
- Batch reference analysis
- Use async orchestration for heavy tasks
