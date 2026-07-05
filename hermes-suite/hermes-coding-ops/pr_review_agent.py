import os
import subprocess
import json
from typing import List, Dict

# Helper to run shell commands safely (no interactive prompts)
def run_cmd(cmd: List[str], cwd: str = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)


def fetch_pr_diff(repo: str, pr_number: str) -> str:
    result = run_cmd(["gh", "pr", "diff", pr_number, "--repo", repo])
    if result.returncode != 0:
        raise RuntimeError(f"Failed to fetch PR diff: {result.stderr}")
    return result.stdout


def run_linters(repo_path: str) -> Dict[str, str]:
    # eslint for js/ts, flake8 for python – adjust as needed
    results = {}
    if os.path.isdir(os.path.join(repo_path, "node_modules")):
        eslint = run_cmd(["npx", "eslint", ".", "-f", "json"], cwd=repo_path)
        results["eslint"] = eslint.stdout if eslint.returncode == 0 else eslint.stderr
    if any(fname.endswith('.py') for fname in os.listdir(repo_path)):
        flake8 = run_cmd(["flake8", ".", "--format=json"], cwd=repo_path)
        results["flake8"] = flake8.stdout if flake8.returncode == 0 else flake8.stderr
    return results


def run_tests(repo_path: str) -> str:
    # Assume npm test or pytest depending on project
    if os.path.isfile(os.path.join(repo_path, "package.json")):
        test_res = run_cmd(["npm", "test", "--silent"], cwd=repo_path)
    elif os.path.isfile(os.path.join(repo_path, "pytest.ini")) or any(f.endswith('.py') for f in os.listdir(repo_path)):
        test_res = run_cmd(["pytest", "-q"], cwd=repo_path)
    else:
        test_res = subprocess.CompletedProcess(args=[], returncode=0, stdout="No tests found", stderr="")
    return test_res.stdout if test_res.returncode == 0 else test_res.stderr


def score_risk(lint_results: Dict[str, str], test_output: str) -> int:
    # Very naive risk scoring: 0 = low, 5 = high
    risk = 0
    for tool, out in lint_results.items():
        if out.strip():
            risk += 1
    if "FAIL" in test_output or "ERROR" in test_output:
        risk += 2
    return min(risk, 5)


def post_summary(messenger: str, channel_id: str, summary: Dict):
    # Currently supports Telegram via bot token env var, or Discord webhook URL.
    if messenger == "telegram":
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        chat_id = channel_id
        text = json.dumps(summary, ensure_ascii=False, indent=2)
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        subprocess.run(["curl", "-s", "-X", "POST", url, "-d", f"chat_id={chat_id}&text={text}"])
    elif messenger == "discord":
        webhook_url = channel_id
        payload = {"content": json.dumps(summary, ensure_ascii=False, indent=2)}
        subprocess.run(["curl", "-s", "-X", "POST", webhook_url, "-H", "Content-Type: application/json", "-d", json.dumps(payload)])
    else:
        raise ValueError("Unsupported messenger")


def main():
    # Expected env vars: REPO, PR_NUMBER, MESSENGER, CHANNEL_ID
    repo = os.getenv("REPO")
    pr_number = os.getenv("PR_NUMBER")
    messenger = os.getenv("MESSENGER", "telegram")
    channel_id = os.getenv("CHANNEL_ID")
    if not all([repo, pr_number, channel_id]):
        raise RuntimeError("Missing required environment variables")
    # Clone repo shallowly into /tmp/repo
    work_dir = "/tmp/repo"
    subprocess.run(["git", "clone", "--depth", "1", f"https://github.com/{repo}.git", work_dir], check=True)
    diff = fetch_pr_diff(repo, pr_number)
    linters = run_linters(work_dir)
    tests = run_tests(work_dir)
    risk = score_risk(linters, tests)
    summary = {
        "repo": repo,
        "pr": pr_number,
        "diff_snippet": diff[:500],
        "linters": linters,
        "tests": tests[:500],
        "risk_score": risk,
    }
    post_summary(messenger, channel_id, summary)
    # Save summary to a JSON file for later reference
    with open("/tmp/pr_review_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
