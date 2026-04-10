# Metrics Dashboard V1

Обязательные метрики системы Antigravity OS v3 (на основе `AGENT_OS_TRACE_FILE`):

| Метрика | Формула | Target | Источник |
|---|---|---|---|
| Pass Rate | `success_tasks / total_tasks` | ≥ 95% | TRACE_FILE |
| Tool Success Rate | `tool_success / tool_total` | ≥ 92% | TRACE_FILE |
| Flake Rate | `flaky_runs / total_runs` | ≤ 3% | TRACE_FILE |
| Ralph Best-of-N Uplift | `best_score - first_score` | > 0.05 | Ralph Loop |
| Free Model Coverage | `free_tier_tasks / total_tasks` | ≥ 80% | TRACE_FILE |
| KI Capture Rate | `ki_generated / c3plus_tasks` | ≥ 70% | Retro workflow |
| Pattern Reuse Rate | `reused / total_patterns` | growing | docs/patterns/ |
| Escalation Rate | `escalated / total` | ≤ 15% | TRACE_FILE |
