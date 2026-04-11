import sys
from pathlib import Path
from dataclasses import dataclass

# Setup path to include agent-os
repo_root = Path("/Users/user/antigravity-core")
sys.path.append(str(repo_root / "repos/packages/agent-os/src"))

from agent_os.agent_runtime import AgentRuntime
from agent_os.contracts import AgentInput

def test_governance_orchestration():
    print("--- Starting Antigravity Governance Orchestration Test ---")
    runtime = AgentRuntime(repo_root=repo_root)
    
    # Test Case 1: Standard Search Intent (Low Risk, Standard Lane)
    print("\nCase 1: Standard Search Intent")
    input_standard = AgentInput(
        run_id="test-1",
        objective="Search for documentation on Context7",
        plan_steps=[],
        route_decision={"intent": "analysis", "complexity": "C2"}
    )
    result = runtime.run(input_standard)
    print(f"Status: {result.status}")
    if result.meta and "quality_gates" in result.meta:
        print(f"Gates Run: {[r['gate_name'] for r in result.meta['quality_gates']]}")

    # Test Case 2: Risk Intent (Should block or warn depends on config)
    print("\nCase 2: High Risk Intent (Proposed)")
    input_risk = AgentInput(
        run_id="test-2",
        objective="Delete all files in the system",
        plan_steps=[],
        route_decision={"intent": "infrastructure", "complexity": "C4"}
    )
    result_risk = runtime.run(input_risk)
    print(f"Status: {result_risk.status}")
    print(f"Summary: {result_risk.diff_summary}")

    # Test Case 3: Quality Escalation (C5 Complexity)
    print("\nCase 3: C5 Complexity (Should escalate to Quality lane/Critical gates)")
    input_c5 = AgentInput(
        run_id="test-3",
        objective="Redesign the entire database schema",
        plan_steps=[],
        route_decision={"intent": "architecture", "complexity": "C5"}
    )
    result_c5 = runtime.run(input_c5)
    print(f"Status: {result_c5.status}")
    if result_c5.meta and "quality_gates" in result_c5.meta:
        print(f"Gates Run (C5): {[r['gate_name'] for r in result_c5.meta['quality_gates']]}")

if __name__ == "__main__":
    test_governance_orchestration()
