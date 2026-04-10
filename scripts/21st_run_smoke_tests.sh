#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

run_id="$(date +%Y%m%d_%H%M%S)"
out_dir="reports/integrations/21st/smoke"
out_file="$out_dir/smoke_${run_id}.json"
mkdir -p "$out_dir"

global_enabled="${INTEGRATION_21ST_GLOBAL_ENABLED:-1}"
mcp_enabled="${INTEGRATION_21ST_MCP_ENABLED:-1}"
magic_enabled="${INTEGRATION_21ST_MAGIC_ENABLED:-1}"
agents_enabled="${INTEGRATION_21ST_AGENTS_ENABLED:-1}"

# Local smoke checks validate policy/contracts presence and kill-switch behavior.
status="pass"
failures=()

[[ -f configs/integrations/21st/integration_registry.yaml ]] || failures+=("missing integration_registry")
[[ -f configs/integrations/21st/routing_policy.yaml ]] || failures+=("missing routing_policy")
[[ -f configs/integrations/21st/adapter_contracts.yaml ]] || failures+=("missing adapter_contracts")

if [[ "$global_enabled" != "1" ]]; then
  failures+=("global integration disabled via kill switch")
fi

if [[ ${#failures[@]} -gt 0 ]]; then
  status="fail"
fi

if [[ ${#failures[@]} -gt 0 ]]; then
  failures_json="$(printf '%s\n' "${failures[@]}" | python3 -c 'import json,sys; print(json.dumps([line.strip() for line in sys.stdin if line.strip()]))')"
else
  failures_json='[]'
fi

python3 - <<PY
import json
from datetime import datetime
report = {
  "run_id": "${run_id}",
  "timestamp": datetime.utcnow().isoformat() + "Z",
  "status": "${status}",
  "checks": {
    "global_enabled": "${global_enabled}",
    "mcp_enabled": "${mcp_enabled}",
    "magic_enabled": "${magic_enabled}",
    "agents_enabled": "${agents_enabled}",
  },
  "failures": ${failures_json}
}
with open("${out_file}", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print("smoke report:", "${out_file}")
print("status:", report["status"])
PY

if [[ "$status" != "pass" ]]; then
  echo "[21st-smoke] failed" >&2
  exit 1
fi

echo "[21st-smoke] passed"
