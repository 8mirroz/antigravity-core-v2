#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

fail() { echo "[21st-validate] ERROR: $*" >&2; exit 1; }
warn() { echo "[21st-validate] WARN: $*" >&2; }
info() { echo "[21st-validate] $*"; }

required_files=(
  "docs/integrations/21st/21ST_FULL_INTEGRATION_STRATEGY.md"
  "docs/integrations/21st/21ST_CAPABILITY_MATRIX.md"
  "docs/integrations/21st/21ST_PHASE_ROUTING_RULES.md"
  "docs/integrations/21st/21ST_TESTING_AND_BENCHMARK_PLAN.md"
  "docs/integrations/21st/21ST_GOVERNANCE_AND_ROLLBACK.md"
  "configs/integrations/21st/integration_registry.yaml"
  "configs/integrations/21st/routing_policy.yaml"
  "configs/integrations/21st/adapter_contracts.yaml"
  "configs/integrations/21st/template_import_policy.yaml"
  "configs/integrations/21st/observability_bridge.yaml"
  "configs/skills/21st-mcp-usage/SKILL.md"
  "configs/skills/21st-magic-usage/SKILL.md"
  "configs/skills/21st-agents-runtime/SKILL.md"
  ".agent/skills/21st-mcp-usage/SKILL.md"
  ".agent/skills/21st-magic-usage/SKILL.md"
  ".agent/skills/21st-agents-runtime/SKILL.md"
)

for f in "${required_files[@]}"; do
  [[ -f "$f" ]] || fail "missing required file: $f"
done

info "required files exist"

# Basic semantic checks (yaml keys and markdown headers)
for y in configs/integrations/21st/*.yaml; do
  grep -q '^version:' "$y" || fail "missing version in $y"
  grep -q '^source_of_truth:' "$y" || fail "missing source_of_truth in $y"
done

grep -q 'kill_switches:' configs/integrations/21st/integration_registry.yaml || fail "kill_switches missing"
grep -q 'route_rules:' configs/integrations/21st/routing_policy.yaml || fail "route_rules missing"
grep -q 'adapters:' configs/integrations/21st/adapter_contracts.yaml || fail "adapters section missing"
grep -q 'scoring:' configs/integrations/21st/template_import_policy.yaml || fail "scoring missing"
grep -q 'required_fields:' configs/integrations/21st/observability_bridge.yaml || fail "required_fields missing"

for md in docs/integrations/21st/*.md; do
  grep -q '^## Purpose' "$md" || fail "missing '## Purpose' in $md"
  grep -q '^## Source Of Truth' "$md" || fail "missing '## Source Of Truth' in $md"
  grep -q '^## Consumers' "$md" || fail "missing '## Consumers' in $md"
  grep -q '^## Validation Rules' "$md" || fail "missing '## Validation Rules' in $md"
done

# Optional deep YAML parse if PyYAML is installed
if python3 - <<'PY'
import importlib.util
import sys
sys.exit(0 if importlib.util.find_spec('yaml') else 1)
PY
then
  info "PyYAML detected, running strict parse"
  python3 - <<'PY'
import yaml
from pathlib import Path
for p in Path('configs/integrations/21st').glob('*.yaml'):
    with p.open('r', encoding='utf-8') as f:
        yaml.safe_load(f)
print('strict yaml parse: ok')
PY
else
  warn "PyYAML not installed, strict parse skipped"
fi

info "validation passed"
