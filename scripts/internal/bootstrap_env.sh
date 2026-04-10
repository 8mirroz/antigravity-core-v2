#!/usr/bin/env bash
set -euo pipefail

if git rev-parse --show-toplevel >/dev/null 2>&1; then
  ROOT="$(git rev-parse --show-toplevel)"
else
  ROOT="$(cd "$(dirname "$0")/.." && pwd)"
fi

PY_BIN="/opt/homebrew/bin/python3.12"
UV_BIN="/opt/homebrew/opt/uv/bin/uv"
NOTEBOOKLM_VENV="$HOME/.antigravity/venvs/notebooklm-py-0.3.4-arm64"
NOTEBOOKLM_CFG="$ROOT/configs/tooling/notebooklm_integration.json"

echo "[bootstrap] repo root: $ROOT"

if ! command -v brew >/dev/null 2>&1; then
  echo "[bootstrap] ERROR: Homebrew is required but not found in PATH" >&2
  exit 2
fi

if [[ ! -x "$PY_BIN" ]]; then
  echo "[bootstrap] installing python@3.12 via Homebrew"
  brew install python@3.12
fi

if [[ ! -x "$UV_BIN" ]]; then
  echo "[bootstrap] installing uv via Homebrew"
  brew install uv
fi

mkdir -p "$HOME/.local/bin"
ln -sf "$UV_BIN" "$HOME/.local/bin/uv"
ln -sf "$PY_BIN" "$HOME/.local/bin/python3.12"

echo "[bootstrap] uv: $(command -v uv)"
echo "[bootstrap] python: $PY_BIN"

if ! command -v qmd >/dev/null 2>&1; then
  echo "[bootstrap] installing qmd via npm"
  npm i -g @tobilu/qmd@2.1.0
fi

echo "[bootstrap] preparing NotebookLM venv: $NOTEBOOKLM_VENV"
"$PY_BIN" -m venv "$NOTEBOOKLM_VENV"
"$NOTEBOOKLM_VENV/bin/python3" -m pip install --upgrade pip
"$NOTEBOOKLM_VENV/bin/python3" -m pip install "notebooklm-py[browser,cookies]==0.3.4"
"$NOTEBOOKLM_VENV/bin/python3" -m playwright install chromium

mkdir -p "$HOME/.antigravity/antigravity/bin"
ln -sf "$NOTEBOOKLM_VENV/bin/notebooklm" "$HOME/.antigravity/antigravity/bin/notebooklm"

echo "[bootstrap] updating notebooklm python_bin in config"
if [[ ! -f "$NOTEBOOKLM_CFG" ]]; then
  echo "[bootstrap] ERROR: notebooklm config not found: $NOTEBOOKLM_CFG" >&2
  exit 2
fi

"$PY_BIN" - <<PY
import json
from pathlib import Path
cfg = Path("$NOTEBOOKLM_CFG")
data = json.loads(cfg.read_text(encoding="utf-8"))
data["python_bin"] = "$NOTEBOOKLM_VENV/bin/python3"
cfg.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("updated", cfg)
PY

echo "[bootstrap] syncing active skills"
python3 "$ROOT/repos/packages/agent-os/scripts/swarmctl.py" publish-skills >/dev/null

echo "[bootstrap] done"
echo "[bootstrap] next checks:"
echo "  bash scripts/system_health_check.sh"
echo "  python3 repos/packages/agent-os/scripts/swarmctl.py doctor"
