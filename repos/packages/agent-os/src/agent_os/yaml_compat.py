from __future__ import annotations

from typing import Any


def _strip_yaml_comment(line: str) -> str:
    in_single = False
    in_double = False
    out: list[str] = []
    for ch in line:
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        if ch == "#" and not in_single and not in_double:
            break
        out.append(ch)
    return "".join(out).rstrip()


def _coerce_scalar(value: str) -> Any:
    value = value.strip().strip("'\"")
    if value.isdigit():
        return int(value)
    # Inline list: [a, b, c]
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [_coerce_scalar(item.strip()) for item in inner.split(",") if item.strip()]
    
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if lowered in ("null", "~", "none"):
        return None
    
    try:
        if "." in value:
            return float(value)
    except ValueError:
        pass
        
    return value


def parse_simple_yaml(yaml_text: str) -> dict[str, Any]:
    """
    Parse a minimal YAML subset used by Antigravity compatibility configs.
    Supports mappings and basic nesting.
    """
    try:
        import yaml  # type: ignore

        data = yaml.safe_load(yaml_text)
        if isinstance(data, dict):
            return data
    except Exception:
        pass

    cleaned_lines: list[tuple[int, str]] = []
    for raw in yaml_text.splitlines():
        raw = _strip_yaml_comment(raw)
        if not raw.strip():
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        cleaned_lines.append((indent, raw.lstrip(" ")))

    root: dict[str, Any] = {}
    stack: list[tuple[int, Any]] = [( -1, root)]

    for idx, (indent, line) in enumerate(cleaned_lines):
        # Pop stack until we find the parent level
        while len(stack) > 1 and indent <= stack[-1][0]:
            stack.pop()

        container = stack[-1][1]

        if ":" in line:
            key, rest = line.split(":", 1)
            key = key.strip()
            rest = rest.strip()

            if rest == "":
                # Potential nested dict
                nested = {}
                container[key] = nested
                stack.append((indent, nested))
            else:
                container[key] = _coerce_scalar(rest)
        elif line.startswith("- "):
            # Very basic list support
            if not isinstance(container, list):
                # If we have a list item but container is a dict, we might need to handle this
                # But for our current configs, we mainly need dicts
                pass
            else:
                container.append(_coerce_scalar(line[2:]))

    return root
