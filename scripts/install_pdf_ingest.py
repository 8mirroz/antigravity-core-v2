#!/usr/bin/env python3
"""
Idempotent Installer for OpenDataLoader PDF 2.5.0 Ingest Adapter
Installs python dependencies via uv, creates inbox/artifact directories,
and safely registers MCP configuration across Antigravity, Hermes, Codex, and Grok.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict

ROOT_DIR = Path(__file__).resolve().parent.parent
PYTHON_DIR = ROOT_DIR / "repos" / "mcp" / "lightrag" / "python"
LIGHTRAG_DIR = ROOT_DIR / "repos" / "mcp" / "lightrag"
INBOX_DIR = Path.home() / ".antigravity" / "pdf-inbox"
INGEST_DIR = Path.home() / ".antigravity" / "pdf-ingest"


def setup_directories() -> None:
    print("→ Ensuring inbox and artifact directories exist...")
    INBOX_DIR.mkdir(parents=True, exist_ok=True)
    INGEST_DIR.mkdir(parents=True, exist_ok=True)
    print(f"  Inbox: {INBOX_DIR}")
    print(f"  Ingest artifacts: {INGEST_DIR}")


def install_python_dependencies() -> None:
    print("→ Installing Python dependencies via uv...")
    if not PYTHON_DIR.exists():
        raise FileNotFoundError(f"Python directory not found: {PYTHON_DIR}")

    # Check uv
    uv_path = shutil.which("uv")
    if not uv_path:
        print("  WARNING: uv not found in PATH; falling back to python3 -m venv")
        venv_dir = PYTHON_DIR / ".venv"
        subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True)
        pip_bin = venv_dir / "bin" / "pip"
        subprocess.run([str(pip_bin), "install", "opendataloader-pdf[hybrid]==2.5.0", "pydantic>=2.0.0"], check=True)
    else:
        # Run uv sync or uv pip install
        subprocess.run(["uv", "venv"], cwd=str(PYTHON_DIR), check=False)
        subprocess.run(
            ["uv", "pip", "install", "opendataloader-pdf[hybrid]==2.5.0", "pydantic>=2.0.0"],
            cwd=str(PYTHON_DIR),
            check=True,
        )
    print("  Python environment setup complete.")


def build_lightrag() -> None:
    print("→ Building LightRAG TypeScript package...")
    subprocess.run(["npm", "run", "build"], cwd=str(LIGHTRAG_DIR), check=True)
    print("  LightRAG built successfully.")


def safe_update_mcp_config(config_path: Path, server_name: str, config_data: Dict[str, Any]) -> None:
    """
    Safely update JSON config file: create .bak backup, apply atomic rename, no secrets logged.
    """
    config_path.parent.mkdir(parents=True, exist_ok=True)

    current_data: Dict[str, Any] = {"mcpServers": {}}
    if config_path.exists():
        # Create backup
        backup_path = config_path.with_suffix(f".json.bak.{int(time.time())}")
        shutil.copy2(config_path, backup_path)
        print(f"  Created backup: {backup_path}")

        try:
            with open(config_path, "r", encoding="utf-8") as f:
                current_data = json.load(f)
        except Exception:
            current_data = {"mcpServers": {}}

    if "mcpServers" not in current_data or not isinstance(current_data["mcpServers"], dict):
        current_data["mcpServers"] = {}

    current_data["mcpServers"][server_name] = config_data

    # Write atomically
    temp_path = config_path.with_suffix(".tmp")
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(current_data, f, indent=2, ensure_ascii=False)
    temp_path.replace(config_path)
    print(f"  Updated MCP config: {config_path}")


def register_mcp_profiles() -> None:
    print("→ Registering PDF-Ingest / LightRAG in user and project MCP configs...")

    lightrag_script = str(LIGHTRAG_DIR / "dist" / "index.js")
    data_dir = str(LIGHTRAG_DIR / "data")

    server_entry = {
        "command": "node",
        "args": [lightrag_script],
        "env": {
            "LIGHTRAG_DATA_DIR": data_dir,
            "ANTIGRAVITY_WORKSPACE": str(ROOT_DIR),
            "LIGHTRAG_EMBEDDING_PROVIDER": "local",
        },
        "description": "OpenDataLoader PDF 2.5.0 + LightRAG PDF Ingest MCP Server",
    }

    target_configs = [
        ROOT_DIR / "configs" / "tooling" / "mcpServers" / "lightrag.json",
        Path.home() / ".antigravity" / "mcp_config.json",
        Path.home() / ".hermes" / "mcp.json",
        Path.home() / ".config" / "hermes" / "mcp.json",
        Path.home() / ".codex" / "mcp.json",
        Path.home() / ".grok" / "mcp.json",
    ]

    for config_path in target_configs:
        try:
            safe_update_mcp_config(config_path, "lightrag", server_entry)
        except Exception as e:
            print(f"  WARNING: Failed to update {config_path}: {e}")


def main() -> None:
    print("=== OpenDataLoader PDF 2.5.0 Installer ===")
    setup_directories()
    install_python_dependencies()
    build_lightrag()
    register_mcp_profiles()
    print("\n✅ PDF Ingest Installation Completed Successfully!")


if __name__ == "__main__":
    main()
