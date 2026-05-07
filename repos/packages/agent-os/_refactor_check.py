#!/usr/bin/env python3
"""Refactoring analysis script for agent-os."""
import ast, sys
from pathlib import Path
from collections import defaultdict

src = Path("src/agent_os")
issues = {"large_files": [], "large_funcs": [], "bare_except": [], "no_type_hints": [], "dup_imports": [], "unused_vars": []}

# Track imports per file
imports_per_file = defaultdict(set)
all_imports = defaultdict(list)

for f in sorted(src.rglob("*.py")):
    try:
        with open(f) as fp:
            content = fp.read()
        tree = ast.parse(content, str(f))
    except Exception:
        continue

    rel = f.relative_to(src)
    lines = content.count('\n') + 1

    if lines > 500:
        issues["large_files"].append(f"{rel} ({lines} lines)")

    file_imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                file_imports.append(alias.name.split('.')[0])
                all_imports[alias.name.split('.')[0]].append(str(rel))
        if isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            file_imports.append(mod.split('.')[0])
            all_imports[mod.split('.')[0]].append(str(rel))

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            fn_lines = (node.end_lineno - node.lineno + 1) if node.end_lineno else 0
            if fn_lines > 100:
                issues["large_funcs"].append(f"{rel}:{node.lineno} {node.name}() ({fn_lines} lines)")

            # Check for bare except
            for child in ast.walk(node):
                if isinstance(child, ast.ExceptHandler):
                    if child.type is None:
                        issues["bare_except"].append(f"{rel}:{child.lineno} {node.name}()")

            # Check type hints
            if node.returns is None and not node.name.startswith("_"):
                if not any(a.annotation for a in node.args.args):
                    has_hint = False
                else:
                    has_hint = bool(node.returns) or any(a.annotation for a in node.args.args)
                if not has_hint:
                    issues["no_type_hints"].append(f"{rel}:{node.lineno} {node.name}()")

    imports_per_file[str(rel)] = set(file_imports)

# Circular import detection
circular = []
imported_by = defaultdict(list)
for mod, files in all_imports.items():
    if mod in ["agent_os", "agentos"]:
        for f in files:
            imported_by[mod].append(f)

print("=== LARGE FILES (>500 lines) ===")
for i in issues["large_files"]: print(f"  {i}")

print("\n=== LARGE FUNCTIONS (>100 lines) ===")
for i in sorted(issues["large_funcs"]): print(f"  {i}")

print("\n=== BARE EXCEPT (except: / except: pass) ===")
for i in sorted(set(issues["bare_except"])): print(f"  {i}")

print("\n=== FILES MISSING TYPE HINTS ON FUNCTIONS ===")
seen = set()
for i in sorted(issues["no_type_hints"]):
    f = i.split(':')[0]
    if f not in seen:
        seen.add(f)
        print(f"  {i}")

print("\n=== DUPLICATE CODE PATTERNS ===")
# Detect duplicate functions by name across files
fn_names = defaultdict(list)
for f in sorted(src.rglob("*.py")):
    try:
        with open(f) as fp:
            tree = ast.parse(fp.read(), str(f))
    except:
        continue
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not node.name.startswith("_"):
                fn_names[node.name].append(str(f.relative_to(src)))
for name, files in sorted(fn_names.items()):
    if len(files) > 1:
        print(f"  {name}() defined in {len(files)} files: {', '.join(files)}")
