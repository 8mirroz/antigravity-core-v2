#!/usr/bin/env python3
"""Check test files for import/syntax errors."""
import ast
import os
import sys

ROOT = "/Users/user/antigravity-core/repos/packages/agent-os/tests"

broken = []
for root, dirs, files in os.walk(ROOT):
    for f in files:
        if f.startswith("test_") and f.endswith(".py"):
            path = os.path.join(root, f)
            try:
                with open(path) as fh:
                    ast.parse(fh.read())
            except SyntaxError as e:
                broken.append((path, "SYNTAX ERROR", str(e)))

if broken:
    print("=== BROKEN TEST FILES ===")
    for path, err_type, msg in broken:
        print(f"{err_type}: {path}")
        print(f"  {msg}")
else:
    print("No syntax errors found in test files")
