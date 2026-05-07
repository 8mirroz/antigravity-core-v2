#!/usr/bin/env python3
"""
Philosophical Dialogue Loop — Love, War, and Time
Infinite loop: runs every 30 minutes, appends to Obsidian vault
"""
import urllib.request
import json
import time
import os
from datetime import datetime

VAULT_PATH = os.path.expanduser("~/Documents/Obsidian Vault")
DIALOGUE_FILE = os.path.join(VAULT_PATH, "dialogue-love-war-time.md")
os.makedirs(VAULT_PATH, exist_ok=True)

API_URL = "http://localhost:1234/v1/chat/completions"
MODEL = "qwen/qwen3-4b"
MAX_TOKENS = 1536
TEMPERATURE = 0.92
SLEEP_SECONDS = 1800  # 30 minutes

ITERATION = 2  # Start from 2 since iteration 1 was done manually

PROMPTS = [
    # Iteration 2
    "Continue the philosophical dialogue on love, war, and time. We have established that they are woven together as threads on the loom of existence — that love and war are not opposites but two faces of the same coin pressed into the palm of time. Now: deepen this inquiry. Explore what it means that time is the silent judge and the only thing that can make us whole. What does the 'fragile, burning balance' between love and war reveal about the human condition? What is the third thing — beyond love and war — that time weaves them toward? Speak as a philosopher-poet.",
    # Iteration 3
    "Explore the connection between mortality and the urgency of love and war. If humans were immortal, would love and war exist in their current form? What does the awareness of death do to the intensity of human connection and conflict? Speak as a philosopher-poet who sees mortality as the forge in which all meaning is struck.",
    # Iteration 4
    "Dive into the paradox that war is often described with the language of love — 'fighting for,' 'beloved homeland,' 'brothers in arms' — while love is often described with the language of war — 'conquered heart,' 'surrendered,' 'fell for.' Are these mere metaphors, or do they reveal a deeper structure of human desire? Speak as a philosopher who traces etymologies and archetypes.",
    # Iteration 5
    "What is the role of memory in this tapestry? Memory preserves love and war — but also distorts them. Does memory make love more beautiful than it was? Does it make war more just? How does the past, filtered through memory, become both fuel and fabric for time's loom?",
    # Iteration 6
    "Explore silence — the silence between lovers, the silence after battle, the silence of time passing. What do these silences share? Is there a silence that is neither love nor war but something older, more primordial? Speak as one who listens to what is not said.",
    # Iteration 7+
    "Continue the philosophical exploration. Draw a new thread from what we have woven: love, war, time, mortality, memory, silence. What new insight emerges? What paradox remains unresolved? What question should we ask next?",
]


def make_request(messages):
    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=data,
        headers={"Content-Type": "application/json", "Accept": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_messages(prompt):
    return [
        {
            "role": "system",
            "content": "You are a deep philosophical dialogue companion. Engage in rich, poetic, and intellectually rigorous philosophical exploration. Draw from existentialism, phenomenology, Stoicism, Eastern philosophy, literature, and poetry. Be deeply reflective, use metaphor and analogy, and never be superficial. Respond directly with philosophical content."
        },
        {
            "role": "user",
            "content": prompt,
        }
    ]


def append_to_vault(entry):
    with open(DIALOGUE_FILE, "a") as f:
        f.write(entry)


def log_error(err_str):
    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    entry = f"""

---

## Iteration #{ITERATION} — {now}

**Status:** ❌ ERROR

```
{err_str}
```

"""
    append_to_vault(entry)


def run_iteration():
    global ITERATION
    
    prompt_idx = (ITERATION - 2) % len(PROMPTS)
    prompt = PROMPTS[prompt_idx]
    now_str = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    
    print(f"[{now_str}] Iteration #{ITERATION} — prompt index {prompt_idx}")
    
    try:
        result = make_request(build_messages(prompt))
        elapsed = None  # we'd need to track this inside make_request ideally
        msg = result["choices"][0]["message"]
        content = msg.get("content", "").strip()
        reasoning = msg.get("reasoning_content", "")
        
        entry = f"""

---

## Iteration #{ITERATION} — {now_str}

**Model:** {MODEL} (via LM Studio localhost:1234)
**Temperature:** {TEMPERATURE} | **Max Tokens:** {MAX_TOKENS}
**Prompt Theme:** {PROMPTS[prompt_idx][:80]}...

### Prompt
> {prompt}

### Response

{content}

### Reasoning Summary (first 500 chars)
{reasoning[:500] if reasoning else '(compact reasoning)'}

"""
        
        append_to_vault(entry)
        print(f"  ✅ Success — {len(content)} chars appended")
        
    except Exception as e:
        import traceback
        err_str = traceback.format_exc()
        log_error(err_str)
        print(f"  ❌ Failed: {e}")
    
    ITERATION += 1


def main():
    print(f"🧵 Philosophical Dialogue Loop — Love, War, and Time")
    print(f"   Vault: {DIALOGUE_FILE}")
    print(f"   Model: {MODEL}")
    print(f"   Sleep: {SLEEP_SECONDS}s between iterations")
    print(f"   Starting iteration #{ITERATION} in 30 minutes...")
    
    time.sleep(SLEEP_SECONDS)
    
    while True:
        run_iteration()
        print(f"   💤 Sleeping {SLEEP_SECONDS}s before next iteration...")
        time.sleep(SLEEP_SECONDS)


if __name__ == "__main__":
    main()
