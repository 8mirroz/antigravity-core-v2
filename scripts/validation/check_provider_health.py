#!/usr/bin/env python3
"""
Provider Health Check

Verifies that all enabled runtime providers are:
1. Declared in runtime_providers.json
2. Registered in RuntimeRegistry._builtin_factories
3. Instantiable (can be created without error)

Exit codes:
  0 — All providers healthy
  1 — One or more providers unhealthy
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

GREEN = "\033[0;32m"
RED = "\033[0;31m"
YELLOW = "\033[1;33m"
NC = "\033[0m"


def check_provider_health(repo_root: Path) -> dict[str, Any]:
    """Check health of all runtime providers."""
    results: dict[str, Any] = {
        "ok": True,
        "providers": [],
        "unhealthy": [],
    }

    try:
        sys.path.insert(0, str(repo_root / "repos" / "packages" / "agent-os" / "src"))
        from agent_os.runtime_registry import RuntimeRegistry
    except ImportError as e:
        return {
            "ok": False,
            "error": f"Cannot import RuntimeRegistry: {e}",
            "providers": [],
            "unhealthy": [],
        }

    registry = RuntimeRegistry(repo_root)
    parity = registry.provider_parity_report()

    # Check declared providers
    for name in parity["declared_providers"]:
        provider_info = {
            "name": name,
            "declared": True,
            "enabled": name in parity["enabled_providers"],
            "registered": name in parity["registered_providers"],
            "instantiable": False,
            "error": None,
        }

        # Check if enabled but not registered
        if provider_info["enabled"] and not provider_info["registered"]:
            provider_info["error"] = "Enabled but no factory registered"
            provider_info["health"] = "unhealthy"
            results["ok"] = False
            results["unhealthy"].append(name)

        # Check if disabled but registered
        elif not provider_info["enabled"] and provider_info["registered"]:
            provider_info["health"] = "disabled"
            provider_info["error"] = "Registered but disabled"

        # Check if disabled and not registered — expected state
        elif not provider_info["enabled"] and not provider_info["registered"]:
            provider_info["health"] = "disabled_unregistered"
            provider_info["error"] = "Disabled and no factory (expected for deprecated providers)"

        # Check if both enabled and registered — try to instantiate
        elif provider_info["enabled"] and provider_info["registered"]:
            try:
                instance = registry.get_provider(name)
                provider_info["instantiable"] = True
                provider_info["health"] = "healthy"
            except Exception as e:
                provider_info["error"] = f"Instantiation failed: {e}"
                provider_info["health"] = "unhealthy"
                results["ok"] = False
                results["unhealthy"].append(name)

        else:
            provider_info["health"] = "unknown"
            provider_info["error"] = f"State: enabled={provider_info['enabled']}, registered={provider_info['registered']}"

        results["providers"].append(provider_info)

    # Summary
    healthy = sum(1 for p in results["providers"] if p.get("health") == "healthy")
    disabled = sum(1 for p in results["providers"] if p.get("health") == "disabled")
    unhealthy = len(results["unhealthy"])

    results["summary"] = {
        "total": len(results["providers"]),
        "healthy": healthy,
        "disabled": disabled,
        "unhealthy": unhealthy,
        "parity_ok": parity["parity_ok"],
    }

    return results


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    print(f"{YELLOW}{'='*60}{NC}")
    print(f"{YELLOW}Provider Health Check{NC}")
    print(f"{YELLOW}{'='*60}{NC}\n")

    results = check_provider_health(repo_root)

    if "error" in results:
        print(f"{RED}❌ {results['error']}{NC}")
        sys.exit(1)

    for p in results["providers"]:
        health = p.get("health", "unknown")
        if health == "healthy":
            icon = GREEN + "✅" + NC
        elif health == "disabled":
            icon = YELLOW + "⏸️" + NC
        elif health == "disabled_unregistered":
            icon = YELLOW + "⏸️" + NC
        else:
            icon = RED + "❌" + NC

        status_parts = []
        if p["enabled"]:
            status_parts.append("enabled")
        if p["registered"]:
            status_parts.append("registered")
        if p["instantiable"]:
            status_parts.append("instantiable")

        print(f"  {icon} {p['name']}: {', '.join(status_parts)}")
        if p.get("error"):
            print(f"      {RED}⚠ {p['error']}{NC}")

    summary = results.get("summary", {})
    print(f"\n{'='*60}")
    print(f"  Healthy: {summary.get('healthy', 0)}")
    print(f"  Disabled: {summary.get('disabled', 0)}")
    print(f"  Unhealthy: {summary.get('unhealthy', 0)}")
    print(f"  Parity OK: {summary.get('parity_ok', False)}")

    if results["ok"]:
        print(f"\n{GREEN}✅ Provider health check passed{NC}")
    else:
        print(f"\n{RED}❌ Provider health check FAILED — {len(results['unhealthy'])} unhealthy provider(s){NC}")

    if not results["ok"]:
        sys.exit(1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
