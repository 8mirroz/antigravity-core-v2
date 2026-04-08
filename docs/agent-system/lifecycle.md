# Agent Lifecycle

1. **Creation**: Define an agent using `AGENT.md` template in `configs/registry/agents/`.
2. **Validation**: Run the registration linter to verify schema adherence.
3. **Adapter Mapping**: Map the agent in `configs/adapters/(antigravity|hermes)/agent-map.yaml`.
4. **Testing**: Run QA checks in sandbox.
5. **Deployment**: Merge to main config tree.
6. **Deprecation**: Move to `configs/registry/archive/` and update routing maps.
