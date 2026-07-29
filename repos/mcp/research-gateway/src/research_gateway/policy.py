from __future__ import annotations

import ipaddress
from urllib.parse import urlparse

from .contracts import ResearchPolicy


class PolicyViolation(ValueError):
    """Raised when a request is outside the explicit research boundary."""


def _is_private_or_local_host(host: str) -> bool:
    normalized = host.rstrip(".").lower()
    if normalized in {"localhost", "localhost.localdomain"} or normalized.endswith(".local"):
        return True
    try:
        address = ipaddress.ip_address(normalized)
        return not address.is_global
    except ValueError:
        return False


def validate_url(url: str, policy: ResearchPolicy) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise PolicyViolation("only http and https URLs are allowed")
    if parsed.username or parsed.password:
        raise PolicyViolation("URLs with credentials are not allowed")
    if not parsed.hostname:
        raise PolicyViolation("URL must include a hostname")
    host = parsed.hostname.rstrip(".").lower()
    if _is_private_or_local_host(host):
        raise PolicyViolation(f"host resolves to private or local address: {host}")
    # Enforce the host allowlist before resolution. This is intentional: some
    # managed networks transparently resolve approved public hosts to private
    # proxy addresses. Literal IPs and local hostnames are rejected above;
    # redirects are validated again against the same immutable allowlist.
    if host not in policy.approved_hosts:
        raise PolicyViolation(f"host is not allowlisted: {host}")
    return parsed.geturl()
