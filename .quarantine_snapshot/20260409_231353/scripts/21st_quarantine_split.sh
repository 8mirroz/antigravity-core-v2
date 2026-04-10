#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

run_id="$(date +%Y%m%d_%H%M%S)"
report_dir="reports/integrations/21st/workdir"
mkdir -p "$report_dir"

all_file="$report_dir/status_${run_id}.txt"
intentional_file="$report_dir/intentional_${run_id}.txt"
noise_file="$report_dir/noise_${run_id}.txt"
unknown_file="$report_dir/unknown_${run_id}.txt"
summary_file="$report_dir/summary_${run_id}.md"

git status --porcelain > "$all_file"

patterns_intentional='^(configs/integrations/21st/|docs/integrations/21st/|configs/skills/21st-|\.agent/skills/21st-|scripts/21st_|repos/adapters/21st/|repos/packages/agent-os/src/agent_os/integration_21st_policy\.py|repos/packages/agent-os/src/agent_os/workflow_router\.py|repos/packages/agent-os/src/agent_os/runtime_registry\.py|repos/packages/agent-os/src/agent_os/runtime_providers/twentyfirst_agents\.py|repos/packages/agent-os/src/agent_os/runtime_providers/__init__\.py|repos/packages/agent-os/scripts/swarmctl\.py|\.github/workflows/21st-integration\.yml|repos/packages/agent-os/tests/test_integration_21st_policy\.py|repos/packages/agent-os/tests/test_swarmctl_21st_integration\.py|repos/packages/agent-os/tests/test_workflow_router_21st_enrichment\.py)$'
patterns_noise='^(logs/|outputs/|runtime/|tmp/|\.agent/memory/|\.agent/runtime/|repos/packages/agent-os/logs/|reports/integrations/21st/smoke/|reports/integrations/21st/benchmarks/)'

awk '{print $2}' "$all_file" | rg "$patterns_intentional" > "$intentional_file" || true
awk '{print $2}' "$all_file" | rg "$patterns_noise" > "$noise_file" || true
awk '{print $2}' "$all_file" | rg -v "$patterns_intentional" | rg -v "$patterns_noise" > "$unknown_file" || true

intentional_count=$(wc -l < "$intentional_file" | tr -d ' ')
noise_count=$(wc -l < "$noise_file" | tr -d ' ')
unknown_count=$(wc -l < "$unknown_file" | tr -d ' ')

q_branch="quarantine/workdir-${run_id}"
q_dir="${ROOT%/*}/antigravity-core-quarantine-${run_id}"

git worktree add "$q_dir" -b "$q_branch" HEAD >/dev/null 2>&1 || true

snapshot_dir="$q_dir/.quarantine_snapshot/${run_id}"
mkdir -p "$snapshot_dir"
cp "$unknown_file" "$snapshot_dir/unknown_files.txt"

while IFS= read -r rel; do
  [[ -z "$rel" ]] && continue
  if [[ -f "$ROOT/$rel" ]]; then
    mkdir -p "$snapshot_dir/$(dirname "$rel")"
    cp "$ROOT/$rel" "$snapshot_dir/$rel"
  fi
done < "$unknown_file"

cat > "$summary_file" <<MD
# 21st Quarantine Split Summary

- run_id: \
  \
  ${run_id}
- root: ${ROOT}
- quarantine_worktree: ${q_dir}
- quarantine_branch: ${q_branch}

## Counts
- intentional: ${intentional_count}
- noise: ${noise_count}
- unknown: ${unknown_count}

## Files
- all: ${all_file}
- intentional: ${intentional_file}
- noise: ${noise_file}
- unknown: ${unknown_file}

## Snapshot
- unknown snapshot: ${snapshot_dir}

## Notes
- No destructive operations were executed.
- Current worktree state is unchanged.
MD

echo "[21st-quarantine] summary: $summary_file"
echo "[21st-quarantine] quarantine worktree: $q_dir"
