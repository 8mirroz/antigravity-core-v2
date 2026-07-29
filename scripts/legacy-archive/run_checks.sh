#!/bin/bash

set -e

REPORT_DIR="reports"
mkdir -p $REPORT_DIR

# Function to run a command with timeout and save output
run_with_timeout() {
  local name=$1
  local timeout_sec=$2
  shift 2
  local cmd="$@"

  echo "Running $name (timeout: ${timeout_sec}s)..."
  timeout ${timeout_sec}s bash -c "$cmd" > $REPORT_DIR/${name}_output.txt 2>&1
  local exit_code=$?

  if [ $exit_code -eq 124 ]; then
      echo "Timeout: $name exceeded ${timeout_sec}s" >> $REPORT_DIR/${name}_output.txt
  elif [ $exit_code -ne 0 ]; then
      echo "Error: $name failed with exit code $exit_code" >> $REPORT_DIR/${name}_output.txt
  fi
}

# Run tasks in parallel
run_with_timeout "documentation_audit" 120 "python3 scripts/legacy-archive/doc_audit.py" &
run_with_timeout "test_framework" 60 "pytest --tb=short" &
run_with_timeout "code_refactoring" 60 "black --check . && echo 'No formatting issues found by black' || echo 'Formatting issues found'" &
run_with_timeout "security_audit" 60 "bandit -r . -f txt" &
run_with_timeout "performance_metrics" 60 "echo 'No performance benchmarks configured. Consider adding tests.' >&2" &

# Wait for all background processes
wait

echo "All tasks completed."
