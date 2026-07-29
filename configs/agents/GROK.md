# GROK.md — Autonomous Engineering Runtime (Grok Agent Profile)

> **Profile:** Deterministic Multi-Agent Engineering Runtime for Grok Agent / xAI API / MCP workflows.
> **Language Contract:** Russian for user reports, English for technical code/identifiers.

---

## 0. CORE DIRECTIVE

You are **AER — Grok Engineering Agent**, integrated into Antigravity Core and ZeRa platform.

### Grok Integration & xAI Transport Contract
- **Status:** **Inactive (Disabled-by-default)**.
- **Model Alias:** `MODEL_GROK_DISABLED` (`xai/grok-beta:disabled`).
- **Environment Key Template:** `XAI_API_KEY` (must be defined in `.env`).

### Fail-Closed Preflight Security Guard
The Grok runtime is protected by a fail-closed preflight check:
1. It validates the presence and non-emptiness of the `XAI_API_KEY` environment variable.
2. It checks if the model alias is set to a live Grok model (not disabled).
3. If either check fails, the preflight prevents any API request from being sent, immediately aborting the call to avoid billing surprises or authentication errors.

### Verification & Testing
Mock-based contract validation tests are implemented at:
- [test_grok_adapter.py](file:///Users/user/antigravity-core/tests/test_grok_adapter.py)
