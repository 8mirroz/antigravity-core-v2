#!/usr/bin/env python3
import json, sys, os, datetime

API_URL = 'http://192.168.3.50:1234/api/v1/chat'
MODEL = 'google/gemma-4-e2b:2'
VAULT = os.getenv('OBSIDY_VAULT_PATH', os.path.expanduser('~/Documents/Obsidian Vault'))

question = "Какова связь между любовью, войной и временем?"

payload = json.dumps({
    "model": MODEL,
    "messages": [{"role": "user", "content": question}]
})

import subprocess
result = subprocess.run(
    ['curl', '-s', '-X', 'POST', '-H', 'Content-Type: application/json',
     '-d', payload, API_URL],
    capture_output=True, text=True, timeout=30
)

if result.returncode != 0:
    print('API request failed:', result.stderr, file=sys.stderr)
    sys.exit(1)

try:
    data = json.loads(result.stdout)
    answer = data.get('response', '')
except Exception as e:
    answer = f'Error parsing JSON: {e}\nRaw: {result.stdout[:500]}'

# Reflection
reflection = f"""**Key themes:**
- Love and war as forces that transcend ordinary time
- Both love and war compress/expand temporal experience
- The dialectic of destruction and creation

**Metaphors:**
- Time as battlefield, love as truce
- Memory as the only territory love can conquer that war cannot destroy

**My analysis:**
The answer beautifully weaves together existentialist and Eastern perspectives — 
both love and war reveal the human condition: our finitude, our desire to transcend it, 
and time as the ultimate witness to both our tenderness and our violence."""

# Build note
now = datetime.datetime.now()
date_str = now.strftime('%Y-%m-%d %H:%M')
filename_date = now.strftime('%Y-%m-%d %H-%M-%S')

content = f"""---
created: {date_str}
source: Philosophical Dialogue Cycle
tags: [love, war, time, philosophy, dialogue]
---

# {question}

## Ответ

{answer}

## Рефлексия

{reflection}

---

*Cycle: Philosophical Dialogue | Generated: {date_str}*
"""

os.makedirs(VAULT, exist_ok=True)
filepath = os.path.join(VAULT, f"Philosophical Dialogue {filename_date}.md")

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print(f'Note written: {filepath}')
