# Antigravity Research Gateway

Read-only stdio MCP gateway for approved public-web research. It is the only
Antigravity component permitted to import Scrapling. The gateway denies
unapproved hosts, local/private targets, robots exclusions, redirects outside
the allowlist, oversized responses, and suspicious prompt-injection content.

Bootstrap in an isolated environment:

```bash
python3.12 -m venv .venv
.venv/bin/pip install -e '.[dev]'
```

This release deliberately does not run `scrapling install`: the gateway only
exposes the policy-approved HTTP fetch path and never enables browser engines,
stealth, proxies, authentication, CAPTCHA solving, or browser-driving tools.
