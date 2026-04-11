#!/bin/bash
# init_memory_quarantine.sh — Инициализация папки карантина для сомнительной памяти.

QUARANTINE_DIR=".agent/memory/quarantine"

echo "🌌 Initializing Memory Quarantine System..."

if [ ! -d "$QUARANTINE_DIR" ]; then
    mkdir -p "$QUARANTINE_DIR"
    echo "✅ Created directory: $QUARANTINE_DIR"
else
    echo "ℹ️ Directory already exists: $QUARANTINE_DIR"
fi

# Create README for the quarantine area
cat > "$QUARANTINE_DIR/README.md" <<EOF
# Memory Quarantine Area

This directory contains memory entries that failed quality gates or schema validation.

## Purpose
- Isolation of low-confidence or high-noise writes.
- Buffer for manual review by a Librarian or Audit agent.
- Prevention of database pollution.

## Lifecycle
- Items in this folder are NOT searchable by default.
- Retention: 14 days (defined in \`memory_catalog.yaml\`).
- Action: review → promote OR review → purge.
EOF

echo "✅ Quarantine README created."
echo "🌌 Memory Quarantine initialized successfully."
