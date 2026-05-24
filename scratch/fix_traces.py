import json
import os

trace_path = '/Users/user/antigravity-core/logs/agent_traces.jsonl'
temp_path = trace_path + '.tmp'

fixed_count = 0

with open(trace_path, 'r') as f_in, open(temp_path, 'w') as f_out:
    for line_num, line in enumerate(f_in, 1):
        line = line.strip()
        if not line:
            continue
        try:
            data = json.loads(line)
            if data.get('event_type') == 'agent_run_started' and 'status' not in data:
                data['status'] = 'ok'
                fixed_count += 1
            f_out.write(json.dumps(data) + '\n')
        except Exception as e:
            # If line is invalid JSON, keep it as is
            f_out.write(line + '\n')

os.replace(temp_path, trace_path)
print(f"Fixed {fixed_count} lines in trace file.")
