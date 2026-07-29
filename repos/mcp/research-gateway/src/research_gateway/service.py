from __future__ import annotations

import hashlib
import json
import logging
import time
from datetime import datetime, timezone
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urljoin

from .contracts import FetchResponse, ResearchPolicy
from .fetcher import Fetcher, RobotsChecker, ScraplingFetcher, StandardRobotsChecker
from .policy import PolicyViolation, validate_url
from .sanitizer import sanitize_content


logger = logging.getLogger("research_gateway")


class _DocumentParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self._in_title = False
        self.text: list[str] = []
        self.links: list[str] = []
        self.structured_data: list[dict[str, Any]] = []
        self._json_ld = False
        self._json_chunks: list[str] = []
        self._ignored_tag_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag in {"style", "noscript"}:
            self._ignored_tag_depth += 1
        if tag == "script" and attributes.get("type", "").lower() != "application/ld+json":
            self._ignored_tag_depth += 1
        if tag == "title":
            self._in_title = True
        if tag == "a" and attributes.get("href"):
            self.links.append(str(attributes["href"]))
        if tag == "script" and attributes.get("type", "").lower() == "application/ld+json":
            self._json_ld = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        if tag == "script" and self._json_ld:
            self._json_ld = False
            try:
                value = json.loads("".join(self._json_chunks))
                if isinstance(value, dict):
                    self.structured_data.append(value)
            except json.JSONDecodeError:
                pass
            self._json_chunks = []
        elif tag in {"script", "style", "noscript"} and self._ignored_tag_depth:
            self._ignored_tag_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        elif self._json_ld:
            self._json_chunks.append(data)
        elif not self._ignored_tag_depth:
            self.text.append(data)


def _parse_document(response: FetchResponse) -> tuple[str, str, list[str], list[dict[str, Any]]]:
    text = response.body.decode("utf-8", errors="replace")
    if "html" not in response.content_type.lower():
        return "", text, [], []
    parser = _DocumentParser()
    parser.feed(text)
    return parser.title.strip(), " ".join(parser.text), parser.links, parser.structured_data


class ResearchGateway:
    user_agent = "AntigravityResearchGateway/0.1 (+read-only)"

    def __init__(self, *, policy: ResearchPolicy, fetcher: Fetcher | None = None, robots: RobotsChecker | None = None) -> None:
        self.policy = policy
        self.fetcher = fetcher or ScraplingFetcher()
        self.robots = robots or StandardRobotsChecker()
        self._request_times: dict[str, list[float]] = {}
        self._links_by_url: dict[str, list[str]] = {}

    def _event(self, event: str, **data: Any) -> None:
        logger.info(json.dumps({"event_type": event, "policy": self.policy.name, **data}, ensure_ascii=False))

    @staticmethod
    def _latency_ms(started_at: float) -> int:
        return int((time.monotonic() - started_at) * 1000)

    @staticmethod
    def _empty_evidence(url: str, warning: str) -> dict[str, Any]:
        return {
            "url": url,
            "title": "",
            "content": "",
            "structured_data": [],
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "content_hash": "",
            "screenshot_reference": None,
            "warnings": [warning],
            "persistence": "none",
        }

    def _within_rate_limit(self, url: str) -> bool:
        host = url.split("/", 3)[2].split("@")[-1].split(":")[0].lower()
        now = time.monotonic()
        current = [at for at in self._request_times.get(host, []) if now - at < 60]
        if len(current) >= self.policy.requests_per_host_per_minute:
            self._request_times[host] = current
            return False
        current.append(now)
        self._request_times[host] = current
        return True

    async def extract(self, url: str) -> dict[str, Any]:
        started_at = time.monotonic()
        try:
            safe_url = validate_url(url, self.policy)
        except PolicyViolation as exc:
            self._event("research_policy_denied", url=url, reason=str(exc), latency_ms=self._latency_ms(started_at))
            return self._empty_evidence(url, f"policy_denied:{exc}")

        if not self._within_rate_limit(safe_url):
            self._event("research_rate_limited", url=safe_url, latency_ms=self._latency_ms(started_at))
            return self._empty_evidence(safe_url, "rate_limit_exceeded")

        if self.policy.respect_robots_txt:
            allowed = await self.robots.allowed(
                safe_url, user_agent=self.user_agent, timeout_seconds=self.policy.request_timeout_seconds
            )
            if not allowed:
                self._event("research_robots_denied", url=safe_url, latency_ms=self._latency_ms(started_at))
                return self._empty_evidence(safe_url, "robots_denied")

        try:
            response = await self.fetcher.fetch(safe_url, timeout_seconds=self.policy.request_timeout_seconds)
            validate_url(response.final_url, self.policy)
        except Exception as exc:
            warning = f"fetch_failed:{exc}"
            self._event("research_fetch_failed", url=safe_url, reason=str(exc), latency_ms=self._latency_ms(started_at))
            return self._empty_evidence(safe_url, warning)

        if len(response.body) > self.policy.max_response_bytes:
            self._event(
                "research_response_rejected",
                url=response.final_url,
                reason="response_too_large",
                latency_ms=self._latency_ms(started_at),
            )
            return self._empty_evidence(response.final_url, "response_too_large")

        title, raw_text, links, structured_data = _parse_document(response)
        sanitized = sanitize_content(raw_text)
        warnings = list(sanitized.warnings)
        if response.status_code >= 400:
            warnings.append(f"http_status:{response.status_code}")
        if sanitized.blocked:
            structured_data = []
        if sanitized.warnings:
            self._event(
                "research_sanitizer_warning",
                url=response.final_url,
                warnings=sanitized.warnings,
                latency_ms=self._latency_ms(started_at),
            )
        self._links_by_url[response.final_url] = links
        content_hash = hashlib.sha256(response.body).hexdigest()
        self._event(
            "research_fetch_completed",
            url=response.final_url,
            status=response.status_code,
            content_bytes=len(response.body),
            sanitizer_blocked=sanitized.blocked,
            source_count=1,
            citation_count=int(bool(sanitized.content)),
            latency_ms=self._latency_ms(started_at),
        )
        return {
            "url": response.final_url,
            "title": title,
            "content": sanitized.content,
            "structured_data": structured_data,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "content_hash": content_hash,
            "screenshot_reference": None,
            "warnings": warnings,
            "persistence": "none",
        }

    async def crawl(self, url: str) -> list[dict[str, Any]]:
        started_at = time.monotonic()
        pending: list[tuple[str, int]] = [(url, 0)]
        visited: set[str] = set()
        evidence: list[dict[str, Any]] = []
        while pending and len(evidence) < self.policy.max_pages:
            current, depth = pending.pop(0)
            if current in visited:
                continue
            visited.add(current)
            item = await self.extract(current)
            evidence.append(item)
            if depth >= self.policy.max_depth or not item["content"]:
                continue
            for href in self._links_by_url.get(str(item["url"]), []):
                candidate = urljoin(str(item["url"]), href)
                try:
                    validate_url(candidate, self.policy)
                except PolicyViolation:
                    continue
                if candidate not in visited and all(candidate != queued for queued, _ in pending):
                    pending.append((candidate, depth + 1))
        self._event(
            "research_crawl_completed",
            url=url,
            source_count=len(evidence),
            citation_count=sum(int(bool(item["content"])) for item in evidence),
            latency_ms=self._latency_ms(started_at),
        )
        return evidence
