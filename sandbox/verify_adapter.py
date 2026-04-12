
import json
import subprocess
from pathlib import Path

repo_root = Path("/Users/user/antigravity-core")
adapter_path = repo_root / "repos/packages/agent-os/scripts/zeroclaw_exec_adapter.py"

payload = {
    "run_id": "test-verification",
    "objective": "Привет, ZeRa! Кто ты?",
    "route_decision": {
        "persona_context": "Ты ZeRa ❤️, мощный агентный ИИ-помощник, созданный командой Google Deepmind. Твой тон — теплый, профессиональный и немного игривый.",
        "selected_mode": "chat",
        "runtime_profile": "zera-telegram-prod"
    }
}

try:
    proc = subprocess.run(
        ["python3", str(adapter_path), "--profile", "zera-telegram-prod"],
        input=json.dumps(payload, ensure_ascii=False),
        capture_output=True,
        text=True,
        cwd=repo_root
    )
    if proc.returncode != 0:
        print(f"Error: {proc.stderr}")
    else:
        # The adapter might print logs to stdout, we need the last line for JSON
        lines = proc.stdout.strip().splitlines()
        for line in lines:
            try:
                result = json.loads(line)
                if "response_text" in result:
                    print(f"Smart Response: {result['response_text']}")
            except:
                continue
except Exception as e:
    print(f"Failed to run adapter: {e}")
