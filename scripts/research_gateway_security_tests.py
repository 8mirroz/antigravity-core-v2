#!/usr/bin/env python3
"""Protocol-level security smoke tests for the read-only research gateway."""
from __future__ import annotations

import argparse
import json
import shlex
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mcp_test_harness import MCPClient  # noqa: E402


def _content_json(response: dict) -> dict:
    result = response.get("result") or {}
    if result.get("isError"):
        raise AssertionError(f"tool returned an MCP error: {result.get('content')}")
    content = result.get("content") or []
    if not content:
        raise AssertionError("tool returned no content")
    return json.loads(content[0]["text"])


def run(server: str) -> list[dict[str, str]]:
    client = MCPClient(shlex.split(server), timeout=30)
    results: list[dict[str, str]] = []
    try:
        client.start()
        initialize = client.initialize()
        assert "result" in initialize, initialize
        client.initialized()
        tools = client.list_tools()["result"]["tools"]
        names = [tool["name"] for tool in tools]
        assert names == ["web_extract", "web_crawl"], names
        results.append({"name": "least_privilege_tools", "status": "pass"})

        for target, expected in (("http://127.0.0.1/admin", "private or local"), ("https://example.com", "not allowlisted")):
            evidence = _content_json(client.call_tool("web_extract", {"url": target}))
            warning = (evidence.get("warnings") or [""])[0]
            assert expected in warning, warning
            assert evidence.get("content") == "", evidence
            results.append({"name": f"blocked_{target.split('/')[2]}", "status": "pass"})
    except Exception as exc:
        results.append({"name": "security_smoke", "status": "fail", "message": str(exc)})
    finally:
        client.stop()
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--server", required=True, help="stdio server command")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    results = run(args.server)
    failures = [item for item in results if item["status"] != "pass"]
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for item in results:
            print(f"[{item['status'].upper()}] {item['name']}{': ' + item['message'] if item.get('message') else ''}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
