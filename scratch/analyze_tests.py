#!/usr/bin/env python3
"""Analyze test coverage for antigravity-core."""
import ast
import os
import sys

ROOT = "/Users/user/antigravity-core"

# Get all source files
source_files = set()
src_dir = os.path.join(ROOT, "repos/packages/agent-os/src/agent_os")
if os.path.exists(src_dir):
    for f in os.listdir(src_dir):
        if f.endswith(".py") and not f.startswith("__"):
            source_files.add(f.replace(".py", ""))

# Get all test files and what they test
test_files = []
for root, dirs, files in os.walk(os.path.join(ROOT, "repos/packages/agent-os/tests")):
    for f in files:
        if f.startswith("test_") and f.endswith(".py"):
            path = os.path.join(root, f)
            test_files.append(path)

print(f"Total source modules: {len(source_files)}")
print(f"Total test files: {len(test_files)}")

# Map test files to source modules they likely test
test_to_module = {}
for tf in test_files:
    basename = os.path.basename(tf).replace("test_", "").replace(".py", "")
    # e.g., test_memory.py -> memory
    test_to_module[tf] = basename

# Find tested modules
tested_modules = set()
for tf, mod in test_to_module.items():
    # Normalize: model_router -> model_router
    #            ego_router_adapter -> eggent_router_adapter
    tested_modules.add(mod)

print("\n=== Modules WITH tests ===")
for m in sorted(tested_modules):
    print(f"  ✓ {m}")

print("\n=== Modules WITHOUT tests ===")
untested = source_files - tested_modules
for m in sorted(untested):
    print(f"  ✗ {m}.py")

# Check for empty/stub tests
print("\n=== Checking for empty/stub test files ===")
for tf in sorted(test_files):
    try:
        with open(tf) as f:
            content = f.read()
        tree = ast.parse(content)
        funcs = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith('test_')]
        if len(funcs) == 0:
            print(f"  ⚠ EMPTY/STUB: {tf}")
        elif len(funcs) <= 2:
            # Check if functions are just pass or stubs
            for n in ast.walk(tree):
                if isinstance(n, ast.FunctionDef) and n.name.startswith('test_'):
                    if len(n.body) <= 1:
                        print(f"  ⚠ STUB: {tf} (function: {n.name})")
                        break
    except SyntaxError as e:
        print(f"  ❌ SYNTAX ERROR: {tf} - {e}")
    except Exception as e:
        print(f"  ? ERROR: {tf} - {e}")

# Check source files for critical modules
critical_modules = [
    "model_router",  # router logic
    "task_classifier",  # task classification
    "skill_loader",  # skill loading
    "memory",  # memory operations
    "retriever",  # memory operations
    "registry",  # agent orchestration
    "agent_runtime",  # agent orchestration
    "eggent_router_adapter",  # router
    "workflow_router",  # router
]

print("\n=== Critical modules coverage ===")
for mod in sorted(critical_modules):
    if mod in tested_modules:
        print(f"  ✓ {mod}")
    else:
        print(f"  ✗ {mod} (MISSING)")
