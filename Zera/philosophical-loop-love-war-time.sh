#!/bin/bash
# Philosophical Dialogue Loop: Love, War, and Time
# Runs indefinitely, documenting reflections every 30 minutes

VAULT_DIR="/Users/user/Obsidian/vault/notes"
SCRIPT_DIR="/Users/user/antigravity-core/Zera"
CYCLE_FILE="$SCRIPT_DIR/love-war-time-cycle.state"
LOG_FILE="$SCRIPT_DIR/philosophical-loop.log"
ITERVAL=1800  # 30 minutes in seconds

# Initialize cycle counter
if [ ! -f "$CYCLE_FILE" ]; then
    echo "1" > "$CYCLE_FILE"
fi

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
}

log "Starting philosophical dialogue loop: Love, War, and Time"

while true; do
    CYCLE=$(cat "$CYCLE_FILE")
    log "Starting iteration $CYCLE"
    
    # Run the philosophical cycle via hermes cron or direct execution
    # The cron job scheduler will handle re-triggering this script
    # For now, we just track state and wait
    
    echo $((CYCLE + 1)) > "$CYCLE_FILE"
    log "Iteration $CYCLE complete. Waiting ${ITERVAL}s before next cycle."
    
    sleep "$INTERVAL"
done
