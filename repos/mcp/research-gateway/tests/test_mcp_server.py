from __future__ import annotations

import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[1] / "src"
if str(PACKAGE_ROOT) not in sys.path:
    sys.path.insert(0, str(PACKAGE_ROOT))

from research_gateway.server import ResearchMcpServer


def test_tools_list_exposes_only_read_only_research_tools() -> None:
    server = ResearchMcpServer.for_test()

    response = server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}})

    assert [tool["name"] for tool in response["result"]["tools"]] == ["web_extract", "web_crawl"]
    assert all("write" not in tool["name"] for tool in response["result"]["tools"])


def test_missing_url_is_rejected_as_tool_error() -> None:
    server = ResearchMcpServer.for_test()

    response = server.handle(
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "web_extract", "arguments": {}}}
    )

    assert response["result"]["isError"] is True
    assert "url" in response["result"]["content"][0]["text"]
