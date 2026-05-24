#!/usr/bin/env python3
"""
Philosophical Dialogue Helper
Handles API call and answer extraction for the shell wrapper.
"""
import json, os, sys, urllib.request, urllib.error

API_URL = "http://localhost:1234/v1/chat/completions"
MODEL = "google/gemma-4-e2b"
TIMEOUT = 150

def main():
    if os.getenv("ALLOW_LOCAL_MODEL", "").strip().lower() not in {"1", "true", "yes", "on"}:
        print("SKIP: local model disabled (set ALLOW_LOCAL_MODEL=1 to enable)", file=sys.stderr)
        sys.exit(0)

    question = sys.argv[1] if len(sys.argv) > 1 else ""
    if not question:
        print("ERROR: No question provided", file=sys.stderr)
        sys.exit(1)
    
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": question}],
        "temperature": 0.9,
    }
    
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        if e.code == 502:
            print(f"ERROR_NEEDS_MODEL: Server returned 502 — model not loaded", file=sys.stderr)
            sys.exit(10)
        print(f"ERROR: HTTP {e.code} {e.reason}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    
    try:
        d = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"ERROR: JSON parse failed ({e}): {raw[:200]}", file=sys.stderr)
        sys.exit(1)
    
    # OpenAI-style response
    choices = d.get("choices", [])
    if choices:
        msg = choices[0].get("message", {})
        content = msg.get("content", "")
        if content:
            # Escape for shell — replace newlines with literal \n for safe passing
            safe = content.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n")
            print(safe)
            sys.exit(0)
    
    # Fallback: raw JSON
    print(raw[:500], file=sys.stderr)
    print("ERROR: No answer found in response", file=sys.stderr)
    sys.exit(1)

if __name__ == "__main__":
    main()
