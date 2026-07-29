#!/usr/bin/env python3
"""
Unified CLI Launcher for OpenDataLoader PDF 2.5.0 + LightRAG Ingest
Usage:
    python3 scripts/pdf_ingest_launcher.py status
    python3 scripts/pdf_ingest_launcher.py doctor
    python3 scripts/pdf_ingest_launcher.py extract --pdf ~/.antigravity/pdf-inbox/sample.pdf
    python3 scripts/pdf_ingest_launcher.py ingest --pdf ~/.antigravity/pdf-inbox/sample.pdf
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
EXTRACTOR_SCRIPT = ROOT_DIR / "repos" / "mcp" / "lightrag" / "python" / "pdf_extractor.py"
LIGHTRAG_DIR = ROOT_DIR / "repos" / "mcp" / "lightrag"


def run_doctor() -> bool:
    print("=== OpenDataLoader PDF System Doctor ===")

    # 1. Check Python extractor script
    if EXTRACTOR_SCRIPT.exists():
        print("  [OK] Extractor engine script present:", EXTRACTOR_SCRIPT)
    else:
        print("  [FAIL] Extractor engine script missing!")
        return False

    # 2. Run extractor status
    try:
        res = subprocess.run(
            [sys.executable, str(EXTRACTOR_SCRIPT), "status"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=10,
        )
        if res.returncode == 0:
            status_data = json.loads(res.stdout)
            print("  [OK] OpenDataLoader Version:", status_data.get("version"))
            print("  [OK] JDK Available:", status_data.get("jdk", {}).get("available"))
            print("  [OK] JDK Version:", status_data.get("jdk", {}).get("version"))
            print("  [OK] Inbox Dir:", status_data.get("inbox_dir"))
            print("  [OK] Workspace Dir:", status_data.get("workspace_dir"))
        else:
            print("  [FAIL] Extractor status check failed:", res.stderr)
            return False
    except Exception as e:
        print("  [FAIL] Failed to execute status check:", e)
        return False

    # 3. Check LightRAG build
    dist_file = LIGHTRAG_DIR / "dist" / "index.js"
    if dist_file.exists():
        print("  [OK] LightRAG built at:", dist_file)
    else:
        print("  [WARN] LightRAG build missing (run 'npm run build' in repos/mcp/lightrag)")

    # 4. Check MCP config files
    configs = [
        Path.home() / ".antigravity" / "mcp_config.json",
        Path.home() / ".hermes" / "mcp.json",
        Path.home() / ".codex" / "mcp.json",
        Path.home() / ".grok" / "mcp.json",
    ]

    for cfg in configs:
        if cfg.exists():
            print(f"  [OK] MCP Config found: {cfg}")
        else:
            print(f"  [INFO] MCP Config absent: {cfg}")

    print("\n✅ System Doctor Pass completed!")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="OpenDataLoader PDF Ingest Launcher")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("status", help="Get OpenDataLoader and JDK health status")
    subparsers.add_parser("doctor", help="Run comprehensive environment doctor check")

    extract_p = subparsers.add_parser("extract", help="Extract PDF without indexing into LightRAG")
    extract_p.add_argument("--pdf", required=True, help="Path to input PDF file")
    extract_p.add_argument("--mode", choices=["auto", "hybrid", "fast", "external-hybrid"], default="auto")
    extract_p.add_argument("--sanitize-pii", action="store_true")

    ingest_p = subparsers.add_parser("ingest", help="Extract PDF and ingest into LightRAG")
    ingest_p.add_argument("--pdf", required=True, help="Path to input PDF file")
    ingest_p.add_argument("--mode", choices=["auto", "hybrid", "fast", "external-hybrid"], default="auto")
    ingest_p.add_argument("--sanitize-pii", action="store_true")

    args = parser.parse_args()

    if args.command == "doctor":
        success = run_doctor()
        sys.exit(0 if success else 1)

    elif args.command == "status":
        subprocess.run([sys.executable, str(EXTRACTOR_SCRIPT), "status"], check=True)

    elif args.command in ("extract", "ingest"):
        cmd_args = [
            sys.executable,
            str(EXTRACTOR_SCRIPT),
            "extract",
            "--pdf",
            args.pdf,
            "--mode",
            args.mode,
        ]
        if args.sanitize_pii:
            cmd_args.append("--sanitize-pii")

        res = subprocess.run(cmd_args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0:
            print(res.stderr or res.stdout, file=sys.stderr)
            sys.exit(res.returncode)

        print(res.stdout)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
