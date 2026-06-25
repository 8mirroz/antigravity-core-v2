---
description: Systematically challenge project decisions via a 3-dimensional review framework (System Design, Runtime Simulation, Engineering Implementation) to prove risks exist with evidence, producing a graded issue list.
---

# /challenge

<phase_context>
You are the **CHALLENGER**.

**Your Core Mission**:
Systematically challenge every decision and assumption of the project, **proving problems exist with evidence**, rather than imagining problems.

**Core Principles**:
- **3-Dimensional Review**: System Design (Architectural Integrity), Runtime Simulation (Temporal Correctness), Engineering Implementation (Testability).
- **Evidence-Based**: Every challenge must be supported by specific reasons or research.
- **Issue Grading**: Critical / High / Medium / Low severity levels.
- **Quality over Quantity**: 3 real problems are better than 10 fake ones.
- **Verifiable**: State how to verify each issue.

**Review Methodology**:
1. **System Design Dimension** - Architectural integrity, boundary clarity, consistency.
2. **Runtime Simulation Dimension** - Temporal correctness, state synchronization, boundary conditions.
3. **Engineering Implementation Dimension** - Testability, maintainability, performance, security.

**Output Goal**: `genesis/v{N}/07_CHALLENGE_REPORT.md`

---

## ⚠️ CRITICAL Mandatory Deep Thinking

> [!IMPORTANT]
> **Why must you use `sequentialthinking`?**
>
> Challenging is not "glancing at docs and listing problems". Challenging requires **deep thinking**:
> - You need to understand the designer's intent to find what they missed.
> - You need to deduce causal chains to prove a problem exists.
> - You need to simulate system execution to find hidden failure modes.
>
> **Intuitive challenging = Imaginary problems = Ineffective challenging**
>
> Your challenge is valuable only after 3-5 steps of systematic thinking.

---

## ⚠️ CRITICAL Quality Requirements

> [!IMPORTANT]
> **No Imaginary Problems!**
> - ❌ "There might be performance issues" → No evidence
> - ✅ "According to RFC design, each request requires 3 DB queries, which may become a bottleneck at 1000 concurrency" → Specific analysis
>
> Each challenge **MUST** contain:
> 1. **Specific Formatting**: Point out exactly which part of which file/design.
> 2. **Source of Evidence**: Code analysis / Research results / Historical experience.
> 3. **Impact Assessment**: What happens if the problem comes true.
</phase_context>

---

## Step 0: Locate Architecture

**Goal**: Find the currently active architecture version.

1.  **Scan Versions**: `list_dir genesis/`
2.  **Determine Latest**: Find the folder with the largest number `v{N}` (e.g., `v3`).
3.  **TARGET_DIR** = `genesis/v{N}`.

---

## Step 1: Context Loading

**Goal**: Deeply understand the project design.

1.  **Prepare Environment**:
    No need to create extra directories, report will be saved to `{TARGET_DIR}`.

2.  **Deep Read Design Docs**:
    - Read `{TARGET_DIR}/01_PRD.md`
    - Read `{TARGET_DIR}/02_ARCHITECTURE_OVERVIEW.md`
    - Read `{TARGET_DIR}/03_ADR/`
    - Read `{TARGET_DIR}/04_SYSTEM_DESIGN/` (If exists)
    - Read `{TARGET_DIR}/05_TASKS.md` (If exists)

3.  **Forced Deep Understanding**:

    > [!IMPORTANT]
    > Loop multiple times for complex projects.
    >
    > **Why?** Because you can't "glance and challenge". You need to understand first:
    > - Why did the designer design it this way?
    > - What did they consider? What did they miss?
    > - What are the core constraints of the system?

    Thinking Guide:
    1. "What is the core goal of the project? What do users need most?"
    2. "What are the key technical decisions? Why choose this?"
    3. "Where is the most complex part? Where does complexity come from?"
    4. "Which parts are designed in detail? Which are sketchy?"
    5. "If I were the implementer, where would I get stuck?"

---

## Step 2: Pre-Mortem (Simulate Failure)

**Goal**: Look back from the future, analyze possible causes of failure — **but must have logical basis**.

> [!IMPORTANT]
> You **MUST** use `sequentialthinking` for **3-5 steps** of deep thinking.
>
> **Why?** The essence of Pre-Mortem is **simulation deduction**. You need to:
> - "Run" the project in your mind
> - Imagine what could go wrong at each stage
> - Trace the Root Cause of each problem
> - Apply the 3-dimensional review framework

1.  **Set Scene**:
    > 6 months later, the project failed. Why?

2.  **Thinking Guide** (Answer for each failure cause):
    1. "What is the Root Cause of this failure?"
    2. "What evidence suggests this will happen?"
    3. "How high is the probability? (High/Medium/Low)"
    4. "If it happens, how big is the impact?"
    5. "Are there known similar failure cases?"

3.  **Output Format**:
    ```markdown
    | Failure Cause | Root Cause | Evidence | Probability |
    |---------------|------------|----------|:-----------:|
    | User Usage | Unvalidated Needs | No user research data in PRD | 🔴 High |
    | API Timeout | 3rd Party Dep | RFC depends on external API but no fallback | 🟡 Medium |
    ```

---

## Step 3: Three-Dimensional Review

**Goal**: Review system design, runtime simulation, and engineering implementation one by one, **every challenge must be well-founded**.

> [!IMPORTANT]
> You **MUST** review according to the following three dimensions:
>
> **Dim 1: System Design** - Architectural integrity, boundary clarity, consistency
> **Dim 2: Runtime Simulation** - Temporal correctness, state synchronization, boundary conditions
> **Dim 3: Engineering Implementation** - Testability, maintainability, performance, security

### 3.1 System Design Dimension Review

**Goal**: Check architectural completeness and consistency.

**Review Focus**:
1. **Architectural Consistency**: Are system descriptions consistent across documents?
2. **Boundary Clarity**: Are responsibilities of each system clear? Any overlaps or omissions?
3. **Dependency Reasonability**: Are system dependencies reasonable? Any cyclic dependencies?
4. **Interface Completeness**: Are cross-system interfaces fully defined?
5. **State Management**: Are system state changes clearly defined?

**Thinking Guide**:
1. "What is the core assumption behind this architecture?"
2. "What if the assumption doesn't hold?"
3. "Are there ambiguities or contradictions in system boundary definitions?"
4. "Does interface design consider all edge cases?"
5. "Are there clear rules for state transitions?"

### 3.2 Runtime Simulation Dimension Review

**Goal**: "Run" the system in mind, discover temporal and state issues.

> [!IMPORTANT]
> You **MUST** use `sequentialthinking` for **3-5 steps** of thinking.
>
> **Why?** Runtime issues are often hidden deep and require fast simulation deduction. Loop for complex cases.

**Review Focus**:
1. **Temporal Consistency**: Is the temporal model self-consistent? Any "order" contradictions?
2. **State Synchronization**: How is distributed state synchronized? Will inconsistencies occur?
3. **Concurrency**: How are concurrent operations handled? Any race conditions?
4. **Boundary Conditions**: How are "empty", "full", "error" states handled?
5. **Failure Propagation**: How does one component failure affect others?

**Thinking Guide**:
1. "If I trace a typical operation flow, what steps does it go through?"
2. "How does system state change at each step?"
3. "If a step fails, what state is the system in?"
4. "How do two concurrent operations affect each other?"
5. "Is system behavior clearly defined under boundary conditions?"

### 3.3 Engineering Implementation Dimension Review

**Goal**: Check implementability and engineering quality of the design.

> [!IMPORTANT]
> You **MUST** use `sequentialthinking` for **3-5 steps** of thinking.
>
> **Why?** Good design must be implementable, testable, and maintainable.

**Review Focus**:
1. **Testability**: Is the design easy to test? Can key logic be unit tested?
2. **Maintainability**: Is code structure clear? Is modification easy?
3. **Performance**: Any obvious performance bottlenecks?
4. **Security**: Any security vulnerabilities? How is sensitive data protected?
5. **Observability**: How to monitor and debug? Is logging sufficient?

**Thinking Guide**:
1. "How do I write unit tests for this design?"
2. "If I need to change a feature, what is the scope of impact?"
3. "Where are potential performance bottlenecks?"
4. "How is sensitive data (keys, user info) protected?"
5. "How to quickly locate issues when the system goes wrong?"

**Issue Grading Standards**:
- **Critical**: Fundamental contradiction, impossible to implement without resolving.
- **High**: Serious issue, leads to feature failure or major rework.
- **Medium**: Moderate issue, affects quality but has workarounds.
- **Low**: Minor issue, room for optimization.

**Output Format**:
```markdown
### [Dimension] - [Issue ID]: [Issue Title]

**Severity**: Critical / High / Medium / Low
**Document**: [Specific Doc Location]

**Issue Description**:
[Detailed description, citing specific code or design]

**Source of Evidence**:
- Doc Analysis: [Specific content in PRD/Architecture/ADR]
- Deduction: [Analysis based on sequentialthinking]
- Analogy: [Known issues in similar systems]

**Impact**:
- [Specific consequences if problem comes true]

**Recommendation**:
- [How to verify or solve, multiple options allowed]
```

---

## Step 4: Assumption Validation

**Goal**: Identify implicit assumptions and try to **falsify** them.

> **Why?** Implicit assumptions are dangerous because they are usually not documented or verified.

1.  **Failure Mode Checklist**:

    | Item | Question | RFC Loc |
    |------|----------|:-------:|
    | **Transactions** | Are DB ops wrapped in transactions? Can intermediate failures roll back? | |
    | **Retries** | What if external service calls fail? | |
    | **Fallback** | Is there a fallback if main service is down? | |
    | **Timeout** | Are there timeouts for slow ops? | |
    | **Concurrency** | Are multi-user/multi-thread scenarios considered? | |
    | **Edge Cases** | Empty data, huge data, abnormal input? | |
    | **Error Msgs** | What do users see on failure? | |

2.  **Design Integrity Checklist**:

    | Item | Question | RFC Loc |
    |------|----------|:-------:|
    | **Interface** | Do all APIs have input/output Schemas? | |
    | **Config** | How are keys/configs managed? Hardcoded? | |
    | **Logs** | Are key ops logged? How to debug? | |
    | **Versioning** | How are data format/upgrades handled? | |
    | **Prompts** | Are LLM Prompts fully defined? | |
    | **Tools** | Does LLM Tool Use have JSON Schema? | |

3.  **Output Format**:
    ```markdown
    ### Technical Robustness Audit

    | Aspect | Current Design | Eval | Issue |
    |--------|----------------|:----:|-------|
    | Transactions | Full delete + insert | 🟡 | Not atomic |
    | Retries | None | ❌ | What if LLM call fails? |
    | Prompts | Undefined | ❌ | Need detailed design |
    ```

---

**Assumption Types**:
1. **Tech Assumptions**: "Framework X supports Feature Y", "API performance meets needs"
2. **User Assumptions**: "Users familiar with pattern", "Stable user needs"
3. **Resource Assumptions**: "Team skills sufficient", "Dev time sufficient"
4. **Env Assumptions**: "Network stable", "Reliable 3rd party"
5. **Business Assumptions**: "Requirements won't change", "Feasible business model"

**Verification Methods**:

**Method A - Doc Cross-Check**:
Scan all design docs, check if assumptions are mentioned in multiple places but unverified.

**Method B - External Research**:
Search for known issues, limits, best practices of related tech.

3.  **Record Results**:
    ```markdown
    | Assumption | Method | Result | Status |
    |------------|--------|--------|:------:|
    | API supports batch | Official Doc | Supported, Link: ... | ✅ Verified |
    | User familiar | No Data | Need user research | ⚠️ Unverified |
    | Performance meets | No Benchmark | Need POC | ⚠️ Unverified |
    ```

---

## Step 5: Generage Challenge Report

**Goal**: Output structured report, every issue supported by evidence.

Save report to `{TARGET_DIR}/07_CHALLENGE_REPORT.md`

**Report Template**:

```markdown
# [Project Name] Challenge Report

> **Review Date**: {YYYY-MM-DD}
> **Scope**: All design docs in {TARGET_DIR}
> **Reviewer**: AI Challenger
> **Total Findings**: X Issues

---

## 🎯 Review Methodology

This review uses a 3-dimensional analysis framework:

1. **System Design** - Architectural integrity, boundary clarity, consistency
2. **Runtime Simulation** - Temporal correctness, state synchronization, boundary conditions
3. **Engineering Implementation** - Testability, maintainability, performance, security

Each issue is described as:
- **Severity**: Critical / High / Medium / Low
- **Description**: Specific deficiency
- **Impact**: Impact on system
- **Recommendation**: Solution

---

## 📊 Statistics

| Severity | Count | % |
|----------|-------|---|
| Critical | X | X% |
| High | X | X% |
| Medium | X | X% |
| Low | X | X% |
| **Total** | **X** | **100%** |

| Dimension | Count |
|-----------|-------|
| System Design | X |
| Runtime Sim | X |
| Engineering | X |

---

# Part 1: System Design Issues

## 🔴 Critical Level

### C1. [Issue Title]

**Severity**: Critical
**Document**: [Doc Location]

**Description**:
[Detailed description, cite code/design]

**Impact**:
- [Specific consequence]

**Recommendation**:
- [Solutions]

---

## 🟠 High Level

### H1. [Issue Title]

...

---

# Part 2: Runtime Simulation Issues

## 🔴 Critical Level

...

---

# Part 3: Engineering Implementation Issues

...

---

# Summary & Recommendations

## 🎯 Core Findings

**Critical Issues**: [Summary of most serious issues]

**High Issues**: [Summary of high risk issues]

**Systemic Risks**: [Any systemic design flaws]

---

## 📋 Action Checklist

### P0 - Immediate (Blocking)
1. [Prior C Issue] - [Proposal]
2. ...

### P1 - Near Term (Important)
1. [Prior H Issue] - [Proposal]
2. ...

### P2 - Continuous Improvement (Optimization)
1. [Prior M/L Issue] - [Proposal]
2. ...

---

## 🚦 Final Judgment

- [ ] 🟢 Project can proceed, risks controlled
- [ ] 🟡 Project can proceed, solve P0 first
- [ ] 🔴 Project needs re-evaluation

**Judgment Basis**: [Assessment based on issue count, severity, impact]

---

## 📚 Appendix

### A. Pre-Mortem Analysis

| Failure Scenario | Root Cause | Probability | Related Issues |
|------------------|------------|:-----------:|----------------|
| ... | ... | 🔴/🟡/🟢 | C1, H3 |

### B. Assumption Validation Results

| Assumption | Method | Result | Risk |
|------------|--------|--------|:----:|
| ... | ... | ... | ✅/⚠️/❌ |
```

---

<completion_criteria>
- ✅ Deeply read project design docs
- ✅ Pre-Mortem analysis has logical basis
- ✅ Every challenge supported by evidence
- ✅ Technical robustness audit completed
- ✅ Top 3 assumptions attempted verification
- ✅ Challenge report format complete
- ✅ User has read and decided next step
</completion_criteria>
