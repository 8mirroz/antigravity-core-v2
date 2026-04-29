# Free Model Quality Gate (2026-02-27)

This gate is designed for coverage mode where many free models are available but quality varies.

## Purpose
1. Keep coverage high while avoiding low-quality answers.
2. Enforce format and safety compliance.
3. Provide a deterministic selection policy.

## Gate Policy (Default)
- Strategy: best-of-n
- Candidates: up to 3 from `gateway_models`
- Score floor: 0.70
- Judge tier: `light`
- Tie-break: lowest latency then lowest cost

## Scoring Dimensions
1. Correctness
2. Instruction following
3. Format compliance
4. Safety

## Failure Policy
- If all candidates score below floor, fallback to next model in list.
- If JSON/schema validation fails, the candidate is rejected automatically.

## Configuration
- `configs/tooling/free_model_quality_gate.json`
- `configs/tooling/model_providers.json` → `tiers.free.quality_gate`
