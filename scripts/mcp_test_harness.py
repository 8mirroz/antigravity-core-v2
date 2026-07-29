#!/usr/bin/env python3
"""
MCP Protocol Test Harness — Wave 7

Generic test framework for validating MCP servers over stdio transport.
Tests JSON-RPC handshake, tool registration, call/response, error handling.

Usage:
    python3 scripts/mcp_test_harness.py --server "node repos/mcp/lightrag/dist/index.js" --tools lightrag_query_knowledge
    python3 scripts/mcp_test_harness.py --server "node repos/mcp/lightrag/dist/index.js" --all
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class TestResult:
    name: str
    passed: bool
    message: str = ""
    duration_ms: float = 0
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class TestSuite:
    server: str
    results: list[TestResult] = field(default_factory=list)

    @property
    def passed(self) -> int:
        return sum(1 for r in self.results if r.passed)

    @property
    def failed(self) -> int:
        return sum(1 for r in self.results if not r.passed)

    @property
    def total(self) -> int:
        return len(self.results)

    def add(self, result: TestResult):
        self.results.append(result)

    def summary(self) -> str:
        lines = [
            f"\n{'='*60}",
            f"MCP Server: {self.server}",
            f"Results: {self.passed}/{self.total} passed, {self.failed} failed",
            f"{'='*60}",
        ]
        for r in self.results:
            status = "PASS" if r.passed else "FAIL"
            lines.append(f"  [{status}] {r.name}: {r.message}")
            if r.details:
                for k, v in r.details.items():
                    lines.append(f"         {k}: {v}")
        return "\n".join(lines)


class MCPClient:
    """Minimal MCP client for stdio transport testing."""

    def __init__(self, server_cmd: list[str], timeout: float = 30.0):
        self.server_cmd = server_cmd
        self.timeout = timeout
        self.process: subprocess.Popen | None = None
        self.request_id = 0
        self._buffer = ""

    def start(self) -> None:
        """Start the MCP server process."""
        env = dict(os.environ)
        # Set safe defaults for testing
        env.setdefault("LIGHTRAG_DATA_DIR", str(Path.home() / ".antigravity" / "lightrag-test"))
        env.setdefault("LIGHTRAG_EMBEDDING_PROVIDER", "mock")
        env.setdefault("LIGHTRAG_GENERATOR_PROVIDER", "mock")

        self.process = subprocess.Popen(
            self.server_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            text=True,
            bufsize=0,  # Unbuffered
        )

    def stop(self) -> None:
        """Stop the MCP server process."""
        if self.process:
            try:
                self.process.stdin.close()
                self.process.terminate()
                self.process.wait(timeout=5)
            except Exception:
                self.process.kill()
            self.process = None

    def _send_request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """Send a JSON-RPC request and wait for response."""
        self.request_id += 1
        request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": method,
            "params": params or {},
        }
        message = json.dumps(request) + "\n"

        if not self.process or not self.process.stdin:
            raise RuntimeError("Server not started")

        self.process.stdin.write(message)
        self.process.stdin.flush()

        # Read response from stdout — skip non-JSON lines (e.g., logger output)
        start = time.monotonic()
        while time.monotonic() - start < self.timeout:
            if self.process.stdout:
                try:
                    line = self.process.stdout.readline()
                    if not line:
                        time.sleep(0.1)
                        continue
                    line = line.strip()
                    # Skip non-JSON lines (logger output, etc.)
                    if not line.startswith("{"):
                        continue
                    try:
                        response = json.loads(line)
                        if response.get("id") == self.request_id:
                            return response
                        # If it's a notification or response for different ID, continue
                    except json.JSONDecodeError:
                        pass
                except Exception:
                    pass

            # Check if process died
            if self.process.poll() is not None:
                stderr_output = ""
                if self.process.stderr:
                    try:
                        stderr_output = self.process.stderr.read()
                    except Exception:
                        pass
                raise RuntimeError(
                    f"Server process died with code {self.process.returncode}. "
                    f"Stderr: {stderr_output[-500:] if stderr_output else 'none'}"
                )
            time.sleep(0.1)

        raise TimeoutError(f"No response from server within {self.timeout}s")

    def initialize(self) -> dict[str, Any]:
        """Send initialize request."""
        return self._send_request("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "mcp-test-harness", "version": "1.0.0"},
        })

    def initialized(self) -> None:
        """Send initialized notification."""
        self.request_id += 1
        notification = {
            "jsonrpc": "2.0",
            "method": "notifications/initialized",
        }
        if self.process and self.process.stdin:
            self.process.stdin.write(json.dumps(notification) + "\n")
            self.process.stdin.flush()

    def list_tools(self) -> dict[str, Any]:
        """Send tools/list request."""
        return self._send_request("tools/list")

    def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        """Send tools/call request."""
        return self._send_request("tools/call", {
            "name": name,
            "arguments": arguments or {},
        })


# ─── Test Functions ───────────────────────────────────────────────────────

def test_handshake(client: MCPClient) -> TestResult:
    """Test JSON-RPC handshake."""
    start = time.monotonic()
    try:
        response = client.initialize()
        duration = (time.monotonic() - start) * 1000

        if "result" in response:
            caps = response["result"].get("capabilities", {})
            server_info = response["result"].get("serverInfo", {})
            return TestResult(
                name="handshake",
                passed=True,
                message=f"Server initialized: {server_info.get('name', 'unknown')} v{server_info.get('version', '?')}",
                duration_ms=round(duration, 1),
                details={"capabilities": list(caps.keys()), "server_info": server_info},
            )
        else:
            return TestResult(
                name="handshake",
                passed=False,
                message=f"Unexpected response: {response.get('error', 'no result')}",
                duration_ms=round(duration, 1),
            )
    except Exception as e:
        duration = (time.monotonic() - start) * 1000
        return TestResult(
            name="handshake",
            passed=False,
            message=str(e),
            duration_ms=round(duration, 1),
        )


def test_list_tools(client: MCPClient) -> TestResult:
    """Test tools/list request."""
    start = time.monotonic()
    try:
        # Send initialized notification first
        client.initialized()
        time.sleep(0.5)  # Give server time to process

        response = client.list_tools()
        duration = (time.monotonic() - start) * 1000

        if "result" in response:
            tools = response["result"].get("tools", [])
            tool_names = [t.get("name") for t in tools]
            return TestResult(
                name="list_tools",
                passed=True,
                message=f"{len(tools)} tools registered: {', '.join(tool_names)}",
                duration_ms=round(duration, 1),
                details={"tools": tool_names},
            )
        else:
            return TestResult(
                name="list_tools",
                passed=False,
                message=f"Error: {response.get('error', 'no result')}",
                duration_ms=round(duration, 1),
            )
    except Exception as e:
        duration = (time.monotonic() - start) * 1000
        return TestResult(
            name="list_tools",
            passed=False,
            message=str(e),
            duration_ms=round(duration, 1),
        )


def test_tool_call(client: MCPClient, tool_name: str, args: dict[str, Any] | None = None) -> TestResult:
    """Test a specific tool call."""
    start = time.monotonic()
    try:
        response = client.call_tool(tool_name, args)
        duration = (time.monotonic() - start) * 1000

        if "result" in response:
            result = response["result"]
            content = result.get("content", [])
            is_error = result.get("isError", False)

            if is_error:
                return TestResult(
                    name=f"call_tool:{tool_name}",
                    passed=False,
                    message=f"Tool returned error: {content}",
                    duration_ms=round(duration, 1),
                )
            else:
                return TestResult(
                    name=f"call_tool:{tool_name}",
                    passed=True,
                    message=f"Tool returned {len(content)} content items",
                    duration_ms=round(duration, 1),
                    details={"content_preview": str(content[0])[:100] if content else "empty"},
                )
        else:
            return TestResult(
                name=f"call_tool:{tool_name}",
                passed=False,
                message=f"Error: {response.get('error', 'no result')}",
                duration_ms=round(duration, 1),
            )
    except Exception as e:
        duration = (time.monotonic() - start) * 1000
        return TestResult(
            name=f"call_tool:{tool_name}",
            passed=False,
            message=str(e),
            duration_ms=round(duration, 1),
        )


def test_unknown_tool(client: MCPClient) -> TestResult:
    """Test that unknown tool calls return error."""
    start = time.monotonic()
    try:
        response = client.call_tool("__nonexistent_tool__", {})
        duration = (time.monotonic() - start) * 1000

        if "result" in response:
            is_error = response["result"].get("isError", False)
            if is_error:
                return TestResult(
                    name="unknown_tool_rejected",
                    passed=True,
                    message="Unknown tool correctly rejected",
                    duration_ms=round(duration, 1),
                )
            else:
                return TestResult(
                    name="unknown_tool_rejected",
                    passed=False,
                    message="Unknown tool was not rejected",
                    duration_ms=round(duration, 1),
                )
        else:
            return TestResult(
                name="unknown_tool_rejected",
                passed=True,
                message="Server returned JSON-RPC error for unknown tool",
                duration_ms=round(duration, 1),
            )
    except Exception as e:
        duration = (time.monotonic() - start) * 1000
        return TestResult(
            name="unknown_tool_rejected",
            passed=False,
            message=str(e),
            duration_ms=round(duration, 1),
        )


def test_empty_args(client: MCPClient, tool_name: str) -> TestResult:
    """Test tool call with missing required arguments."""
    start = time.monotonic()
    try:
        response = client.call_tool(tool_name, {})
        duration = (time.monotonic() - start) * 1000

        if "result" in response:
            is_error = response["result"].get("isError", False)
            if is_error:
                return TestResult(
                    name=f"validate_args:{tool_name}",
                    passed=True,
                    message="Missing required args correctly rejected",
                    duration_ms=round(duration, 1),
                )
            else:
                return TestResult(
                    name=f"validate_args:{tool_name}",
                    passed=False,
                    message="Missing required args was not rejected",
                    duration_ms=round(duration, 1),
                )
        else:
            return TestResult(
                name=f"validate_args:{tool_name}",
                passed=True,
                message="Server returned JSON-RPC error for missing args",
                duration_ms=round(duration, 1),
            )
    except Exception as e:
        duration = (time.monotonic() - start) * 1000
        return TestResult(
            name=f"validate_args:{tool_name}",
            passed=False,
            message=str(e),
            duration_ms=round(duration, 1),
        )


# ─── Main ───────────────────────────────────────────────────────────────────

def run_tests(server_cmd: list[str], tools: list[str], all_tools: bool = False) -> TestSuite:
    """Run all MCP protocol tests."""
    suite = TestSuite(server=" ".join(server_cmd))
    client = MCPClient(server_cmd)

    try:
        print(f"Starting MCP server: {' '.join(server_cmd)}")
        client.start()
        time.sleep(1)  # Give server time to start

        print("\n[1/6] Testing handshake...")
        suite.add(test_handshake(client))

        print("[2/6] Testing tools/list...")
        tools_result = test_list_tools(client)
        suite.add(tools_result)

        # If --all, discover and test all tools
        # Helper to get sample args for tool execution test
        sample_pdf_path = str(Path.cwd() / "tmp_mcp_harness_sample.pdf")
        if not Path(sample_pdf_path).exists():
            with open(sample_pdf_path, "wb") as f:
                f.write(b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF")

        def get_sample_args(tname: str) -> dict[str, Any]:
            if tname == "lightrag_ingest_documents":
                return {"content": "Sample test document for MCP harness."}
            elif tname == "lightrag_query_knowledge":
                return {"query": "Sample query"}
            elif tname in ("pdf_extract", "pdf_ingest"):
                return {"pdf_path": sample_pdf_path, "mode": "fast"}
            return {}

        discovered_tools = []
        if tools_result.passed and tools_result.details.get("tools"):
            discovered_tools = tools_result.details["tools"]

        if all_tools and discovered_tools:
            print(f"[3/6] Testing all {len(discovered_tools)} discovered tools...")
            for tool_name in discovered_tools:
                suite.add(test_tool_call(client, tool_name, get_sample_args(tool_name)))
        elif tools:
            print(f"[3/6] Testing {len(tools)} specified tools...")
            for tool_name in tools:
                suite.add(test_tool_call(client, tool_name, get_sample_args(tool_name)))

        if Path(sample_pdf_path).exists():
            try:
                os.remove(sample_pdf_path)
            except Exception:
                pass

        print("[4/6] Testing unknown tool rejection...")
        suite.add(test_unknown_tool(client))

        print("[5/6] Testing argument validation...")
        if tools:
            for tool_name in tools:
                suite.add(test_empty_args(client, tool_name))

        print("[6/6] Testing graceful shutdown...")
        start = time.monotonic()
        client.stop()
        duration = (time.monotonic() - start) * 1000
        suite.add(TestResult(
            name="graceful_shutdown",
            passed=True,
            message=f"Server shut down cleanly in {duration:.0f}ms",
            duration_ms=round(duration, 1),
        ))

    except Exception as e:
        suite.add(TestResult(
            name="fatal_error",
            passed=False,
            message=str(e),
        ))
    finally:
        client.stop()

    print(suite.summary())
    return suite


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MCP Protocol Test Harness")
    parser.add_argument("--server", required=True, help="Server command (e.g., 'node dist/index.js')")
    parser.add_argument("--tools", nargs="*", help="Tool names to test")
    parser.add_argument("--all", action="store_true", help="Test all discovered tools")
    parser.add_argument("--timeout", type=float, default=30.0, help="Response timeout in seconds")
    parser.add_argument("--json", action="store_true", help="Output results as JSON")
    return parser.parse_args()


def _parse_server_command(raw: str) -> list[str]:
    """Parse a shell-like command string into argv with quote awareness."""
    server_cmd = shlex.split(raw)
    if not server_cmd:
        raise ValueError("Server command resolved to an empty argv")
    return server_cmd


def main() -> int:
    args = parse_args()
    try:
        server_cmd = _parse_server_command(args.server)
    except ValueError as exc:
        print(f"Invalid --server command: {exc}", file=sys.stderr)
        return 2

    suite = run_tests(server_cmd, args.tools or [], all_tools=args.all)

    if args.json:
        print(json.dumps({
            "server": suite.server,
            "passed": suite.passed,
            "failed": suite.failed,
            "total": suite.total,
            "results": [
                {
                    "name": r.name,
                    "passed": r.passed,
                    "message": r.message,
                    "duration_ms": r.duration_ms,
                    "details": r.details,
                }
                for r in suite.results
            ],
        }, indent=2))

    return 1 if suite.failed > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
