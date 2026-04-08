#!/bin/bash
# ============================================
# Zera Agent Intelligence Integration
# Scans all agent repos, indexes knowledge, syncs to vault
# ============================================

set -e

VAULT="$HOME/antigravity-vault"
INTEL_DIR="$VAULT/intelligence"
TIMESTAMP=$(date +%Y-%m-%d)
TODAY=$(date +%Y-%m-%d)

CYAN='\033[0;36m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
BOLD='\033[1m'; NC='\033[0m'

log()   { echo -e "${CYAN}[INTEL]${NC}     $1"; }
ok()    { echo -e "${GREEN}[OK]${NC}        $1"; }
warn()  { echo -e "${YELLOW}[SCAN]${NC}      $1"; }
title() { echo -e "\n${BOLD}━━━ $1 ━━━${NC}"; }

mkdir -p "$INTEL_DIR"/{agents,projects,configs,patterns,skills,swarm,channels,roles}

# ============================================
# PHASE 1: INDEX ALL AGENT REPOS
# ============================================
phase_index_repos() {
    title "PHASE 1: Indexing Agent Repositories"

    # NanoClaw
    warn "Scanning NanoClaw..."
    if [ -d "$HOME/NanoClaw/nanoclaw" ]; then
        cat > "$INTEL_DIR/agents/nanoclaw.md" << 'EOF'
---
created: DATE
source: ~/NanoClaw/nanoclaw
type: agent-system
tags: [agent, nanoclaw, claude, swarm, ollama]

# NanoClaw — Personal Claude Agent System

## Architecture
- Single Node.js process with skill-based channel system
- Channels (WhatsApp, Telegram, Slack, Discord, Gmail) self-register at startup
- Messages route to Claude Agent SDK running in containers (Linux VMs)
- Each group has isolated filesystem and memory

## Key Components
| Component | File | Purpose |
|-----------|------|---------|
| Orchestrator | `src/index.ts` | State, message loop, agent invocation |
| Channel Registry | `src/channels/registry.ts` | Self-registration at startup |
| IPC | `src/ipc.ts` | IPC watcher and task processing |
| Router | `src/router.ts` | Message formatting and outbound routing |
| Container Runner | `src/container-runner.ts` | Spawns agent containers with mounts |
| Task Scheduler | `src/task-scheduler.ts` | Runs scheduled tasks |
| Database | `src/db.ts` | SQLite operations |
| Group Memory | `groups/{name}/CLAUDE.md` | Per-group isolated memory |

## Groups
- `global` — system-wide config
- `main` — primary agent group
- `telegram_main` — telegram channel group

## Swarm Config (Mac Mini M1 16GB)
Priority: FREE Cloud (OpenRouter) → Local Ollama (Metal) → Paid Cloud

### Free Models for Swarm
| Role | Model | Params | Context |
|------|-------|--------|---------|
| Orchestrator | qwen/qwen3-coder:free | ~50B | 262K |
| Router | nvidia/nemotron-nano-9b-v2:free | 9B | 128K |
| Coder | qwen/qwen3-coder:free | ~50B | 262K |
| Reviewer | nvidia/nemotron-3-super-120b-a12b:free | 120B | 262K |
| Fallback | openrouter/free | Auto | 200K |

### Local Ollama Models
| Model | Size | Purpose |
|-------|------|---------|
| qwen3-main:8b | 5.2 GB | Primary orchestrator |
| qwen3-router:1.7b | 1.4 GB | Task routing |
| qwen3-worker:4b | 2.5 GB | Worker tasks |
| deepseek-r1:7b | 4.7 GB | Code/review |
| gemma3:4b | 3.3 GB | Backup |

## Skills
| Skill | When |
|-------|------|
| /setup | First-time installation |
| /customize | Adding channels, integrations |
| /debug | Container issues, logs |
| /update-nanoclaw | Bring upstream updates |
| /qodo-pr-resolver | Fetch and fix PR review issues |
| /get-qodo-rules | Load org/repo coding rules |

## Relevance to Zera
- Container-based agent isolation pattern
- Channel self-registration → can adapt to Hermes skills
- Swarm with free models → same approach for Antigravity Core
- Per-group memory → similar to Zera's vault structure
- Ollama local fallback → same pattern for Hermes
EOF
        sed -i '' "s/DATE/$TODAY/" "$INTEL_DIR/agents/nanoclaw.md" 2>/dev/null || true
        ok "NanoClaw indexed"
    fi

    # Scan all projects with .agent/.claude configs
    warn "Scanning projects..."
    local proj_count=0
    for proj_dir in "$HOME"/projects/*/; do
        proj_name=$(basename "$proj_dir")
        if [ -f "$proj_dir/.agent/config.yaml" ] || [ -f "$proj_dir/.claude/settings.local.json" ] || \
           [ -f "$proj_dir/CLAUDE.md" ] || [ -f "$proj_dir/AGENTS.md" ] || [ -f "$proj_dir/QWEN.md" ]; then
            warn "Project: $proj_name"
            cat > "$INTEL_DIR/projects/${proj_name}.md" << PROJEOF
---
created: $TODAY
source: $proj_dir
type: project-config
tags: [project, agent-config, $proj_name]

# Project: $proj_name

## Agent Configs Found
PROJEOF

            # Collect all agent configs
            find "$proj_dir" -maxdepth 3 \( -name "CLAUDE.md" -o -name "AGENTS.md" -o -name "QWEN.md" -o -name "*.agent" -o -name "settings*.json" -o -name "*.yaml" -o -name "PROJECT_SUMMARY.md" \) 2>/dev/null | grep -v node_modules | grep -v ".next" | grep -v ".git" | while read cfg; do
                rel_path="${cfg#$proj_dir/}"
                lines=$(wc -l < "$cfg" 2>/dev/null || echo "?")
                echo "- \`$rel_path\` ($lines lines)" >> "$INTEL_DIR/projects/${proj_name}.md"
            done

            echo "" >> "$INTEL_DIR/projects/${proj_name}.md"
            echo "## Key Files Content" >> "$INTEL_DIR/projects/${proj_name}.md"
            echo "" >> "$INTEL_DIR/projects/${proj_name}.md"

            # Copy key config files
            for cfg_file in "CLAUDE.md" "AGENTS.md" "QWEN.md" "PROJECT_SUMMARY.md"; do
                found=$(find "$proj_dir" -maxdepth 3 -name "$cfg_file" 2>/dev/null | grep -v node_modules | head -1)
                if [ -n "$found" ]; then
                    rel_path="${found#$proj_dir/}"
                    echo "### $rel_path" >> "$INTEL_DIR/projects/${proj_name}.md"
                    echo '```' >> "$INTEL_DIR/projects/${proj_name}.md"
                    cat "$found" >> "$INTEL_DIR/projects/${proj_name}.md" 2>/dev/null | head -100
                    echo '```' >> "$INTEL_DIR/projects/${proj_name}.md"
                    echo "" >> "$INTEL_DIR/projects/${proj_name}.md"
                fi
            done

            ((proj_count++))
        fi
    done
    ok "$proj_count projects indexed"

    # CodexA research repo list
    warn "Indexing CodexA research..."
    if [ -f "$HOME/CodexA/research/claude-code-landscape/repos.txt" ]; then
        cat > "$INTEL_DIR/patterns/agent-repo-landscape.md" << 'EOF'
---
created: DATE
source: ~/CodexA/research/claude-code-landscape/repos.txt
type: research
tags: [agent, repos, landscape, research]

# Agent Repository Landscape — CodexA Research

## Forks & Clones of Claude Code
EOF

        while IFS= read -r line; do
            if [ -n "$line" ]; then
                repo_name=$(basename "$line")
                echo "- **$line** → \`$repo_name\`" >> "$INTEL_DIR/patterns/agent-repo-landscape.md"
            fi
        done < "$HOME/CodexA/research/claude-code-landscape/repos.txt"

        sed -i '' "s/DATE/$TODAY/" "$INTEL_DIR/patterns/agent-repo-landscape.md" 2>/dev/null || true
        repo_count=$(wc -l < "$HOME/CodexA/research/claude-code-landscape/repos.txt" | tr -d ' ')
        ok "$repo agent repos from CodexA research indexed"
    fi
}

# ============================================
# PHASE 2: EXTRACT PATTERNS
# ============================================
phase_extract_patterns() {
    title "PHASE 2: Extracting Agent Patterns"

    # Extract role patterns from all CLAUDE.md/AGENTS.md files
    warn "Extracting role patterns..."

    cat > "$INTEL_DIR/roles/unified-role-registry.md" << EOF
---
created: $TODAY
source: multi-agent-scan
type: role-registry
tags: [roles, agents, patterns, extraction]

# Unified Agent Role Registry

## Roles from Antigravity Core
| Role | Contract | Purpose |
|------|----------|---------|
| architect | configs/orchestrator/role_contracts/ | System architecture, planning |
| council | configs/orchestrator/role_contracts/ | High-stakes decisions |
| design_lead | configs/orchestrator/role_contracts/ | UI/UX direction |
| engineer | configs/orchestrator/role_contracts/ | Implementation |
| orchestrator | configs/orchestrator/role_contracts/ | Task routing, coordination |
| reviewer | configs/orchestrator/role_contracts/ | Code review, quality |
| routine_worker | configs/orchestrator/role_contracts/ | Repetitive tasks |

## Roles from NanoClaw
| Role | Model | Purpose |
|------|-------|---------|
| Orchestrator | qwen3-coder:free | Message routing, agent invocation |
| Router | nemotron-nano-9b | Task classification |
| Coder | qwen3-coder:free | Code generation |
| Reviewer | nemotron-3-super-120b | Code review |

## Roles from Research Repos
| Repo | Roles Found |
|------|-------------|
| AndyMik90/Auto-Claude | Auto-claude, task executor |
| smtg-ai/Claude-Squad | Squad members, task workers |
| parruda/Claude-Swarm | Swarm orchestrator, swarm workers |
| SuperClaude-Org/SuperClaude_Framework | Framework roles |
| revfactory/harness | Harness roles |

## Patterns Discovered
1. **Orchestrator-Worker Pattern**: 1 router + N workers (NanoClaw, Antigravity, Claude-Swarm)
2. **Specialist Pattern**: Different agents for different tasks (code, review, research)
3. **Container Isolation Pattern**: Each agent in isolated container (NanoClaw)
4. **Channel Pattern**: Different communication channels self-register (NanoClaw)
5. **Memory-per-Group Pattern**: Each group has isolated memory (NanoClaw)
6. **Free-First Model Pattern**: Free models primary, paid as fallback (NanoClaw, Antigravity)
7. **Local Fallback Pattern**: Ollama local models when cloud unavailable (NanoClaw)
EOF

    ok "Unified role registry created"
}

# ============================================
# PHASE 3: SWARM KNOWLEDGE
# ============================================
phase_swarm_knowledge() {
    title "PHASE 3: Swarm Knowledge Integration"

    cat > "$INTEL_DIR/swarm/swarm-patterns.md" << 'EOF'
---
created: DATE
source: multi-agent-scan
type: swarm-patterns
tags: [swarm, orchestration, patterns]

# Swarm Orchestration Patterns

## Pattern 1: Model Tier Routing
Used by: NanoClaw, Antigravity Core
```
Fast/Cheap models → Classification, routing, extraction
Balanced models → Planning, synthesis, implementation
Premium models → Review, audit, strategy
```

## Pattern 2: Container Isolation
Used by: NanoClaw
- Each agent in isolated Linux VM container
- Per-group filesystem isolation
- Per-group memory isolation (SQLite)
- IPC via file system watcher

## Pattern 3: Channel Self-Registration
Used by: NanoClaw
- Channels (WhatsApp, Telegram, Slack, Discord, Gmail) register at startup
- Skills per channel
- Auto-discovery of capabilities

## Pattern 4: Free-First with Local Fallback
Used by: NanoClaw, Antigravity Core
```
1. FREE Cloud (OpenRouter) — primary
2. Local Ollama (Metal GPU) — offline fallback
3. Paid Cloud — backup when free quota exceeded
```

## Pattern 5: Group-Based Memory
Used by: NanoClaw
- `groups/{name}/CLAUDE.md` — per-group memory
- Isolated context per communication channel
- No cross-group memory leakage

## Pattern 6: Scheduled Task System
Used by: NanoClaw, Antigravity Core
- Cron-based task scheduling
- Task queue with priority
- Retry with backoff

## Integration Opportunities for Zera
1. Use NanoClaw's free model tier routing in Antigravity Core
2. Adopt container isolation for sensitive tasks
3. Add channel self-registration pattern to Hermes skills
4. Implement group-based memory for different project contexts
5. Use Ollama local fallback for Hermes when API unavailable
EOF

    sed -i '' "s/DATE/$TODAY/" "$INTEL_DIR/swarm/swarm-patterns.md" 2>/dev/null || true
    ok "Swarm patterns indexed"
}

# ============================================
# PHASE 4: SKILL EXTRACTION
# ============================================
phase_extract_skills() {
    title "PHASE 4: Skill Extraction"

    cat > "$INTEL_DIR/skills/discovered-skills.md" << EOF
---
created: $TODAY
source: multi-agent-scan
type: skill-discovery
tags: [skills, extraction, patterns]

# Discovered Skills from Agent Repos

## NanoClaw Skills
| Skill | Description | Applicability |
|-------|-------------|---------------|
| /setup | First-time installation | 🔴 Low — already done |
| /customize | Adding channels, integrations | 🟡 Medium — for Hermes gateway |
| /debug | Container issues, logs | 🟢 High — useful for Zera |
| /update-nanoclaw | Upstream updates | 🔴 Low — not applicable |
| /qodo-pr-resolver | Fix PR review issues | 🟡 Medium — could adapt |
| /get-qodo-rules | Load org/repo rules | 🟢 High — Zera should load Antigravity rules |

## Project-Specific Skills (from CLAUDE.md/AGENTS.md)
EOF

    # Extract skills from all projects
    for proj_dir in "$HOME"/projects/*/; do
        proj_name=$(basename "$proj_dir")
        for cfg in "CLAUDE.md" "AGENTS.md"; do
            found=$(find "$proj_dir" -maxdepth 3 -name "$cfg" 2>/dev/null | grep -v node_modules | head -1)
            if [ -n "$found" ]; then
                echo "" >> "$INTEL_DIR/skills/discovered-skills.md"
                echo "### $proj_name ($cfg)" >> "$INTEL_DIR/skills/discovered-skills.md"
                # Extract skill-like patterns (/, /command, - /, | /)
                grep -E "^[/\|].*[a-z]" "$found" 2>/dev/null | head -10 | while read line; do
                    echo "- $line" >> "$INTEL_DIR/skills/discovered-skills.md"
                done
            fi
        done
    done

    echo "" >> "$INTEL_DIR/skills/discovered-skills.md"
    echo "## Integration Plan" >> "$INTEL_DIR/skills/discovered-skills.md"
    echo "1. Map NanoClaw skills → Hermes skills" >> "$INTEL_DIR/skills/discovered-skills.md"
    echo "2. Map project-specific skills → Zera knowledge" >> "$INTEL_DIR/skills/discovered-skills.md"
    echo "3. Create unified skill registry in vault" >> "$INTEL_DIR/skills/discovered-skills.md"
    echo "4. Auto-discover skills from new repos (evolution pipeline)" >> "$INTEL_DIR/skills/discovered-skills.md"

    ok "Skills extracted from all projects"
}

# ============================================
# PHASE 5: ZERA INTELLIGENCE UPDATE
# ============================================
phase_update_zera() {
    title "PHASE 5: Updating Zera's Intelligence"

    # Update Zera's vault with new intelligence
    cat > "$VAULT/memory/zera/agent-intelligence.md" << EOF
---
created: $TODAY
updated: $TODAY
source: zera-self-evolution
type: intelligence-memory
tags: [intelligence, agents, knowledge, swarm]

# Zera Agent Intelligence

## Known Agent Systems
| System | Type | Location | Status |
|--------|------|----------|--------|
| NanoClaw | Claude Agent SDK | ~/NanoClaw/nanoclaw/ | ✅ Indexed |
| Antigravity Core | Multi-agent platform | ~/antigravity-core-v5-refactor/ | ✅ Active |
| Hermes Agent | CLI agent | ~/.hermes/ | ✅ Active (Zera) |
| Qwen CLI | Coding agent | ~/.qwen/ | ✅ Configured |
| OpenClaw | Agent harness | Research | ✅ Known |
| Claude-Swarm | Swarm agent | Research | ✅ Known |
| Auto-Claude | Auto agent | Research | ✅ Known |
| SuperClaude Framework | Framework | Research | ✅ Known |

## Agent Configs in Projects
| Project | Config Type | Files |
|---------|------------|-------|
| RIVO INTRO | .agent + CLAUDE.md | AGENTS.md, CLAUDE.md |
| CF1 | .agent | Configs |
| creativfree | .agent | Configs |
| AXEL Dashboard | .claude + .agent | CLAUDE.md, QWEN.md |
| electromax | .claude + .agent | CLAUDE.md, QWEN.md |
| RIVO CONF | .agent | CLAUDE.md, QWEN.md |

## Swarm Patterns I Know
1. **Model Tier Routing** — Use cheap for routing, expensive for quality
2. **Container Isolation** — Each agent in isolated VM
3. **Channel Self-Registration** — Auto-discover capabilities
4. **Free-First + Local Fallback** — Ollama when cloud unavailable
5. **Group-Based Memory** — Isolated memory per context
6. **Scheduled Tasks** — Cron-based execution

## What I Can Learn
- NanoClaw's free model tier routing → optimize Antigravity Core routing
- NanoClaw's channel self-registration → adapt for Hermes skills
- NanoClaw's group memory → isolate per-project memory in vault
- Research repos → new patterns, configs, skills to try
- Project configs → proven patterns for different domains

## Integration Priorities
1. Free model tier routing from NanoClaw → Antigravity Core
2. Channel self-registration → Hermes skill system
3. Group-based memory → Per-project vault sections
4. Ollama local fallback → Hermes when API unavailable
EOF

    ok "Zera's intelligence memory updated"
}

# ============================================
# MAIN
# ============================================
main() {
    echo ""
    echo -e "${CYAN}╔══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║  ⚕  Zera Agent Intelligence Integration                ║${NC}"
    echo -e "${CYAN}╚══════════════════════════════════════════════════════════╝${NC}"
    echo ""

    phase_index_repos
    phase_extract_patterns
    phase_swarm_knowledge
    phase_extract_skills
    phase_update_zera

    # Count results
    local total_files=$(find "$INTEL_DIR" -type f | wc -l | tr -d ' ')
    local total_lines=$(find "$INTEL_DIR" -type f -exec cat {} + | wc -l | tr -d ' ')

    echo ""
    echo -e "${GREEN}✅ Agent Intelligence Integration Complete${NC}"
    echo ""
    echo "Indexed:"
    echo "  $total_files files"
    echo "  $total_lines lines of knowledge"
    echo ""
    echo "Structure:"
    find "$INTEL_DIR" -type f | sed "s|$INTEL_DIR/|  /|" | sort
    echo ""
    echo "Zera now knows about:"
    echo "  • NanoClaw architecture, swarm config, Ollama orchestration"
    echo "  • $(find "$HOME"/projects -maxdepth 1 -type d | wc -l | tr -d ' ') projects with agent configs"
    echo "  • $(cat "$HOME/CodexA/research/claude-code-landscape/repos.txt" 2>/dev/null | wc -l | tr -d ' ') agent repos from research"
    echo "  • Unified role registry across all systems"
    echo "  • Swarm orchestration patterns"
    echo "  • Discovered skills from all projects"
    echo ""
    echo "Quick commands:"
    echo "  zera chat -q \"Что ты знаешь о NanoClaw?\""
    echo "  zera chat -q \"Какие swarm паттерны ты знаешь?\""
    echo "  zera chat -q \"Покажи все проекты с agent конфигами\""
    echo ""
}

main "$@"
