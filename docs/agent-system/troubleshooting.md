# Troubleshooting Agent System

## Common Issues
### Missing Runtime Mapping
**Error:** `Agent ID not found in adapter map.`
**Fix:** Add the canonical ID to `configs/adapters/.../agent-map.yaml`.

### Schema Validation Failure
**Error:** `Invalid fields in agent frontmatter`
**Fix:** Validate the `.md` file using `agent.schema.yaml`. Remove undefined fields.

### Workflow Stuck
**Error:** `Workflow missing completion_criteria`
**Fix:** Ensure the workflow specifies atomic completion conditions in `configs/registry/workflows/`.
