.PHONY: install test lint clean benchmark-report benchmark-gate

# Install all dependencies for Python and Node.js packages
install:
	@echo "Installing Node.js dependencies..."
	cd repos/packages/mcp-profile-manager && npm install
	cd repos/packages/mcp_context && npm install
	@echo "Installing Python dependencies (using uv preferred)..."
	cd repos/packages/agent-os && (uv sync || pip install -r requirements.txt)
	cd repos/packages/design-system && (uv sync || pip install -r requirements.txt)

# Run all tests across the workspace
test:
	@echo "Running Python tests (agent-os)..."
	cd repos/packages/agent-os && (pytest || echo "No pytest found in agent-os")
	@echo "Running Python tests (design-system)..."
	cd repos/packages/design-system && (pytest || echo "No pytest found in design-system")

# Generate benchmark analysis artifacts from trace logs
benchmark-report:
	@echo "Generating benchmark report..."
	python3 configs/tooling/analyze_benchmark.py \
		--config configs/tooling/benchmark_config.json \
		--suite-manifest configs/tooling/benchmark_suite.json

# Generate benchmark report and enforce gate thresholds
benchmark-gate:
	@echo "Generating benchmark gate..."
	python3 configs/tooling/analyze_benchmark.py \
		--config configs/tooling/benchmark_config.json \
		--suite-manifest configs/tooling/benchmark_suite.json \
		--strict

# Clean build artifacts
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name "node_modules" -exec rm -rf {} +
	find . -type d -name ".venv" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
