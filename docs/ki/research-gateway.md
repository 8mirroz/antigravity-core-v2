# Research Gateway Operations

The `data-scraping` MCP profile exposes only `research-gateway`. Bootstrap its
isolated environment from `repos/mcp/research-gateway` and then validate the
stdio protocol and security boundary:

```bash
.venv/bin/python -m pytest tests -q
python3 ../../../scripts/mcp_test_harness.py --server '.venv/bin/antigravity-research-gateway'
python3 ../../../scripts/research_gateway_security_tests.py --server '.venv/bin/antigravity-research-gateway'
```

The default `official-and-github` profile permits only configured official and
GitHub documentation hosts. Gateway responses are transient evidence; any
write-back or knowledge promotion remains an explicit approval action.
