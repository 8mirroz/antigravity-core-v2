#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
ROUTER_BASE_URL="${ROUTER_BASE_URL:-http://localhost:20128/v1}"
ROUTER_ORIGIN="${ROUTER_BASE_URL%/v1}"
ROUTER_USE_BARE_MODE="${ROUTER_USE_BARE_MODE:-1}"
ROUTER_ENABLE_MCP="${ROUTER_ENABLE_MCP:-0}"
ROUTER_CLAUDE_DEBUG="${ROUTER_CLAUDE_DEBUG:-0}"

# Load key from .env-router.sh (preferred) or .env-router.bat (compat)
if [[ -f "${SCRIPT_DIR}/.env-router.sh" ]]; then
  # shellcheck disable=SC1091
  source "${SCRIPT_DIR}/.env-router.sh"
elif [[ -f "${SCRIPT_DIR}/.env-router.bat" ]]; then
  if [[ -z "${ROUTER_API_KEY:-}" ]]; then
    ROUTER_API_KEY="$(sed -nE 's/^[[:space:]]*set[[:space:]]+ROUTER_API_KEY=(.*)$/\1/p' "${SCRIPT_DIR}/.env-router.bat" | head -n1 | tr -d '\r')"
    export ROUTER_API_KEY
  fi
elif [[ -f ".env-router.sh" ]]; then
  # shellcheck disable=SC1091
  source ".env-router.sh"
elif [[ -f ".env-router.bat" && -z "${ROUTER_API_KEY:-}" ]]; then
  ROUTER_API_KEY="$(sed -nE 's/^[[:space:]]*set[[:space:]]+ROUTER_API_KEY=(.*)$/\1/p' ".env-router.bat" | head -n1 | tr -d '\r')"
  export ROUTER_API_KEY
fi

if [[ -z "${ROUTER_API_KEY:-}" ]]; then
  echo "[ERROR] ROUTER_API_KEY is not set."
  echo "Create ${SCRIPT_DIR}/.env-router.sh with:"
  echo "  export ROUTER_API_KEY=YOUR_API_KEY_HERE"
  exit 1
fi

TASK="${1:-code}"
CLAUDE_EXTRA_ARGS=()
MODEL="kr/claude-sonnet-4.5"
TEMPERATURE="0.3"
MAX_TOKENS="8192"
ROUTE_REASON="default balanced coding route"

case "${TASK}" in
  sonnet)
    MODEL="kr/claude-sonnet-4.5"; TEMPERATURE="0.25"; MAX_TOKENS="10000"; ROUTE_REASON="agent sonnet route" ;;
  opus)
    MODEL="antigravity/claude-opus-4-6-thinking"; TEMPERATURE="0.2"; MAX_TOKENS="16000"; ROUTE_REASON="agent opus route" ;;
  haiku)
    MODEL="kr/claude-haiku-4.5"; TEMPERATURE="0.25"; MAX_TOKENS="5000"; ROUTE_REASON="agent haiku route" ;;
  qwen-fast)
    MODEL="qw/qwen3-coder-flash"; TEMPERATURE="0.2"; MAX_TOKENS="4096"; ROUTE_REASON="qwen fast alias route" ;;
  qwen-code)
    MODEL="qw/qwen3-coder-plus"; TEMPERATURE="0.25"; MAX_TOKENS="8192"; ROUTE_REASON="qwen code alias route" ;;
  gpt4o)
    MODEL="gh/gpt-4o"; TEMPERATURE="0.3"; MAX_TOKENS="8000"; ROUTE_REASON="gpt-4o alias route" ;;
  gpt54)
    MODEL="cx/gpt-5.4"; TEMPERATURE="0.2"; MAX_TOKENS="16000"; ROUTE_REASON="gpt-5.4 alias route" ;;
  gpt54-mini)
    MODEL="cx/gpt-5.4-mini"; TEMPERATURE="0.2"; MAX_TOKENS="6000"; ROUTE_REASON="gpt-5.4-mini alias route" ;;
  codex53)
    MODEL="cx/gpt-5.3-codex"; TEMPERATURE="0.2"; MAX_TOKENS="12000"; ROUTE_REASON="gpt-5.3-codex alias route" ;;
  codex52)
    MODEL="gh/gpt-5.2-codex"; TEMPERATURE="0.2"; MAX_TOKENS="12000"; ROUTE_REASON="gpt-5.2-codex alias route" ;;
  codex51-max)
    MODEL="cx/gpt-5.1-codex-max"; TEMPERATURE="0.2"; MAX_TOKENS="16000"; ROUTE_REASON="gpt-5.1-codex-max alias route" ;;
  gfast)
    MODEL="antigravity/gemini-3-flash"; TEMPERATURE="0.2"; MAX_TOKENS="6000"; ROUTE_REASON="gemini fast alias route" ;;
  gpro)
    MODEL="antigravity/gemini-3.1-pro-low"; TEMPERATURE="0.2"; MAX_TOKENS="14000"; ROUTE_REASON="gemini pro alias route" ;;
  qwen-vision)
    MODEL="qw/vision-model"; TEMPERATURE="0.2"; MAX_TOKENS="8192"; ROUTE_REASON="qwen vision alias route" ;;
  fast)
    MODEL="qw/qwen3-coder-flash"; TEMPERATURE="0.2"; MAX_TOKENS="4096"; ROUTE_REASON="fast cheap coding route" ;;
  code)
    MODEL="qw/qwen3-coder-plus"; TEMPERATURE="0.25"; MAX_TOKENS="8192"; ROUTE_REASON="primary coding route" ;;
  smart)
    MODEL="kr/claude-sonnet-4.5"; TEMPERATURE="0.25"; MAX_TOKENS="10000"; ROUTE_REASON="high quality balanced route" ;;
  review)
    MODEL="antigravity/claude-opus-4-6-thinking"; TEMPERATURE="0.2"; MAX_TOKENS="16000"; ROUTE_REASON="deep audit and reasoning route" ;;
  architect)
    MODEL="cx/gpt-5.4"; TEMPERATURE="0.2"; MAX_TOKENS="16000"; ROUTE_REASON="architecture and system design route" ;;
  codex)
    MODEL="gh/gpt-5.2-codex"; TEMPERATURE="0.2"; MAX_TOKENS="12000"; ROUTE_REASON="codex execution route" ;;
  codexmax)
    MODEL="cx/gpt-5.1-codex-max"; TEMPERATURE="0.2"; MAX_TOKENS="16000"; ROUTE_REASON="max depth codex route" ;;
  mini)
    MODEL="cx/gpt-5.4-mini"; TEMPERATURE="0.2"; MAX_TOKENS="6000"; ROUTE_REASON="small fast assistant route" ;;
  legacy-codex)
    MODEL="cx/gpt-5.3-codex"; TEMPERATURE="0.2"; MAX_TOKENS="12000"; ROUTE_REASON="legacy codex route" ;;
  vision)
    MODEL="qw/vision-model"; TEMPERATURE="0.2"; MAX_TOKENS="8192"; ROUTE_REASON="vision route" ;;
  gemini-fast)
    MODEL="antigravity/gemini-3-flash"; TEMPERATURE="0.2"; MAX_TOKENS="6000"; ROUTE_REASON="fast gemini route" ;;
  gemini-pro)
    MODEL="antigravity/gemini-3.1-pro-low"; TEMPERATURE="0.2"; MAX_TOKENS="14000"; ROUTE_REASON="deep gemini route" ;;
  cheap)
    MODEL="kr/claude-haiku-4.5"; TEMPERATURE="0.25"; MAX_TOKENS="5000"; ROUTE_REASON="cheap low latency route" ;;
  general)
    MODEL="gh/gpt-4o"; TEMPERATURE="0.3"; MAX_TOKENS="8000"; ROUTE_REASON="general multimodal route" ;;
  coder)
    MODEL="qw/coder-model"; TEMPERATURE="0.2"; MAX_TOKENS="10000"; ROUTE_REASON="generic coder route" ;;
esac

# Manual model override: 2nd arg, unless it is a Claude CLI flag.
if [[ -n "${2:-}" && "${2}" != --* ]]; then
  MODEL="${2}"
  ROUTE_REASON="manual model override"
  if [[ $# -gt 2 ]]; then
    CLAUDE_EXTRA_ARGS=("${@:3}")
  fi
elif [[ $# -gt 1 ]]; then
  CLAUDE_EXTRA_ARGS=("${@:2}")
fi

export OPENAI_BASE_URL="${ROUTER_ORIGIN}/v1"
export OPENAI_API_KEY="${ROUTER_API_KEY}"
export CLAUDE_BASE_URL="${ROUTER_BASE_URL}"
export CLAUDE_API_KEY="${ROUTER_API_KEY}"
export CLAUDE_MODEL="${MODEL}"
export ANTHROPIC_BASE_URL="${ROUTER_ORIGIN}"
export ANTHROPIC_API_KEY="${ROUTER_API_KEY}"
export ANTHROPIC_AUTH_TOKEN="${ROUTER_API_KEY}"
export MODEL
export TEMPERATURE
export MAX_TOKENS
export DEFAULT_MODEL="${MODEL}"
export API_BASE_URL="${ROUTER_BASE_URL}"
export API_KEY="${ROUTER_API_KEY}"
export ANTIGRAVITY_ROOT="${REPO_ROOT}"
export LIGHTRAG_PATH="${LIGHTRAG_PATH:-${REPO_ROOT}/repos/mcp/lightrag}"

SETTINGS_FILE="${REPO_ROOT}/.claude/settings.json"
RUNTIME_SETTINGS_FILE=""
ACTIVE_SKILLS_FILE="${REPO_ROOT}/.agent/skills/.active_set_manifest.json"
AWESOME_PACK_DIR="${REPO_ROOT}/repos/skills/awesome-claude-code"
AWESOME_INDEX_FILE="${AWESOME_PACK_DIR}/THE_RESOURCES_TABLE.csv"
LOCAL_CLAUDE_TEMPLATES_DIR="${REPO_ROOT}/templates/claude-code"
CLAUDE_TEMPLATE_INSTALLER="${REPO_ROOT}/scripts/install_claude_templates.sh"

if [[ "${ROUTER_SYNC_TEMPLATES:-1}" == "1" ]]; then
  if [[ -x "${CLAUDE_TEMPLATE_INSTALLER}" ]]; then
    if [[ ! -f "${REPO_ROOT}/.claude/commands/context-prime.md" || ! -f "${REPO_ROOT}/.claude/settings.json" ]]; then
      bash "${CLAUDE_TEMPLATE_INSTALLER}" --target "${REPO_ROOT}" >/dev/null || true
    fi
  fi
fi

MCP_CONFIG_FILES=()
if [[ "${ROUTER_ENABLE_MCP}" == "1" ]]; then
  for cfg in \
    "${REPO_ROOT}/configs/tooling/mcpServers/omniroute.json" \
    "${REPO_ROOT}/configs/tooling/mcpServers/agent-pool.json" \
    "${REPO_ROOT}/configs/tooling/mcpServers/lightrag.json" \
    "${REPO_ROOT}/configs/tooling/mcpServers/magic21st.json"; do
    if [[ -f "${cfg}" ]]; then
      MCP_CONFIG_FILES+=("${cfg}")
    fi
  done
fi

MERGED_MCP_CONFIG=""
if [[ ${#MCP_CONFIG_FILES[@]} -gt 0 ]]; then
  MERGED_MCP_CONFIG="$(mktemp -t claude-mcp-config)"
  python3 - "${MERGED_MCP_CONFIG}" "${MCP_CONFIG_FILES[@]}" <<'PY'
import json
import os
import re
import sys
from pathlib import Path

out_path = Path(sys.argv[1])
source_files = [Path(p) for p in sys.argv[2:]]

allowed_keys = {
    "command",
    "args",
    "env",
    "cwd",
    "timeout",
    "transport",
    "url",
    "headers",
}

var_pattern = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}")

def expand_vars(value):
    if isinstance(value, str):
        return var_pattern.sub(lambda m: os.environ.get(m.group(1), m.group(0)), value)
    if isinstance(value, list):
        return [expand_vars(v) for v in value]
    if isinstance(value, dict):
        return {k: expand_vars(v) for k, v in value.items()}
    return value

def normalize_servers(data):
    if isinstance(data, dict) and "mcpServers" in data and isinstance(data["mcpServers"], dict):
        return data["mcpServers"]
    if isinstance(data, dict):
        return data
    return {}

merged = {"mcpServers": {}}
for path in source_files:
    if not path.exists():
        continue
    raw = json.loads(path.read_text(encoding="utf-8"))
    servers = normalize_servers(raw)
    for name, cfg in servers.items():
        if not isinstance(cfg, dict):
            continue
        sanitized = {k: expand_vars(v) for k, v in cfg.items() if k in allowed_keys}
        merged["mcpServers"][name] = sanitized

out_path.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
PY
  trap 'if [[ "${ROUTER_KEEP_MCP_BUNDLE:-0}" != "1" && -n "${MERGED_MCP_CONFIG}" && -f "${MERGED_MCP_CONFIG}" ]]; then rm -f "${MERGED_MCP_CONFIG}"; fi' EXIT
fi

RUNTIME_SETTINGS_FILE="$(mktemp -t claude-router-settings)"
python3 - "${SETTINGS_FILE}" "${RUNTIME_SETTINGS_FILE}" <<'PY'
import json
import os
import sys
from pathlib import Path

source = Path(sys.argv[1])
target = Path(sys.argv[2])

settings = {}
if source.exists():
    settings = json.loads(source.read_text(encoding="utf-8"))

env = dict(settings.get("env") or {})
env.update(
    {
        "ANTHROPIC_BASE_URL": os.environ["ANTHROPIC_BASE_URL"],
        "ANTHROPIC_API_KEY": os.environ["ANTHROPIC_API_KEY"],
        "ANTHROPIC_AUTH_TOKEN": os.environ["ANTHROPIC_AUTH_TOKEN"],
        "CLAUDE_CODE_AUTO_COMPACT_WINDOW": os.environ.get("CLAUDE_CODE_AUTO_COMPACT_WINDOW", "128000"),
    }
)
settings["env"] = env
settings["model"] = os.environ["MODEL"]
settings["disableLoginPrompt"] = True

target.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")
PY

cleanup_runtime_files() {
  if [[ "${ROUTER_KEEP_MCP_BUNDLE:-0}" != "1" && -n "${MERGED_MCP_CONFIG}" && -f "${MERGED_MCP_CONFIG}" ]]; then
    rm -f "${MERGED_MCP_CONFIG}"
  fi
  if [[ "${ROUTER_KEEP_SETTINGS:-0}" != "1" && -n "${RUNTIME_SETTINGS_FILE}" && -f "${RUNTIME_SETTINGS_FILE}" ]]; then
    rm -f "${RUNTIME_SETTINGS_FILE}"
  fi
}
trap cleanup_runtime_files EXIT

APPEND_SYSTEM_PROMPT=$(
  cat <<EOF
Antigravity workspace bootstrap (critical):
- CWD must be ${REPO_ROOT}.
- Mandatory governance order: AGENTS.md -> RULES.md -> configs/rules/WORKSPACE_STANDARD.md.
- Use active skills from .agent/skills and manifest ${ACTIVE_SKILLS_FILE}.
- Prefer MCP tools first when available; bootstrap MCP from configs/tooling/mcpServers/*.json.
- Optional curated pack path: ${AWESOME_PACK_DIR}
- Pack index: ${AWESOME_INDEX_FILE}
- Local Claude templates path: ${LOCAL_CLAUDE_TEMPLATES_DIR}
- Use pack as reference/source index only. Do not blindly copy external resources without license check.
- Architecture/style constraints are repository-first. Keep changes minimal and production-grade.
EOF
)

echo
echo "====================================="
echo "Task:        ${TASK}"
echo "Route:       ${ROUTE_REASON}"
echo "Endpoint:    ${ANTHROPIC_BASE_URL}"
echo "Model:       ${MODEL}"
echo "Temperature: ${TEMPERATURE}"
echo "Max Tokens:  ${MAX_TOKENS}"
echo "Repo Root:   ${REPO_ROOT}"
echo "MCP Configs: ${#MCP_CONFIG_FILES[@]}"
echo "MCP Enabled: ${ROUTER_ENABLE_MCP}"
echo "Bare Mode:   ${ROUTER_USE_BARE_MODE}"
if [[ -n "${MERGED_MCP_CONFIG}" ]]; then
  echo "MCP Bundle:  ${MERGED_MCP_CONFIG}"
fi
echo "Settings:    ${RUNTIME_SETTINGS_FILE}"
echo "====================================="
echo

if [[ "${ROUTER_DRY_RUN:-0}" == "1" ]]; then
  echo "[DRY RUN] Claude settings: ${RUNTIME_SETTINGS_FILE}"
  if [[ ${#MCP_CONFIG_FILES[@]} -gt 0 ]]; then
    printf '[DRY RUN] MCP: %s\n' "${MCP_CONFIG_FILES[@]}"
  else
    echo "[DRY RUN] MCP: none"
  fi
  if [[ -n "${MERGED_MCP_CONFIG}" ]]; then
    echo "[DRY RUN] Merged MCP config preview:"
    sed -n '1,200p' "${MERGED_MCP_CONFIG}"
  fi
  echo "[DRY RUN] Environment prepared. Command not executed."
  exit 0
fi

if [[ -n "${ROUTER_RUN_CMD:-}" ]]; then
  cd "${REPO_ROOT}"
  exec bash -lc "${ROUTER_RUN_CMD}"
elif command -v claude >/dev/null 2>&1; then
  cd "${REPO_ROOT}"
  CLAUDE_ARGS=(
    --add-dir "${REPO_ROOT}"
    --add-dir "${AWESOME_PACK_DIR}"
    --add-dir "${LOCAL_CLAUDE_TEMPLATES_DIR}"
    --add-dir "${REPO_ROOT}/.agent/skills"
    --settings "${RUNTIME_SETTINGS_FILE}"
    --setting-sources project
    --append-system-prompt "${APPEND_SYSTEM_PROMPT}"
    --model "${MODEL}"
  )
  if [[ "${ROUTER_CLAUDE_DEBUG}" == "1" ]]; then
    CLAUDE_ARGS+=(--debug api)
  fi
  if [[ "${ROUTER_USE_BARE_MODE}" == "1" ]]; then
    CLAUDE_ARGS+=(--bare)
  fi
  if [[ -n "${MERGED_MCP_CONFIG}" ]]; then
    CLAUDE_ARGS+=(--mcp-config "${MERGED_MCP_CONFIG}")
  fi
  if [[ ${#CLAUDE_EXTRA_ARGS[@]} -gt 0 ]]; then
    CLAUDE_ARGS+=("${CLAUDE_EXTRA_ARGS[@]}")
  fi
  exec claude "${CLAUDE_ARGS[@]}"
elif [[ -f "${REPO_ROOT}/index.js" ]]; then
  cd "${REPO_ROOT}"
  exec node index.js
else
  echo "[ERROR] No entrypoint found."
  echo "Set ROUTER_DRY_RUN=1 to validate env only, or run:"
  echo "  ROUTER_RUN_CMD='npm start' bash ${SCRIPT_DIR}/claudecode_free.bat ${TASK}"
  exit 1
fi
