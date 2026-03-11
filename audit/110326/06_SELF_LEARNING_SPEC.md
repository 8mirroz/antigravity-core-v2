# Self-Learning Enforcement Mechanism
**Priority:** 4 (Critical for autonomy)  
**Current Score:** 4.4/10 → **Target:** 8.0/10  
**Status:** Design Specification

---

## Overview

This specification transforms self-learning from an advisory practice to an **enforced completion gate**, ensuring knowledge capture is mandatory, validated, and actionable.

---

## 1. Enforcement Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Task Completion Flow                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Task Execution Complete                                        │
│         ↓                                                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Completion Gate Check (Router Middleware)              │   │
│  │                                                          │   │
│  │  IF complexity >= C3:                                   │   │
│  │    → Check: retro_written?                              │   │
│  │    → Check: retro_validated?                            │   │
│  │    → Check: pattern_extracted? (if C4+)                 │   │
│  │                                                          │   │
│  │  IF any check fails:                                    │   │
│  │    → BLOCK completion                                   │   │
│  │    → Prompt agent with template                         │   │
│  │    → Return to retro-writing step                       │   │
│  └─────────────────────────────────────────────────────────┘   │
│         ↓ (all checks pass)                                     │
│  Mark task complete                                             │
│         ↓                                                       │
│  Emit trace events                                              │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Configuration Changes

### 2.1 Router Middleware

```yaml
# Add to configs/orchestrator/router.yaml

completion_gates:
  enabled: true
  enforce_by_complexity:
    C1:
      require_retro: false
      require_pattern: false
    C2:
      require_retro: false
      require_pattern: false
    C3:
      require_retro: true
      require_pattern: false
      validation_required: true
    C4:
      require_retro: true
      require_pattern: true
      validation_required: true
      adr_update_check: true
    C5:
      require_retro: true
      require_pattern: true
      validation_required: true
      adr_update_check: true
      council_review: true

  retro:
    template: "docs/patterns/KI_CAPTURE_TEMPLATE.md"
    path_pattern: "docs/ki/retro_{{task_id}}.md"
    max_length: 2000  # tokens
    min_length: 200   # tokens
    
  pattern:
    path_pattern: "docs/patterns/{{task_type}}_{{YYYYMMDD}}_{{task_id}}.md"
    extraction_prompt: ".agent/prompts/pattern_extraction.md"
    
  validation:
    schema: ".agent/schemas/retro_validation.json"
    auto_reject_invalid: true
    max_retries: 2
```

### 2.2 Task State Machine

```yaml
# Add to .agent/config/task_states.yaml

states:
  - name: "executing"
    transitions:
      - to: "retro_required"
        condition: "complexity >= C3 AND execution_complete"
      - to: "complete"
        condition: "complexity <= C2 AND execution_complete"
  
  - name: "retro_required"
    entry_action: "prompt_agent_write_retro"
    transitions:
      - to: "retro_writing"
        condition: "agent_acknowledged"
  
  - name: "retro_writing"
    transitions:
      - to: "retro_validation"
        condition: "retro_file_created"
  
  - name: "retro_validation"
    entry_action: "validate_retro"
    transitions:
      - to: "pattern_extraction"
        condition: "validation_passed AND complexity >= C4"
      - to: "complete"
        condition: "validation_passed AND complexity == C3"
      - to: "retro_writing"
        condition: "validation_failed AND retries < 2"
      - to: "escalated"
        condition: "validation_failed AND retries >= 2"
  
  - name: "pattern_extraction"
    entry_action: "extract_pattern"
    transitions:
      - to: "complete"
        condition: "pattern_saved"
  
  - name: "complete"
    exit_action: "emit_trace_events"
  
  - name: "escalated"
    entry_action: "notify_orchestrator"
```

---

## 3. Retro Validation System

### 3.1 Validation Schema

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "Retro Validation Schema",
  "type": "object",
  "required": [
    "task_id",
    "task_type",
    "complexity",
    "symptom",
    "root_cause",
    "fix_applied",
    "verification_command",
    "verification_result"
  ],
  "properties": {
    "task_id": {
      "type": "string",
      "format": "uuid",
      "description": "Unique task identifier"
    },
    "task_type": {
      "type": "string",
      "enum": ["T1", "T2", "T3", "T4", "T5", "T6", "T7"]
    },
    "complexity": {
      "type": "string",
      "enum": ["C1", "C2", "C3", "C4", "C5"]
    },
    "symptom": {
      "type": "string",
      "minLength": 20,
      "maxLength": 500,
      "description": "Observable error or issue"
    },
    "root_cause": {
      "type": "string",
      "minLength": 30,
      "maxLength": 1000,
      "description": "Underlying cause (not surface symptom)"
    },
    "fix_applied": {
      "type": "string",
      "minLength": 20,
      "maxLength": 2000,
      "description": "Description of fix with code diff reference"
    },
    "verification_command": {
      "type": "string",
      "minLength": 1,
      "maxLength": 500,
      "description": "Command to verify fix"
    },
    "verification_result": {
      "type": "string",
      "enum": ["passed", "failed", "partial"],
      "description": "Result of verification command"
    },
    "routing_implications": {
      "type": "string",
      "maxLength": 500,
      "description": "Should routing policy change based on this?"
    }
  },
  "custom_rules": {
    "no_secrets": {
      "pattern": "^(?!.*(api[_-]?key|secret|password|token|credential)).*$",
      "flags": "is",
      "message": "Retro contains potential secrets"
    },
    "has_verification": {
      "condition": "verification_command != '' AND verification_result == 'passed'",
      "message": "Verification required and must pass"
    },
    "no_speculation": {
      "pattern": "^(?!.*(maybe|perhaps|might|could|speculate)).*$",
      "flags": "im",
      "message": "Avoid speculation; state facts only",
      "exception": "Explicitly marked hypotheses"
    }
  }
}
```

### 3.2 Validation Implementation

```python
# repos/packages/agent-os/src/agent_os/learning/retro_validator.py

import re
import json
from pathlib import Path
from typing import Tuple, List, Dict, Any
from jsonschema import validate, ValidationError


class RetroValidator:
    """Validates knowledge capture entries before acceptance."""
    
    SCHEMA_PATH = ".agent/schemas/retro_validation.json"
    SECRET_PATTERNS = [
        r'api[_-]?key\s*[=:]\s*["\']?[A-Za-z0-9]{16,}',
        r'secret\s*[=:]\s*["\']?[A-Za-z0-9]{8,}',
        r'password\s*[=:]\s*["\']?.{4,}',
        r'bearer\s+[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+',
    ]
    SPECULATION_WORDS = ['maybe', 'perhaps', 'might', 'could', 'speculate']
    
    def __init__(self, schema_path: str = None):
        self.schema_path = schema_path or self.SCHEMA_PATH
        self.schema = self._load_schema()
    
    def _load_schema(self) -> dict:
        """Load validation schema."""
        with open(self.schema_path, 'r') as f:
            return json.load(f)
    
    def validate(self, retro: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate retro entry against schema and custom rules.
        
        Returns:
            (is_valid, list_of_errors)
        """
        errors = []
        
        # Schema validation
        try:
            validate(instance=retro, schema=self.schema)
        except ValidationError as e:
            errors.append(f"Schema validation: {e.message}")
        
        # Custom rule: No secrets
        retro_text = json.dumps(retro).lower()
        for pattern in self.SECRET_PATTERNS:
            if re.search(pattern, retro_text, re.IGNORECASE):
                errors.append("Security: Potential secret detected")
                break
        
        # Custom rule: Has verification
        if not retro.get('verification_command', '').strip():
            errors.append("Verification: Command required")
        if retro.get('verification_result') != 'passed':
            errors.append("Verification: Result must be 'passed'")
        
        # Custom rule: No speculation (unless marked)
        speculation_found = False
        for word in self.SPECULATION_WORDS:
            if word in retro_text:
                # Check if explicitly marked as hypothesis
                if 'hypothesis:' not in retro_text and 'speculation:' not in retro_text:
                    speculation_found = True
                    break
        
        if speculation_found:
            errors.append(
                "Content: Avoid speculation. "
                "Mark hypotheses explicitly with 'Hypothesis:' prefix"
            )
        
        # Length checks
        for field in ['symptom', 'root_cause', 'fix_applied']:
            content = retro.get(field, '')
            if len(content) < self.schema['properties'][field]['minLength']:
                errors.append(f"Content: '{field}' too short (min {self.schema['properties'][field]['minLength']} chars)")
        
        return (len(errors) == 0, errors)
    
    def validate_file(self, file_path: str) -> Tuple[bool, List[str]]:
        """Validate retro from file."""
        content = Path(file_path).read_text()
        
        # Try to parse as markdown with frontmatter
        retro = self._parse_markdown_frontmatter(content)
        return self.validate(retro)
    
    def _parse_markdown_frontmatter(self, content: str) -> dict:
        """Extract structured data from markdown frontmatter."""
        # Simple frontmatter parser (YAML between --- markers)
        import yaml
        
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                frontmatter = yaml.safe_load(parts[1])
                return frontmatter
        
        # Fallback: try to extract key fields from content
        retro = {}
        for field in self.schema['required']:
            # Look for "**Field**:" pattern
            match = re.search(rf'\*\*{field}\*\*:\s*(.+?)(?=\n\*\*|$)', content, re.DOTALL)
            if match:
                retro[field] = match.group(1).strip()
        
        return retro
```

---

## 4. Ralph's Loop Failure Capture

### 4.1 Problem

Current Ralph's Loop isolation prevents learning from failed iterations.

### 4.2 Solution: Failure Journal

```yaml
# Add to .agent/config/model_router.yaml

ralph_loop:
  failure_capture:
    enabled: true
    journal_path: ".agent/memory/ralph_failures.jsonl"
    
    capture_on_each_iteration:
      - model_used
      - score
      - score_breakdown
      - sandbox_result
      - failure_reason (if failed)
      - key_decisions
    
    include_in_retro: true
    retro_section: "## Ralph's Loop Iterations\n\n{iterations_summary}"
```

### 4.3 Failure Journal Schema

```json
{
  "iteration_id": "uuid-v4",
  "task_id": "uuid",
  "iteration_number": 1,
  "model": "deepseek/deepseek-v3:free",
  "timestamp": "ISO-8601",
  
  "score": {
    "overall": 0.65,
    "breakdown": {
      "correctness": 0.70,
      "speed": 0.60,
      "code_quality": 0.65,
      "token_efficiency": 0.70,
      "tool_success_rate": 0.55
    }
  },
  
  "sandbox": {
    "executed": true,
    "passed": false,
    "error": "AssertionError: expected 5, got 4",
    "test_output": "..."
  },
  
  "failure_analysis": {
    "primary_cause": "off-by-one error in loop",
    "secondary_factors": ["insufficient edge case handling"],
    "key_decisions": [
      "Chose array iteration over recursion",
      "Used 0-based indexing"
    ]
  },
  
  "learning_points": [
    "Array length calculation needs +1 for inclusive range",
    "Edge case: empty input not handled"
  ]
}
```

---

## 5. Pattern Promotion Pipeline

### 5.1 Automatic Pattern Detection

```python
# repos/packages/agent-os/src/agent_os/learning/pattern_detector.py

class PatternDetector:
    """
    Automatically detect reusable patterns from completed retros.
    """
    
    PROMOTION_CRITERIA = {
        'min_success_count': 3,      # Pattern used successfully 3+ times
        'min_domain_specificity': 0.6,  # Not too generic
        'max_age_days': 90,          # Pattern from last 90 days
        'validation_required': True,  # Must pass validation
    }
    
    def detect_candidates(self) -> List[dict]:
        """Find pattern candidates from retro database."""
        # 1. Load all retros
        retros = self._load_retros()
        
        # 2. Group by task_type + root_cause_pattern
        clusters = self._cluster_by_similarity(retros)
        
        # 3. Score each cluster
        candidates = []
        for cluster in clusters:
            score = self._score_cluster(cluster)
            if score >= self.PROMOTION_CRITERIA['min_success_count']:
                candidates.append({
                    'cluster_id': cluster.id,
                    'pattern_summary': cluster.summary,
                    'retro_count': len(cluster.retros),
                    'score': score,
                    'domain': cluster.domain,
                })
        
        return sorted(candidates, key=lambda x: x['score'], reverse=True)
    
    def _cluster_by_similarity(self, retros: List[dict]) -> List[Cluster]:
        """Cluster retlos by root cause similarity."""
        # Use semantic similarity on root_cause field
        # Algorithm: DBSCAN or simple threshold-based clustering
        pass
    
    def _score_cluster(self, cluster: Cluster) -> float:
        """Score cluster for pattern promotion."""
        score = 0
        
        # Base score: number of successful applications
        score += len(cluster.retros) * 1.0
        
        # Bonus: domain specificity
        if cluster.domain_specificity > 0.6:
            score += 2.0
        
        # Bonus: recency
        avg_age = self._average_age_days(cluster.retros)
        if avg_age < 30:
            score += 1.0
        elif avg_age < 60:
            score += 0.5
        
        return score
```

### 5.2 Promotion Workflow

```markdown
# /pattern-promote

<role:PATTERN_CURATOR>
Goal: Review pattern candidates → Promote to docs/patterns/
</role>

<candidates>
  Load from: .agent/memory/pattern_candidates.json
  Generated by: PatternDetector (nightly job)
</candidates>

<review>
  For each candidate:
    1. Read cluster summary
    2. Sample 2-3 retlos from cluster
    3. Check: Reusable? Clear? Actionable?
    4. Decision: Promote | Reject | Needs refinement
</review>

<promote>
  If "Promote":
    1. Extract common elements
    2. Write pattern doc (template: docs/patterns/PATTERN_TEMPLATE.md)
    3. Save to: docs/patterns/{domain}_{pattern_name}.md
    4. Link to source retlos
</promote>

<output>
  Pattern promotion report:
    - Promoted: N patterns
    - Rejected: M patterns (with reasons)
    - Needs refinement: K patterns
</output>
```

---

## 6. Knowledge Retrieval Integration

### 6.1 Pre-Task Context Injection

```yaml
# Add to configs/orchestrator/router.yaml

context_injection:
  enabled: true
  
  # Before task starts, load relevant patterns
  pre_task:
    query_pattern: "{task_type} {domain}"
    source: "docs/patterns/"
    top_k: 3
    min_relevance: 0.7
    
  # During task, suggest relevant retlos
  during_task:
    trigger: "error_detected OR decision_point"
    query_pattern: "{current_context}"
    source: "docs/ki/"
    top_k: 2
```

### 6.2 Retrieval API

```python
# repos/packages/agent-os/src/agent_os/learning/retriever.py

class KnowledgeRetriever:
    """Retrieve relevant knowledge for current task context."""
    
    def __init__(self):
        self.pattern_index = self._build_pattern_index()
        self.retro_index = self._build_retro_index()
    
    def get_relevant_patterns(self, task_type: str, domain: str, top_k: int = 3) -> List[dict]:
        """Get patterns relevant to current task."""
        query = f"{task_type} {domain}"
        return self._semantic_search(query, self.pattern_index, top_k)
    
    def get_relevant_retros(self, context: str, top_k: int = 2) -> List[dict]:
        """Get retlos relevant to current context (e.g., error message)."""
        return self._semantic_search(context, self.retro_index, top_k)
    
    def _semantic_search(self, query: str, index: dict, top_k: int) -> List[dict]:
        """Semantic search with cosine similarity."""
        # Embed query
        query_embedding = self._embed(query)
        
        # Score all entries
        scored = []
        for entry_id, entry in index.items():
            similarity = cosine_similarity(query_embedding, entry['embedding'])
            if similarity >= 0.7:  # min_relevance
                scored.append((similarity, entry))
        
        # Return top-k
        scored.sort(key=lambda x: x[0], reverse=True)
        return [entry for _, entry in scored[:top_k]]
```

---

## 7. Trace Events

### 7.1 Event Schema

```json
{
  "event_type": "retro_written",
  "timestamp": "ISO-8601",
  "task_id": "uuid",
  "complexity": "C3",
  "retro_path": "docs/ki/retro_uuid.md",
  "validation": {
    "passed": true,
    "attempts": 1,
    "errors": []
  },
  "pattern_extracted": false,
  "duration_seconds": 120
}

---

{
  "event_type": "ralph_iteration",
  "timestamp": "ISO-8601",
  "task_id": "uuid",
  "iteration": 2,
  "model": "deepseek/deepseek-v3:free",
  "score": 0.68,
  "sandbox_passed": false,
  "failure_captured": true,
  "journal_path": ".agent/memory/ralph_failures.jsonl"
}

---

{
  "event_type": "pattern_promoted",
  "timestamp": "ISO-8601",
  "pattern_id": "uuid",
  "pattern_name": "react_useeffect_cleanup",
  "domain": "frontend",
  "source_retros": ["uuid1", "uuid2", "uuid3"],
  "promotion_score": 5.5
}
```

---

## 8. Implementation Roadmap

### Phase 1: Enforcement Gate (Days 1-2)

- [ ] Add `completion_gates` to router.yaml
- [ ] Implement task state machine
- [ ] Create retro validation schema
- [ ] Update triage workflow to set retro requirement

### Phase 2: Validation System (Days 2-3)

- [ ] Implement RetroValidator class
- [ ] Add secret detection
- [ ] Add speculation detection
- [ ] Create validation feedback loop

### Phase 3: Ralph's Loop Integration (Day 3-4)

- [ ] Create failure journal schema
- [ ] Update Ralph's Loop to capture failures
- [ ] Add failure summary to retlos

### Phase 4: Pattern Pipeline (Days 4-5)

- [ ] Implement PatternDetector
- [ ] Create pattern promotion workflow
- [ ] Build pattern index for retrieval

### Phase 5: Retrieval Integration (Day 5)

- [ ] Implement KnowledgeRetriever
- [ ] Add pre-task context injection
- [ ] Add during-task suggestion system

---

## 9. Success Metrics

| Metric | Baseline | Target | Measurement |
|--------|----------|--------|-------------|
| Retro capture rate | ~30% (voluntary) | 100% (enforced) | % of C3+ with retro |
| Validation pass rate | N/A | >85% | % passing first attempt |
| Pattern extraction | ~5% | >40% | % of C4+ with pattern |
| Knowledge reuse | ~10% | >50% | Tasks using prior patterns |
| Self-learning score | 4.4/10 | 8.0/10 | Composite metric |

---

**Status:** Ready for implementation  
**Review:** Agent OS Team, Architecture Council  
**Next:** Master Planner task decomposition
