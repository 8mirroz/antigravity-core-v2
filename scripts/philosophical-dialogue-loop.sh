#!/bin/bash
# Philosophical Dialogue Loop — Love, War, and Time
# Iterates every 30 minutes, appending to Obsidian vault

VAULT_PATH="/Users/user/Documents/Obsidian Vault"
DIALOGUE_FILE="$VAULT_PATH/dialogue-love-war-time.md"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Guard: block local-model calls unless explicitly enabled.
if [[ "${ALLOW_LOCAL_MODEL:-0}" != "1" ]]; then
    echo "[$(date)] SKIP: local model disabled (set ALLOW_LOCAL_MODEL=1 to enable)"
    exit 0
fi

# Wait initial 30 minutes before first run
echo "[$(date)] Philosophical Dialogue Loop started. Waiting 30min before first iteration..."
sleep 1800

ITERATION=2
while true; do
    TIMESTAMP=$(date +"%Y-%m-%dT%H:%M:%S")
    echo "[$TIMESTAMP] Iteration #$ITERATION starting..."

    python3 << 'PYEOF'
import urllib.request
import json
import time
import os
from datetime import datetime

vault_path = os.path.expanduser("~/Documents/Obsidian Vault")
file_path = os.path.join(vault_path, "dialogue-love-war-time.md")
os.makedirs(vault_path, exist_ok=True)

url = "http://localhost:1234/v1/chat/completions"

# Build conversation — continue from previous themes
payload = {
    "model": "qwen/qwen3-4b",
    "messages": [
        {
            "role": "system",
            "content": "You are a deep philosophical dialogue companion. Engage in rich, poetic, and intellectually rigorous philosophical exploration. Draw from existentialism, phenomenology, Stoicism, Eastern philosophy, literature, and poetry. Be deeply reflective, use metaphor and analogy, and never be superficial. Respond directly with philosophical content — no thinking or reasoning tags."
        },
        {
            "role": "user",
            "content": "Continue the philosophical dialogue on love, war, and time. We have established that they are woven together as threads on the loom of existence — that love and war are not opposites but two faces of the same coin pressed into the palm of time. Now: deepen this inquiry. Explore what it means that time is the silent judge and the only thing that can make us whole. What does the 'fragile, burning balance' between love and war reveal about the human condition? What is the third thing — beyond love and war — that time weaves them toward? Speak as a philosopher-poet."
        }
    ],
    "temperature": 0.92,
    "max_tokens": 1536
}

data = json.dumps(payload).encode("utf-8")
req = urllib.request.Request(
    url,
    data=data,
    headers={"Content-Type": "application/json", "Accept": "application/json"}
)

start = time.time()
try:
    with urllib.request.urlopen(req, timeout=300) as resp:
        elapsed = time.time() - start
        result = json.loads(resp.read().decode("utf-8"))
    
    msg = result["choices"][0]["message"]
    content = msg.get("content", "").strip()
    reasoning = msg.get("reasoning_content", "")
    
    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    
    entry = f"""

---

## Iteration #{__import__('os').environ.get('ITER', '?')} — {now}

**Model:** qwen/qwen3-4b (via LM Studio localhost:1234)
**Duration:** ~{int(elapsed)}s | 1536 max_tokens | temperature 0.92

### Prompt
> Continue the philosophical dialogue on love, war, and time. Deepen the inquiry into what it means that time is the silent judge and the only thing that can make us whole. What does the 'fragile, burning balance' between love and war reveal about the human condition? What is the third thing — beyond love and war — that time weaves them toward?

### Response

{content}

### Reasoning Summary
{reasoning[:500] if reasoning else '(compact reasoning)'}

"""
    
    with open(file_path, "a") as f:
        f.write(entry)
    
    print(f"✅ Iteration complete in {elapsed:.1f}s — appended to vault ({len(content)} chars)")
    
except Exception as e:
    import traceback
    err = traceback.format_exc()
    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    entry = f"""

---

## Iteration #{__import__('os').environ.get('ITER', '?')} — {now}

**Status:** ❌ ERROR — {e}

```
{err}
```

"""
    with open(file_path, "a") as f:
        f.write(entry)
    print(f"❌ Iteration failed: {e}")

PYEOF

    echo "[$(date)] Iteration complete. Sleeping 30 minutes..."
    sleep 1800
    ITERATION=$((ITERATION + 1))
done
