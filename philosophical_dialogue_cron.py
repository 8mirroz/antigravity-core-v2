import json, sys
import os
from hermes_tools import terminal, write_file, read_file
API_URL = 'http://192.168.3.50:1234/api/v1/chat'
MODEL = 'google/gemma-4-e2b:2'
VAULT = f"{os.getenv('OBSIDY_VAULT_PATH', os.path.expanduser('~/Documents/Obsidian Vault'))}"
question = "Какова связь между любовью, войной и временем?"
payload = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": question}]})
# Send request via curl
cmd = f"curl -s -X POST -H 'Content-Type: application/json' -d '{payload}' {API_URL}"
resp = terminal(command=cmd, timeout=30)
if resp['exit_code'] != 0:
    print('API request failed', resp['output'], file=sys.stderr)
    sys.exit(1)
# Parse response
try:
    data = json.loads(resp['output'])
    answer = data.get('response', '')
except Exception as e:
    answer = f'Error parsing JSON: {e}'
# Reflection
reflection = f"Reflection on the answer:\n{answer}\n\nMetaphors and insights:\n... (to be filled manually)"
# Create markdown note
import datetime
now = datetime.datetime.now().strftime('%Y-%m-%d %H-%M-%S')
filename = f"{VAULT}/Philosophical Dialogue {now}.md"
content = f"# {question}\n\n**Answer:**\n{answer}\n\n**Reflection:**\n{reflection}\n\nTags: #love #war #time #philosophy #dialogue"
write_file(path=filename, content=content)
print('Note written to', filename)
