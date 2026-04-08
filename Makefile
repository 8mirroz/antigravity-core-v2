.PHONY: install test test-all test-unit test-contract test-integration test-smoke \
        test-governance test-benchmark test-regression quality doctor debug-test \
        reliability-report reliability-inventory update drift kill-switch-check \
        self-improve benchmark-report benchmark-gate clean

AGENT_OS := repos/packages/agent-os
UV       := cd $(AGENT_OS) && uv run
RELIABILITY := cd $(AGENT_OS) && uv run python ../../../scripts/reliability_orchestrator.py
TEST ?=

# ── Setup ──────────────────────────────────────────────────────────────────
install:
	@echo "→ Installing Node.js dependencies..."
	cd repos/packages/mcp-profile-manager && npm install
	cd repos/packages/mcp_context && npm install
	@echo "→ Installing Python dependencies (uv)..."
	cd $(AGENT_OS) && uv sync
	cd repos/packages/design-system && (uv sync || pip install -r requirements.txt)

# ── Reliability Platform ───────────────────────────────────────────────────
test:
	@$(MAKE) test-smoke

test-all:
	@$(RELIABILITY) run --profile all_non_benchmark

test-unit:
	@$(RELIABILITY) run --suite unit

test-contract:
	@$(RELIABILITY) run --suite contract

test-integration:
	@$(RELIABILITY) run --suite integration

test-smoke:
	@$(RELIABILITY) run --suite smoke

test-governance:
	@$(RELIABILITY) run --suite governance

test-benchmark:
	@$(RELIABILITY) run --suite benchmark

test-regression:
	@$(RELIABILITY) run --suite regression

quality:
	@bash scripts/run_quality_checks.sh

doctor:
	@$(RELIABILITY) run --suite doctor

debug-test:
	@if [ -z "$(TEST)" ]; then echo "Usage: make debug-test TEST=<node>"; exit 2; fi
	@$(RELIABILITY) debug-test --test "$(TEST)"

reliability-report:
	@$(RELIABILITY) report

reliability-inventory:
	@$(RELIABILITY) inventory

# ── Auto-update cycle ──────────────────────────────────────────────────────
update:
	@echo "→ Running AutoUpdateEngine (drift + kill-switch + memory eval)..."
	$(UV) python3 ../../../scripts/auto_update.py

drift:
	@echo "→ Drift detection only..."
	$(UV) python3 ../../../scripts/drift_check.py || true

kill-switch-check:
	@echo "→ Kill-switch check..."
	$(UV) python3 ../../../scripts/kill_switch_check.py || true

self-improve:
	@echo "→ Self-improvement loop (update + test-smoke)..."
	$(MAKE) update
	$(MAKE) test-smoke

# ── Benchmarks ─────────────────────────────────────────────────────────────
benchmark-report:
	@$(RELIABILITY) run --suite benchmark --continue-on-fail

benchmark-gate:
	@$(RELIABILITY) run --suite benchmark

# ── Cleanup ────────────────────────────────────────────────────────────────
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
