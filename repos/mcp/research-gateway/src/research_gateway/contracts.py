from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ResearchPolicy:
    name: str
    approved_hosts: tuple[str, ...]
    max_pages: int
    max_depth: int
    max_response_bytes: int
    request_timeout_seconds: int
    requests_per_host_per_minute: int
    respect_robots_txt: bool

    @classmethod
    def from_mapping(cls, name: str, data: dict[str, Any]) -> "ResearchPolicy":
        hosts = data.get("approved_hosts") or []
        if not isinstance(hosts, list) or not all(isinstance(host, str) and host.strip() for host in hosts):
            raise ValueError(f"policy '{name}' must contain approved_hosts")
        return cls(
            name=name,
            approved_hosts=tuple(host.strip().lower() for host in hosts),
            max_pages=max(1, int(data.get("max_pages", 1))),
            max_depth=max(0, int(data.get("max_depth", 0))),
            max_response_bytes=max(1024, int(data.get("max_response_bytes", 1_000_000))),
            request_timeout_seconds=max(1, int(data.get("request_timeout_seconds", 15))),
            requests_per_host_per_minute=max(1, int(data.get("requests_per_host_per_minute", 10))),
            respect_robots_txt=bool(data.get("respect_robots_txt", True)),
        )


@dataclass(frozen=True)
class FetchResponse:
    requested_url: str
    final_url: str
    status_code: int
    content_type: str
    body: bytes
