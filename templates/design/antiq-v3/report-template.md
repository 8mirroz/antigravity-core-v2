# AntiQ v3 Audit Report

Run ID: `{{run_id}}`
Profile: `{{profile}}`
Routing Source: `{{execution.routing_source}}`
Orchestration Path: `{{execution.orchestration_path}}`

## Scores
- Overall: **{{scores.overall}}**

{{scores.dimensions_markdown}}

## Findings
{{findings_markdown}}

## Recommendations
{{recommendations_markdown}}

## Determinism
- Hash: `{{determinism.determinism_hash}}`
- Schema Version: `{{determinism.schema_version}}`
- Rules: `{{determinism.normalization_rules_csv}}`

## Artifact Convention
- `{{artifacts.result_path}}`
- `{{artifacts.report_path}}`
