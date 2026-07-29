from __future__ import annotations

import asyncio
import urllib.robotparser
import urllib.request
from typing import Protocol
from urllib.parse import urljoin, urlparse

from .contracts import FetchResponse


class Fetcher(Protocol):
    async def fetch(self, url: str, *, timeout_seconds: int) -> FetchResponse: ...


class RobotsChecker(Protocol):
    async def allowed(self, url: str, *, user_agent: str, timeout_seconds: int) -> bool: ...


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Fail closed instead of following a robots.txt redirect to another host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[no-untyped-def]
        return None


class ScraplingFetcher:
    """The sole Scrapling integration point; no stealth, proxy, or browser mode."""

    async def fetch(self, url: str, *, timeout_seconds: int) -> FetchResponse:
        return await asyncio.to_thread(self._fetch_sync, url, timeout_seconds)

    @staticmethod
    def _fetch_sync(url: str, timeout_seconds: int) -> FetchResponse:
        try:
            from scrapling.fetchers import Fetcher as ScraplingHttpFetcher
        except ImportError as exc:  # pragma: no cover - exercised by deployment health check
            raise RuntimeError("Scrapling fetchers are not installed; run the gateway bootstrap") from exc

        response = ScraplingHttpFetcher.get(url, timeout=timeout_seconds, follow_redirects=False)
        body = getattr(response, "body", None)
        if body is None:
            body = getattr(response, "content", b"")
        if isinstance(body, str):
            body = body.encode("utf-8", errors="replace")
        headers = getattr(response, "headers", {}) or {}
        content_type = str(headers.get("content-type") or headers.get("Content-Type") or "text/html")
        return FetchResponse(
            requested_url=url,
            final_url=str(getattr(response, "url", url)),
            status_code=int(getattr(response, "status", 200)),
            content_type=content_type,
            body=bytes(body),
        )


class StandardRobotsChecker:
    async def allowed(self, url: str, *, user_agent: str, timeout_seconds: int) -> bool:
        return await asyncio.to_thread(self._allowed_sync, url, user_agent, timeout_seconds)

    @staticmethod
    def _allowed_sync(url: str, user_agent: str, timeout_seconds: int) -> bool:
        parsed = urlparse(url)
        robots_url = urljoin(f"{parsed.scheme}://{parsed.netloc}", "/robots.txt")
        try:
            opener = urllib.request.build_opener(_NoRedirect)
            with opener.open(robots_url, timeout=timeout_seconds) as response:
                lines = response.read().decode("utf-8", errors="replace").splitlines()
        except OSError:
            return False
        robots = urllib.robotparser.RobotFileParser(robots_url)
        robots.parse(lines)
        return robots.can_fetch(user_agent, url)
