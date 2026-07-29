from __future__ import annotations

import asyncio
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any

import yaml

from .contracts import ResearchPolicy
from .service import ResearchGateway


TOOLS = [
    {
        "name": "web_extract",
        "description": "Read one allowlisted public web page and return sanitized, citable evidence. Never writes or authenticates.",
        "inputSchema": {"type": "object", "properties": {"url": {"type": "string", "format": "uri"}}, "required": ["url"]},
    },
    {
        "name": "web_crawl",
        "description": "Read an allowlisted public seed URL under the configured page/depth policy. Never writes or authenticates.",
        "inputSchema": {"type": "object", "properties": {"url": {"type": "string", "format": "uri"}}, "required": ["url"]},
    },
]


def _policy_from_file(path: Path, profile: str) -> ResearchPolicy:
    payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    profiles = payload.get("profiles") if isinstance(payload, dict) else None
    if not isinstance(profiles, dict) or not isinstance(profiles.get(profile), dict):
        raise ValueError(f"research policy profile is missing: {profile}")
    return ResearchPolicy.from_mapping(profile, profiles[profile])


class ResearchMcpServer:
    def __init__(self, gateway: ResearchGateway) -> None:
        self.gateway = gateway

    @classmethod
    def for_test(cls) -> "ResearchMcpServer":
        policy = ResearchPolicy(
            name="test", approved_hosts=("github.com",), max_pages=1, max_depth=0,
            max_response_bytes=4096, request_timeout_seconds=1, requests_per_host_per_minute=1, respect_robots_txt=True,
        )
        return cls(ResearchGateway(policy=policy))

    def handle(self, request: dict[str, Any]) -> dict[str, Any]:
        request_id = request.get("id")
        method = request.get("method")
        if method == "initialize":
            return {
                "jsonrpc": "2.0", "id": request_id,
                "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "antigravity-research-gateway", "version": "0.1.0"}},
            }
        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": request_id, "result": {"tools": TOOLS}}
        if method == "tools/call":
            params = request.get("params") or {}
            name = params.get("name")
            arguments = params.get("arguments") or {}
            url = arguments.get("url")
            if not isinstance(url, str) or not url.strip():
                return self._tool_error(request_id, "url is required")
            if name == "web_extract":
                result: Any = asyncio.run(self.gateway.extract(url))
            elif name == "web_crawl":
                result = asyncio.run(self.gateway.crawl(url))
            else:
                return self._tool_error(request_id, f"unknown tool: {name}")
            return {"jsonrpc": "2.0", "id": request_id, "result": {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}], "isError": False}}
        if request_id is None:
            return {}
        return {"jsonrpc": "2.0", "id": request_id, "error": {"code": -32601, "message": f"method not found: {method}"}}

    @staticmethod
    def _tool_error(request_id: Any, message: str) -> dict[str, Any]:
        return {"jsonrpc": "2.0", "id": request_id, "result": {"content": [{"type": "text", "text": message}], "isError": True}}


def main() -> int:
    logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(message)s")
    root = Path(__file__).resolve().parents[5]
    policy_path = Path(os.getenv("RESEARCH_GATEWAY_POLICY_PATH") or root / "configs/tooling/research_gateway_policy.yaml")
    profile = os.getenv("RESEARCH_GATEWAY_POLICY_PROFILE", "official-and-github")
    server = ResearchMcpServer(ResearchGateway(policy=_policy_from_file(policy_path, profile)))
    for line in sys.stdin:
        try:
            request = json.loads(line)
            if not isinstance(request, dict):
                raise ValueError("JSON-RPC request must be an object")
            response = server.handle(request)
            if response:
                print(json.dumps(response, ensure_ascii=False), flush=True)
        except Exception as exc:
            print(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32603, "message": str(exc)}}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
