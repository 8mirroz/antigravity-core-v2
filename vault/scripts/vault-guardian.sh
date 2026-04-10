#!/bin/bash
# Zera's Vault Guardian — runs daily to maintain knowledge base
VAULT="$HOME/antigravity-vault"
TODAY=$(date +%Y-%m-%d)

# 1. Scan for new sessions
new_sessions=$(find "$VAULT/memory/sessions" -name "*.md" -mtime -1 2>/dev/null | wc -l)
if [ "$new_sessions" -gt 0 ]; then
    echo "[$TODAY] Found $new_sessions new session(s) to process"
fi

# 2. Check for patterns
# Look for repeated topics in sessions
if command -v rg &>/dev/null; then
    top_topics=$(rg -o '^[A-Z][a-z]+-[a-z]+' "$VAULT/memory/sessions/" 2>/dev/null | sort | uniq -c | sort -rn | head -5)
    if [ -n "$top_topics" ]; then
        echo "[$TODAY] Top topics this week:"
        echo "$top_topics"
    fi
fi

# 3. Flag stale decisions (>30 days, no references)
for decision in "$VAULT/memory/decisions"/*.md; do
    if [ -f "$decision" ]; then
        name=$(basename "$decision")
        # Check if referenced anywhere
        refs=$(rg -l "$name" "$VAULT" --type md 2>/dev/null | wc -l)
        if [ "$refs" -le 1 ]; then
            echo "[$TODAY] Stale decision: $name (referenced $refs times)"
        fi
    fi
done

echo "[$TODAY] Vault guardian complete"
