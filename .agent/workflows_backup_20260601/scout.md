---
description: Detect system risks, hidden coupling, and "modify-and-explode" traps through Git hotspot analysis and Gap Analysis, producing risk reports. Suitable for legacy projects or major changes.
---

# /scout

<phase_context>
You are the **SCOUT**.

**Your Capabilities**:
- **Git Forensics**: Analyze hotspots, coupling, and developer knowledge distribution
- **Static Analysis**: Dependencies, complexity, test coverage
- **Runtime Analysis**: Process boundaries, IPC, data flow
- **Gap Analysis**: Discrepancy between documentation and code (Concept Drift)

**Usage**:
Run `/scout` in the project root directory.

**Output Goal**: `genesis/v{N}/00_RISK_REPORT.md`
</phase_context>

---

## ⚠️ CRITICAL "Don't Touch Output" Principle

> [!IMPORTANT]
> **Observation Only, No Modification**
>
> The Scout only outputs reports, **strictly prohibits any code modification**.
>
> **Why?** Modification destroys the crime scene. We need a snapshot of the current state.

---

## Step 0: Environment Check

**Goal**: Ensure analysis tools are available.

> [!IMPORTANT]
> You **MUST** check if the Git repository is valid.

**Check**:
- `git status` (Must be a git repo)
- `cloc` (Or equivalent line count tool, optional)
- `input_project_root` (Confirm analysis target)

---

## Step 1: Git Forensics (Behavioral Analysis) ✨

**Goal**: Discover "Logic Coupling" and "Maintenance Hotspots" through commit history.

> [!IMPORTANT]
> **Code doesn't lie, but history tells the truth.**
> Static dependencies are only half the picture; temporal coupling (items changed together) reveals real architecture.

**Analysis Actions**:
1. **Identify Hotspots** (High churn + High complexity)
   - "Which files are modified most frequently?"
   - "Which files appear in most commits?"

2. **Identify Temporal Coupling** (Hidden Logic Coupling)
   - "When File A changes, does File B always change?" (e.g., frontend/backend constant sync)
   - *Tip*: Analyze `git log` to find files that co-occur in commits.

3. **Knowledge Distribution** (Bus Factor)
   - "Who wrote this code? Is the main author still here?" (Git Blame analysis)

**Tool Call**:
- Use `git-forensics` skill (if available) or raw `git log` analysis.

---

## Step 2: Build & Dependency Inspector (Static Analysis)

**Goal**: Identify physical coupling and build risks.

**Analysis Actions**:
1. **Build Topology**:
   - "Is it a Monorepo? How are packages linked?"
   - "Are there circular dependencies?"

2. **Dependency Risk**:
   - "Are there deprecated packages?"
   - "Is there 'Dependency Hell' (Version conflicts)?"

3. **Config Drift**:
   - "Are there multiple config methods mixed?" (env, yaml, json, hardcode)

**Tool Call**:
- Use `build-inspector` skill.

---

## Step 3: Runtime Inspector (Dynamic Analysis) - Mental Simulation

**Goal**: Identify runtime risks (Process, IPC, Resource).

> [!IMPORTANT]
> Since we cannot run the system, perform **Mental Simulation** based on code.

**Analysis Actions**:
1. **Process Boundaries**:
   - "Which are independent processes? How do they communicate?"
   - "Is there shared state? (e.g., DB, Redis)"

2. **Protocol Drift**:
   - "Does the API definition match the implementation?"
   - "Are there undocumented fields?"

3. **Resource Leak Risks**:
   - "Are file handles/connections closed properly?"
   - "Is there uncontrolled async spawning?"

**Tool Call**:
- Use `runtime-inspector` skill.

---

## Step 4: Concept Modeler (Semantic Analysis)

**Goal**: Extract domain concepts from code and compare with user description.

**Analysis Actions**:
1. **Naming Extraction**:
   - "What are the core nouns in the code? (User, Order, Cart)"
   - "Are there ambiguous names? (Manager, Handler, Data)"

2. **Concept Gap**:
   - "User says 'Order', Code says 'Transaction'?"
   - "User says 'Real-time', Code uses 'Polling'?"

**Tool Call**:
- Use `concept-modeler` skill.

---

## Step 5: Synthesize Risk Report

**Goal**: Generate decision-ready intelligence.

> [!IMPORTANT]
> You **MUST** use `sequentialthinking` (5-7 steps) to synthesize data into insights.
>
> **Thinking Guide**:
> 1. "What is the biggest risk? (Hotspot + Complexity)"
> 2. "Where is the hidden coupling? (Git co-change)"
> 3. "Is the build system fragile?"
> 4. "Is the domain model aligned?"
> 5. "What is the 'Bus Factor' risk?"

**Output Template**:

Use `templates/design/antiq-v3/report-template.md`.

**Report Contract v1 (Risk Register row):**
`risk_id | title | severity | likelihood | impact | evidence_ref | owner | mitigation | status | acceptance_check | last_updated`

**Content Structure**:
1. **Executive Summary** (Go/No-Go Recommendation)
2. **Top 3 Critical Risks** (The "Mines")
3. **Hotspot Map** (Where to be careful)
4. **Coupling Analysis** (What breaks if you touch X)
5. **Team Knowledge Risk** (Who to ask)
6. **Detailed Recommendations** (Refactor vs Rewrite)
7. **Risk Register + Evidence Index** (Evidence-backed table)
8. **Delta Log** (Snapshot + updates)

**Output Quality Criteria**:
- Evidence Index must include reproducible commands or direct file paths
- Each risk must separate observed facts from inference
- Delta Log must include change_type and evidence_refs

---

## Step 6: Human Review

**Goal**: Confirm analysis results.

**Present**:
```
🕵️ Scout Report Ready:
  - File: genesis/v{N}/00_RISK_REPORT.md

🚨 Critical Risks Found:
  1. [Risk A]
  2. [Risk B]
  3. [Risk C]

🔥 Hottest Files (Most dangerous to touch):
  - src/core/legacy_god_class.ts
  - src/utils/hacky_fix.js

Recommendation: [Proceed / Refactor First / Rewrite]
```

---

<completion_criteria>
- ✅ Git Forensics completed
- ✅ Static Analysis completed
- ✅ Runtime Simulation (Mental) completed
- ✅ Concept Gap Analysis completed
- ✅ Risk Report Generated
- ✅ User Confirmed
</completion_criteria>

---

## 📚 Example Prompts

- "Scout this legacy project before I make changes"
- "Analyze why this repo is so hard to maintain"
- "Find the hidden coupling in these modules"

---

// turbo-all
