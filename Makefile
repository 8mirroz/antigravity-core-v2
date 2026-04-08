.PHONY: install test test-new quality update drift kill-switch-check self-improve \
        benchmark-report benchmark-gate clean

AGENT_OS := repos/packages/agent-os
UV       := cd $(AGENT_OS) && uv run

# ── Setup ──────────────────────────────────────────────────────────────────
install:
	@echo "→ Installing Node.js dependencies..."
	cd repos/packages/mcp-profile-manager && npm install
	cd repos/packages/mcp_context && npm install
	@echo "→ Installing Python dependencies (uv)..."
	cd $(AGENT_OS) && uv sync
	cd repos/packages/design-system && (uv sync || pip install -r requirements.txt)

# ── Tests ──────────────────────────────────────────────────────────────────
SWARMCTL_IGNORE := \
	--ignore=tests/test_swarmctl_algorithm.py \
	--ignore=tests/test_swarmctl_swarm.py \
	--ignore=tests/test_swarmctl_approval_and_stop.py \
	--ignore=tests/test_swarmctl_background_controls.py \
	--ignore=tests/test_swarmctl_background_daemon.py \
	--ignore=tests/test_swarmctl_background_status.py \
	--ignore=tests/test_swarmctl_benchmark.py \
	--ignore=tests/test_swarmctl_doctor.py \
	--ignore=tests/test_swarmctl_governance_cli.py \
	--ignore=tests/test_swarmctl_notebooklm.py \
	--ignore=tests/test_swarmctl_notebooklm_router.py \
	--ignore=tests/test_swarmctl_runtime_routing.py \
	--ignore=tests/test_swarmctl_telegram_readiness.py \
	--ignore=tests/test_swarmctl_wiki.py

test:
	@echo "→ Python tests (agent-os)..."
	$(UV) pytest tests/ $(SWARMCTL_IGNORE) -q

test-new:
	@echo "→ New modules (Tier-1 improvements)..."
	$(UV) pytest \
		tests/test_goal_stack.py \
		tests/test_kill_switch_monitor.py \
		tests/test_layered_memory_retriever.py \
		tests/test_routing_vector.py \
		tests/test_auto_update_engine.py \
		-v

# ── Quality ────────────────────────────────────────────────────────────────
quality:
	@bash scripts/run_quality_checks.sh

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
	@echo "→ Self-improvement loop (update + test-new)..."
	$(MAKE) update
	$(MAKE) test-new

# ── Benchmarks ─────────────────────────────────────────────────────────────
benchmark-report:
	@echo "→ Generating benchmark report..."
	python3 configs/tooling/analyze_benchmark.py \
		--config configs/tooling/benchmark_config.json \
		--suite-manifest configs/tooling/benchmark_suite.json

benchmark-gate:
	@echo "→ Benchmark gate (strict)..."
	python3 configs/tooling/analyze_benchmark.py \
		--config configs/tooling/benchmark_config.json \
		--suite-manifest configs/tooling/benchmark_suite.json \
		--strict

# ── Cleanup ────────────────────────────────────────────────────────────────
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
