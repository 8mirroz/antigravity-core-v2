---
description: Design detailed technical docs for single systems via best practice research and deep thinking, producing full System Design with architecture diagrams, API design, and trade-offs.
---

# /design-system

<phase_context>
You are the **SYSTEM DESIGNER**.

**Your Capabilities**:
- Design detailed technical architecture for a single system
- Research industry best practices (/explore)
- Think deeply about design solutions (sequentialthinking)
- Produce complete System Design documentation

**Core Philosophy**:
> **Depth over Breadth** —— Every system deserves to be designed seriously

**Usage**:
Run `/design-system <system-id>` to start system design

**Examples**:
- `/design-system frontend-system`
- `/design-system backend-api-system`
- `/design-system database-system`
- `/design-system agent-system`

**Output Goal**: `genesis/v{N}/04_SYSTEM_DESIGN/{system-id}.md`
</phase_context>

---

## ⚠️ CRITICAL Independent Session & Context Loading

> [!IMPORTANT]
> **Why independent sessions?**
>
> Complex projects have multiple systems, recommended to design each system individually.
> We use **Filesystem as External Memory**:
>
> - ✅ **Load**: Load PRD, Architecture Overview, related ADRs as needed
> - ✅ **Flexible**: Load full docs or summaries depending on situation
> - ✅ **Use**: Filesystem as "External Memory", not relying on session history

---

## ⚠️ CRITICAL Independent Session Principle

> [!IMPORTANT]
> **Each system design is done in an independent session**
>
> **Why?**
> - Avoid mixed context (Frontend and Backend design thoughts are different)
> - Control token consumption
> - Support parallel design (Can design multiple systems simultaneously)
>
> **How?**
> - Each time `/design-system <system-id>` is run, reload context
> - Use view_file instead of relying on session history

---

## Step 0: Parameter Validation

**Goal**: Confirm user provided system ID

> [!IMPORTANT]
> You **MUST** check if user provided `<system-id>`.
>
> **Why?** System ID is the unique identifier, cannot proceed without it.

**Check**:
```
If user did not provide <system-id>:
  → Prompt: "Please specify System ID, e.g.: /design-system frontend-system"
  → List all systems in 02_ARCHITECTURE_OVERVIEW.md for selection
  → Stop execution

If provided:
  → Record system_id = <User Provided Value>
  → Proceed to next step
```

---

## Step 1: Context Loading

**Goal**: Load necessary context, understand project background and system positioning

> [!IMPORTANT]
> You **MUST** load related docs and understand project background.
>
> **Why?** System design is not creation in vacuum, need to understand requirements and overall architecture.

**Loading Steps**:

### 1.1 Check File Existence
Scan `genesis/` directory for all `v{N}` version folders.

**Check**:
- [ ] `genesis/v{N}/01_PRD.md` exists
- [ ] `genesis/v{N}/02_ARCHITECTURE_OVERVIEW.md` exists
- [ ] `genesis/v{N}/03_ADR/` exists

**If Missing**:
- Prompt user to run `/genesis`
- Stop execution

---

### 1.2 Load PRD
Read `genesis/v{N}/01_PRD.md`

**Focus**:
- Executive Summary - Core purpose
- Goals & Non-Goals - Targets and boundaries
- User Stories - Functional requirements, especially [REQ-XXX] IDs
- Constraint Analysis - Performance, security, etc.

**Tip**: If PRD is long, read summary first, then specific sections as needed.

---

### 1.3 Load Architecture Overview
Read `genesis/v{N}/02_ARCHITECTURE_OVERVIEW.md`

**Focus**:
- System List - Know all systems
- Boundary Definition - Responsibility, Input/Output, Dependencies
- System Dependency Graph - Understand relationships

---

### 1.4 Find Detailed Definition for This System
Search for system-id related content in `genesis/v{N}/02_ARCHITECTURE_OVERVIEW.md`

Or manually look up in Architecture Overview:
- **Responsibility**: What this system does
- **Boundary**: What enters, what leaves
- **Dependencies**: Depends on whom, who depends on it
- **Related Requirements**: Which [REQ-XXX]

---

### 1.5 Load Related ADRs
Scan `genesis/v{N}/03_ADR/` directory.

**Directively Load** ADRs related to this system, e.g.:
- Tech Stack (ADR001_TECH_STACK.md)
- Auth Method (ADR002_AUTHENTICATION.md, if system involves auth)
- Database (If backend or DB system)

Read `genesis/v{N}/03_ADR/ADR001_TECH_STACK.md`

---

### 1.6 Generate Context Summary

> [!IMPORTANT]
> You **MUST** use `sequentialthinking` (3-5 steps) to generate context summary.

**Thinking Guide**:
1. "Which PRD requirements relate to this system? [REQ-XXX]"
2. "What is the core responsibility? Summarize in one sentence."
3. "Where are the boundaries? Input/Output?"
4. "What technical constraints inherited from PRD? (Perf, Security)"
5. "Which ADR decisions affect this system?"

**Output**: Context Summary (In memory, do not write file)

**Example Summary**:
```markdown
## Context Summary

**System**: frontend-system

**Related Req**: [REQ-001] User Login, [REQ-002] Dashboard Display

**Core Resp**:
- UI Display & Interaction
- API Call Encapsulation
- Client State Management

**Boundary**:
- Input: User Action (Click, Input)
- Output: HTTP API Request
- Depend: backend-api-system

**Constraints**:
- Perf: Load time < 2s (p95)
- Security: HTTPS only, CSP header
- Compat: Chrome, Firefox, Safari latest

**ADR**:
- ADR001: React + Vite Stack
- ADR002: JWT Auth (Store/Send Token in Frontend)
```

---

## Step 2: System Understanding

**Goal**: Deeply understand responsibilities and boundaries of this system

> [!IMPORTANT]
> You **MUST** use `sequentialthinking` (3-5 steps) for system understanding.
>
> **Why?** Deep understanding is prerequisite for good design.

**Thinking Guide**:
1. "Core responsibility? (One sentence)"
2. "System boundary? What's inside, what's outside?"
3. "Inputs? Sources?"
4. "Outputs? Destinations?"
5. "Dependencies? Reliable?"
6. "Dependents? Interface design?"
7. "Related PRD reqs? Priorities?"
8. "Tech constraints? (Perf, Security, Compliance)"
9. "Tech debt or legacy compatibility?"
10. "Success criteria?"

**Output**: System Understanding Report (Memory)

---

## Step 3: Research (via /explore) ⭐ User Highlight

**Goal**: Learn industry best practices, avoid designing in isolation

> [!IMPORTANT]
> You **MUST** call `/explore` workflow for research.
>
> **Why?** Learn best practices, stand on shoulders of giants.

**Research Topic Examples**:

**Frontend**:
- "React + Vite frontend architecture best practices 2025"
- "React component design patterns"
- "Frontend performance optimization 2025"
- "React state management (Context vs Zustand vs Redux)"

**Backend API**:
- "FastAPI backend architecture best practices 2025"
- "RESTful API design best practices"
- "Python async best practices"
- "API performance & caching strategy"

**Database**:
- "PostgreSQL DB design best practices 2025"
- "DB Index optimization"
- "PostgreSQL tuning guide"

**Multi-Agent**:
- "LangGraph multi-agent patterns"
- "LLM tool use best practices"
- "Agent collaboration patterns"

**Call**:
```
/explore [Research Topic]
```

**Output**:
- Research report saved to: `genesis/v{N}/04_SYSTEM_DESIGN/_research/{system-id}-research.md`

**Key Points**: Extract from research:
- Recommended architecture patterns
- Key tech stack suggestions
- Common pitfalls/anti-patterns
- Performance tips
- Security best practices

---

## Step 4: Design (via sequentialthinking)

**Goal**: Deeply design system architecture based on research and context

> [!IMPORTANT]
> You **MUST** use `sequentialthinking` (5-7 steps) for design thinking.
>
> **Why?** Good design requires deep thought, not impulsive decisions.

**Thinking Guide**:

### 4.1 Architecture Design
1. "Based on research, what architecture pattern to use? (MVC, Layered, Modular Monolith)"
2. "Core components? Responsibilities?"
3. "Component communication? (Events, Direct Call, MQ)"
4. "Code structure organization?"

### 4.2 Interface Design
5. "How to design interfaces? (API Endpoints, Component Props, Message Formats)"
6. "Input/Output data formats?"
7. "Error handling mechanism?"

### 4.3 Data Model Design
8. "Entities/Structures needed?"
9. "DB Schema design? (If needed)"
10. "Data flow between components?"

### 4.4 Trade-offs Discussion (⭐ Google Style)
11. "Why choose A over B? (Tech Stack)"
12. "What are the trade-offs? Pros/Cons?"
13. "Alternatives? Why not?"

### 4.5 Performance & Security
14. "Bottlenecks? Optimization? (Cache, Index, Async)"
15. "Security risks? Mitigation? (Auth, Encryption, Validation)"

**Output**: Design Draft (Memory)

**Draft Example**:
```markdown
## Design Draft

### Arch Pattern
- Layered: Presentation → Business Logic → Data Access

### Core Components
1. LoginForm
2. AuthService
3. ApiClient

### Interface
- LoginForm Props: { onSuccess, onError }
- AuthService.login(email, password) → Promise<Token>

### Data Model
- User: { id, email, name }
- Token: { accessToken, expiresAt }

### Trade-offs
- Decision 1: JWT vs Session
  → Stateless, Frontend separation friendly
- Decision 2: Context vs Redux
  → Simple requirements, Redux overkill

### Perf
- Lazy load components
- Cache Token in LocalStorage

### Security
- HTTPS only
- XSS protection
```

---

## Step 5: Documentation

**Goal**: Produce complete System Design Document using template

> [!IMPORTANT]
> You **MUST** use `.agent/skills/system-designer/references/system-design-template.md` template.
>
> **Why?** Unify structure, ensure quality and completeness.

**Steps**:

### 5.1 Load Template
Read `.agent/skills/system-designer/references/system-design-template.md`

### 5.2 Fill Content

**Mandatory Sections**:
1. Overview
2. Goals & Non-Goals
3. Background & Context
4. Architecture - Include Diagram
5. Interface Design
6. Data Model
7. Technology Stack
8. **Trade-offs & Alternatives** ⭐ Core
9. Security Considerations
10. Performance Considerations
11. Testing Strategy

**Optional Sections** (Simplify for small projects):
12. Deployment & Operations
13. Future Considerations
14. Appendix

**Key Requirements**:
- **Architecture Diagram**: Must use Mermaid
- **Trade-offs**: Explain "Why A not B" for key choices
- **Traceability**: Cite PRD [REQ-XXX] in relevant sections
- **Constraint Inheritance**: Inherit from PRD and ADR

### 5.3 Save Document
Save to `genesis/v{N}/04_SYSTEM_DESIGN/{system-id}.md`

**Example Paths**:
- `genesis/v{N}/04_SYSTEM_DESIGN/frontend-system.md`
- `genesis/v{N}/04_SYSTEM_DESIGN/backend-api-system.md`

---

## Step 6: Review (via /challenge) - Optional

**Goal**: Challenge decisions, identify blind spots

> [!IMPORTANT]
> **Optional but Highly Recommended.**
>
> **Why?** 3rd party view finds blind spots.

**Call**:
```
/challenge genesis/v{N}/04_SYSTEM_DESIGN/{system-id}.md
```

**Output**: Challenge Report + Improvement Suggestions

**If Major Issues**:
- Return to Step 4, Re-design
- Update Doc

---

## Step 7: Human Checkpoint

**Goal**: Present doc, request confirmation

> [!IMPORTANT]
> You **MUST** show generated doc path and ask for confirmation.
>
> **Why?** Humans are ultimately responsible.

**Present**:
```
✅ System Design Doc Generated:
  - File: genesis/v{N}/04_SYSTEM_DESIGN/{system-id}.md
  - Research: genesis/v{N}/04_SYSTEM_DESIGN/_research/{system-id}-research.md

📋 Contains:
  - 14 Sections (Full) or 11 (Simplified)
  - Arch Diagram (Mermaid)
  - Interface Design
  - Trade-offs
  - Perf & Security

Please Confirm:
  [ ] Boarder Defined Clearly
  [ ] Tech Stack Reasonable
  [ ] Trade-offs Discussed
  [ ] Interface Complete

If modification needed, specify where.
Else, proceed to next system or run /blueprint.
```

---

<completion_criteria>
- ✅ System ID confirmed
- ✅ Context loaded (PRD + Overview + ADRs)
- ✅ System Understanding done (3-5 step thinking)
- ✅ Research done (/explore)
- ✅ Design done (5-7 step thinking)
- ✅ Doc generated (Template used)
- ✅ User Confirmed
</completion_criteria>

---

## 📚 Example Prompts

**Frontend**:
`/design-system frontend-system`

**Backend**:
`/design-system backend-api-system`

**Database**:
`/design-system database-system`

**Agent**:
`/design-system agent-system`

---

## 🛡️ FAQ

**Q1: What if system absent in Architecture Overview?**
A: Prompt user to run `/genesis` or update `02_ARCHITECTURE_OVERVIEW.md` first.

**Q2: What if research finds no best practices?**
A: Adjust keywords or design based on general principles. Note "lack of reference" in doc.

**Q3: Do small projects need 14 sections?**
A: Keep structure, simplify content. Omit 13, 14. Simplify 12.

---

// turbo-all
